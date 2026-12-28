"""Offline SQLite FTS5 snapshot loader for REAtlas JSON.gz bundles."""

from __future__ import annotations

import gzip
import json
import sqlite3
from pathlib import Path

_CREATE_TOOLS = """CREATE TABLE tools (
    id TEXT PRIMARY KEY,
    full_name TEXT,
    category TEXT,
    tier TEXT,
    status TEXT,
    mcp_support TEXT,
    license TEXT,
    stars INTEGER,
    pushed_at TEXT,
    url TEXT,
    payload_json TEXT
)"""

_CREATE_FTS = """CREATE VIRTUAL TABLE tools_fts USING fts5(
    id, full_name, description, impact_en, impact_pt, tags, targets, stages
)"""


def load_snapshot_sqlite(snapshot_gz: Path, dest_sqlite: Path) -> int:
    """Build a local FTS5 SQLite index from a REAtlas JSON.gz snapshot."""
    with gzip.open(snapshot_gz, "rt", encoding="utf-8") as fh:
        tools = json.load(fh).get("tools", [])

    dest_sqlite.parent.mkdir(parents=True, exist_ok=True)
    if dest_sqlite.exists():
        dest_sqlite.unlink()

    conn = sqlite3.connect(dest_sqlite)
    try:
        conn.execute(_CREATE_TOOLS)
        conn.execute(_CREATE_FTS)
        for tool in tools:
            impact = tool.get("inference_impact", {})
            conn.execute(
                "INSERT INTO tools VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (
                    tool["id"],
                    tool["full_name"],
                    tool["category"],
                    tool["tier"],
                    tool["status"],
                    tool["mcp_support"],
                    tool["license"],
                    int(tool["stars"]),
                    tool["pushed_at"],
                    tool["url"],
                    json.dumps(tool),
                ),
            )
            conn.execute(
                "INSERT INTO tools_fts VALUES (?,?,?,?,?,?,?,?)",
                (
                    tool["id"],
                    tool["full_name"],
                    tool.get("description", ""),
                    impact.get("en", ""),
                    impact.get("pt_BR", ""),
                    " ".join(tool.get("tags", [])),
                    " ".join(tool.get("targets", [])),
                    " ".join(tool.get("stages", [])),
                ),
            )
        conn.commit()
    finally:
        conn.close()
    return len(tools)
