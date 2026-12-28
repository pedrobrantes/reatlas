"""Tests for zero-dependency REAtlasClient, CLI, and JSON-RPC 2.0 MCP server."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

from build_api import build_site_and_api  # noqa: E402

from reatlas.cli import main as cli_main  # noqa: E402
from reatlas.client import REAtlasClient  # noqa: E402
from reatlas.mcp_server import REAtlasMcpServer  # noqa: E402


def test_route_and_search_local_api(tmp_path: Path) -> None:
    build_site_and_api(ROOT, tmp_path)
    client = REAtlasClient(local_api_dir=tmp_path / "api" / "v1")

    asar_route = client.route_target("app.asar")
    assert asar_route["target_id"] == "electron-js"
    assert asar_route["confidence"] == "high"

    elf_route = client.route_target("7f454c46")
    assert elf_route["target_id"] == "native"

    flutter_route = client.route_target("libapp.so")
    assert flutter_route["target_id"] == "flutter-rn"

    mcp_tools = client.list_tools(query="ghidra", mcp_only=True, limit=10)
    assert len(mcp_tools) >= 3
    assert all(t["mcp_support"] != "none" for t in mcp_tools)


def test_mcp_server_protocol_roundtrip(tmp_path: Path) -> None:
    build_site_and_api(ROOT, tmp_path)
    server = REAtlasMcpServer(REAtlasClient(local_api_dir=tmp_path / "api" / "v1"))

    init_resp = server.handle_message(
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2025-03-26"},
            }
        )
    )
    assert init_resp is not None
    assert init_resp["result"]["serverInfo"]["name"] == "reatlas"

    list_resp = server.handle_message(
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    )
    assert list_resp is not None
    names = {t["name"] for t in list_resp["result"]["tools"]}
    assert "reatlas_route_target" in names
    assert "reatlas_search_tools" in names

    call_resp = server.handle_message(
        json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "reatlas_route_target", "arguments": {"hint": "sample.apk"}},
            }
        )
    )
    assert call_resp is not None
    payload = json.loads(call_resp["result"]["content"][0]["text"])
    assert payload["target_id"] == "android-apk"

    assert (
        server.handle_message(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        is None
    )


def test_cli_route_stdout(tmp_path: Path, capsys) -> None:
    build_site_and_api(ROOT, tmp_path)
    rc = cli_main(["--local-api", str(tmp_path / "api" / "v1"), "route", "capture.pcapng"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["target_id"] == "protocols-tls"
