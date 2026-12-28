> Language: **English** | [Portugues (BR)](./PROGRESS.pt-BR.md)

# Progress & Roadmap

## Current Status (v0.1.0 — 2026-12-28)
- Synthesized **187 verified reverse-engineering repositories** across 9 categories with upstream SPDX licenses and credits.
- Defined Draft 2020-12 JSON Schemas for tools, targets (12), playbooks (6), and deterministic decision-tree routing rules (12).
- Implemented zero-dependency Python CLI and JSON-RPC 2.0 stdio MCP server (`src/reatlas/`).
- Built GitHub Pages static JSON API v1, OpenAPI 3.1.0 spec, `llms.txt`, `llms-full.txt`, `SKILL.md`, and interactive explorer (`site/`).
- Configured 6 GitHub Actions workflows for CI, Pages deploy, weekly telemetry refresh, monthly discovery curation Issues, link checks, and monthly FTS5 SQLite snapshot Releases.
- Added bilingual EN/PT-BR documentation, 6 practical tutorials, custom SVG/PNG branding, and DevTools/PLG launch brief.

## Next Milestones
- Submit initial inclusion PRs to curated awesome lists once Pages API is live.
- Add structured compatibility matrix fields (OS, CPU arch, required host engines) per tool.
- Evaluate optional Nix `flake.nix` devShell wrapping `reatlas` + safe read-only analysis utilities.
