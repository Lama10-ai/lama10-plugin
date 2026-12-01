# MFM-2207 validation

Last updated: 2026-12-01. MCP connection: `lama10`, URL `https://mcp.lama10.ai/mcp`.

## Verified in development

- Claude Code's strict plugin and marketplace manifest validators pass. Its local
  component inventory shows the shared `create-media` skill and `lama10` MCP server.
- The portable manifests pass the official Agent Plugins 1.0 JSON schemas.
- The existing Codex profile has successfully installed the plugin from its GitHub
  marketplace. This is not evidence of a clean install or authenticated production MCP.
- The sync exporter tests cover published content, reference files, updates,
  renames, removals, idempotence, package versions, malformed catalogs, unsafe
  paths, symlinks, hand-written skill collisions, missing credentials, authenticated
  requests and rejected redirects. Backend tests check 401 without credentials,
  503 when the export secret is unset, and successful authorized export, all uncached.
- An offline contract check passed the backend router's JSON response through
  the exporter and the Agent Skill validator, including the bundled reference file.
  This used a fixture and is not a production publication-to-GitHub test.

## Production acceptance evidence still required

| Client / behavior | Evidence needed | Current result |
| --- | --- | --- |
| Claude Code | Clean install, Starter production OAuth, connected MCP, listed workflow skills | Not run |
| Cursor | Clean install, Starter production OAuth, connected MCP, listed workflow skills | Not run |
| VS Code / Copilot | Clean install in Copilot harness, OAuth, connected MCP, listed workflow skills | Not run |
| Codex | Clean install, Starter production OAuth, connected MCP, listed workflow skills | Not run |
| Manus | Import a skill's GitHub folder URL, confirm it and its references under Skills | Not run |
| Workflow sync | Publish in production, observe matching skill and references in a GitHub commit less than 24 hours later | Not run; release the protected backend endpoint and configure matching backend/Actions export secrets before enabling `LAMA10_WORKFLOW_SYNC_ENABLED` |

The ticket's last account-access comment still says the production account is
pending. MFM-2206 remains responsible for the first five published workflows.
Use the README's installation steps in clean client profiles, record client
versions and the test time, and attach screenshots of the connected MCP and
visible skills. Record a read-only `get_balance` or model-list result without
copying tokens or account identifiers into the evidence.

HTTP checks from this development environment encountered Cloudflare HTTP 403,
error 1010 (`browser_signature_banned`). Those checks do not prove that a normal
client's OAuth flow succeeds or fails. The registered OpenAI MCP app linkage
needed for its install-time connection UI has not been completed here; public
directory submission belongs to MFM-2208.

## Public-directory draft — 0.3.1

The listing subtitle is within 30 characters and the package now declares the
public support, privacy and terms URLs. The five positive and three negative
review cases in `plugin.json` are proposed scenarios, not evidence of execution.
Run them with the dedicated production reviewer account and attach a real demo
recording before submitting. No reviewer credentials belong in the package.

Helpdesk request #13 covers production DNS/TLS/routing for `mcp.lama10.ai` and
the OpenAI well-known domain challenge. The public transport URL includes `/mcp`,
as required by the existing backend. This supersedes the earlier origin-only
configuration; no root-path transport alias is required.
Domain verification, production OAuth/tool scans, reviewer account access and
video evidence are still pending. This package must remain a draft until those
requirements are complete.

The OpenAI portal accepted the 0.3.1 ZIP on 2026-11-30: the subtitle and three
missing-link blockers cleared, the `create-media` skill passed its checks, and
all five positive and three negative review case forms were imported. The portal
still requires reviewer credentials and a demo recording URL. Its metadata scan
also shows nonblocking privacy-URL-accessibility and category findings.

## MCP route correction — 0.3.2

The requester confirmed that the transport URL must include `/mcp`. Production
HTTP probes without credentials reproduced 404 on POST and GET to the origin
root, while POST `/mcp` returned the MCP Bearer challenge (401) and GET `/mcp`
returned 405. This verifies route reachability and authentication enforcement,
not an authenticated tool scan. The advertised OAuth resource is currently
`https://api.lama10.ai/mcp`; the issuer remains on the existing API domain.

The well-known domain challenge is separate from the transport and remains at
`https://mcp.lama10.ai/.well-known/openai-apps-challenge`, without an `/mcp`
prefix. That challenge returned 404 at the time of the probe. Helpdesk #13 has
been updated with the transport-path correction and these diagnostics.

The portal initially rejected both reupload and global import of 0.3.2 with
"MCP URL must match the existing app". After explicit requester approval, the
old origin-only registration was deleted and a new 0.3.2 draft was accepted:
`plugin_asdk_app_6b0e5f208a648191b55827570377cb2a`. Its `/mcp` connection is
authorized and OpenAI discovered 19 production tools. The completed scan reports
two nonblocking annotation findings on `generate_image` and `generate_video`.

Domain verification still needs the application endpoint from
https://github.com/socialmendia-ai/mainframe/pull/5045 and runtime configuration.
Helpdesk #13 confirms that production DNS/TLS and ingress forwarding are ready.
The public challenge value shown by OpenAI stayed the same after recreation.
Reviewer access, actual execution of the review cases and the demo recording
remain separate outstanding acceptance requirements.

## OAuth resource correction — 0.3.3

Production now advertises `resource: https://mcp.lama10.ai/mcp` from both
protected-resource discovery aliases. Its authorization server remains
`https://api.lama10.ai/api/auth`, and its public JWKS endpoint responds with 200.
The OpenAI portal confirms that domain verification is complete.

The existing OpenAI draft still generated an authorization link with
`resource=https://api.lama10.ai/mcp` during reconnection, followed by a failed
authenticated tool scan. Version 0.3.3 explicitly sets
`mcpServers.lama10.extensions.com.openai.auth.resource` to the canonical MCP URL,
using OpenAI's documented OAuth resource override. The transport URL, OAuth
issuer and tool permissions retain their existing values.

All 15 workflow-sync tests and the manifest URL/version assertions pass.
Claude's local plugin validator passes with its existing directory advisory
about the Claude manifest's missing privacy-policy URL.

Upload this package to the existing draft, inspect the saved OAuth resource,
then reconnect and verify the new authorization link and authenticated tool
scan. A corrected package alone is not evidence that the scan or review cases
passed. Do not copy authorization links, tokens or reviewer credentials into
this repository.

## Automatic OAuth registration — 0.3.4

The recreated OpenAI draft prompted for an OAuth client secret before a client
had been supplied. Declare `auth.client.mode: dcr` explicitly so OpenAI uses
the production discovery document's registration endpoint. Lama10 supports
unauthenticated dynamic client registration; no client secret belongs in the
package. Keep the explicit canonical OAuth resource from 0.3.3.

## Registered public OpenAI client — 0.3.5

After the corrected backend deployment, both public hosts advertise
`https://mcp.lama10.ai/mcp`. A public OAuth client was registered for OpenAI's
`https://chatgpt.com/connector_platform_oauth_redirect` callback, with token
endpoint authentication method `none`. The registration response links it only
to the canonical MCP resource. Its client ID is public metadata, not a secret;
PKCE and the registered redirect URI protect the authorization-code flow.

An anonymous authorization request with this client reaches the Lama10 login
page, while the previous cached client returns `invalid_target`. This does not
prove a completed OAuth exchange or an authenticated tool scan. Declare the
verified public client explicitly for OpenAI to avoid reusing that stale DCR
client. Reviewer credentials and registration response files remain outside the
repository and release ZIP.
