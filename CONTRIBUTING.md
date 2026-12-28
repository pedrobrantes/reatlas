> Language: **English** | [Portugues (BR)](./CONTRIBUTING.pt-BR.md)

# Contributing to REAtlas

Contributions that raise reverse-engineering inference accuracy, improve tool metadata, keep licenses accurate, or strengthen automated verification are welcome.

## Rules

1. **Edit source files only.** Update `catalog/tools/*.yaml`, `catalog/targets.yaml`, `catalog/playbooks.yaml`, or `catalog/decision-tree.yaml`. Never hand-edit `CREDITS*.md` or `docs/generated/`.
2. **Metadata and original synthesis only.** Do not copy third-party source code, private binaries, or proprietary documentation into this repository.
3. **Verify upstream provenance.** Include the real GitHub URL, accurate SPDX license (or `NONE` if absent), and note any safety cautions (untrusted install scripts, archived status, large repo size).
4. **Keep docs bilingual and emoji-free.** Update English `*.md` files and their linked `*.pt-BR.md` siblings together.

## Local Workflow

```bash
uv sync
uv run python scripts/validate_catalog.py
uv run python scripts/render_docs.py
uv run python scripts/build_api.py
uv run python scripts/build_snapshot.py
uv run ruff check src scripts tests
uv run pytest
```

## Ways to Contribute

- Use the [Suggest a Tool](https://github.com/pedrobrantes/reatlas/issues/new?template=add-tool.yml) issue template.
- Propose a new playbook or target routing rule via [Propose a Playbook](https://github.com/pedrobrantes/reatlas/issues/new?template=new-playbook.yml).
- Flag broken links, archived repos, or inaccurate licenses via [Report Issue](https://github.com/pedrobrantes/reatlas/issues/new?template=report-issue.yml).
