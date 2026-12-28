(() => {
  const state = { items: [], categories: [], targets: [], tree: null };

  const el = (id) => document.getElementById(id);

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderStats(stats) {
    el("stat-tools").textContent = stats.total_tools.toLocaleString();
    el("stat-mcp").textContent = stats.mcp_enabled_tools.toLocaleString();
    el("stat-targets").textContent = stats.total_targets;
    el("stat-playbooks").textContent = stats.total_playbooks;
    el("stat-date").textContent = stats.generated_at;
  }

  function populateSelects() {
    const catSel = el("category-select");
    for (const c of state.categories) {
      const opt = document.createElement("option");
      opt.value = c.id;
      opt.textContent = `${c.name.en} (${c.count})`;
      catSel.appendChild(opt);
    }
    const tgtSel = el("target-select");
    for (const t of state.targets) {
      const opt = document.createElement("option");
      opt.value = t.id;
      opt.textContent = t.name.en;
      tgtSel.appendChild(opt);
    }
  }

  function renderTools() {
    const q = el("search-input").value.trim().toLowerCase();
    const terms = q ? q.split(/\s+/) : [];
    const cat = el("category-select").value;
    const tgt = el("target-select").value;
    const tier = el("tier-select").value;
    const mcpOnly = el("mcp-only").checked;

    const filtered = state.items.filter((item) => {
      if (cat && item.category !== cat) return false;
      if (tier && item.tier !== tier) return false;
      if (tgt && !item.targets.includes(tgt) && !item.targets.includes("all")) return false;
      if (mcpOnly && item.mcp_support === "none") return false;
      if (!terms.length) return true;
      const hay = [
        item.full_name,
        item.summary_en,
        item.summary_pt,
        item.category,
        item.license,
        ...item.tags,
        ...item.targets,
        ...item.stages,
      ].join(" ").toLowerCase();
      return terms.every((term) => hay.includes(term));
    });

    el("result-count").textContent = `${filtered.length} of ${state.items.length} shown`;
    const grid = el("tools-grid");
    grid.innerHTML = filtered.slice(0, 120).map((t) => `
      <article class="card">
        <div class="card-head">
          <a class="card-title" href="${escapeHtml(t.url)}" target="_blank" rel="noopener">${escapeHtml(t.full_name)}</a>
          <span class="card-stars">*${Number(t.stars).toLocaleString()}</span>
        </div>
        <p class="card-desc">${escapeHtml(t.summary_en)}</p>
        <div class="badges">
          <span class="badge">${escapeHtml(t.tier)}</span>
          <span class="badge">${escapeHtml(t.license)}</span>
          ${t.mcp_support !== "none" ? `<span class="badge badge-mcp">mcp:${escapeHtml(t.mcp_support)}</span>` : ""}
          ${t.status === "archived" ? `<span class="badge badge-archived">archived</span>` : ""}
          <a class="badge" href="./api/v1/tools/${encodeURIComponent(t.id)}.json">json</a>
        </div>
      </article>
    `).join("");
  }

  function routeHint() {
    const hint = el("route-input").value.trim().toLowerCase();
    const out = el("route-output");
    if (!hint || !state.tree) {
      out.hidden = true;
      return;
    }
    const tokens = new Set(hint.split(/[\s/_-]+/));
    let best = null;
    let bestScore = 0;
    for (const rule of state.tree.rules) {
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
    const targetId = best ? best.target_id : state.tree.default_target;
    const rationale = best ? best.rationale : "Defaulting to native binary triage workflow.";
    const recIds = best ? best.recommended_tool_ids : [];
    const itemsById = new Map(state.items.map((i) => [i.id, i]));
    const recs = recIds.map((id) => itemsById.get(id)).filter(Boolean);
    out.innerHTML = `
      <strong>Target:</strong> <code>${escapeHtml(targetId)}</code>
      &middot; <a href="./api/v1/targets/${encodeURIComponent(targetId)}.json">API JSON</a>
      <p class="muted" style="margin:6px 0">${escapeHtml(rationale)}</p>
      <ul>${recs.map((r) => `<li><a href="${escapeHtml(r.url)}" target="_blank" rel="noopener">${escapeHtml(r.full_name)}</a> — ${escapeHtml(r.summary_en)}</li>`).join("")}</ul>
    `;
    out.hidden = false;
  }

  async function init() {
    const [stats, idx, cats, tgts, tree] = await Promise.all([
      fetch("./api/v1/stats.json").then((r) => r.json()),
      fetch("./api/v1/search-index.json").then((r) => r.json()),
      fetch("./api/v1/categories.json").then((r) => r.json()),
      fetch("./api/v1/targets.json").then((r) => r.json()),
      fetch("./api/v1/decision-tree.json").then((r) => r.json()),
    ]);
    state.items = idx.items;
    state.categories = cats.categories;
    state.targets = tgts.targets;
    state.tree = tree;
    renderStats(stats);
    populateSelects();
    renderTools();

    for (const id of ["search-input", "category-select", "target-select", "tier-select", "mcp-only"]) {
      el(id).addEventListener("input", renderTools);
      el(id).addEventListener("change", renderTools);
    }
    el("route-btn").addEventListener("click", routeHint);
    el("route-input").addEventListener("keydown", (e) => {
      if (e.key === "Enter") routeHint();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "/" && document.activeElement.tagName !== "INPUT") {
        e.preventDefault();
        el("search-input").focus();
      }
    });
  }

  init().catch((err) => {
    el("result-count").textContent = `Failed to load catalog: ${err.message}`;
  });
})();
