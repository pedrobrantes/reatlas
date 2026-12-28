> Language: **English** | [Portugues (BR)](./api-reference.pt-BR.md)

# API v1 Reference

Base URL: `https://pedrobrantes.github.io/reatlas/api/v1`

All endpoints are static, CDN-cached, read-only JSON documents built automatically from `catalog/` and validated against `schemas/`.

| Endpoint | Purpose |
| :--- | :--- |
| `/index.json` | Manifest and directory of all endpoints |
| `/health.json` | Freshness date, status, and API version |
| `/stats.json` | Totals by tier, category, MCP support, status, and top licenses |
| `/tools.json` | Full array of all indexed repositories |
| `/tools/{id}.json` | Single repository detail (ID format: `owner--repo`, lowercased) |
| `/categories.json` | Category list with counts and shard URLs |
| `/categories/{slug}.json` | All repositories inside a single category |
| `/targets.json` | All 12 target archetypes |
| `/targets/{slug}.json` | Target archetype with resolved tool objects for `first_pass`, `inference_boost`, and `runtime_verify` |
| `/playbooks.json` | All structured inference-accuracy playbooks |
| `/playbooks/{slug}.json` | Single playbook with ordered steps and verification checks |
| `/decision-tree.json` | Deterministic routing rules (extensions, magics, keywords) |
| `/search-index.json` | Token-efficient compact index for client-side or agent RAG search |
| `/credits.json` | Upstream attribution table with owners, SPDX licenses, and URLs |

## Companion Machine-Readable Files

- `https://pedrobrantes.github.io/reatlas/openapi.json` — OpenAPI 3.1.0 specification
- `https://pedrobrantes.github.io/reatlas/llms.txt` — Concise LLM entrypoint
- `https://pedrobrantes.github.io/reatlas/llms-full.txt` — Full compact synthesis corpus
- `https://pedrobrantes.github.io/reatlas/SKILL.md` — Installable Agent Skill
- `https://pedrobrantes.github.io/reatlas/schemas/tool.schema.json` — JSON Schema Draft 2020-12
