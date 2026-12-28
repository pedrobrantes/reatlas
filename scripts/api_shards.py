"""Shard writers producing /api/v1/*.json files for REAtlas GitHub Pages."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from api_specs import BASE_URL, build_index_manifest
from catalog_stats import CATEGORY_META


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_api_shards(
    api: Path,
    stats: dict[str, Any],
    tools: list[dict[str, Any]],
    targets: list[dict[str, Any]],
    playbooks: list[dict[str, Any]],
    tree: dict[str, Any],
) -> None:
    """Write all versioned JSON shards under dist/api/v1/."""
    tools_by_id = {t["id"]: t for t in tools}
    write_json(
        api / "health.json",
        {"status": "ok", "generated_at": stats["generated_at"], "api_version": "v1"},
    )
    write_json(api / "stats.json", stats)
    write_json(
        api / "tools.json",
        {"generated_at": stats["generated_at"], "count": len(tools), "tools": tools},
    )
    write_json(
        api / "targets.json",
        {"generated_at": stats["generated_at"], "count": len(targets), "targets": targets},
    )
    write_json(
        api / "playbooks.json",
        {"generated_at": stats["generated_at"], "count": len(playbooks), "playbooks": playbooks},
    )
    write_json(api / "decision-tree.json", tree)

    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for tool in tools:
        by_cat[tool["category"]].append(tool)
        write_json(api / "tools" / f"{tool['id']}.json", tool)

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
        write_json(
            api / "categories" / f"{slug}.json",
            {
                "id": slug,
                "name": {"en": name_en, "pt_BR": name_pt},
                "count": len(items),
                "tools": items,
            },
        )
    write_json(
        api / "categories.json", {"generated_at": stats["generated_at"], "categories": categories}
    )

    for target in targets:
        resolved = {
            k: [tools_by_id[i] for i in target[k] if i in tools_by_id]
            for k in ("first_pass", "inference_boost", "runtime_verify")
        }
        write_json(api / "targets" / f"{target['id']}.json", {**target, "resolved": resolved})
    for pb in playbooks:
        write_json(api / "playbooks" / f"{pb['id']}.json", pb)

    search_items = [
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
    write_json(
        api / "search-index.json",
        {"generated_at": stats["generated_at"], "count": len(search_items), "items": search_items},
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
    write_json(
        api / "credits.json",
        {"generated_at": stats["generated_at"], "count": len(credits), "credits": credits},
    )
    write_json(api / "index.json", build_index_manifest(stats))
