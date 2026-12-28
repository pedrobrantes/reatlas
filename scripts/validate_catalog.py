#!/usr/bin/env python3
"""Validate all REAtlas YAML catalogs against Draft 2020-12 JSON Schemas and cross-reference rules."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_yaml(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected YAML mapping, got {type(data).__name__}")
    return data


def load_catalog(
    root: Path = REPO_ROOT,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    tools: list[dict[str, Any]] = []
    for path in sorted((root / "catalog" / "tools").glob("*.yaml")):
        data = load_yaml(path)
        for t in data.get("tools", []):
            tools.append({**t, "_source": str(path.relative_to(root))})
    targets = load_yaml(root / "catalog" / "targets.yaml").get("targets", [])
    playbooks = load_yaml(root / "catalog" / "playbooks.yaml").get("playbooks", [])
    tree = load_yaml(root / "catalog" / "decision-tree.yaml")
    return tools, targets, playbooks, tree


def _validate_schema(
    data: dict[str, Any], schema_path: Path, label: str, errors: list[str]
) -> None:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
        loc = ".".join(str(p) for p in err.absolute_path) or "<root>"
        errors.append(f"{label}: schema error at {loc}: {err.message}")


def validate_all(
    root: Path = REPO_ROOT, today: dt.date | None = None
) -> tuple[dict[str, int], list[str]]:
    ref_date = today or dt.datetime.now(dt.UTC).date()
    errors: list[str] = []
    schemas_dir = root / "schemas"

    tool_ids: dict[str, str] = {}
    full_names: dict[str, str] = {}
    all_tools: list[dict[str, Any]] = []

    tool_files = sorted((root / "catalog" / "tools").glob("*.yaml"))
    if not tool_files:
        return {}, ["No tool catalog YAML files found in catalog/tools/"]

    for path in tool_files:
        rel = str(path.relative_to(root))
        try:
            data = load_yaml(path)
        except Exception as exc:
            errors.append(f"{rel}: failed to load YAML: {exc}")
            continue
        _validate_schema(data, schemas_dir / "tool.schema.json", rel, errors)
        file_cat = data.get("category")
        for tool in data.get("tools", []):
            if not isinstance(tool, dict):
                continue
            tid = tool.get("id", "")
            fn = str(tool.get("full_name", "")).lower()
            if tool.get("category") != file_cat:
                errors.append(
                    f"{rel}: tool '{tid}' category '{tool.get('category')}' != file category '{file_cat}'"
                )
            if tid in tool_ids:
                errors.append(f"{rel}: duplicate tool id '{tid}' (already in {tool_ids[tid]})")
            else:
                tool_ids[tid] = rel
            if fn in full_names:
                errors.append(f"{rel}: duplicate full_name '{fn}' (already in {full_names[fn]})")
            else:
                full_names[fn] = rel
            lv = tool.get("last_verified")
            if isinstance(lv, str):
                try:
                    if dt.date.fromisoformat(lv) > ref_date:
                        errors.append(f"{rel}: tool '{tid}' has future last_verified date {lv}")
                except ValueError:
                    errors.append(f"{rel}: tool '{tid}' has invalid date {lv!r}")
            all_tools.append(tool)

    targets_data = load_yaml(root / "catalog" / "targets.yaml")
    _validate_schema(
        targets_data, schemas_dir / "target.schema.json", "catalog/targets.yaml", errors
    )
    targets = targets_data.get("targets", [])
    target_ids = {t["id"] for t in targets if isinstance(t, dict) and "id" in t}
    if len(target_ids) != len(targets):
        errors.append("catalog/targets.yaml: duplicate target ids detected")

    playbooks_data = load_yaml(root / "catalog" / "playbooks.yaml")
    _validate_schema(
        playbooks_data, schemas_dir / "playbook.schema.json", "catalog/playbooks.yaml", errors
    )
    playbooks = playbooks_data.get("playbooks", [])
    playbook_ids = {p["id"] for p in playbooks if isinstance(p, dict) and "id" in p}
    if len(playbook_ids) != len(playbooks):
        errors.append("catalog/playbooks.yaml: duplicate playbook ids detected")

    tree_data = load_yaml(root / "catalog" / "decision-tree.yaml")
    _validate_schema(
        tree_data, schemas_dir / "decision-tree.schema.json", "catalog/decision-tree.yaml", errors
    )

    # Cross-reference checks
    known_tools = set(tool_ids.keys())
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
        for t in pb.get("targets", []):
            if t != "all" and t not in target_ids:
                errors.append(f"playbook '{pid}': unknown target '{t}'")
        for step in pb.get("steps", []):
            for ref in step.get("tool_ids", []):
                if ref not in known_tools:
                    errors.append(
                        f"playbook '{pid}' step {step.get('order')}: dangling tool ref '{ref}'"
                    )
        tpath = pb.get("tutorial_path", "")
        if tpath and not (root / tpath).exists():
            errors.append(f"playbook '{pid}': missing tutorial_path '{tpath}'")

    if tree_data.get("default_target") not in target_ids:
        errors.append(f"decision-tree: unknown default_target '{tree_data.get('default_target')}'")
    for rule in tree_data.get("rules", []):
        rid = rule.get("id", "<unknown>")
        if rule.get("target_id") not in target_ids:
            errors.append(
                f"decision-tree rule '{rid}': unknown target_id '{rule.get('target_id')}'"
            )
        for ref in rule.get("recommended_tool_ids", []):
            if ref not in known_tools:
                errors.append(f"decision-tree rule '{rid}': dangling tool ref '{ref}'")

    stats = {
        "tools": len(all_tools),
        "targets": len(targets),
        "playbooks": len(playbooks),
        "rules": len(tree_data.get("rules", [])),
    }
    return stats, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate REAtlas catalog schemas and cross-references."
    )
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)

    stats, errors = validate_all(args.root)
    if args.as_json:
        print(json.dumps({"valid": not errors, "stats": stats, "errors": errors}, indent=2))
    elif errors:
        print(f"INVALID: {len(errors)} error(s)", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
    else:
        print(f"OK: validated {stats}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
