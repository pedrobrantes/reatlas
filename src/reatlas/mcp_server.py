"""Zero-dependency JSON-RPC 2.0 stdio MCP server for REAtlas."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from . import __version__
from .client import REAtlasClient
from .mcp_tools import TOOL_DEFINITIONS, InvalidParamsError, call_tool, text_result

SUPPORTED_PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
DEFAULT_PROTOCOL_VERSION = "2025-03-26"


def _result(req_id: Any, payload: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": payload}


def _error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


class REAtlasMcpServer:
    """Minimal JSON-RPC 2.0 stdio MCP server backed by REAtlasClient."""

    def __init__(self, client: REAtlasClient) -> None:
        self.client = client

    def handle_message(self, raw_line: str) -> dict[str, Any] | None:
        text = raw_line.strip()
        if not text:
            return None
        try:
            msg = json.loads(text)
        except json.JSONDecodeError:
            return _error(None, -32700, "Parse error: invalid JSON")
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
            rid = msg.get("id") if isinstance(msg, dict) else None
            return _error(rid, -32600, "Invalid Request")
        req_id = msg.get("id")
        method = msg.get("method")
        if not isinstance(method, str):
            return _error(req_id, -32600, "Invalid Request: missing method")
        if method.startswith("notifications/"):
            return None
        if method == "initialize":
            params = msg.get("params") or {}
            req_ver = params.get("protocolVersion") if isinstance(params, dict) else None
            ver = req_ver if req_ver in SUPPORTED_PROTOCOL_VERSIONS else DEFAULT_PROTOCOL_VERSION
            return _result(
                req_id,
                {
                    "protocolVersion": ver,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "reatlas", "version": __version__},
                },
            )
        if method == "ping":
            return _result(req_id, {})
        if method == "tools/list":
            return _result(req_id, {"tools": TOOL_DEFINITIONS})
        if method == "tools/call":
            params = msg.get("params")
            if not isinstance(params, dict) or not isinstance(params.get("name"), str):
                return _error(req_id, -32602, "params.name must be a non-empty string")
            args = params.get("arguments", {})
            if not isinstance(args, dict):
                return _error(req_id, -32602, "params.arguments must be an object")
            try:
                return _result(req_id, call_tool(self.client, params["name"], args))
            except InvalidParamsError as exc:
                return _error(req_id, -32602, str(exc))
            except Exception as exc:
                return _result(req_id, text_result({"error": str(exc)}, is_error=True))
        return _error(req_id, -32601, f"Method not found: {method}")

    def serve(self, stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
        for line in stdin:
            resp = self.handle_message(line)
            if resp is not None:
                stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                stdout.flush()
        return 0
