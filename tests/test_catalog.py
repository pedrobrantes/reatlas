"""Tests for catalog schemas, cross-references, bilingual pairs, and emoji-free Markdown."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from validate_catalog import validate_all  # noqa: E402


def test_catalog_is_valid() -> None:
    stats, errors = validate_all(ROOT)
    assert errors == [], f"Catalog validation failed: {errors}"
    assert stats["tools"] >= 180
    assert stats["targets"] >= 10
    assert stats["playbooks"] >= 6
    assert stats["rules"] >= 10


def test_markdown_docs_have_no_emojis() -> None:
    md_files = [
        p
        for p in ROOT.rglob("*.md")
        if ".git" not in p.parts and ".venv" not in p.parts and "dist" not in p.parts
    ]
    bad = [
        str(p.relative_to(ROOT))
        for p in md_files
        if any(ord(ch) > 0x1F000 for ch in p.read_text(encoding="utf-8"))
    ]
    assert bad == [], f"Emojis found in Markdown files: {bad}"


def test_bilingual_doc_pairs_exist() -> None:
    required_en = [
        "README.md",
        "AGENTS.md",
        "PROGRESS.md",
        "CONTRIBUTING.md",
        "CREDITS.md",
        "docs/architecture.md",
        "docs/api-reference.md",
        "docs/launch-brief.md",
        "docs/generated/catalog.md",
        "docs/tutorials/01-quickstart-agent-api.md",
        "docs/tutorials/02-native-binary-inference.md",
        "docs/tutorials/03-electron-js-and-web.md",
        "docs/tutorials/04-android-flutter-unity.md",
        "docs/tutorials/05-protocols-tls-firmware.md",
        "docs/tutorials/06-safe-verified-agent-loop.md",
    ]
    for rel in required_en:
        en = ROOT / rel
        pt = ROOT / rel.replace(".md", ".pt-BR.md")
        assert en.exists(), f"Missing EN doc: {rel}"
        assert pt.exists(), f"Missing PT-BR sibling: {pt.relative_to(ROOT)}"
