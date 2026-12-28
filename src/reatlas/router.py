"""Deterministic routing from file hints, extensions, magic hex, and keywords."""

from __future__ import annotations

from typing import Any


def match_rule(tree: dict[str, Any], hint: str) -> tuple[dict[str, Any] | None, int]:
    """Return (best_matching_rule, score) for a user-supplied target hint."""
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
            kl = kw.lower()
            if " " in kl and kl in text:
                score += 3
            elif kl in tokens or (len(kl) >= 4 and kl in text):
                score += 2
        if score > best_score:
            best_score = score
            best_rule = rule

    return best_rule, best_score


def build_route_response(
    hint: str,
    tree: dict[str, Any],
    targets: dict[str, dict[str, Any]],
    tools_by_id: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Build structured routing response with rationale and recommended tools."""
    best_rule, score = match_rule(tree, hint)
    if best_rule is None:
        target_id = tree.get("default_target", "native")
        matched_id = "default"
        rationale = "No specific hint matched; defaulting to native triage workflow."
        rec_ids = targets.get(target_id, {}).get("first_pass", [])
    else:
        target_id = best_rule["target_id"]
        matched_id = best_rule["id"]
        rationale = best_rule["rationale"]
        rec_ids = best_rule.get("recommended_tool_ids", [])

    recommended = [tools_by_id[tid] for tid in rec_ids if tid in tools_by_id]
    return {
        "query": hint,
        "target_id": target_id,
        "matched_rule_id": matched_id,
        "confidence": "high" if score >= 5 else ("medium" if score >= 2 else "fallback"),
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
