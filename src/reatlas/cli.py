"""Command-line interface for REAtlas."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import DEFAULT_API_BASE
from .client import REAtlasClient
from .mcp_server import REAtlasMcpServer


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reatlas",
        description="Query the REAtlas API or run its zero-dependency stdio MCP server.",
    )
    parser.add_argument("--api-base", default=DEFAULT_API_BASE, help="REAtlas API v1 base URL")
    parser.add_argument("--local-api", type=Path, default=None, help="Local dist/api/v1 directory")
    parser.add_argument("--offline", action="store_true", help="Use cached/bundled data only")
    sub = parser.add_subparsers(dest="command", required=True)

    ps = sub.add_parser("search", help="Search indexed RE tools")
    ps.add_argument("query", nargs="?", default="")
    ps.add_argument("--category", default="")
    ps.add_argument("--target", default="")
    ps.add_argument("--stage", default="")
    ps.add_argument("--tier", default="")
    ps.add_argument("--mcp-only", action="store_true")
    ps.add_argument("--include-archived", action="store_true")
    ps.add_argument("--limit", type=int, default=15)

    sub.add_parser("route", help="Route a target hint").add_argument("hint")
    sub.add_parser("tool", help="Get metadata for one tool ID").add_argument("id")
    sub.add_parser("playbook", help="Get an inference playbook").add_argument("id")
    for cmd, desc in (
        ("targets", "List supported target archetypes"),
        ("credits", "List upstream attribution credits"),
        ("stats", "Show REAtlas catalog statistics"),
        ("mcp-serve", "Run stdio JSON-RPC 2.0 MCP server"),
    ):
        sub.add_parser(cmd, help=desc)
    return parser


def _dump(obj: object) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    client = REAtlasClient(
        api_base=args.api_base, local_api_dir=args.local_api, offline=args.offline
    )
    cmd = args.command
    if cmd == "search":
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
    if cmd == "route":
        _dump(client.route_target(args.hint))
        return 0
    if cmd == "tool":
        tool = client.get_tool(args.id)
        if tool is None:
            print(f"Tool not found: {args.id}", file=sys.stderr)
            return 1
        _dump(tool)
        return 0
    if cmd == "playbook":
        items = client.fetch("playbooks.json").get("playbooks", [])
        match = next((p for p in items if p.get("id") == args.id), None)
        if match is None:
            print(f"Playbook not found: {args.id}", file=sys.stderr)
            return 1
        _dump(match)
        return 0
    if cmd in {"targets", "credits", "stats"}:
        _dump(client.fetch(f"{cmd}.json"))
        return 0
    if cmd == "mcp-serve":
        return REAtlasMcpServer(client).serve()
    return 2
