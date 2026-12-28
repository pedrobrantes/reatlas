> Idioma: [English](./AGENTS.md) | **Portugues (BR)**

# AGENTS.pt-BR.md — Guia de Operacao do REAtlas

## Mapa do Repositorio

- `schemas/` — JSON Schemas Draft 2020-12 (`tool`, `target`, `playbook`, `decision-tree`).
- `catalog/tools/*.yaml` — Fonte unica de verdade dos metadados organizados em 9 categorias.
- `catalog/targets.yaml` — 12 arquetipos de alvo com listas `first_pass`, `inference_boost` e `runtime_verify`.
- `catalog/playbooks.yaml` — Playbooks estruturados vinculados aos tutoriais.
- `catalog/decision-tree.yaml` — Regras deterministicas de roteamento por extensao, magic e palavra-chave.
- `scripts/` — `validate_catalog.py`, `render_docs.py`, `build_api.py`, `build_snapshot.py`, `refresh_metrics.py`, `discover_repos.py`, `check_links.py`.
- `src/reatlas/` — CLI Python zero-dependencia e servidor MCP stdio JSON-RPC 2.0 consumindo a API v1 no GitHub Pages com cache ETag.
- `site/` — Explorer web estatico copiado para `dist/` pelo `build_api.py`.
- `assets/` — Logos SVG claro/escuro, banners e `social-preview.png` (1280x640).
- `docs/` — Arquitetura, referencia da API, launch brief, catalogos gerados e 6 tutoriais bilingues.
- `.github/` — CI, Pages, refresh semanal, descoberta mensal via Issue, link-check, Release mensal, Dependabot e templates.

## Regras Obrigatorias

1. **Fonte unica**: Edite apenas `catalog/*.yaml` e `catalog/tools/*.yaml`. Nunca edite manualmente `CREDITS*.md` ou `docs/generated/`.
2. **Sem redistribuicao de codigo de terceiros**: Apenas metadados, links, licencas SPDX e sintese original com atribuicao upstream.
3. **Documentacao bilingue sem emojis**: Mantenha arquivos `*.md` em ingles e seus pares `*.pt-BR.md` sincronizados e sem emojis.
4. **Seguranca**: Mantenha `permissions:` minimas nos workflows. Nunca faca auto-merge de descobertas externas sem revisao humana.

## Comandos de Verificacao

```bash
uv run python scripts/validate_catalog.py
uv run python scripts/render_docs.py
uv run python scripts/build_api.py
uv run python scripts/build_snapshot.py
uv run ruff check src scripts tests
uv run pytest
```
