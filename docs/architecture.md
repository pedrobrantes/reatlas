> Language: **English** | [Portugues (BR)](./architecture.pt-BR.md)

# Architecture & GitHub-Native Pipeline

REAtlas uses zero external servers or paid infrastructure. Every build, validation, telemetry refresh, curation scan, API deployment, and offline snapshot runs inside GitHub.

```text
catalog/*.yaml + schemas/*.schema.json
        |
        +--> validate_catalog.py   (Draft 2020-12 schema + cross-ref integrity)
        +--> render_docs.py        (CREDITS*.md + docs/generated/catalog*.md + stats.json)
        +--> build_api.py          (dist/ -> GitHub Pages: API v1 JSON, OpenAPI 3.1,
        |                           llms.txt, llms-full.txt, SKILL.md, schemas, explorer)
        +--> build_snapshot.py     (dist-release/ -> json.gz + SQLite FTS5 + SHA256SUMS)
```

## Self-Maintaining Automation Loop

1. **CI (`ci.yml`)**: Runs on every push/PR with `contents: read`. Blocks schema drift, dangling references, stale generated docs, lint errors (`ruff`), and test failures (`pytest`).
2. **Pages (`pages.yml`)**: Builds and deploys `dist/` via official OIDC-authenticated `actions/deploy-pages`.
3. **Refresh (`refresh.yml`)**: Weekly cron uses `GITHUB_TOKEN` to refresh stars, forks, `pushed_at`, `archived`, `license`, and `description`, marks deleted repos as `missing`, re-renders docs, commits telemetry changes, and calls `pages.yml` to keep the live API fresh.
4. **Discovery (`discover.yml`)**: Monthly cron queries GitHub Search for high-signal new RE/MCP/LLM-decompilation projects and opens a **human-reviewed Issue** instead of auto-merging unverified code.
5. **Link Check (`link-check.yml`)**: Weekly cron reports 404/410 active upstream links via Issue.
6. **Snapshot Release (`release.yml`)**: Monthly cron (and `v*` tags) attaches `reatlas-snapshot.json.gz`, `reatlas.sqlite` (FTS5), and `SHA256SUMS.txt` to GitHub Releases.

## Client & Agent Access Layer

`src/reatlas/` has zero third-party runtime dependencies (Python 3.11+ stdlib only):
- `client.py` fetches `/api/v1/*.json` over HTTPS with ETag conditional requests (`If-None-Match`), local XDG disk cache, and offline fallback.
- `cli.py` exposes deterministic routing, filtering, lookup, and `mcp-serve`.
- `mcp_server.py` implements JSON-RPC 2.0 over stdio supporting protocol versions `2025-06-18`, `2025-03-26`, and `2024-11-05`.
