#!/usr/bin/env python3
"""Build GitHub Pages bundle (dist/): API v1 shards, OpenAPI 3.1, llms.txt, and explorer UI."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from typing import Any

from api_llms import build_llms_full_txt, build_llms_txt
from api_shards import write_api_shards, write_json
from api_specs import build_openapi
from catalog_loader import REPO_ROOT, load_catalog
from catalog_stats import compute_stats


def build_site_and_api(root: Path = REPO_ROOT, out_dir: Path | None = None) -> dict[str, Any]:
    dest = out_dir or (root / "dist")
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)

    tools_raw, targets, playbooks, tree = load_catalog(root)
    tools = [{k: v for k, v in t.items() if not k.startswith("_")} for t in tools_raw]
    tools.sort(key=lambda x: (-int(x["stars"]), x["id"]))
    stats = compute_stats(tools, targets, playbooks)

    write_api_shards(dest / "api" / "v1", stats, tools, targets, playbooks, tree)
    write_json(dest / "openapi.json", build_openapi(stats))
    (dest / "llms.txt").write_text(build_llms_txt(stats, targets, playbooks), encoding="utf-8")
    (dest / "llms-full.txt").write_text(
        build_llms_full_txt(stats, tools, targets, playbooks), encoding="utf-8"
    )
    (dest / ".nojekyll").write_text("", encoding="utf-8")

    shutil.copytree(root / "schemas", dest / "schemas")
    if (root / "SKILL.md").exists():
        shutil.copy2(root / "SKILL.md", dest / "SKILL.md")
    if (root / "assets").exists():
        shutil.copytree(root / "assets", dest / "assets")
    if (root / "site").exists():
        for entry in (root / "site").iterdir():
            if entry.is_file():
                shutil.copy2(entry, dest / entry.name)
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build REAtlas GitHub Pages API and static site.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    stats = build_site_and_api(args.root, args.out)
    print(
        f"Built dist/ with {stats['total_tools']} tools, {stats['total_targets']} targets, {stats['total_playbooks']} playbooks"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
