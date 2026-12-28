"""Zero-dependency HTTP + ETag-cache client for REAtlas API v1."""

from __future__ import annotations

import hashlib
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from . import DEFAULT_API_BASE
from .router import build_route_response
from .search import filter_tools
from .snapshot import load_snapshot_sqlite

__all__ = ["REAtlasClient", "load_snapshot_sqlite"]


def _default_cache_dir() -> Path:
    xdg = os.environ.get("XDG_CACHE_HOME")
    return (Path(xdg) if xdg else Path.home() / ".cache") / "reatlas"


def _bundled_dist_api() -> Path | None:
    for base in (Path(__file__).resolve().parents[2], Path.cwd()):
        cand = base / "dist" / "api" / "v1"
        if (cand / "tools.json").exists():
            return cand
    return None


class REAtlasClient:
    """Fetch REAtlas API v1 payloads with conditional ETag caching and offline fallback."""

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

    def _fallback(self, clean: str, data_path: Path) -> dict[str, Any] | None:
        if data_path.exists():
            return json.loads(data_path.read_text(encoding="utf-8"))
        bundled = _bundled_dist_api()
        if bundled is not None and (bundled / clean).exists():
            return json.loads((bundled / clean).read_text(encoding="utf-8"))
        return None

    def fetch(self, rel_path: str) -> dict[str, Any]:
        """Return JSON payload for a path relative to /api/v1/."""
        clean = rel_path.lstrip("/")
        if ".." in clean.split("/"):
            raise ValueError(f"Invalid API path: {rel_path!r}")
        if self.local_api_dir is not None:
            return json.loads((self.local_api_dir / clean).read_text(encoding="utf-8"))

        digest = hashlib.sha256(f"{self.api_base}/{clean}".encode()).hexdigest()[:24]
        data_path = self.cache_dir / f"{digest}.json"
        meta_path = self.cache_dir / f"{digest}.meta.json"
        if self.offline:
            cached = self._fallback(clean, data_path)
            if cached is not None:
                return cached
            raise RuntimeError(f"Offline mode and '{clean}' is not cached or bundled.")

        url = f"{self.api_base}/{clean}"
        if not url.startswith("https://"):
            raise ValueError(f"Refusing non-HTTPS remote API base: {self.api_base!r}")
        headers = {"User-Agent": "reatlas-client/0.1 (+https://github.com/pedrobrantes/reatlas)"}
        if meta_path.exists() and data_path.exists():
            etag = json.loads(meta_path.read_text(encoding="utf-8")).get("etag")
            if isinstance(etag, str) and etag:
                headers["If-None-Match"] = etag

        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers=headers), timeout=self.timeout
            ) as resp:
                raw = resp.read().decode("utf-8")
                self.cache_dir.mkdir(parents=True, exist_ok=True)
                data_path.write_text(raw, encoding="utf-8")
                if resp.headers.get("ETag"):
                    meta_path.write_text(
                        json.dumps({"etag": resp.headers["ETag"]}), encoding="utf-8"
                    )
                return json.loads(raw)
        except (urllib.error.HTTPError, OSError):
            cached = self._fallback(clean, data_path)
            if cached is not None:
                return cached
            raise

    def list_tools(self, **kwargs: Any) -> list[dict[str, Any]]:
        return filter_tools(self.fetch("tools.json").get("tools", []), **kwargs)

    def get_tool(self, tool_id: str) -> dict[str, Any] | None:
        key = tool_id.strip().lower()
        return next(
            (
                t
                for t in self.fetch("tools.json").get("tools", [])
                if t.get("id") == key or t.get("full_name", "").lower() == key
            ),
            None,
        )

    def route_target(self, hint: str) -> dict[str, Any]:
        targets = {t["id"]: t for t in self.fetch("targets.json").get("targets", [])}
        tools_by_id = {t["id"]: t for t in self.fetch("tools.json").get("tools", [])}
        return build_route_response(hint, self.fetch("decision-tree.json"), targets, tools_by_id)
