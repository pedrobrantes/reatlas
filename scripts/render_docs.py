#!/usr/bin/env python3
"""Render bilingual Markdown catalogs, CREDITS files, and docs/generated/stats.json."""

from __future__ import annotations

import argparse
import datetime as dt
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from validate_catalog import REPO_ROOT, load_catalog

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
    tools: list[dict[str, Any]], targets: list[dict[str, Any]], playbooks: list[dict[str, Any]]
) -> dict[str, Any]:
    by_tier = Counter(t["tier"] for t in tools)
    by_cat = Counter(t["category"] for t in tools)
    by_mcp = Counter(t["mcp_support"] for t in tools)
    by_status = Counter(t["status"] for t in tools)
    by_license = Counter(t["license"] for t in tools)
    last_verified = max(
        (t["last_verified"] for t in tools), default=dt.datetime.now(dt.UTC).date().isoformat()
    )
    return {
        "schema_version": "1.0",
        "generated_at": last_verified,
        "total_tools": len(tools),
        "total_targets": len(targets),
        "total_playbooks": len(playbooks),
        "mcp_enabled_tools": sum(v for k, v in by_mcp.items() if k != "none"),
        "by_tier": dict(sorted(by_tier.items())),
        "by_category": dict(sorted(by_cat.items())),
        "by_mcp_support": dict(sorted(by_mcp.items())),
        "by_status": dict(sorted(by_status.items())),
        "top_licenses": dict(by_license.most_common(12)),
    }


def render_catalog(tools: list[dict[str, Any]], stats: dict[str, Any], lang: str) -> str:
    en = lang == "en"
    tier_order = {"core": 0, "extra": 1, "heavy": 2, "archived": 3}
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in tools:
        by_cat[t["category"]].append(t)

    lines = [
        "> Language: **English** | [Portugues (BR)](./catalog.pt-BR.md)"
        if en
        else "> Idioma: [English](./catalog.md) | **Portugues (BR)**",
        "",
        "# REAtlas Generated Catalog" if en else "# Catalogo Gerado do REAtlas",
        "",
        (
            f"Auto-generated from `catalog/tools/*.yaml` (last verified `{stats['generated_at']}`). "
            f"Total indexed repositories: **{stats['total_tools']}** "
            f"(`core`: {stats['by_tier'].get('core', 0)}, `extra`: {stats['by_tier'].get('extra', 0)}, "
            f"`heavy`: {stats['by_tier'].get('heavy', 0)}, `archived`: {stats['by_tier'].get('archived', 0)}). "
            f"MCP-capable entries: **{stats['mcp_enabled_tools']}**."
        )
        if en
        else (
            f"Gerado automaticamente de `catalog/tools/*.yaml` (ultima verificacao `{stats['generated_at']}`). "
            f"Total de repositorios indexados: **{stats['total_tools']}** "
            f"(`core`: {stats['by_tier'].get('core', 0)}, `extra`: {stats['by_tier'].get('extra', 0)}, "
            f"`heavy`: {stats['by_tier'].get('heavy', 0)}, `archived`: {stats['by_tier'].get('archived', 0)}). "
            f"Entradas com suporte a MCP: **{stats['mcp_enabled_tools']}**."
        ),
        "",
        "> Do not hand-edit this file. Update `catalog/tools/*.yaml` and run `scripts/render_docs.py`."
        if en
        else "> Nao edite este arquivo manualmente. Atualize `catalog/tools/*.yaml` e execute `scripts/render_docs.py`.",
        "",
    ]

    for cat in CATEGORY_META:
        items = by_cat.get(cat, [])
        if not items:
            continue
        items.sort(key=lambda x: (tier_order.get(x["tier"], 9), -int(x["stars"]), x["id"]))
        title = CATEGORY_META[cat][0 if en else 1]
        lines += [f"## {title} ({len(items)})", ""]
        lines.append(
            "| Repository | Tier | MCP | Stars | License | Last Push | Inference Impact |"
            if en
            else "| Repositorio | Tier | MCP | Estrelas | Licenca | Ultimo Push | Impacto na Inferencia |"
        )
        lines.append("| :--- | :--- | :--- | ---: | :--- | :--- | :--- |")
        for t in items:
            note = t["inference_impact"]["en" if en else "pt_BR"].replace("|", "\\|")
            lines.append(
                f"| [{t['full_name']}]({t['url']}) | `{t['tier']}` | `{t['mcp_support']}` | {t['stars']:,} | {t['license']} | {t['pushed_at'] or '-'} | {note} |"
            )
        lines.append("")
    return "\n".join(lines)


