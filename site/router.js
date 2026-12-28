window.REAtlasRouter = {
  route(tree, rawHint) {
    const hint = String(rawHint || "").trim().toLowerCase();
    if (!hint || !tree) return null;
    const tokens = new Set(hint.split(/[\s/_-]+/));
    let best = null;
    let bestScore = 0;

    for (const rule of tree.rules) {
      let score = 0;
      for (const ext of rule.match_extensions) {
        if (hint.endsWith(ext) || `${hint} `.includes(`${ext} `)) score += 5 + ext.length;
      }
      for (const magic of rule.match_magics) {
        if (hint.replace(/\s+/g, "").includes(magic)) score += 6;
      }
      for (const kw of rule.match_keywords) {
        if (kw.includes(" ") && hint.includes(kw)) score += 3;
        else if (tokens.has(kw) || (kw.length >= 4 && hint.includes(kw))) score += 2;
      }
      if (score > bestScore) {
        bestScore = score;
        best = rule;
      }
    }

    return {
      targetId: best ? best.target_id : tree.default_target,
      rationale: best ? best.rationale : "Defaulting to native binary triage workflow.",
      recIds: best ? best.recommended_tool_ids : [],
    };
  },
};
