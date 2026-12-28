"""Zero-dependency JSON-RPC 2.0 stdio MCP server exposing the REAtlas API to AI agents."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from . import __version__
from .client import REAtlasClient

SUPPORTED_PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
DEFAULT_PROTOCOL_VERSION = "2025-03-26"

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "reatlas_route_target",
        "description": "Route a binary/app filename, extension, magic hex, or description to the best RE target profile, playbook IDs, and ranked tools.",
        "inputSchema": {
            "type": "object",
            "required": ["hint"],
            "additionalProperties": False,
            "properties": {
                "hint": {
                    "type": "string",
                    "description": "Filename, extension (.asar, .apk, .pcap, .wasm), hex magic (7f454c46), or plain description.",
                }
            },
        },
    },
    {
        "name": "reatlas_search_tools",
        "description": "Search the curated REAtlas reverse-engineering catalog by keyword, category, target archetype, inference stage, tier, or MCP support.",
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
        "description": "Retrieve full verified metadata, license, cautions, and inference-impact notes for a specific REAtlas tool ID or owner/repo.",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "additionalProperties": False,
            "properties": {"id": {"type": "string"}},
        },
    },
    {
        "name": "reatlas_get_playbook",
        "description": "Fetch a structured multi-step reverse-engineering playbook with expected evidence and verification checks.",
        "inputSchema": {
            "type": "object",
            "required": ["id"],
            "additionalProperties": False,
            "properties": {"id": {"type": "string"}},
        },
    },
    {
        "name": "reatlas_list_targets",
        "description": "List all supported software target archetypes (native, electron-js, android-apk, flutter-rn, unity-il2cpp, dotnet-jvm, python-packaged, go-rust, firmware-iot, protocols-tls, wasm, ios-macos).",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
    {
        "name": "reatlas_get_credits",
        "description": "Return upstream attribution credits, licenses, and repository links for referenced tools.",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 300}},
        },
    },
    {
        "name": "reatlas_stats",
        "description": "Return live REAtlas catalog statistics (counts by tier, category, MCP support, and last generation date).",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
]


class InvalidParamsError(ValueError):
    """Raised when an MCP tool call supplies invalid arguments."""


def _result(req_id: Any, payload: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": payload}


def _error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _text_result(data: Any, *, is_error: bool = False) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(data, indent=2, ensure_ascii=False)}],
        "isError": is_error,
    }


class REAtlasMcpServer:
    """Minimal JSON-RPC 2.0 stdio MCP server backed by REAtlasClient."""

    def __init__(self, client: REAtlasClient) -> None:
        self.client = client

    def _call_tool(self, params: Any) -> dict[str, Any]:
        if not isinstance(params, dict):
            raise InvalidParamsError("params must be an object")
        name = params.get("name")
        args = params.get("arguments", {})
        if not isinstance(name, str) or not name:
            raise InvalidParamsError("params.name must be a non-empty string")
        if not isinstance(args, dict):
            raise InvalidParamsError("params.arguments must be an object")

        if name == "reatlas_route_target":
            hint = args.get("hint")
            if not isinstance(hint, str) or not hint.strip():
                raise InvalidParamsError("hint must be a non-empty string")
            return _text_result(self.client.route_target(hint))

        if name == "reatlas_search_tools":
            tools = self.client.list_tools(
                query=str(args.get("query", "")),
                category=str(args.get("category", "")),
                target=str(args.get("target", "")),
                stage=str(args.get("stage", "")),
                tier=str(args.get("tier", "")),
                mcp_only=bool(args.get("mcp_only", False)),
                include_archived=bool(args.get("include_archived", False)),
                limit=int(args.get("limit", 15)),
            )
            return _text_result({"count": len(tools), "tools": tools})

        if name == "reatlas_get_tool":
            tid = args.get("id")
            if not isinstance(tid, str) or not tid.strip():
                raise InvalidParamsError("id must be a non-empty string")
            tool = self.client.get_tool(tid)
            if tool is None:
                return _text_result({"error": f"Tool not found: {tid}"}, is_error=True)
            return _text_result(tool)

        if name == "reatlas_get_playbook":
            pid = args.get("id")
            if not isinstance(pid, str) or not pid.strip():
                raise InvalidParamsError("id must be a non-empty string")
            playbooks = self.client.fetch("playbooks.json").get("playbooks", [])
            match = next((p for p in playbooks if p.get("id") == pid.strip()), None)
            if match is None:
                return _text_result({"error": f"Playbook not found: {pid}"}, is_error=True)
            return _text_result(match)

        if name == "reatlas_list_targets":
            return _text_result(self.client.fetch("targets.json"))

        if name == "reatlas_get_credits":
            limit = max(1, min(int(args.get("limit", 250)), 300))
            credits_data = self.client.fetch("credits.json")
            entries = credits_data.get("credits", [])[:limit]
            return _text_result({"total": len(credits_data.get("credits", [])), "credits": entries})

        if name == "reatlas_stats":
            return _text_result(self.client.fetch("stats.json"))

        raise InvalidParamsError(f"Unknown tool: {name}")

    def handle_message(self, raw_line: str) -> dict[str, Any] | None:
        text = raw_line.strip()
        if not text:
            return None
        try:
            msg = json.loads(text)
        except json.JSONDecodeError:
            return _error(None, -32700, "Parse error: invalid JSON")
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
            return _error(
                msg.get("id") if isinstance(msg, dict) else None, -32600, "Invalid Request"
            )
        req_id = msg.get("id")
        method = msg.get("method")
        if not isinstance(method, str):
            return _error(req_id, -32600, "Invalid Request: missing method")
        if method.startswith("notifications/"):
            return None
        if method == "initialize":
            params = msg.get("params") or {}
            requested = params.get("protocolVersion") if isinstance(params, dict) else None
            version = (
                requested if requested in SUPPORTED_PROTOCOL_VERSIONS else DEFAULT_PROTOCOL_VERSION
            )
            return _result(
                req_id,
                {
                    "protocolVersion": version,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "reatlas", "version": __version__},
                },
            )
        if method == "ping":
            return _result(req_id, {})
        if method == "tools/list":
            return _result(req_id, {"tools": TOOL_DEFINITIONS})
        if method == "tools/call":
            try:
                return _result(req_id, self._call_tool(msg.get("params")))
            except InvalidParamsError as exc:
                return _error(req_id, -32602, str(exc))
            except Exception as exc:
                return _result(req_id, _text_result({"error": str(exc)}, is_error=True))
        return _error(req_id, -32601, f"Method not found: {method}")

    def serve(self, stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
        for line in stdin:
            resp = self.handle_message(line)
            if resp is not None:
                stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                stdout.flush()
        return 0
