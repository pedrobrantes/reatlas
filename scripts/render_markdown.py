"""Markdown renderers for generated catalog tables and upstream credits."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from catalog_stats import CATEGORY_META

TIER_ORDER = {"core": 0, "extra": 1, "heavy": 2, "archived": 3}


def render_catalog(tools: list[dict[str, Any]], stats: dict[str, Any], lang: str) -> str:
    en = lang == "en"
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in tools:
        by_cat[t["category"]].append(t)

    tiers = stats["by_tier"]
    header = (
        f"> Language: **English** | [Portugues (BR)](./catalog.pt-BR.md)\n\n"
        f"# REAtlas Generated Catalog\n\n"
        f"Auto-generated (`{stats['generated_at']}`). Total: **{stats['total_tools']}** "
        f"(`core`: {tiers.get('core', 0)}, `extra`: {tiers.get('extra', 0)}, "
        f"`heavy`: {tiers.get('heavy', 0)}, `archived`: {tiers.get('archived', 0)}). "
        f"MCP-capable: **{stats['mcp_enabled_tools']}**.\n\n"
        f"> Do not hand-edit. Update `catalog/tools/*.yaml` and run `scripts/render_docs.py`.\n"
        if en
        else f"> Idioma: [English](./catalog.md) | **Portugues (BR)**\n\n"
        f"# Catalogo Gerado do REAtlas\n\n"
        f"Gerado automaticamente (`{stats['generated_at']}`). Total: **{stats['total_tools']}** "
        f"(`core`: {tiers.get('core', 0)}, `extra`: {tiers.get('extra', 0)}, "
        f"`heavy`: {tiers.get('heavy', 0)}, `archived`: {tiers.get('archived', 0)}). "
        f"Suporte MCP: **{stats['mcp_enabled_tools']}**.\n\n"
        f"> Nao edite manualmente. Atualize `catalog/tools/*.yaml` e execute `scripts/render_docs.py`.\n"
    )
    lines = [header]
    cols = (
        "| Repository | Tier | MCP | Stars | License | Last Push | Inference Impact |"
        if en
        else "| Repositorio | Tier | MCP | Estrelas | Licenca | Ultimo Push | Impacto na Inferencia |"
    )
    for cat, titles in CATEGORY_META.items():
        items = sorted(
            by_cat.get(cat, []),
            key=lambda x: (TIER_ORDER.get(x["tier"], 9), -int(x["stars"]), x["id"]),
        )
        if not items:
            continue
        lines += [
            f"## {titles[0 if en else 1]} ({len(items)})",
            "",
            cols,
            "| :--- | :--- | :--- | ---: | :--- | :--- | :--- |",
        ]
        for t in items:
            note = t["inference_impact"]["en" if en else "pt_BR"].replace("|", "\\|")
            lines.append(
                f"| [{t['full_name']}]({t['url']}) | `{t['tier']}` | `{t['mcp_support']}` | {t['stars']:,} | {t['license']} | {t['pushed_at'] or '-'} | {note} |"
            )
        lines.append("")
    return "\n".join(lines)


def render_credits(tools: list[dict[str, Any]], stats: dict[str, Any], lang: str) -> str:
    en = lang == "en"
    intro = (
        "> Language: **English** | [Portugues (BR)](./CREDITS.pt-BR.md)\n\n"
        "# Upstream Credits & Attributions\n\n"
        "REAtlas does **not** redistribute third-party source code. Every indexed project remains "
        "under its own upstream license and author attribution. Not affiliated with `morluto/rea`.\n\n"
        f"Attributed upstream repositories: **{stats['total_tools']}** (`{stats['generated_at']}`).\n"
        if en
        else "> Idioma: [English](./CREDITS.md) | **Portugues (BR)**\n\n"
        "# Creditos e Atribuicoes Upstream\n\n"
        "O REAtlas **nao** redistribui codigo-fonte de terceiros. Cada projeto permanece sob sua "
        "propria licenca upstream e atribuicao original. Nao afiliado a `morluto/rea`.\n\n"
        f"Repositorios upstream atribuidos: **{stats['total_tools']}** (`{stats['generated_at']}`).\n"
    )
    cols = (
        "| Owner / Org | Repository | Upstream License | Category | Status |"
        if en
        else "| Autor / Org | Repositorio | Licenca Upstream | Categoria | Status |"
    )
    lines = [intro, cols, "| :--- | :--- | :--- | :--- | :--- |"]
    for t in sorted(tools, key=lambda x: x["full_name"].lower()):
        lines.append(
            f"| {t['owner']} | [{t['full_name']}]({t['url']}) | `{t['license']}` | `{t['category']}` | `{t['status']}` |"
        )
    lines.append("")
    return "\n".join(lines)
