"""Generators for llms.txt and llms-full.txt agent discovery corpora."""

from __future__ import annotations

from typing import Any

from api_specs import BASE_URL


def build_llms_txt(
    stats: dict[str, Any], targets: list[dict[str, Any]], playbooks: list[dict[str, Any]]
) -> str:
    """Return concise llms.txt entrypoint Markdown."""
    lines = [
        "# REAtlas",
        "",
        "> Self-maintaining reverse-engineering atlas, static JSON API, and zero-dependency MCP server for AI agents.",
        "",
        f"Indexed: {stats['total_tools']} | Targets: {stats['total_targets']} | Playbooks: {stats['total_playbooks']} | MCP: {stats['mcp_enabled_tools']} | Verified: {stats['generated_at']}",
        "",
        "## Agent Entrypoints",
        f"- [API Index JSON]({BASE_URL}/api/v1/index.json): Discover all API v1 shards.",
        f"- [Decision Tree JSON]({BASE_URL}/api/v1/decision-tree.json): Deterministic router.",
        f"- [Search Index JSON]({BASE_URL}/api/v1/search-index.json): Compact search index.",
        f"- [OpenAPI 3.1 Spec]({BASE_URL}/openapi.json): Machine-readable API contract.",
        f"- [Full Corpus]({BASE_URL}/llms-full.txt): Complete compact synthesis.",
        f"- [Agent Skill]({BASE_URL}/SKILL.md): Installable skill instructions.",
        f"- [Credits JSON]({BASE_URL}/api/v1/credits.json): Attribution and SPDX licenses.",
        "",
        "## Target Archetypes",
    ]
    lines += [
        f"- [{t['id']}]({BASE_URL}/api/v1/targets/{t['id']}.json): {t['name']['en']} — {t['summary']['en']}"
        for t in targets
    ]
    lines += ["", "## Playbooks"]
    lines += [
        f"- [{p['id']}]({BASE_URL}/api/v1/playbooks/{p['id']}.json): {p['title']['en']}"
        for p in playbooks
    ]
    lines += [
        "",
        "## Safety Rule",
        "Metadata only; audit upstream repositories before executing setup scripts.",
        "",
    ]
    return "\n".join(lines)


def build_llms_full_txt(
    stats: dict[str, Any],
    tools: list[dict[str, Any]],
    targets: list[dict[str, Any]],
    playbooks: list[dict[str, Any]],
) -> str:
    """Return full compact Markdown synthesis for agent RAG ingestion."""
    lines = [
        "# REAtlas — Full Agent Context",
        "",
        f"Source: https://github.com/pedrobrantes/reatlas | API: {BASE_URL}/api/v1/ | Verified: {stats['generated_at']}",
        "License: MIT (code) / CC-BY-4.0 (data & docs).",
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
        lines += [f"### {p['id']} — {p['title']['en']}", p["goal"]["en"]]
        lines += [
            f"{s['order']}. [{s['stage']}] {s['action']['en']} (tools: {', '.join(s['tool_ids'])})"
            for s in p["steps"]
        ]
        lines.append("")
    lines += ["## Indexed Repositories", ""]
    for tool in sorted(tools, key=lambda x: (x["status"] != "active", -int(x["stars"]), x["id"])):
        caution = f" | caution: {tool['caution']}" if tool.get("caution") else ""
        lines.append(
            f"- `{tool['id']}` ({tool['full_name']}, *{tool['stars']}, {tool['license']}, mcp={tool['mcp_support']}): "
            f"{tool['inference_impact']['en']} [{tool['url']}]{caution}"
        )
    lines.append("")
    return "\n".join(lines)