def render_credits(tools: list[dict[str, Any]], stats: dict[str, Any], lang: str) -> str:
    en = lang == "en"
    lines = [
        "> Language: **English** | [Portugues (BR)](./CREDITS.pt-BR.md)"
        if en
        else "> Idioma: [English](./CREDITS.md) | **Portugues (BR)**",
        "",
        "# Upstream Credits & Attributions" if en else "# Creditos e Atribuicoes Upstream",
        "",
        (
            "REAtlas is an independent synthesis and indexing project. It does **not** redistribute "
            "third-party source code. Every referenced project, paper, dataset, and skill remains "
            "the intellectual property of its respective author(s) and maintainer(s) under its own "
            "upstream license. REAtlas is not affiliated with or endorsed by `morluto/rea` or any "
            "other indexed repository."
        )
        if en
        else (
            "O REAtlas e um projeto independente de sintese e indexacao. Ele **nao** redistribui "
            "codigo-fonte de terceiros. Cada projeto, artigo, dataset e skill referenciado permanece "
            "sob propriedade de seus respectivos autores e mantenedores e regido por sua propria "
            "licenca upstream. O REAtlas nao e afiliado nem endossado por `morluto/rea` ou qualquer "
            "outro repositorio indexado."
        ),
        "",
        (
            f"Total attributed upstream repositories: **{stats['total_tools']}** (verified `{stats['generated_at']}`)."
        )
        if en
        else (
            f"Total de repositorios upstream atribuidos: **{stats['total_tools']}** (verificado em `{stats['generated_at']}`)."
        ),
        "",
        "| Owner / Org | Repository | Upstream License | Category | Status |"
        if en
        else "| Autor / Org | Repositorio | Licenca Upstream | Categoria | Status |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for t in sorted(tools, key=lambda x: x["full_name"].lower()):
        lines.append(
            f"| {t['owner']} | [{t['full_name']}]({t['url']}) | `{t['license']}` | `{t['category']}` | `{t['status']}` |"
        )
    lines.append("")
    return "\n".join(lines)


def render_all(root: Path = REPO_ROOT) -> dict[str, Any]:
    tools, targets, playbooks, _ = load_catalog(root)
    clean_tools = [{k: v for k, v in t.items() if not k.startswith("_")} for t in tools]
    stats = compute_stats(clean_tools, targets, playbooks)

    gen_dir = root / "docs" / "generated"
    gen_dir.mkdir(parents=True, exist_ok=True)
    (gen_dir / "stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    (gen_dir / "catalog.md").write_text(render_catalog(clean_tools, stats, "en"), encoding="utf-8")
    (gen_dir / "catalog.pt-BR.md").write_text(
        render_catalog(clean_tools, stats, "pt"), encoding="utf-8"
    )
    (root / "CREDITS.md").write_text(render_credits(clean_tools, stats, "en"), encoding="utf-8")
    (root / "CREDITS.pt-BR.md").write_text(
        render_credits(clean_tools, stats, "pt"), encoding="utf-8"
    )
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render REAtlas generated Markdown docs and stats."
    )
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    args = parser.parse_args(argv)
    stats = render_all(args.root)
    print(f"Rendered docs for {stats['total_tools']} tools (last_verified={stats['generated_at']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
