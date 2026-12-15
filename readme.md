# Lama10 plugin

![Lama10 logo](assets/logo.png)

Create images and videos with Lama10 in Codex, Claude Code, Cursor,
VS Code with GitHub Copilot, Gemini CLI, and Antigravity. Individual skills can also be imported into Manus.
The hosted MCP endpoint is **https://mcp.lama10.ai/mcp**. Sign in with your
Lama10 account through each client's OAuth flow.

The clients share the `skills/` directory, which contains the hand-written
`create-media` guide. The sync job adds published workflows to that same directory.

| Client | Package and connection | Installation catalog |
| --- | --- | --- |
| Codex | Portable `plugin.json` and `mcp.json` | `.agents/plugins/marketplace.json` |
| Claude Code | `.claude-plugin/plugin.json`, with an HTTP MCP connection | `.claude-plugin/marketplace.json` |
| Cursor | `.cursor-plugin/plugin.json`, with an HTTP MCP connection | Local plugin import |
| VS Code / GitHub Copilot | Portable `plugin.json` and `mcp.json` | Install from repository URL |
| Gemini CLI | `gemini-extension.json` and `GEMINI.md` | Gemini CLI extensions gallery (repository topic `gemini-cli-extension`) |
| Antigravity | `antigravity/plugin.json` and `antigravity/mcp_config.json` (its own folder with a copy of `skills/`) | Install from the folder URL; Antigravity Marketplace after partner review |
| Manus | One folder containing `SKILL.md` and its references | Import the skill's GitHub folder URL |

Cursor and Claude Code use their own manifests for the MCP connection and
discover the shared `skills/` directory automatically.
No credentials are included in the repository.

## Codex

If you installed version 0.1.0, remove the earlier local plugin first with
`codex plugin remove lama10-local@lama10-development`. Version 0.2.0 uses the
production plugin identity `lama10@lama10`.

Register the repository and install the plugin:

```sh
codex plugin marketplace add https://github.com/Lama10-ai/lama10-plugin
codex plugin add lama10@lama10
codex mcp login lama10
```

For development from a local checkout, use `codex plugin marketplace add .`
instead of the GitHub URL. Restart the client or open a new chat after installation,
then ask Lama10 to show your balance or available models.

