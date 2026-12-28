"""Command-line interface for REAtlas."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import DEFAULT_API_BASE
from .client import REAtlasClient
from .mcp_server import REAtlasMcpServer


def _build_client(args: argparse.Namespace) -> REAtlasClient:
    return REAtlasClient(
        api_base=args.api_base,
        local_api_dir=args.local_api,
        offline=args.offline,
    )


def _dump(obj: object) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="reatlas",
        description="Query the REAtlas reverse-engineering knowledge API or run its stdio MCP server.",
    )
    parser.add_argument("--api-base", default=DEFAULT_API_BASE, help="Base URL for REAtlas API v1")
    parser.add_argument(
        "--local-api",
        type=Path,
        default=None,
        help="Read API JSON shards from a local dist/api/v1 directory",
    )
    parser.add_argument(
        "--offline", action="store_true", help="Use only cached or bundled API data"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search indexed RE tools")
    p_search.add_argument("query", nargs="?", default="")
    p_search.add_argument("--category", default="")
    p_search.add_argument("--target", default="")
    p_search.add_argument("--stage", default="")
    p_search.add_argument("--tier", default="")
    p_search.add_argument("--mcp-only", action="store_true")
    p_search.add_argument("--include-archived", action="store_true")
    p_search.add_argument("--limit", type=int, default=15)

    p_route = sub.add_parser(
        "route", help="Route a target hint (filename, extension, magic, description)"
    )
    p_route.add_argument("hint")

    p_tool = sub.add_parser("tool", help="Get full metadata for one tool ID or owner/repo")
    p_tool.add_argument("id")

    p_pb = sub.add_parser("playbook", help="Get a structured inference playbook")
    p_pb.add_argument("id")

    sub.add_parser("targets", help="List supported target archetypes")
    sub.add_parser("credits", help="List upstream attribution credits")
    sub.add_parser("stats", help="Show REAtlas catalog statistics")
    sub.add_parser("mcp-serve", help="Run zero-dependency JSON-RPC 2.0 stdio MCP server")

    args = parser.parse_args(argv)
    client = _build_client(args)

    if args.command == "search":
        tools = client.list_tools(
            query=args.query,
            category=args.category,
            target=args.target,
            stage=args.stage,
            tier=args.tier,
            mcp_only=args.mcp_only,
            include_archived=args.include_archived,
            limit=args.limit,
        )
        _dump({"count": len(tools), "tools": tools})
        return 0

    if args.command == "route":
        _dump(client.route_target(args.hint))
        return 0

    if args.command == "tool":
        tool = client.get_tool(args.id)
        if tool is None:
            print(f"Tool not found: {args.id}", file=sys.stderr)
            return 1
        _dump(tool)
        return 0

    if args.command == "playbook":
        playbooks = client.fetch("playbooks.json").get("playbooks", [])
        match = next((p for p in playbooks if p.get("id") == args.id), None)
        if match is None:
            print(f"Playbook not found: {args.id}", file=sys.stderr)
            return 1
        _dump(match)
        return 0

    if args.command == "targets":
        _dump(client.fetch("targets.json"))
        return 0

    if args.command == "credits":
        _dump(client.fetch("credits.json"))
        return 0

    if args.command == "stats":
        _dump(client.fetch("stats.json"))
        return 0

    if args.command == "mcp-serve":
        return REAtlasMcpServer(client).serve()

    return 2
