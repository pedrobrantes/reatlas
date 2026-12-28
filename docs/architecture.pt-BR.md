> Idioma: [English](./architecture.md) | **Portugues (BR)**

# Arquitetura e Pipeline Nativo do GitHub

O REAtlas opera com zero servidores externos e zero custo de infraestrutura. Validacao, atualizacao de metricas, descoberta, API, site e snapshots rodam integralmente no GitHub.

```text
catalog/*.yaml + schemas/*.schema.json
        |
        +--> validate_catalog.py   (schema Draft 2020-12 + integridade referencial)
        +--> render_docs.py        (CREDITS*.md + docs/generated/catalog*.md + stats.json)
        +--> build_api.py          (dist/ -> GitHub Pages: API v1 JSON, OpenAPI 3.1,
        |                           llms.txt, llms-full.txt, SKILL.md, schemas, explorer)
        +--> build_snapshot.py     (dist-release/ -> json.gz + SQLite FTS5 + SHA256SUMS)
```

## Loop de Automanutencao

1. **CI (`ci.yml`)**: Executa em todo push/PR com `contents: read`. Impede drift de schema, referencias quebradas, docs desatualizados, erros de lint (`ruff`) e falhas de testes (`pytest`).
2. **Pages (`pages.yml`)**: Gera e publica `dist/` via `actions/deploy-pages`.
3. **Refresh (`refresh.yml`)**: Cron semanal usa `GITHUB_TOKEN` para atualizar estrelas, forks, `pushed_at`, `archived`, licenca e descricao, marca repositorios removidos como `missing`, regenera docs, commita e republica o Pages.
4. **Descoberta (`discover.yml`)**: Cron mensal busca novos projetos relevantes de ER/MCP/descompilacao LLM e abre uma **Issue para revisao humana** (sem auto-merge).
5. **Link Check (`link-check.yml`)**: Cron semanal reporta links 404/410 via Issue.
6. **Release de Snapshot (`release.yml`)**: Cron mensal (e tags `v*`) publica `reatlas-snapshot.json.gz`, `reatlas.sqlite` (FTS5) e `SHA256SUMS.txt`.

## Camada de Acesso para Agentes

`src/reatlas/` nao tem dependencias externas de runtime (apenas stdlib Python 3.11+):
- `client.py` busca `/api/v1/*.json` via HTTPS com cache ETag em disco e fallback offline.
- `cli.py` expoe roteamento deterministico, busca, detalhes e `mcp-serve`.
- `mcp_server.py` implementa JSON-RPC 2.0 sobre stdio (versoes `2025-06-18`, `2025-03-26` e `2024-11-05`).
