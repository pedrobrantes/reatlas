"""Tests for offline snapshot JSON.gz + SQLite FTS5 generation."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_snapshot import build_snapshot  # noqa: E402


def test_build_snapshot_creates_fts5_db(tmp_path: Path) -> None:
    dest = build_snapshot(ROOT, tmp_path)
    gz = dest / "reatlas-snapshot.json.gz"
    db = dest / "reatlas.sqlite"
    sums = dest / "SHA256SUMS.txt"
    assert gz.exists() and gz.stat().st_size > 1000
    assert db.exists() and db.stat().st_size > 1000
    assert "reatlas-snapshot.json.gz" in sums.read_text(encoding="utf-8")
    assert "reatlas.sqlite" in sums.read_text(encoding="utf-8")

    conn = sqlite3.connect(db)
    try:
        count = conn.execute("SELECT COUNT(*) FROM tools").fetchone()[0]
        hits = conn.execute(
            "SELECT id FROM tools_fts WHERE tools_fts MATCH 'ghidra' LIMIT 5"
        ).fetchall()
        assert count >= 180
        assert len(hits) >= 1
    finally:
        conn.close()
