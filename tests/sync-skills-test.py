import copy
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request

spec = importlib.util.spec_from_file_location("sync_skills", Path(__file__).parents[1] / "scripts/sync-skills.py")
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)


class SyncSkillsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for relative in ("plugin.json", ".claude-plugin/plugin.json"):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"name": "lama10", "version": "0.3.0"}))
        manual = self.root / "skills/create-media/SKILL.md"
        manual.parent.mkdir(parents=True)
        manual.write_text("Hand-written media guidance")
        self.workflow = {
            "name": "image-style", "description": 'Create an image: "with style"',
            "useWhen": "A still image needs a style", "notFor": "Videos",
            "instructions": "Use the live Lama10 catalog.\nPreserve the requested style.",
            "files": [{"name": "guide.md", "content": "Reference guide"}],
            "version": 1, "published_at": "2026-11-30T10:00:00Z",
        }

    def snapshot(self, workflows=None):
        return {"schema_version": 1, "workflows": workflows if workflows is not None else [self.workflow]}

    def files(self):
        return {str(path.relative_to(self.root)): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}

    def test_exports_content_references_and_publication_metadata(self):
        self.assertTrue(exporter.sync(self.root, self.snapshot()))
        skill = (self.root / "skills/image-style/SKILL.md").read_text()
        self.assertIn(self.workflow["instructions"], skill)
        self.assertIn("references/guide.md", skill)
        self.assertEqual((self.root / "skills/image-style/references/guide.md").read_text(), "Reference guide")
        self.assertEqual(json.loads((self.root / exporter.INDEX).read_text())["workflows"][0]["version"], 1)
        self.assertEqual(json.loads((self.root / "plugin.json").read_text())["version"], "0.3.1")

    def test_identical_snapshot_does_not_change_files_or_versions(self):
        exporter.sync(self.root, self.snapshot())
        before = self.files()
        self.assertFalse(exporter.sync(self.root, self.snapshot()))
        self.assertEqual(self.files(), before)

    def test_published_instruction_whitespace_and_reference_text_are_preserved(self):
        self.workflow["instructions"] = "Preserve this hard break.  \nNext line.\n\n"
        self.workflow["files"][0]["content"] = "Guía original.  \n"
        exporter.sync(self.root, self.snapshot())
        self.assertIn(self.workflow["instructions"], (self.root / "skills/image-style/SKILL.md").read_text())
        self.assertEqual((self.root / "skills/image-style/references/guide.md").read_text(), self.workflow["files"][0]["content"])

    def test_publication_updates_remove_old_reference_files(self):
        exporter.sync(self.root, self.snapshot())
        self.workflow.update(instructions="New publication", files=[], version=2)
        exporter.sync(self.root, self.snapshot())
        self.assertFalse((self.root / "skills/image-style/references/guide.md").exists())
        self.assertIn("New publication", (self.root / "skills/image-style/SKILL.md").read_text())

    def test_rename_and_empty_catalog_remove_only_generated_skills(self):
        exporter.sync(self.root, self.snapshot())
        self.workflow["name"] = "image-from-style"
        exporter.sync(self.root, self.snapshot())
        self.assertFalse((self.root / "skills/image-style").exists())
        exporter.sync(self.root, self.snapshot([]))
        self.assertFalse((self.root / "skills/image-from-style").exists())
        self.assertEqual((self.root / "skills/create-media/SKILL.md").read_text(), "Hand-written media guidance")

    def test_invalid_snapshot_never_changes_a_previous_export(self):
        exporter.sync(self.root, self.snapshot())
        before = self.files()
        for invalid in ({"error": "temporarily_unavailable"}, {"schema_version": 1}, {"schema_version": True, "workflows": []}, self.snapshot([self.workflow, self.workflow])):
            with self.subTest(invalid=invalid), self.assertRaises((ValueError, TypeError)):
                exporter.sync(self.root, invalid)
            self.assertEqual(self.files(), before)

    def test_path_traversal_and_malformed_content_are_rejected_before_writes(self):
        for field, value in (("name", "../outside"), ("name", "-invalid"), ("version", True), ("instructions", "x\n" * 501)):
            workflow = copy.deepcopy(self.workflow)
            workflow[field] = value
            before = self.files()
            with self.subTest(field=field), self.assertRaises(ValueError):
                exporter.sync(self.root, self.snapshot([workflow]))
            self.assertEqual(self.files(), before)
        self.workflow["files"][0]["name"] = "../../outside"
        with self.assertRaises(ValueError):
            exporter.sync(self.root, self.snapshot())

    def test_hand_written_skill_collisions_and_symlinks_are_rejected(self):
        self.workflow["name"] = "create-media"
        with self.assertRaises(ValueError):
            exporter.sync(self.root, self.snapshot())
        self.workflow["name"] = "image-style"
        (self.root / "skills/image-style").symlink_to(self.root / "skills/create-media", target_is_directory=True)
        with self.assertRaises(ValueError):
            exporter.sync(self.root, self.snapshot())

    def test_both_client_versions_are_bumped_together(self):
        exporter.sync(self.root, self.snapshot())
        versions = [json.loads((self.root / relative).read_text())["version"] for relative in ("plugin.json", ".claude-plugin/plugin.json")]
        self.assertEqual(versions, ["0.3.1", "0.3.1"])

    def test_gemini_and_antigravity_versions_follow_the_plugin_version(self):
        for relative in ("gemini-extension.json", "antigravity/plugin.json"):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"name": "lama10", "version": "0.3.0"}))
        self.assertTrue(exporter.sync(self.root, self.snapshot()))
        for relative in ("plugin.json", ".claude-plugin/plugin.json", "gemini-extension.json", "antigravity/plugin.json"):
            self.assertEqual(json.loads((self.root / relative).read_text())["version"], "0.3.1")

    def test_antigravity_gets_a_real_copy_of_the_skills(self):
        (self.root / "antigravity").mkdir()
        self.assertTrue(exporter.sync(self.root, self.snapshot()))
        copy_root = self.root / "antigravity/skills"
        self.assertFalse(copy_root.is_symlink())
        self.assertEqual((copy_root / "image-style/SKILL.md").read_text(), (self.root / "skills/image-style/SKILL.md").read_text())
        self.assertEqual((copy_root / "create-media/SKILL.md").read_text(), "Hand-written media guidance")
        self.assertFalse((copy_root / exporter.INDEX.name).exists())

    def test_repository_antigravity_skills_match_the_shared_skills(self):
        repo = Path(__file__).parents[1]
        def tree(base):
            return {str(path.relative_to(base)): path.read_bytes() for path in base.rglob("*")
                    if path.is_file() and path.name != exporter.INDEX.name}
        self.assertFalse((repo / "antigravity/skills").is_symlink())
        self.assertEqual(tree(repo / "antigravity/skills"), tree(repo / "skills"),
                         "antigravity/skills is out of date: run python3 scripts/sync-skills.py --snapshot or copy skills/")

    def test_mismatched_optional_manifest_version_stops_the_sync(self):
        (self.root / "gemini-extension.json").write_text(json.dumps({"name": "lama10", "version": "0.2.9"}))
        with self.assertRaisesRegex(ValueError, "matching release versions"):
            exporter.sync(self.root, self.snapshot())

    def test_invalid_ownership_index_does_not_remove_any_skills(self):
        exporter.sync(self.root, self.snapshot())
        (self.root / exporter.INDEX).write_text('{"schema_version": 2, "workflows": []}')
        before = self.files()
        with self.assertRaises(ValueError):
            exporter.sync(self.root, self.snapshot([]))
        self.assertEqual(self.files(), before)

    def test_http_source_failure_never_starts_a_sync(self):
        failure = HTTPError(exporter.SOURCE_URL, 503, "Unavailable", None, None)
        self.addCleanup(failure.close)
        with patch.object(exporter, "fetch_snapshot", side_effect=failure), patch.object(exporter, "sync") as sync, patch("sys.argv", ["sync-skills.py"]):
            with self.assertRaises(HTTPError):
                exporter.main()
            sync.assert_not_called()

    def test_missing_or_malformed_token_never_fetches_or_syncs(self):
        for token in ("", "   ", "test token", "test\ncredential"):
            with self.subTest(token=token), patch.dict(exporter.os.environ, {"LAMA10_WORKFLOW_EXPORT_TOKEN": token}), patch.object(exporter, "build_opener") as opener, patch.object(exporter, "sync") as sync, patch("sys.argv", ["sync-skills.py"]):
                with self.assertRaises(ValueError):
                    exporter.main()
                opener.assert_not_called()
                sync.assert_not_called()

    def test_online_fetch_uses_authorization_header_and_fixed_https_source(self):
        with patch.dict(exporter.os.environ, {"LAMA10_WORKFLOW_EXPORT_TOKEN": "test-export-credential"}), patch.object(exporter, "build_opener") as opener:
            opener.return_value.open.return_value = BytesIO(json.dumps(self.snapshot()).encode())
            self.assertEqual(exporter.fetch_snapshot(), self.snapshot())
            request = opener.return_value.open.call_args.args[0]
            self.assertEqual(request.full_url, exporter.SOURCE_URL)
            self.assertEqual(request.get_header("Authorization"), "Bearer test-export-credential")
            self.assertEqual(opener.return_value.open.call_args.kwargs, {"timeout": 30})
            self.assertIsInstance(opener.call_args.args[0], exporter.RejectRedirects)

    def test_redirects_are_rejected_without_forwarding_credentials(self):
        request = Request(exporter.SOURCE_URL, headers={"Authorization": "Bearer test-export-credential"})
        for code in (301, 302, 303, 307, 308):
            for target in ("https://other.example/export", "http://api.lama10.ai/export", exporter.SOURCE_URL + "/"):
                with self.subTest(code=code, target=target), self.assertRaises(HTTPError) as rejected:
                    exporter.RejectRedirects().redirect_request(request, None, code, "Redirect", {}, target)
                rejected.exception.close()

    def test_offline_snapshot_does_not_require_a_network_credential(self):
        snapshot_path = self.root / "snapshot.json"
        snapshot_path.write_text(json.dumps(self.snapshot()))
        with patch.dict(exporter.os.environ, {}, clear=True), patch.object(exporter, "fetch_snapshot") as fetch, patch.object(exporter, "sync", return_value=False) as sync, patch("sys.argv", ["sync-skills.py", "--snapshot", str(snapshot_path)]):
            exporter.main()
            fetch.assert_not_called()
            self.assertEqual(sync.call_args.args[1], self.snapshot())


if __name__ == "__main__":
    unittest.main()
