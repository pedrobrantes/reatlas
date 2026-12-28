> Idioma: [English](./CONTRIBUTING.md) | **Portugues (BR)**

# Contribuindo com o REAtlas

Contribuicoes que elevem a precisao de inferencia em engenharia reversa, melhorem metadados, corrijam licencas ou reforcem verificacao automatizada sao bem-vindas.

## Regras

1. **Edite apenas arquivos fonte.** Atualize `catalog/tools/*.yaml`, `catalog/targets.yaml`, `catalog/playbooks.yaml` ou `catalog/decision-tree.yaml`. Nunca edite manualmente `CREDITS*.md` ou `docs/generated/`.
2. **Apenas metadados e sintese original.** Nao copie codigo-fonte de terceiros, binarios privados ou documentacao proprietaria para este repositorio.
3. **Verifique procedencia upstream.** Inclua a URL real no GitHub, licenca SPDX exata (ou `NONE` se ausente) e alertas de seguranca quando aplicavel.
4. **Documentacao bilingue e sem emojis.** Atualize sempre o par `*.md` e `*.pt-BR.md`.

## Fluxo Local

```bash
uv sync
uv run python scripts/validate_catalog.py
uv run python scripts/render_docs.py
uv run python scripts/build_api.py
uv run python scripts/build_snapshot.py
uv run ruff check src scripts tests
uv run pytest
```
