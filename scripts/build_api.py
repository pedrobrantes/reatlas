#!/usr/bin/env python3
"""Build GitHub Pages bundle (dist/): static JSON API v1, OpenAPI 3.1, llms.txt, schemas, and explorer UI."""

from __future__ import annotations

import argparse
import json
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Any

from render_docs import CATEGORY_META, compute_stats
from validate_catalog import REPO_ROOT, load_catalog

BASE_URL = "https://pedrobrantes.github.io/reatlas"


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build_openapi(stats: dict[str, Any]) -> dict[str, Any]:
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "REAtlas Static API",
            "version": "1.0.0",
            "description": (
                "GitHub Pages-hosted read-only JSON API indexing curated reverse-engineering tools, "
                "MCP servers, LLM decompilation research, target routing rules, playbooks, and upstream credits."
            ),
            "license": {"name": "CC-BY-4.0", "url": "https://creativecommons.org/licenses/by/4.0/"},
        },
        "servers": [{"url": f"{BASE_URL}/api/v1", "description": "GitHub Pages global CDN"}],
        "paths": {
            "/index.json": {
                "get": {
                    "summary": "API manifest and endpoint directory",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/health.json": {
                "get": {
                    "summary": "Health and freshness metadata",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/stats.json": {
                "get": {
                    "summary": "Aggregate catalog statistics",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/tools.json": {
                "get": {
                    "summary": f"All {stats['total_tools']} indexed RE repositories",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/tools/{id}.json": {
                "get": {
                    "summary": "Single tool detail by ID",
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "string"}}
                    ],
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/categories.json": {
                "get": {
                    "summary": "Category directory",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/categories/{slug}.json": {
                "get": {
                    "summary": "Tools inside one category",
                    "parameters": [
                        {
                            "name": "slug",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/targets.json": {
                "get": {
                    "summary": "All target archetypes",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/targets/{slug}.json": {
                "get": {
                    "summary": "Single target archetype with resolved tool objects",
                    "parameters": [
                        {
                            "name": "slug",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/playbooks.json": {
                "get": {
                    "summary": "All inference-accuracy playbooks",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/playbooks/{slug}.json": {
                "get": {
                    "summary": "Single playbook detail",
                    "parameters": [
                        {
                            "name": "slug",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/decision-tree.json": {
                "get": {
                    "summary": "Deterministic target routing rules",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/search-index.json": {
                "get": {
                    "summary": "Compact token-friendly search index",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/credits.json": {
                "get": {
                    "summary": "Upstream license & attribution table",
                    "responses": {"200": {"description": "OK"}},
                }
            },
        },
    }


def build_llms_txt(
    stats: dict[str, Any], targets: list[dict[str, Any]], playbooks: list[dict[str, Any]]
) -> str:
    lines = [
        "# REAtlas",
        "",
        "> Self-maintaining reverse-engineering atlas, static JSON API, and zero-dependency MCP server designed to improve AI agent inference accuracy on any software target.",
        "",
        f"Indexed repositories: {stats['total_tools']} | Targets: {stats['total_targets']} | Playbooks: {stats['total_playbooks']} | MCP-capable: {stats['mcp_enabled_tools']} | Last verified: {stats['generated_at']}",
        "",
        "## Agent Entrypoints",
        f"- [API Index JSON]({BASE_URL}/api/v1/index.json): Discover all API v1 shards.",
        f"- [Decision Tree JSON]({BASE_URL}/api/v1/decision-tree.json): Deterministic file/magic/keyword router.",
        f"- [Search Index JSON]({BASE_URL}/api/v1/search-index.json): Compact searchable catalog.",
        f"- [OpenAPI 3.1 Spec]({BASE_URL}/openapi.json): Machine-readable API contract.",
        f"- [Full Corpus for LLMs]({BASE_URL}/llms-full.txt): Complete compact synthesis in Markdown.",
        f"- [Agent Skill]({BASE_URL}/SKILL.md): Installable skill instructions.",
        f"- [Upstream Credits JSON]({BASE_URL}/api/v1/credits.json): Attribution and SPDX licenses.",
        "",
        "## Target Archetypes",
    ]
    for t in targets:
        lines.append(
            f"- [{t['id']}]({BASE_URL}/api/v1/targets/{t['id']}.json): {t['name']['en']} — {t['summary']['en']}"
        )
    lines += ["", "## Playbooks"]
    for p in playbooks:
        lines.append(
            f"- [{p['id']}]({BASE_URL}/api/v1/playbooks/{p['id']}.json): {p['title']['en']}"
        )
    lines += [
        "",
        "## Safety Rule",
        "REAtlas indexes upstream repositories as metadata only and does not redistribute third-party code. Audit any external tool before executing setup scripts or installing MCP servers.",
        "",
    ]
    return "\n".join(lines)


def build_llms_full_txt(
    stats: dict[str, Any],
    tools: list[dict[str, Any]],
    targets: list[dict[str, Any]],
    playbooks: list[dict[str, Any]],
) -> str:
    lines = [
        "# REAtlas — Full Agent Context",
        "",
        f"Source: https://github.com/pedrobrantes/reatlas | API: {BASE_URL}/api/v1/ | Verified: {stats['generated_at']}",
        "License: MIT (code) / CC-BY-4.0 (data & docs). Upstream repositories retain their own licenses.",
        "",
        "## Target Routing Profiles",
        "",
    ]
    for t in targets:
        lines += [
            f"### {t['id']} — {t['name']['en']}",
            t["summary"]["en"],
            f"- First pass: {', '.join(t['first_pass'])}",
            f"- Inference boost: {', '.join(t['inference_boost'])}",
            f"- Runtime verify: {', '.join(t['runtime_verify'])}",
            f"- Pitfalls: {' | '.join(t['pitfalls'])}",
            "",
        ]
    lines += ["## Playbooks", ""]
    for p in playbooks:
        lines.append(f"### {p['id']} — {p['title']['en']}")
        lines.append(p["goal"]["en"])
        for step in p["steps"]:
            lines.append(
                f"{step['order']}. [{step['stage']}] {step['action']['en']} (tools: {', '.join(step['tool_ids'])})"
            )
        lines.append("")
    lines += ["## Indexed Repositories (Active First)", ""]
    for tool in sorted(tools, key=lambda x: (x["status"] != "active", -int(x["stars"]), x["id"])):
        caution = f" | caution: {tool['caution']}" if tool.get("caution") else ""
        lines.append(
            f"- `{tool['id']}` ({tool['full_name']}, *{tool['stars']}, {tool['license']}, mcp={tool['mcp_support']}, tier={tool['tier']}, targets={','.join(tool['targets'])}): "
            f"{tool['inference_impact']['en']} [{tool['url']}]{caution}"
        )
    lines.append("")
    return "\n".join(lines)


def build_site_and_api(root: Path = REPO_ROOT, out_dir: Path | None = None) -> dict[str, Any]:
    dest = out_dir or (root / "dist")
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)

    tools_raw, targets, playbooks, tree = load_catalog(root)
    tools = [{k: v for k, v in t.items() if not k.startswith("_")} for t in tools_raw]
    tools.sort(key=lambda x: (-int(x["stars"]), x["id"]))
    tools_by_id = {t["id"]: t for t in tools}
    stats = compute_stats(tools, targets, playbooks)

    api = dest / "api" / "v1"
    _write_json(
        api / "health.json",
        {"status": "ok", "generated_at": stats["generated_at"], "api_version": "v1"},
    )
    _write_json(api / "stats.json", stats)
    _write_json(
        api / "tools.json",
        {"generated_at": stats["generated_at"], "count": len(tools), "tools": tools},
    )
    _write_json(
        api / "targets.json",
        {"generated_at": stats["generated_at"], "count": len(targets), "targets": targets},
    )
    _write_json(
        api / "playbooks.json",
        {"generated_at": stats["generated_at"], "count": len(playbooks), "playbooks": playbooks},
    )
    _write_json(api / "decision-tree.json", tree)

    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for tool in tools:
        by_cat[tool["category"]].append(tool)
        _write_json(api / "tools" / f"{tool['id']}.json", tool)

    categories = []
    for slug, (name_en, name_pt) in CATEGORY_META.items():
        items = by_cat.get(slug, [])
        categories.append(
            {
                "id": slug,
                "name": {"en": name_en, "pt_BR": name_pt},
                "count": len(items),
                "endpoint": f"{BASE_URL}/api/v1/categories/{slug}.json",
            }
        )
        _write_json(
            api / "categories" / f"{slug}.json",
            {
                "id": slug,
                "name": {"en": name_en, "pt_BR": name_pt},
                "count": len(items),
                "tools": items,
            },
        )
    _write_json(
        api / "categories.json", {"generated_at": stats["generated_at"], "categories": categories}
    )

    for target in targets:
        enriched = {
            **target,
            "resolved": {
                "first_pass": [tools_by_id[i] for i in target["first_pass"] if i in tools_by_id],
                "inference_boost": [
                    tools_by_id[i] for i in target["inference_boost"] if i in tools_by_id
                ],
                "runtime_verify": [
                    tools_by_id[i] for i in target["runtime_verify"] if i in tools_by_id
                ],
            },
        }
        _write_json(api / "targets" / f"{target['id']}.json", enriched)

    for pb in playbooks:
        _write_json(api / "playbooks" / f"{pb['id']}.json", pb)

    search_index = [
        {
            "id": t["id"],
            "full_name": t["full_name"],
            "category": t["category"],
            "tier": t["tier"],
            "status": t["status"],
            "mcp_support": t["mcp_support"],
            "stars": t["stars"],
            "license": t["license"],
            "targets": t["targets"],
            "stages": t["stages"],
            "tags": t["tags"],
            "summary_en": t["inference_impact"]["en"],
            "summary_pt": t["inference_impact"]["pt_BR"],
            "url": t["url"],
        }
        for t in tools
    ]
    _write_json(
        api / "search-index.json",
        {"generated_at": stats["generated_at"], "count": len(search_index), "items": search_index},
    )

    credits = [
        {
            "id": t["id"],
            "owner": t["owner"],
            "full_name": t["full_name"],
            "license": t["license"],
            "category": t["category"],
            "status": t["status"],
            "url": t["url"],
        }
        for t in sorted(tools, key=lambda x: x["full_name"].lower())
    ]
    _write_json(
        api / "credits.json",
        {"generated_at": stats["generated_at"], "count": len(credits), "credits": credits},
    )

    _write_json(
        api / "index.json",
        {
            "name": "REAtlas Static API",
            "api_version": "v1",
            "generated_at": stats["generated_at"],
            "base_url": f"{BASE_URL}/api/v1",
            "license": "CC-BY-4.0",
            "repository": "https://github.com/pedrobrantes/reatlas",
            "endpoints": {
                "health": f"{BASE_URL}/api/v1/health.json",
                "stats": f"{BASE_URL}/api/v1/stats.json",
                "tools": f"{BASE_URL}/api/v1/tools.json",
                "tool_by_id": f"{BASE_URL}/api/v1/tools/{{id}}.json",
                "categories": f"{BASE_URL}/api/v1/categories.json",
                "category_by_slug": f"{BASE_URL}/api/v1/categories/{{slug}}.json",
                "targets": f"{BASE_URL}/api/v1/targets.json",
                "target_by_slug": f"{BASE_URL}/api/v1/targets/{{slug}}.json",
                "playbooks": f"{BASE_URL}/api/v1/playbooks.json",
                "playbook_by_slug": f"{BASE_URL}/api/v1/playbooks/{{slug}}.json",
                "decision_tree": f"{BASE_URL}/api/v1/decision-tree.json",
                "search_index": f"{BASE_URL}/api/v1/search-index.json",
                "credits": f"{BASE_URL}/api/v1/credits.json",
                "openapi": f"{BASE_URL}/openapi.json",
                "llms_txt": f"{BASE_URL}/llms.txt",
                "llms_full_txt": f"{BASE_URL}/llms-full.txt",
                "skill_md": f"{BASE_URL}/SKILL.md",
            },
        },
    )

    _write_json(dest / "openapi.json", build_openapi(stats))
    (dest / "llms.txt").write_text(build_llms_txt(stats, targets, playbooks), encoding="utf-8")
    (dest / "llms-full.txt").write_text(
        build_llms_full_txt(stats, tools, targets, playbooks), encoding="utf-8"
    )
    (dest / ".nojekyll").write_text("", encoding="utf-8")

    # Copy schemas, SKILL.md, assets, and static explorer site
    shutil.copytree(root / "schemas", dest / "schemas")
    if (root / "SKILL.md").exists():
        shutil.copy2(root / "SKILL.md", dest / "SKILL.md")
    if (root / "assets").exists():
        shutil.copytree(root / "assets", dest / "assets")
    site_dir = root / "site"
    if site_dir.exists():
        for entry in site_dir.iterdir():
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
