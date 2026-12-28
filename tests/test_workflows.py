"""Sanity tests for GitHub Actions workflows and repository governance files."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def test_workflows_parse_and_declare_permissions() -> None:
    wf_dir = ROOT / ".github" / "workflows"
    files = sorted(wf_dir.glob("*.yml"))
    assert len(files) >= 6
    for path in files:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert isinstance(data, dict), f"{path.name} must be a YAML mapping"
        assert "permissions" in data, (
            f"{path.name} must declare explicit least-privilege permissions"
        )
        assert "jobs" in data and data["jobs"], f"{path.name} must declare jobs"
