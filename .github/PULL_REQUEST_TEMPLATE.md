## Summary

Describe what changed and why.

## Checklist

- [ ] Updated source YAML files under `catalog/` (not generated files directly).
- [ ] Preserved upstream attribution and accurate SPDX license metadata.
- [ ] Verified no third-party source code was copied into the repository.
- [ ] Kept English primary docs and `*.pt-BR.md` siblings in sync (no emojis).
- [ ] Ran local checks:
  - `uv run python scripts/validate_catalog.py`
  - `uv run python scripts/render_docs.py`
  - `uv run python scripts/build_api.py`
  - `uv run pytest`
  - `uv run ruff check src scripts tests`