See the [OpenAI packaging guide](https://developers.openai.com/plugins/build/plugins).

## Claude Code

Add the marketplace and install the plugin:

```sh
claude plugin marketplace add Lama10-ai/lama10-plugin
claude plugin install lama10@lama10
```

For a local checkout, use `claude plugin marketplace add .` instead of the GitHub
repository. Start a new Claude Code session, run `/mcp`, select the Lama10 server,
and complete OAuth sign-in. The plugin registers the server; a separate
`claude mcp add` command is unnecessary.

Invoke the shared skill with `/lama10:create-media`, or ask Claude to use Lama10.
To inspect the installed components, run `claude plugin details lama10`.

See the [Claude manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference)
and [marketplace guide](https://code.claude.com/docs/en/plugins/create-marketplace).

## Cursor

For a local installation in the editor, clone the repository into Cursor's
local plugins directory:

```sh
git clone https://github.com/Lama10-ai/lama10-plugin ~/.cursor/plugins/local/lama10
```

Restart Cursor or run **Developer: Reload Window**. Open **Customize** and check
that Lama10 provides the `create-media` skill and the `lama10` MCP server. Complete
the server's OAuth sign-in there. Local plugin imports must be allowed by your
organization's Cursor settings.

From a checkout, you can also load the plugin for one Cursor CLI session:

```sh
cursor-agent --plugin-dir .
```

Ask Cursor to use Lama10, or invoke `/create-media` in chat.
Use a directory containing the plugin files; Cursor skips symlinks whose targets
are outside its local plugins directory.

See [Cursor's local plugin instructions](https://cursor.com/docs/plugins#test-plugins-locally).

## VS Code with GitHub Copilot

1. Sign in to GitHub Copilot in VS Code and select the **Copilot** harness.
2. Open the Command Palette and run **Chat: Install Plugin from Source**.
3. Enter `https://github.com/Lama10-ai/lama10-plugin` and choose the intended
   user or workspace scope. Review the source before accepting the trust prompt.
4. Open **Chat: Open Customizations**, select **Plugins**, and confirm that
   `lama10` is enabled. Open its details to inspect the included skills.
5. Open the MCP server controls for `lama10`, start the server, and complete the
   Lama10 OAuth sign-in. Start a fresh Copilot session and check the `/` skill menu.
6. Ask Lama10 to show your balance and available models to verify the connection.

If the plugin commands are unavailable, check that `chat.plugins.enabled` is
enabled and the selected harness supports plugins. These are agent plugins,
not Visual Studio Marketplace extensions.

See [VS Code's plugin installation guide](https://code.visualstudio.com/docs/agent-customization/agent-plugins).

## Gemini CLI

Install the extension from the repository and sign in:

```sh
gemini extensions install https://github.com/Lama10-ai/lama10-plugin
```

Start Gemini CLI, run `/mcp auth lama10`, and complete the Lama10 OAuth sign-in in
the browser. Run `/extensions list` to check that `lama10` is enabled, then ask
Lama10 to show your balance or available models. For a local checkout, use
`gemini extensions link .` instead.

The extensions gallery lists public repositories that have
`gemini-extension.json` at their root, the `gemini-cli-extension` topic, and a
tagged release. See [Gemini CLI extensions](https://geminicli.com/docs/extensions/).

## Antigravity

Install the plugin from the repository and sign in:

```sh
agy plugin install https://github.com/Lama10-ai/lama10-plugin/tree/main/antigravity
```

Run `agy plugin list` to check that `lama10` and its skills are installed, then
complete the Lama10 OAuth sign-in when the MCP server first connects. The plugin
lives in `antigravity/` so the other clients' files at the root (`GEMINI.md`,
`mcp.json`, the portable `plugin.json`) stay out of it. Its installer refuses links
outside the plugin folder, so `antigravity/skills` is a real copy of `skills/`: the
sync job refreshes it, and a test fails when the two differ. Validate a checkout with
`agy plugin validate --strict ./antigravity` before publishing. Listing in the
Antigravity Marketplace goes through Google's partner review.
See [Antigravity: Build plugins](https://antigravity.google/docs/build-plugins/).

## Manus

1. Open **Skills** in Manus, select **+ Add**, then **Import from GitHub**.
2. Paste the URL of one skill folder, for example:
   `https://github.com/Lama10-ai/lama10-plugin/tree/main/skills/create-media`.
   For a published workflow, use its folder under `skills/` instead.
3. Complete the import and confirm that the skill appears under **Skills**.
   Open it to check that its reference files were included, then select it from
   the `/` menu in a new conversation.

Importing a skill imports its instructions and bundled references; it does not
install the plugin's MCP connection. Connect Lama10 separately in Manus when
using a skill that calls Lama10 tools. If your Manus version accepts only a
repository root URL, package that folder as a ZIP and use **Upload a skill**;
record that separately from the ticket's GitHub folder import acceptance test.

See [Manus's skill import guide](https://help.manus.im/en/articles/14753565-how-to-share-and-use-skills-in-manus).

## Published workflows and automatic sync

Product authors and publishes workflows in the Lama10 back office (MFM-2206).
This repository distributes that published content; it does not author it.

Once enabled, the **Published workflow skills** GitHub Actions workflow runs every
six hours and can be started with **Run workflow**. It reads the authenticated published snapshot
at `https://api.lama10.ai/api/mcp/workflows/export`, exports one `SKILL.md` per
workflow, bundles its files under `references/`, and commits changes to `main`.
The content endpoint is separate from the MCP connection at `https://mcp.lama10.ai/mcp`.

The snapshot contains published texts and publication metadata, excluding drafts,
authors, account data, and credentials. Source failures stop the job instead of
turning a failure into an empty catalog. Only skills recorded in
`skills/.published-workflows.json` are replaced or removed; hand-written skill
collisions stop the sync. Changed content bumps the patch version in all plugin
manifests so clients can update their cached package. An unchanged snapshot creates
no commit and does not change the package version.

The job uses this repository's short-lived `GITHUB_TOKEN` with `contents: write`
to commit generated skills. Reading the snapshot requires a separate, read-only
export credential. Configure the same randomly generated secret (at least 32 bytes)
in the backend as `MCP_WORKFLOW_EXPORT_TOKEN` and in this repository's Actions
secrets as `LAMA10_WORKFLOW_EXPORT_TOKEN`. Never commit it or put it in the URL;
rotate both copies together. The job sends it in an HTTPS Authorization header,
rejects redirects, and stops if the secret is missing. It needs no personal access
token or Lama10 user credentials. The secret is passed only to the sync step on
the default branch, never to pull-request tests.

The exporter treats workflow content and attachments as data; it never executes
them. Published skills are instructions for agents, so back-office admin access
and GitHub write access remain trusted publishing permissions. The export token
cannot create or publish workflows. Final skills remain public in this repository.

Sync is disabled by default. After the protected backend endpoint is released,
both secrets are configured and the connection is verified, set the repository
Actions variable `LAMA10_WORKFLOW_SYNC_ENABLED` to `true`, then use **Run workflow**
to verify the first sync. Tests run independently of that switch.
A six-hour schedule
provides margin against the one-day target, but the production publication-to-commit
test still needs to be recorded; GitHub can delay scheduled jobs.

For an offline conversion check, use a complete export snapshot:

```sh
python3 tests/sync-skills-test.py
python3 scripts/sync-skills.py --snapshot /path/to/published-workflows.json
```

Publication timestamps and versions are recorded in the generated index. To
verify the one-day requirement, compare a back-office publication's timestamp
with the corresponding GitHub sync commit and attach the successful Actions run.

## Validation and connection checks

From a checkout, validate the Claude plugin and marketplace:

```sh
claude plugin validate .claude-plugin/plugin.json --strict
claude plugin validate .claude-plugin/marketplace.json --strict
```

After installation and OAuth sign-in in each client, ask Lama10 to show your
balance and models. These read-only calls check the authenticated connection.
Invoke the shared skill and request a generation to verify the creation flow.
Manifest validation alone does not establish that OAuth or generation works.

Both MCP declarations must keep the same production URL. Codex and Cursor use
`streamable-http`; the Claude manifest uses `http` for that transport.
When publishing a change, keep the versions of all plugin manifests aligned
(`plugin.json`, `.claude-plugin/plugin.json`, `gemini-extension.json` and
`antigravity/plugin.json`); the sync job bumps them together.

See [validation.md](validation.md) for the evidence collected and the remaining
production checks. Installing a package or passing a manifest validator alone
does not satisfy the clean-install and OAuth acceptance criteria.
