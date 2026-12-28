#!/usr/bin/env python3
"""Refresh live GitHub metadata across catalog/tools/*.yaml."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def _gh_get(full_name: str, token: str) -> tuple[int, dict[str, Any] | None]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "reatlas-refresh/0.1"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"https://api.github.com/repos/{full_name}", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except OSError:
        return 0, None


def _apply_payload(tool: dict[str, Any], payload: dict[str, Any], today: str) -> bool:
    lic = (payload.get("license") or {}).get("spdx_id") or "NONE"
    new_vals = {
        "stars": int(payload.get("stargazers_count", tool["stars"])),
        "forks": int(payload.get("forks_count", tool["forks"])),
        "size_kb": int(payload.get("size", tool["size_kb"])),
        "language": payload.get("language") or "unknown",
        "license": lic,
        "pushed_at": (payload.get("pushed_at") or "")[:10],
        "default_branch": payload.get("default_branch") or tool["default_branch"],
        "archived": bool(payload.get("archived")),
        "description": (payload.get("description") or "").strip(),
        "status": "archived" if payload.get("archived") else "active",
    }
    if any(tool.get(k) != v for k, v in new_vals.items()) or tool.get("last_verified") != today:
        tool.update(new_vals)
        tool["last_verified"] = today
        return True
    return False


def refresh_catalog(
    root: Path = REPO_ROOT, *, dry_run: bool = False, delay: float = 0.15
) -> dict[str, int]:
    token = os.environ.get("GITHUB_TOKEN", "") or os.environ.get("GH_TOKEN", "")
    today = dt.datetime.now(dt.UTC).date().isoformat()
    counts = {"updated": 0, "unchanged": 0, "archived": 0, "missing": 0, "errors": 0}
    for path in sorted((root / "catalog" / "tools").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        changed = False
        for tool in data.get("tools", []):
            code, payload = _gh_get(tool["full_name"], token)
            if code == 404:
                changed = changed or (tool["status"] != "missing")
                tool["status"] = "missing"
                counts["missing"] += 1
            elif code in {403, 429}:
                print(f"Rate limited ({code}) at {tool['full_name']}", file=sys.stderr)
                counts["errors"] += 1
                break
            elif code != 200 or payload is None:
                counts["errors"] += 1
            else:
                updated = _apply_payload(tool, payload, today)
                changed = changed or updated
                counts["updated" if updated else "unchanged"] += 1
                counts["archived"] += int(bool(tool["archived"]))
            time.sleep(delay)
        if changed and not dry_run:
            path.write_text(
                yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=110),
                encoding="utf-8",
            )
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Refresh GitHub metadata across catalog YAML.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--delay", type=float, default=0.15)
    args = parser.parse_args(argv)
    print(json.dumps(refresh_catalog(args.root, dry_run=args.dry_run, delay=args.delay), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
