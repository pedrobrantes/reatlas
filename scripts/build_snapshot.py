#!/usr/bin/env python3
"""Build offline release artifacts: JSON.gz snapshot, SQLite FTS5 DB, and SHA256SUMS.txt."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from catalog_loader import load_catalog  # noqa: E402
from catalog_stats import compute_stats  # noqa: E402

from reatlas.snapshot import load_snapshot_sqlite  # noqa: E402


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_snapshot(root: Path = REPO_ROOT, out_dir: Path | None = None) -> Path:
    dest = out_dir or (root / "dist-release")
    dest.mkdir(parents=True, exist_ok=True)
    tools_raw, targets, playbooks, tree = load_catalog(root)
    tools = [{k: v for k, v in t.items() if not k.startswith("_")} for t in tools_raw]
    stats = compute_stats(tools, targets, playbooks)

    bundle = {
        "schema_version": "1.0",
        "generated_at": stats["generated_at"],
        "stats": stats,
        "tools": tools,
        "targets": targets,
        "playbooks": playbooks,
        "decision_tree": tree,
    }
    gz_path = dest / "reatlas-snapshot.json.gz"
    with gzip.open(gz_path, "wt", encoding="utf-8") as fh:
        json.dump(bundle, fh, ensure_ascii=False)

    sqlite_path = dest / "reatlas.sqlite"
    load_snapshot_sqlite(gz_path, sqlite_path)

    sums = [
        f"{_sha256(gz_path)}  {gz_path.name}",
        f"{_sha256(sqlite_path)}  {sqlite_path.name}",
    ]
    (dest / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build offline REAtlas release snapshots.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    dest = build_snapshot(args.root, args.out)
    print(f"Built release snapshot in {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
