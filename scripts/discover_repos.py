#!/usr/bin/env python3
"""Discover new high-signal reverse-engineering / MCP / LLM-decompilation repos via GitHub Search API."""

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

from validate_catalog import REPO_ROOT, load_catalog

QUERIES = [
    "reverse engineering mcp in:name,description,topics",
    "ghidra mcp OR ida mcp OR jadx mcp OR frida mcp in:name,description,topics",
    "llm decompilation OR binary similarity transformer in:name,description,topics",
    "reverse engineering agent OR skill in:name,description,topics",
]


def _search(query: str, token: str, per_page: int = 20) -> list[dict]:
    encoded = urllib.parse.quote(query)
    url = f"https://api.github.com/search/repositories?q={encoded}&sort=stars&order=desc&per_page={per_page}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "reatlas-discover/0.1 (+https://github.com/pedrobrantes/reatlas)",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8")).get("items", [])
    except (urllib.error.HTTPError, OSError):
        return []


def run_discovery(root: Path = REPO_ROOT, min_stars: int = 150) -> list[dict]:
    tools, _, _, _ = load_catalog(root)
    known = {t["full_name"].lower() for t in tools}
    token = os.environ.get("GITHUB_TOKEN", "") or os.environ.get("GH_TOKEN", "")
    candidates: dict[str, dict] = {}
    for q in QUERIES:
        for item in _search(q, token):
            fn = item.get("full_name", "")
            if not fn or fn.lower() in known or item.get("archived"):
                continue
            if int(item.get("stargazers_count", 0)) < min_stars:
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
    parser = argparse.ArgumentParser(
        description="Generate monthly discovery report for human curation."
    )
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--min-stars", type=int, default=150)
    parser.add_argument("--out-md", type=Path, default=REPO_ROOT / "discovery-report.md")
    args = parser.parse_args(argv)

    found = run_discovery(args.root, args.min_stars)
    today = dt.datetime.now(dt.UTC).date().isoformat()
    lines = [
        f"## Automated Discovery Report ({today})",
        "",
        "Candidates found on GitHub not yet indexed in `catalog/tools/*.yaml`. Review manually for relevance, security, and license before opening a PR.",
        "",
    ]
    if not found:
        lines.append("No new candidates above the star threshold this run.")
    else:
        lines.append("| Repository | Stars | Lang | License | Last Push | Description |")
        lines.append("| :--- | ---: | :--- | :--- | :--- | :--- |")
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
