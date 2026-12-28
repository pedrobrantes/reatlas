"""Category labels and aggregate statistics for REAtlas catalogs."""

from __future__ import annotations

import datetime as dt
from collections import Counter
from typing import Any

CATEGORY_META: dict[str, tuple[str, str]] = {
    "awesome-lists": (
        "Awesome Lists, Case Studies & Indexes",
        "Listas Curadas, Estudos de Caso e Indices",
    ),
    "agent-frameworks": (
        "Agent Frameworks & Workbenches",
        "Frameworks Agenticos e Bancadas Completas",
    ),
    "disasm-mcp": (
        "Disassembler & Decompiler MCP Servers",
        "Servidores MCP para Disassemblers e Descompiladores",
    ),
    "runtime-mobile-mcp": (
        "Mobile, Debugger, Symbolic & Network MCPs",
        "Servidores MCP Mobile, Debuggers, Simbolica e Rede",
    ),
    "llm-decompilation": (
        "LLM Decompilation, Types & Similarity",
        "Descompilacao LLM, Recuperacao de Tipos e Similaridade",
    ),
    "skills": ("Agent Skill Packs", "Pacotes de Skills para Agentes"),
    "analysis-diffing": (
        "Binary Analysis, Diffing & Lifting",
        "Analise Binaria, Diffing, Esquemas e Lifting",
    ),
    "web-js-wasm": (
        "JavaScript, Electron, Frontend & WASM",
        "JavaScript, Electron, Frontend e WebAssembly",
    ),
    "ecosystems-dynamic": (
        "Target Ecosystems, Firmware & Dynamic Tools",
        "Ecossistemas Alvo, Firmware e Analise Dinamica",
    ),
}


def compute_stats(
    tools: list[dict[str, Any]],
    targets: list[dict[str, Any]],
    playbooks: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute aggregate REAtlas counts across tiers, categories, MCP, and licenses."""
    by_mcp = Counter(t["mcp_support"] for t in tools)
    last_verified = max(
        (t["last_verified"] for t in tools),
        default=dt.datetime.now(dt.UTC).date().isoformat(),
    )
    return {
        "schema_version": "1.0",
        "generated_at": last_verified,
        "total_tools": len(tools),
        "total_targets": len(targets),
        "total_playbooks": len(playbooks),
        "mcp_enabled_tools": sum(v for k, v in by_mcp.items() if k != "none"),
        "by_tier": dict(sorted(Counter(t["tier"] for t in tools).items())),
        "by_category": dict(sorted(Counter(t["category"] for t in tools).items())),
        "by_mcp_support": dict(sorted(by_mcp.items())),
        "by_status": dict(sorted(Counter(t["status"] for t in tools).items())),
        "top_licenses": dict(Counter(t["license"] for t in tools).most_common(12)),
    }
