# MCP configuration
After install, register a stdio server called `qai` using absolute paths to the installed venv Python and `.qa-intelligence/scripts/mcp_server.py`. The installed script derives workspace root from its own location. Do not point to a personal or production workspace. No API key is necessary for MCP tools.

JSON example (merge, do not replace existing settings):
```json
{"mcpServers":{"qai":{"command":"C:/Projects/MyApp/.qa-intelligence/.venv/Scripts/python.exe","args":["C:/Projects/MyApp/.qa-intelligence/scripts/mcp_server.py"]}}}
```
Claude Code: project MCP settings or documented `claude mcp add` command. Cursor: project MCP settings (`.cursor/mcp.json`). Antigravity: use MCP management UI and its configuration file for your installed version. Codex: use its MCP settings or add server in config TOML:
```toml
[mcp_servers.qai]
command = "C:/Projects/MyApp/.qa-intelligence/.venv/Scripts/python.exe"
args = ["C:/Projects/MyApp/.qa-intelligence/scripts/mcp_server.py"]
```
Replace paths; Unix venv uses `bin/python`. Reload and verify tool list and one `qai_new_run` invocation. Manual merge required; permissions are not bypassed. SDK and all four real client handshakes remain untested in this environment. The fallback Skills shell workflow works independently of this adapter.
