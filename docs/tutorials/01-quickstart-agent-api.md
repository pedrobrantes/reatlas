> Language: **English** | [Portugues (BR)](./01-quickstart-agent-api.pt-BR.md)

# Tutorial 01: Query REAtlas from Any Coding Agent

This tutorial shows how to integrate the REAtlas GitHub Pages API v1, `llms.txt`, CLI, and zero-dependency MCP server into your AI agent workflow in under two minutes.

## 1. Raw HTTP Calls (Zero Install)

Start summary-first so you spend minimal context tokens:

```bash
# 1. Discover available endpoints
curl -s https://pedrobrantes.github.io/reatlas/api/v1/index.json

# 2. Check freshness
curl -s https://pedrobrantes.github.io/reatlas/api/v1/health.json

# 3. Fetch resolved recommendations for a target archetype
curl -s https://pedrobrantes.github.io/reatlas/api/v1/targets/firmware-iot.json | jq '{id, first_pass: [.resolved.first_pass[].full_name], verify: [.resolved.runtime_verify[].full_name]}'

# 4. Pull a single playbook
curl -s https://pedrobrantes.github.io/reatlas/api/v1/playbooks/native-binary-inference.json
```

For frameworks that ingest Markdown directly (Claude Code, opencode, Cursor, Codex), fetch `https://pedrobrantes.github.io/reatlas/llms.txt` or `llms-full.txt`.

## 2. Deterministic Routing via CLI

```bash
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "app.asar"
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "global-metadata.dat"
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "capture.pcapng"
```

The CLI uses ETag caching (`If-None-Match`) under `$XDG_CACHE_HOME/reatlas/` and automatically falls back to cached data when offline.

## 3. Connect the Stdio MCP Server

Add this block to your MCP client configuration:

```json
{
  "mcpServers": {
    "reatlas": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/pedrobrantes/reatlas", "reatlas", "mcp-serve"]
    }
  }
}
```

Exposed tools:
- `reatlas_route_target` — Deterministic routing from filenames, extensions, magic bytes, or keywords.
- `reatlas_search_tools` — Filter by `query`, `category`, `target`, `stage`, `tier`, and `mcp_only`.
- `reatlas_get_tool` — Full metadata, SPDX license, caution note, and inference-impact description.
- `reatlas_get_playbook` — Multi-step workflow with expected evidence.
- `reatlas_list_targets` — Complete list of target archetypes.
- `reatlas_get_credits` — Upstream attribution records.
- `reatlas_stats` — Fresh catalog metrics.

## 4. Offline SQLite FTS5 Search

Download `reatlas.sqlite` and `SHA256SUMS.txt` from the latest GitHub Release:

```bash
sha256sum -c SHA256SUMS.txt
sqlite3 reatlas.sqlite "SELECT full_name, license, stars FROM tools JOIN tools_fts USING(id) WHERE tools_fts MATCH 'decompiler type' ORDER BY stars DESC LIMIT 10;"
```
