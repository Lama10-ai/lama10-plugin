# Lama10 Local plugin

A local development plugin for the Lama10 MCP at `http://localhost:3000/mcp`.
It bundles the MCP connection, a media creation skill, and the existing Lama10 logo.
The portable `plugin.json` and `mcp.json` follow the
[OpenAI plugin packaging guide](https://developers.openai.com/plugins/build/plugins).

## Run and connect

1. Run the Lama10 backend on port 3000 and web-v2 on port 3003. Set the backend's
   `FRONTEND_URL` to `http://localhost:3003`. The backend and web-v2 run from the
   main Lama10 repository; this repository contains only the plugin.
2. Open the desktop Plugins Directory in this repository and select the
   **Lama10 Development** marketplace. Restart the app if the new source is missing.
3. Install **Lama10 Local**, then complete the Lama10 OAuth sign-in and consent flow.
4. Start a new chat with the plugin and ask it to show your Lama10 balance or models.

The repository marketplace is `.agents/plugins/marketplace.json`. On CLI versions
with plugin installation commands, install from this repository with:

```sh
codex plugin marketplace add .
codex plugin add lama10-local@lama10-development
codex mcp login lama10-local
```

The plugin requires execution on this computer because cloud hosts cannot reach
its localhost. OAuth endpoints, dynamic client registration, and business scopes
are discovered from the running server; credentials are supplied by sign-in,
never bundled in the package. This local plugin is separate from the existing
`lama10_local10` MCP connection and requires its own authorization.

To refresh a local installation after changes, update the package version and
reinstall or refresh it in the desktop app.

This package is for local development. Public directory submission requires a
reachable HTTPS deployment and a separate publishing step.
