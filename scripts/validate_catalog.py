#!/usr/bin/env python3
"""Validate REAtlas YAML catalogs against Draft 2020-12 JSON Schemas and cross-refs."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
from catalog_loader import REPO_ROOT, load_catalog, load_yaml
from validate_refs import check_cross_refs

__all__ = ["REPO_ROOT", "load_catalog", "load_yaml", "validate_all"]


def _validate_schema(
    data: dict[str, Any], schema_path: Path, label: str, errors: list[str]
) -> None:
    validator = jsonschema.Draft202012Validator(json.loads(schema_path.read_text(encoding="utf-8")))
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
        loc = ".".join(str(p) for p in err.absolute_path) or "<root>"
        errors.append(f"{label}: schema error at {loc}: {err.message}")


def _validate_tool_files(
    root: Path, ref_date: dt.date, errors: list[str]
) -> tuple[list[dict[str, Any]], set[str]]:
    tool_ids: dict[str, str] = {}
    full_names: dict[str, str] = {}
    all_tools: list[dict[str, Any]] = []
    for path in sorted((root / "catalog" / "tools").glob("*.yaml")):
        rel = str(path.relative_to(root))
        data = load_yaml(path)
        _validate_schema(data, root / "schemas" / "tool.schema.json", rel, errors)
        file_cat = data.get("category")
        for tool in data.get("tools", []):
            tid = tool.get("id", "")
            fn = str(tool.get("full_name", "")).lower()
            if tool.get("category") != file_cat:
                errors.append(f"{rel}: tool '{tid}' category mismatch")
            if tid in tool_ids:
                errors.append(f"{rel}: duplicate tool id '{tid}'")
            tool_ids[tid] = rel
            if fn in full_names:
                errors.append(f"{rel}: duplicate full_name '{fn}'")
            full_names[fn] = rel
            lv = tool.get("last_verified")
            if isinstance(lv, str) and dt.date.fromisoformat(lv) > ref_date:
                errors.append(f"{rel}: tool '{tid}' has future last_verified {lv}")
            all_tools.append(tool)
    return all_tools, set(tool_ids.keys())


def validate_all(
    root: Path = REPO_ROOT, today: dt.date | None = None
) -> tuple[dict[str, int], list[str]]:
    ref_date = today or dt.datetime.now(dt.UTC).date()
    errors: list[str] = []
    if not list((root / "catalog" / "tools").glob("*.yaml")):
        return {}, ["No tool catalog YAML files found in catalog/tools/"]

    all_tools, known_tools = _validate_tool_files(root, ref_date, errors)
    targets_data = load_yaml(root / "catalog" / "targets.yaml")
    playbooks_data = load_yaml(root / "catalog" / "playbooks.yaml")
    tree_data = load_yaml(root / "catalog" / "decision-tree.yaml")
    _validate_schema(
        targets_data, root / "schemas" / "target.schema.json", "catalog/targets.yaml", errors
    )
    _validate_schema(
        playbooks_data, root / "schemas" / "playbook.schema.json", "catalog/playbooks.yaml", errors
    )
    _validate_schema(
        tree_data,
        root / "schemas" / "decision-tree.schema.json",
        "catalog/decision-tree.yaml",
        errors,
    )

    targets = targets_data.get("targets", [])
    playbooks = playbooks_data.get("playbooks", [])
    errors.extend(check_cross_refs(root, all_tools, known_tools, targets, playbooks, tree_data))
    stats = {
        "tools": len(all_tools),
        "targets": len(targets),
        "playbooks": len(playbooks),
        "rules": len(tree_data.get("rules", [])),
    }
    return stats, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate REAtlas catalog schemas and refs.")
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
