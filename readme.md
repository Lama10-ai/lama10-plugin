# Lama10 plugin

Create images and videos with Lama10 in Codex, Claude Code, and Cursor.
The hosted MCP endpoint is **https://mcp.lama10.ai/mcp**. Sign in with your
Lama10 account through each client's OAuth flow.

All three clients share `skills/create-media/SKILL.md`.

| Client | Package and connection | Installation catalog |
| --- | --- | --- |
| Codex | Portable `plugin.json` and `mcp.json` | `.agents/plugins/marketplace.json` |
| Claude Code | `.claude-plugin/plugin.json`, with an HTTP MCP connection | `.claude-plugin/marketplace.json` |
| Cursor | Portable `plugin.json` and `mcp.json` | Local plugin import |

Cursor supports the [Agent Plugins format](https://cursor.com/docs/reference/plugins),
so it uses the same portable package as Codex. Claude Code discovers the shared
`skills/` directory automatically and uses its own manifest's MCP transport format.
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
When publishing a change, keep the versions in both plugin manifests aligned.
