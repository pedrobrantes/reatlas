"""OpenAPI 3.1 specification and API v1 manifest builders."""

from __future__ import annotations

from typing import Any

BASE_URL = "https://pedrobrantes.github.io/reatlas"


def build_openapi(stats: dict[str, Any]) -> dict[str, Any]:
    """Return OpenAPI 3.1.0 specification for REAtlas static JSON API v1."""
    paths = {
        "/index.json": "API manifest and endpoint directory",
        "/health.json": "Health and freshness metadata",
        "/stats.json": "Aggregate catalog statistics",
        "/tools.json": f"All {stats['total_tools']} indexed RE repositories",
        "/tools/{id}.json": "Single tool detail by ID",
        "/categories.json": "Category directory",
        "/categories/{slug}.json": "Tools inside one category",
        "/targets.json": "All target archetypes",
        "/targets/{slug}.json": "Target archetype with resolved tool objects",
        "/playbooks.json": "All inference-accuracy playbooks",
        "/playbooks/{slug}.json": "Single playbook detail",
        "/decision-tree.json": "Deterministic target routing rules",
        "/search-index.json": "Compact token-friendly search index",
        "/credits.json": "Upstream license and attribution table",
    }
    doc_paths: dict[str, Any] = {}
    for route, summary in paths.items():
        op: dict[str, Any] = {"summary": summary, "responses": {"200": {"description": "OK"}}}
        if "{" in route:
            param = route.split("{", 1)[1].split("}", 1)[0]
            op["parameters"] = [
                {"name": param, "in": "path", "required": True, "schema": {"type": "string"}}
            ]
        doc_paths[route] = {"get": op}

    return {
        "openapi": "3.1.0",
        "info": {
            "title": "REAtlas Static API",
            "version": "1.0.0",
            "description": "Read-only GitHub Pages JSON API for reverse-engineering tools, routing, and playbooks.",
            "license": {"name": "CC-BY-4.0", "url": "https://creativecommons.org/licenses/by/4.0/"},
        },
        "servers": [{"url": f"{BASE_URL}/api/v1", "description": "GitHub Pages global CDN"}],
        "paths": doc_paths,
    }


def build_index_manifest(stats: dict[str, Any]) -> dict[str, Any]:
    """Return top-level /api/v1/index.json directory payload."""
    api = f"{BASE_URL}/api/v1"
    return {
        "name": "REAtlas Static API",
        "api_version": "v1",
        "generated_at": stats["generated_at"],
        "base_url": api,
        "license": "CC-BY-4.0",
        "repository": "https://github.com/pedrobrantes/reatlas",
        "endpoints": {
            "health": f"{api}/health.json",
            "stats": f"{api}/stats.json",
            "tools": f"{api}/tools.json",
            "tool_by_id": f"{api}/tools/{{id}}.json",
            "categories": f"{api}/categories.json",
            "category_by_slug": f"{api}/categories/{{slug}}.json",
            "targets": f"{api}/targets.json",
            "target_by_slug": f"{api}/targets/{{slug}}.json",
            "playbooks": f"{api}/playbooks.json",
            "playbook_by_slug": f"{api}/playbooks/{{slug}}.json",
            "decision_tree": f"{api}/decision-tree.json",
            "search_index": f"{api}/search-index.json",
            "credits": f"{api}/credits.json",
            "openapi": f"{BASE_URL}/openapi.json",
            "llms_txt": f"{BASE_URL}/llms.txt",
            "llms_full_txt": f"{BASE_URL}/llms-full.txt",
            "skill_md": f"{BASE_URL}/SKILL.md",
        },
    }
