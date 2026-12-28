"""Filter and rank REAtlas tool entries without external dependencies."""

from __future__ import annotations

from typing import Any


def filter_tools(
    tools: list[dict[str, Any]],
    *,
    query: str = "",
    category: str = "",
    target: str = "",
    stage: str = "",
    tier: str = "",
    mcp_only: bool = False,
    include_archived: bool = False,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Filter tools by metadata predicates and rank keyword matches."""
    terms = [t for t in query.strip().lower().split() if t]
    scored: list[tuple[int, int, dict[str, Any]]] = []

    for tool in tools:
        if not include_archived and tool.get("status") == "archived":
            continue
        if category and tool.get("category") != category:
            continue
        if tier and tool.get("tier") != tier:
            continue
        targets = tool.get("targets", [])
        if target and target not in targets and "all" not in targets:
            continue
        if stage and stage not in tool.get("stages", []):
            continue
        if mcp_only and tool.get("mcp_support") == "none":
            continue
        if terms:
            impact = tool.get("inference_impact", {})
            haystack = " ".join(
                [
                    tool.get("id", ""),
                    tool.get("full_name", ""),
                    tool.get("description", ""),
                    impact.get("en", ""),
                    impact.get("pt_BR", ""),
                    " ".join(tool.get("tags", [])),
                    " ".join(tool.get("stages", [])),
                    " ".join(targets),
                ]
            ).lower()
            if not all(term in haystack for term in terms):
                continue
            name_low = tool.get("full_name", "").lower()
            score = sum(3 if term in name_low else 1 for term in terms)
        else:
            score = 0
        scored.append((score, int(tool.get("stars", 0)), tool))

    scored.sort(key=lambda item: (-item[0], -item[1], item[2].get("id", "")))
    return [item[2] for item in scored[: max(1, min(limit, 200))]]
