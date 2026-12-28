"""Cross-reference integrity checks across REAtlas catalog entities."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def check_cross_refs(
    root: Path,
    all_tools: list[dict[str, Any]],
    known_tools: set[str],
    targets: list[dict[str, Any]],
    playbooks: list[dict[str, Any]],
    tree_data: dict[str, Any],
) -> list[str]:
    """Return semantic cross-reference error strings."""
    errors: list[str] = []
    target_ids = {t["id"] for t in targets if isinstance(t, dict) and "id" in t}
    playbook_ids = {p["id"] for p in playbooks if isinstance(p, dict) and "id" in p}

    for tool in all_tools:
        for rep in tool.get("replaced_by", []) or []:
            if rep == tool["id"]:
                errors.append(f"tool '{tool['id']}': self-reference in replaced_by")
            elif rep not in known_tools:
                errors.append(f"tool '{tool['id']}': dangling replaced_by '{rep}'")

    for target in targets:
        tid = target.get("id", "<unknown>")
        for field in ("first_pass", "inference_boost", "runtime_verify"):
            for ref in target.get(field, []):
                if ref not in known_tools:
                    errors.append(f"target '{tid}': dangling {field} tool ref '{ref}'")
        for pid in target.get("playbook_ids", []):
            if pid not in playbook_ids:
                errors.append(f"target '{tid}': dangling playbook_id '{pid}'")

    for pb in playbooks:
        pid = pb.get("id", "<unknown>")
        for tgt in pb.get("targets", []):
            if tgt != "all" and tgt not in target_ids:
                errors.append(f"playbook '{pid}': unknown target '{tgt}'")
        for step in pb.get("steps", []):
            for ref in step.get("tool_ids", []):
                if ref not in known_tools:
                    errors.append(f"playbook '{pid}' step {step.get('order')}: dangling '{ref}'")
        tpath = pb.get("tutorial_path", "")
        if tpath and not (root / tpath).exists():
            errors.append(f"playbook '{pid}': missing tutorial_path '{tpath}'")

    if tree_data.get("default_target") not in target_ids:
        errors.append(f"decision-tree: unknown default_target '{tree_data.get('default_target')}'")
    for rule in tree_data.get("rules", []):
        rid = rule.get("id", "<unknown>")
        if rule.get("target_id") not in target_ids:
            errors.append(f"decision-tree rule '{rid}': unknown target '{rule.get('target_id')}'")
        for ref in rule.get("recommended_tool_ids", []):
            if ref not in known_tools:
                errors.append(f"decision-tree rule '{rid}': dangling tool ref '{ref}'")
    return errors
