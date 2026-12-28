"""Shared YAML loading helpers for REAtlas validation and build scripts."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML mapping file or raise ValueError."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected YAML mapping, got {type(data).__name__}")
    return data


def load_catalog(
    root: Path = REPO_ROOT,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Return (tools, targets, playbooks, decision_tree)."""
    tools: list[dict[str, Any]] = []
    for path in sorted((root / "catalog" / "tools").glob("*.yaml")):
        for item in load_yaml(path).get("tools", []):
            tools.append({**item, "_source": str(path.relative_to(root))})
    targets = load_yaml(root / "catalog" / "targets.yaml").get("targets", [])
    playbooks = load_yaml(root / "catalog" / "playbooks.yaml").get("playbooks", [])
    tree = load_yaml(root / "catalog" / "decision-tree.yaml")
    return tools, targets, playbooks, tree
