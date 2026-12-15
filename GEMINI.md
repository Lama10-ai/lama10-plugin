# Lama10

This extension connects Gemini CLI to the Lama10 MCP server at https://mcp.lama10.ai/mcp.
Sign in with `/mcp auth lama10` the first time.

Use the connected Lama10 MCP tools. The live server instructions and tool schemas
define the available workflows, model settings, upload steps, and display behavior.
Use the catalog returned by the active connection.

Call `get_balance` once at the start of a new connection; its response includes
current connection instructions. Refresh it after a server catalog update.
If the connection is unavailable, report the connection error and direct the user
to the client's MCP connection settings to complete OAuth sign-in.

For a creation request, resolve the user's model and reference requirements from
the live catalog. When workflow tools are exposed, load the matching published
workflow. Use returned model, asset, style, template, and generation identifiers.
Preserve the user's prompt, settings, and reference roles throughout the flow.

Follow the live upload and selection instructions for readable files, public
media URLs, and interactive pickers. An upload or selection by itself does not
authorize generation. Complete required agreements through the user's confirmation.

A new generation uses a new UUID `client_request_id`; retries of that submission
reuse it. Follow the connection's gallery instructions, which can vary by client,
and present only results and links returned by Lama10. Report queued, completed,
and failed states accurately.
