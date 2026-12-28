#!/usr/bin/env python3
"""Check HTTP availability of indexed upstream repository URLs."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from validate_catalog import REPO_ROOT, load_catalog


def check_url(url: str, token: str) -> int:
    headers = {"User-Agent": "reatlas-link-check/0.1 (+https://github.com/pedrobrantes/reatlas)"}
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except OSError:
        return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check REAtlas upstream repository URLs.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--out-md", type=Path, default=REPO_ROOT / "link-check-report.md")
    args = parser.parse_args(argv)

    tools, _, _, _ = load_catalog(args.root)
    token = os.environ.get("GITHUB_TOKEN", "") or os.environ.get("GH_TOKEN", "")
    broken: list[tuple[str, str, int]] = []

    for tool in tools:
        if tool["status"] == "archived":
            continue
        code = check_url(f"https://api.github.com/repos/{tool['full_name']}", token)
        if code in {404, 410}:
            broken.append((tool["full_name"], tool["url"], code))
        elif code in {403, 429}:
            break
        time.sleep(0.1)

    today = dt.datetime.now(dt.UTC).date().isoformat()
    lines = [f"## Link Check Report ({today})", ""]
    if not broken:
        lines.append("All checked active upstream repositories resolved cleanly.")
    else:
        lines.append("| Repository | URL | HTTP Status |")
        lines.append("| :--- | :--- | ---: |")
        for fn, url, code in broken:
            lines.append(f"| `{fn}` | {url} | {code} |")
    args.out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Link check finished: {len(broken)} broken")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
