#!/usr/bin/env python3
"""Export a complete published workflow snapshot as portable Agent Skills."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener


SOURCE_URL = "https://api.lama10.ai/api/mcp/workflows/export"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FILE_NAME = re.compile(r"[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)*")
INDEX = Path("skills/.published-workflows.json")


class RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, "Workflow export redirects are not allowed", headers, fp)


def fetch_snapshot():
    token = os.environ.get("LAMA10_WORKFLOW_EXPORT_TOKEN", "").strip()
    if not token or any(character.isspace() for character in token):
        raise ValueError("LAMA10_WORKFLOW_EXPORT_TOKEN must be configured for online export")
    request = Request(SOURCE_URL, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    # Never forward the export credential to a redirected host or insecure URL.
    with build_opener(RejectRedirects()).open(request, timeout=30) as response:
        return json.load(response)


def checked_name(value):
    if not isinstance(value, str) or len(value) > 64 or not NAME.fullmatch(value):
        raise ValueError("Invalid skill name in published workflow snapshot")
    return value


def reference_files(files):
    if not isinstance(files, list) or len(files) > 20:
        raise ValueError("Invalid workflow reference files")
    references = {}
    for file in files:
        if not isinstance(file, dict):
            raise ValueError("Invalid workflow reference file")
        filename = file.get("name")
        if not isinstance(filename, str) or len(filename) > 200 or not FILE_NAME.fullmatch(filename):
            raise ValueError("Invalid workflow reference filename")
        if filename in references or not isinstance(file.get("content"), str):
            raise ValueError("Duplicate or invalid workflow reference file")
        references[filename] = file["content"]
    return references


def render_snapshot(snapshot):
    if not isinstance(snapshot, dict) or type(snapshot.get("schema_version")) is not int or snapshot["schema_version"] != 1:
        raise ValueError("Unsupported published workflow snapshot")
    workflows = snapshot.get("workflows")
    if not isinstance(workflows, list):
        raise ValueError("Missing complete workflow catalog")
    output, records = {}, []
    for workflow in workflows:
        if not isinstance(workflow, dict):
            raise ValueError("Invalid published workflow")
        name = checked_name(workflow.get("name"))
        if name in {record["name"] for record in records}:
            raise ValueError("Duplicate published workflow name")
        for field in ("description", "useWhen", "notFor", "instructions"):
            if not isinstance(workflow.get(field), str):
                raise ValueError(f"Missing workflow field: {field}")
        description = workflow["description"]
        instructions = workflow["instructions"]
        if not description.strip() or len(description) > 1024 or "\n" in description or "\r" in description:
            raise ValueError("A skill needs a nonempty one-line description")
        if not instructions.strip() or len(instructions.splitlines()) > 500:
            raise ValueError("Published workflow instructions must contain 1–500 lines")
        if type(workflow.get("version")) is not int or workflow["version"] < 1:
            raise ValueError("Invalid published workflow version")
        published_at = workflow.get("published_at")
        if not isinstance(published_at, str) or datetime.fromisoformat(published_at.replace("Z", "+00:00")).tzinfo is None:
            raise ValueError("Invalid publication timestamp")
        references = reference_files(workflow.get("files"))
        body = f"---\nname: {name}\ndescription: {json.dumps(description, ensure_ascii=False)}\n---\n\n"
        body += f"## Use when\n\n{workflow['useWhen']}\n\n## Not for\n\n{workflow['notFor']}\n\n"
        body += instructions + ("" if instructions.endswith("\n") else "\n")
        if references:
            body += "\n## Workflow files\n\n" + "".join(
                f"- [{filename}](references/{filename})\n" for filename in sorted(references)
            )
        output[Path("skills") / name / "SKILL.md"] = body
        for filename, content in references.items():
            output[Path("skills") / name / "references" / filename] = content
        records.append({key: workflow[key] for key in ("name", "version", "published_at")})
    output[INDEX] = json.dumps({"schema_version": 1, "workflows": sorted(records, key=lambda record: record["name"])}, indent=2) + "\n"
    return output, {record["name"] for record in records}


# Gemini CLI and Antigravity manifests carry the same release version when present.
OPTIONAL_MANIFESTS = (Path("gemini-extension.json"), Path("antigravity/plugin.json"))


def next_manifests(root):
    paths = (Path("plugin.json"), Path(".claude-plugin/plugin.json"))
    paths += tuple(path for path in OPTIONAL_MANIFESTS if (root / path).is_file())
    manifests = [json.loads((root / path).read_text()) for path in paths]
    version = manifests[0]["version"]
    if any(manifest["version"] != version for manifest in manifests) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Plugin manifests must have matching release versions")
    major, minor, patch = map(int, version.split("."))
    for manifest in manifests:
        manifest["version"] = f"{major}.{minor}.{patch + 1}"
    return {path: json.dumps(manifest, indent=2) + "\n" for path, manifest in zip(paths, manifests)}


# The Antigravity installer refuses links outside its plugin folder, so it ships a real copy of skills/.
ANTIGRAVITY_SKILLS = Path("antigravity/skills")


def mirror_antigravity_skills(root):
    """Replaces antigravity/skills with an exact copy of skills/ when the Antigravity plugin exists."""
    target = root / ANTIGRAVITY_SKILLS
    if not (root / "antigravity").is_dir():
        return
    if target.is_symlink() or (root / "skills").is_symlink():
        raise ValueError("Refusing a symlinked Antigravity skills directory")
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(root / "skills", target, ignore=shutil.ignore_patterns(INDEX.name))


def sync(root, snapshot):
    output, names = render_snapshot(snapshot)
    if (root / "skills").is_symlink() or (root / INDEX).is_symlink():
        raise ValueError("Refusing a symlinked skills directory or index")
    old_index = json.loads((root / INDEX).read_text()) if (root / INDEX).exists() else {"schema_version": 1, "workflows": []}
    if not isinstance(old_index, dict) or old_index.get("schema_version") != 1 or not isinstance(old_index.get("workflows"), list):
        raise ValueError("Invalid generated skills ownership index")
    old_names = {checked_name(record["name"]) for record in old_index["workflows"]}
    current = {}
    for name in old_names | names:
        directory = root / "skills" / name
        if directory.exists() and name not in old_names:
            raise ValueError(f"Refusing to overwrite a hand-written skill: {name}")
        if directory.is_symlink() or any(path.is_symlink() for path in directory.rglob("*")):
            raise ValueError("Refusing a symlink inside generated skills")
        for path in directory.rglob("*"):
            if path.is_file():
                current[path.relative_to(root)] = path.read_text()
    if (root / INDEX).exists():
        current[INDEX] = (root / INDEX).read_text()
    if current == output:
        return False
    # Validate the complete snapshot, ownership and versions before touching files.
    manifests = next_manifests(root)
    for name in old_names:
        directory = root / "skills" / name
        if directory.exists():
            shutil.rmtree(directory)
    for relative, content in {**output, **manifests}.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    mirror_antigravity_skills(root)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Use a local JSON snapshot for offline validation")
    args = parser.parse_args()
    if args.snapshot:
        snapshot = json.loads(args.snapshot.read_text())
    else:
        snapshot = fetch_snapshot()
    root = Path(__file__).resolve().parents[1]
    changed = sync(root, snapshot)
    if not changed:
        # Keeps the Antigravity copy current after hand edits to skills/ as well.
        mirror_antigravity_skills(root)
    print(f"Published workflows: {len(snapshot['workflows'])}; {'updated skills and package version' if changed else 'already current'}")


if __name__ == "__main__":
    main()
