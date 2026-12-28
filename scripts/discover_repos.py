#!/usr/bin/env python3
"""Discover new high-signal RE / MCP / LLM-decompilation repos via GitHub Search API."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from catalog_loader import REPO_ROOT, load_catalog

QUERIES = [
    "reverse engineering mcp in:name,description,topics",
    "ghidra mcp OR ida mcp OR jadx mcp OR frida mcp in:name,description,topics",
    "llm decompilation OR binary similarity transformer in:name,description,topics",
    "reverse engineering agent OR skill in:name,description,topics",
]


def _search(query: str, token: str, per_page: int = 20) -> list[dict]:
    url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(query)}&sort=stars&order=desc&per_page={per_page}"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "reatlas-discover/0.1"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(
            urllib.request.Request(url, headers=headers), timeout=20
        ) as resp:
            return json.loads(resp.read().decode("utf-8")).get("items", [])
    except (urllib.error.HTTPError, OSError):
        return []


def run_discovery(root: Path = REPO_ROOT, min_stars: int = 150) -> list[dict]:
    known = {t["full_name"].lower() for t in load_catalog(root)[0]}
    token = os.environ.get("GITHUB_TOKEN", "") or os.environ.get("GH_TOKEN", "")
    candidates: dict[str, dict] = {}
    for q in QUERIES:
        for item in _search(q, token):
            fn = item.get("full_name", "")
            if (
                not fn
                or fn.lower() in known
                or item.get("archived")
                or int(item.get("stargazers_count", 0)) < min_stars
            ):
                continue
            candidates[fn.lower()] = {
                "full_name": fn,
                "url": item["html_url"],
                "stars": int(item["stargazers_count"]),
                "language": item.get("language") or "unknown",
                "license": (item.get("license") or {}).get("spdx_id") or "NONE",
                "pushed_at": (item.get("pushed_at") or "")[:10],
                "description": (item.get("description") or "").strip(),
            }
        time.sleep(1.2)
    return sorted(candidates.values(), key=lambda x: -x["stars"])[:25]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate discovery report for human curation.")
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--min-stars", type=int, default=150)
    parser.add_argument("--out-md", type=Path, default=REPO_ROOT / "discovery-report.md")
    args = parser.parse_args(argv)
    found = run_discovery(args.root, args.min_stars)
    today = dt.datetime.now(dt.UTC).date().isoformat()
    lines = [
        f"## Automated Discovery Report ({today})",
        "",
        "Candidates for human review before opening a PR.",
        "",
    ]
    if not found:
        lines.append("No new candidates above the star threshold this run.")
    else:
        lines += [
            "| Repository | Stars | Lang | License | Last Push | Description |",
            "| :--- | ---: | :--- | :--- | :--- | :--- |",
        ]
        for c in found:
            desc = c["description"].replace("|", "\\|")[:120]
            lines.append(
                f"| [{c['full_name']}]({c['url']}) | {c['stars']:,} | {c['language']} | {c['license']} | {c['pushed_at']} | {desc} |"
            )
    args.out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Discovered {len(found)} candidate(s) -> {args.out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
