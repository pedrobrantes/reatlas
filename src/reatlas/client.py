"""Zero-dependency HTTP + local-cache + deterministic routing client for REAtlas API v1."""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import sqlite3
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from . import DEFAULT_API_BASE


def _default_cache_dir() -> Path:
    xdg = os.environ.get("XDG_CACHE_HOME")
    base = Path(xdg) if xdg else Path.home() / ".cache"
    return base / "reatlas"


def _bundled_dist_api() -> Path | None:
    candidate = Path(__file__).resolve().parent.parent.parent / "dist" / "api" / "v1"
    if (candidate / "tools.json").exists():
        return candidate
    cwd_candidate = Path.cwd() / "dist" / "api" / "v1"
    if (cwd_candidate / "tools.json").exists():
        return cwd_candidate
    return None


class REAtlasClient:
    """Fetch REAtlas API v1 payloads from GitHub Pages (with ETag cache) or a local API dir."""

    def __init__(
        self,
        *,
        api_base: str = DEFAULT_API_BASE,
        local_api_dir: Path | None = None,
        cache_dir: Path | None = None,
        offline: bool = False,
        timeout: float = 15.0,
    ) -> None:
        self.api_base = api_base.rstrip("/")
        self.local_api_dir = local_api_dir
        self.cache_dir = cache_dir or _default_cache_dir()
        self.offline = offline
        self.timeout = timeout

    def _cache_paths(self, rel_path: str) -> tuple[Path, Path]:
        digest = hashlib.sha256(f"{self.api_base}/{rel_path}".encode()).hexdigest()[:24]
        return (
            self.cache_dir / f"{digest}.json",
            self.cache_dir / f"{digest}.meta.json",
        )

    def fetch(self, rel_path: str) -> dict[str, Any]:
        """Return JSON payload for a path relative to /api/v1/ (e.g. 'tools.json')."""
        clean = rel_path.lstrip("/")
        if clean.startswith("/") or ".." in clean.split("/"):
            raise ValueError(f"Invalid API path: {rel_path!r}")

        if self.local_api_dir is not None:
            return json.loads((self.local_api_dir / clean).read_text(encoding="utf-8"))

        bundled = _bundled_dist_api()
        data_path, meta_path = self._cache_paths(clean)

        if self.offline:
            if data_path.exists():
                return json.loads(data_path.read_text(encoding="utf-8"))
            if bundled is not None and (bundled / clean).exists():
                return json.loads((bundled / clean).read_text(encoding="utf-8"))
            raise RuntimeError(f"Offline mode and '{clean}' is not cached or bundled.")

        url = f"{self.api_base}/{clean}"
        if not url.startswith("https://"):
            raise ValueError(f"Refusing non-HTTPS remote API base: {self.api_base!r}")

        headers = {"User-Agent": "reatlas-client/0.1 (+https://github.com/pedrobrantes/reatlas)"}
        if meta_path.exists() and data_path.exists():
            try:
                etag = json.loads(meta_path.read_text(encoding="utf-8")).get("etag")
                if isinstance(etag, str) and etag:
                    headers["If-None-Match"] = etag
            except (OSError, json.JSONDecodeError):
                pass

        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                payload = json.loads(raw)
                self.cache_dir.mkdir(parents=True, exist_ok=True)
                data_path.write_text(raw, encoding="utf-8")
                etag_val = resp.headers.get("ETag")
                if etag_val:
                    meta_path.write_text(
                        json.dumps({"etag": etag_val, "url": url}), encoding="utf-8"
                    )
                return payload
        except urllib.error.HTTPError as exc:
            if exc.code == 304 and data_path.exists():
                return json.loads(data_path.read_text(encoding="utf-8"))
            if data_path.exists():
                return json.loads(data_path.read_text(encoding="utf-8"))
            if bundled is not None and (bundled / clean).exists():
                return json.loads((bundled / clean).read_text(encoding="utf-8"))
            raise
        except OSError:
            if data_path.exists():
                return json.loads(data_path.read_text(encoding="utf-8"))
            if bundled is not None and (bundled / clean).exists():
                return json.loads((bundled / clean).read_text(encoding="utf-8"))
            raise

    def list_tools(
        self,
        *,
        query: str = "",
        category: str = "",
        target: str = "",
        stage: str = "",
        tier: str = "",
        mcp_only: bool = False,
        include_archived: bool = False,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        tools = self.fetch("tools.json").get("tools", [])
        q = query.strip().lower()
        terms = [t for t in q.split() if t]
        scored: list[tuple[int, int, dict[str, Any]]] = []
        for tool in tools:
            if not include_archived and tool.get("status") == "archived":
                continue
            if category and tool.get("category") != category:
                continue
            if tier and tool.get("tier") != tier:
                continue
            if (
                target
                and target not in tool.get("targets", [])
                and "all" not in tool.get("targets", [])
            ):
                continue
            if stage and stage not in tool.get("stages", []):
                continue
            if mcp_only and tool.get("mcp_support") == "none":
                continue
            if terms:
                haystack = " ".join(
                    [
                        tool.get("id", ""),
                        tool.get("full_name", ""),
                        tool.get("description", ""),
                        tool.get("inference_impact", {}).get("en", ""),
                        tool.get("inference_impact", {}).get("pt_BR", ""),
                        " ".join(tool.get("tags", [])),
                        " ".join(tool.get("stages", [])),
                        " ".join(tool.get("targets", [])),
                    ]
                ).lower()
                if not all(term in haystack for term in terms):
                    continue
                score = sum(3 if term in tool.get("full_name", "").lower() else 1 for term in terms)
            else:
                score = 0
            scored.append((score, int(tool.get("stars", 0)), tool))
        scored.sort(key=lambda item: (-item[0], -item[1], item[2].get("id", "")))
        return [item[2] for item in scored[: max(1, min(limit, 200))]]

    def get_tool(self, tool_id: str) -> dict[str, Any] | None:
        key = tool_id.strip().lower()
        tools = self.fetch("tools.json").get("tools", [])
        for tool in tools:
            if tool.get("id") == key or tool.get("full_name", "").lower() == key:
                return tool
        return None

    def route_target(self, hint: str) -> dict[str, Any]:
        """Deterministically route a filename, extension, magic hex, or description to a target."""
        tree = self.fetch("decision-tree.json")
        targets = {t["id"]: t for t in self.fetch("targets.json").get("targets", [])}
        tools_by_id = {t["id"]: t for t in self.fetch("tools.json").get("tools", [])}
        text = hint.strip().lower()
        tokens = set(text.replace("/", " ").replace("_", " ").replace("-", " ").split())

        best_rule: dict[str, Any] | None = None
        best_score = 0
        for rule in tree.get("rules", []):
            score = 0
            for ext in rule.get("match_extensions", []):
                el = ext.lower()
                if text.endswith(el) or f"{el} " in f"{text} ":
                    score += 5 + len(el)
            for magic in rule.get("match_magics", []):
                if magic.lower() in text.replace(" ", ""):
                    score += 6
            for kw in rule.get("match_keywords", []):
                k = kw.lower()
                if " " in k and k in text:
                    score += 3
                elif k in tokens or (len(k) >= 4 and k in text):
                    score += 2
            if score > best_score:
                best_score = score
                best_rule = rule

        if best_rule is None:
            target_id = tree.get("default_target", "native")
            matched_rule_id = "default"
            rationale = "No specific file extension, magic, or keyword matched; defaulting to native triage workflow."
            rec_ids = targets.get(target_id, {}).get("first_pass", [])
        else:
            target_id = best_rule["target_id"]
            matched_rule_id = best_rule["id"]
            rationale = best_rule["rationale"]
            rec_ids = best_rule.get("recommended_tool_ids", [])

        recommended = [tools_by_id[tid] for tid in rec_ids if tid in tools_by_id]
        return {
            "query": hint,
            "target_id": target_id,
            "matched_rule_id": matched_rule_id,
            "confidence": "high"
            if best_score >= 5
            else ("medium" if best_score >= 2 else "fallback"),
            "rationale": rationale,
            "target": targets.get(target_id),
            "recommended_tools": [
                {
                    "id": t["id"],
                    "full_name": t["full_name"],
                    "url": t["url"],
                    "license": t["license"],
                    "mcp_support": t["mcp_support"],
                    "stars": t["stars"],
                    "inference_impact": t["inference_impact"],
                    "caution": t["caution"],
                }
                for t in recommended
            ],
        }


def load_snapshot_sqlite(snapshot_gz: Path, dest_sqlite: Path) -> int:
    """Build a local FTS5 SQLite index from a downloaded REAtlas JSON.gz snapshot."""
    with gzip.open(snapshot_gz, "rt", encoding="utf-8") as fh:
        payload = json.load(fh)
    tools = payload.get("tools", [])
    dest_sqlite.parent.mkdir(parents=True, exist_ok=True)
    if dest_sqlite.exists():
        dest_sqlite.unlink()
    conn = sqlite3.connect(dest_sqlite)
    try:
        conn.execute(
            """CREATE TABLE tools (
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
        )
        conn.execute(
            """CREATE VIRTUAL TABLE tools_fts USING fts5(
                id, full_name, description, impact_en, impact_pt, tags, targets, stages
            )"""
        )
        for t in tools:
            conn.execute(
                "INSERT INTO tools VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (
                    t["id"],
                    t["full_name"],
                    t["category"],
                    t["tier"],
                    t["status"],
                    t["mcp_support"],
                    t["license"],
                    int(t["stars"]),
                    t["pushed_at"],
                    t["url"],
                    json.dumps(t),
                ),
            )
            conn.execute(
                "INSERT INTO tools_fts VALUES (?,?,?,?,?,?,?,?)",
                (
                    t["id"],
                    t["full_name"],
                    t.get("description", ""),
                    t.get("inference_impact", {}).get("en", ""),
                    t.get("inference_impact", {}).get("pt_BR", ""),
                    " ".join(t.get("tags", [])),
                    " ".join(t.get("targets", [])),
                    " ".join(t.get("stages", [])),
                ),
            )
        conn.commit()
    finally:
        conn.close()
    return len(tools)
