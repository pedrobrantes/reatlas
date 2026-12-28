> Language: **English** | [Portugues (BR)](./AGENTS.pt-BR.md)

# AGENTS.md — Operating Guide for REAtlas

## Repository Map

- `schemas/` — Draft 2020-12 JSON Schemas (`tool`, `target`, `playbook`, `decision-tree`).
- `catalog/tools/*.yaml` — Source-of-truth tool metadata grouped across 9 categories.
- `catalog/targets.yaml` — 12 target archetypes with ranked `first_pass`, `inference_boost`, and `runtime_verify` tool lists.
- `catalog/playbooks.yaml` — Structured inference-accuracy playbooks linked to tutorials.
- `catalog/decision-tree.yaml` — Deterministic extension/magic/keyword routing rules.
- `scripts/` — `validate_catalog.py`, `render_docs.py`, `build_api.py`, `build_snapshot.py`, `refresh_metrics.py`, `discover_repos.py`, `check_links.py`.
- `src/reatlas/` — Zero-dependency Python CLI and JSON-RPC 2.0 stdio MCP server consuming GitHub Pages API v1 with ETag caching.
- `site/` — Static explorer web app copied into `dist/` during `build_api.py`.
- `assets/` — Dark/light SVG logos, hero banners, and `social-preview.png` (1280x640).
- `docs/` — Architecture, API reference, launch brief, auto-generated catalogs, and 6 bilingual tutorials.
- `.github/` — CI, Pages deploy, weekly refresh, monthly discovery Issue, link-check, monthly snapshot Release, Dependabot, and Issue/PR templates.

## Mandatory Rules

1. **Source of truth**: Edit only `catalog/*.yaml` and `catalog/tools/*.yaml`. Never hand-edit `CREDITS*.md` or `docs/generated/`.
2. **No third-party code redistribution**: Index metadata, links, SPDX licenses, and original synthesis only. Preserve upstream attribution.
3. **Bilingual docs, zero emojis**: Keep primary English `*.md` files and linked `*.pt-BR.md` siblings synchronized and emoji-free.
4. **Safety**: Keep GitHub Actions `permissions:` minimal. Never auto-merge external discovery results without human review. Never instruct users to run untrusted third-party scripts without audit warnings.

## Verification Commands

```bash
uv run python scripts/validate_catalog.py
uv run python scripts/render_docs.py
uv run python scripts/build_api.py
uv run python scripts/build_snapshot.py
uv run ruff check src scripts tests
uv run pytest
```
