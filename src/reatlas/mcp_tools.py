"""Tool schemas and dispatch handlers for the REAtlas stdio MCP server."""

from __future__ import annotations

import json
from typing import Any

from .client import REAtlasClient

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "reatlas_route_target",
        "description": "Route a filename, extension, magic hex, or hint to ranked RE tools.",
        "inputSchema": {
            "type": "object",
            "required": ["hint"],
            "additionalProperties": False,
            "properties": {"hint": {"type": "string"}},
        },
    },
    {
        "name": "reatlas_search_tools",
        "description": "Search indexed RE tools by keyword, category, target, stage, tier, or MCP.",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "query": {"type": "string"},
                "category": {"type": "string"},
                "target": {"type": "string"},
                "stage": {"type": "string"},
                "tier": {"type": "string", "enum": ["core", "extra", "heavy", "archived"]},
                "mcp_only": {"type": "boolean"},
                "include_archived": {"type": "boolean"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 50},
            },
        },
    },
    {
        "name": "reatlas_get_tool",
        "description": "Fetch full metadata, license, and cautions for a tool ID or owner/repo.",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "additionalProperties": False,
            "properties": {"id": {"type": "string"}},
        },
    },
    {
        "name": "reatlas_get_playbook",
        "description": "Fetch a structured RE playbook with steps and verification checks.",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "additionalProperties": False,
            "properties": {"id": {"type": "string"}},
        },
    },
    {
        "name": "reatlas_list_targets",
        "description": "List all supported software target archetypes.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
    {
        "name": "reatlas_get_credits",
        "description": "Return upstream attribution credits, licenses, and repository links.",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 300}},
        },
    },
    {
        "name": "reatlas_stats",
        "description": "Return REAtlas catalog counts by tier, category, and MCP support.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
]


class InvalidParamsError(ValueError):
    """Raised when an MCP tool call supplies invalid arguments."""


def text_result(data: Any, *, is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(data, indent=2, ensure_ascii=False)}],
        "isError": is_error,
    }


def _require_str(args: dict[str, Any], key: str) -> str:
    val = args.get(key)
    if not isinstance(val, str) or not val.strip():
        raise InvalidParamsError(f"{key} must be a non-empty string")
    return val.strip()


def call_tool(client: REAtlasClient, name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "reatlas_route_target":
        return text_result(client.route_target(_require_str(args, "hint")))
    if name == "reatlas_search_tools":
        tools = client.list_tools(
            query=str(args.get("query", "")),
            category=str(args.get("category", "")),
            target=str(args.get("target", "")),
            stage=str(args.get("stage", "")),
            tier=str(args.get("tier", "")),
            mcp_only=bool(args.get("mcp_only", False)),
            include_archived=bool(args.get("include_archived", False)),
            limit=int(args.get("limit", 15)),
        )
        return text_result({"count": len(tools), "tools": tools})
    if name == "reatlas_get_tool":
        tool = client.get_tool(_require_str(args, "id"))
        return (
            text_result(tool) if tool else text_result({"error": "Tool not found"}, is_error=True)
        )
    if name == "reatlas_get_playbook":
        pid = _require_str(args, "id")
        match = next(
            (p for p in client.fetch("playbooks.json").get("playbooks", []) if p.get("id") == pid),
            None,
        )
        return (
            text_result(match)
            if match
            else text_result({"error": f"Playbook not found: {pid}"}, is_error=True)
        )
    if name == "reatlas_list_targets":
        return text_result(client.fetch("targets.json"))
    if name == "reatlas_get_credits":
        limit = max(1, min(int(args.get("limit", 250)), 300))
        data = client.fetch("credits.json")
        return text_result(
            {"total": len(data.get("credits", [])), "credits": data.get("credits", [])[:limit]}
        )
    if name == "reatlas_stats":
        return text_result(client.fetch("stats.json"))
    raise InvalidParamsError(f"Unknown tool: {name}")
