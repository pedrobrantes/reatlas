"""Tests for static GitHub Pages API v1 build outputs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_api import build_site_and_api  # noqa: E402


def test_build_api_outputs_complete_surface(tmp_path: Path) -> None:
    stats = build_site_and_api(ROOT, tmp_path)
    api = tmp_path / "api" / "v1"
    for name in (
        "index.json",
        "health.json",
        "stats.json",
        "tools.json",
        "categories.json",
        "targets.json",
        "playbooks.json",
        "decision-tree.json",
        "search-index.json",
        "credits.json",
    ):
        assert (api / name).exists(), f"Missing API shard: {name}"

    assert (tmp_path / "openapi.json").exists()
    assert (tmp_path / "llms.txt").exists()
    assert (tmp_path / "llms-full.txt").exists()
    assert (tmp_path / "SKILL.md").exists()
    assert (tmp_path / "index.html").exists()
    assert (tmp_path / ".nojekyll").exists()
    assert (tmp_path / "assets" / "social-preview.png").exists()

    openapi = json.loads((tmp_path / "openapi.json").read_text(encoding="utf-8"))
    assert openapi["openapi"] == "3.1.0"
    assert "/tools.json" in openapi["paths"]

    tools_payload = json.loads((api / "tools.json").read_text(encoding="utf-8"))
    assert tools_payload["count"] == stats["total_tools"]

    native_target = json.loads((api / "targets" / "native.json").read_text(encoding="utf-8"))
    assert len(native_target["resolved"]["first_pass"]) >= 1
    assert len(native_target["resolved"]["runtime_verify"]) >= 1
