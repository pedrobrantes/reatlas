#!/usr/bin/env python3
"""Render bilingual generated catalog docs, CREDITS files, and stats.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from catalog_loader import REPO_ROOT, load_catalog
from catalog_stats import CATEGORY_META, compute_stats
from render_markdown import render_catalog, render_credits

__all__ = ["CATEGORY_META", "compute_stats", "render_all"]


def render_all(root: Path = REPO_ROOT) -> dict[str, Any]:
    tools_raw, targets, playbooks, _ = load_catalog(root)
    clean_tools = [{k: v for k, v in t.items() if not k.startswith("_")} for t in tools_raw]
    stats = compute_stats(clean_tools, targets, playbooks)

    gen_dir = root / "docs" / "generated"
    gen_dir.mkdir(parents=True, exist_ok=True)
    (gen_dir / "stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    (gen_dir / "catalog.md").write_text(render_catalog(clean_tools, stats, "en"), encoding="utf-8")
    (gen_dir / "catalog.pt-BR.md").write_text(
        render_catalog(clean_tools, stats, "pt"), encoding="utf-8"
    )
    (root / "CREDITS.md").write_text(render_credits(clean_tools, stats, "en"), encoding="utf-8")
    (root / "CREDITS.pt-BR.md").write_text(
        render_credits(clean_tools, stats, "pt"), encoding="utf-8"
    )
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render REAtlas generated Markdown docs.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    args = parser.parse_args(argv)
    stats = render_all(args.root)
    print(f"Rendered docs for {stats['total_tools']} tools (last_verified={stats['generated_at']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
