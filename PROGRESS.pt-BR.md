> Idioma: [English](./PROGRESS.md) | **Portugues (BR)**

# Progresso e Roadmap

## Status Atual (v0.1.0 — 2026-12-28)
- **187 repositorios verificados de engenharia reversa** sintetizados em 9 categorias com licencas SPDX e creditos upstream.
- JSON Schemas Draft 2020-12 definidos para ferramentas, alvos (12), playbooks (6) e regras deterministicas de roteamento (12).
- CLI Python zero-dependencia e servidor MCP stdio JSON-RPC 2.0 implementados (`src/reatlas/`).
- API JSON estatica v1 no GitHub Pages, especificacao OpenAPI 3.1.0, `llms.txt`, `llms-full.txt`, `SKILL.md` e explorer interativo (`site/`).
- 6 workflows GitHub Actions configurados para CI, Pages, refresh semanal, descoberta mensal via Issue, link-check e Releases mensais com snapshot SQLite FTS5.
- Documentacao bilingue EN/PT-BR, 6 tutoriais praticos, identidade visual SVG/PNG e launch brief DevTools/PLG.

## Proximos Marcos
- Enviar PRs de inclusao para listas awesome apos confirmar a API no ar.
- Adicionar matriz estruturada de compatibilidade (SO, arquitetura, motores exigidos) por ferramenta.
- Avaliar `flake.nix` opcional expondo `reatlas` e utilitarios somente leitura.
