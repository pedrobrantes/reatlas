(() => {
  const state = { items: [], categories: [], targets: [], tree: null };
  const el = (id) => document.getElementById(id);
  const esc = (s) =>
    String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  function renderStats(stats) {
    el("stat-tools").textContent = stats.total_tools.toLocaleString();
    el("stat-mcp").textContent = stats.mcp_enabled_tools.toLocaleString();
    el("stat-targets").textContent = stats.total_targets;
    el("stat-playbooks").textContent = stats.total_playbooks;
    el("stat-date").textContent = stats.generated_at;
  }

  function populateSelects() {
    for (const c of state.categories) {
      el("category-select").add(new Option(`${c.name.en} (${c.count})`, c.id));
    }
    for (const t of state.targets) {
      el("target-select").add(new Option(t.name.en, t.id));
    }
  }

  function renderTools() {
    const terms = el("search-input").value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const cat = el("category-select").value;
    const tgt = el("target-select").value;
    const tier = el("tier-select").value;
    const mcpOnly = el("mcp-only").checked;
    const filtered = state.items.filter((t) => {
      if (cat && t.category !== cat) return false;
      if (tier && t.tier !== tier) return false;
      if (tgt && !t.targets.includes(tgt) && !t.targets.includes("all")) return false;
      if (mcpOnly && t.mcp_support === "none") return false;
      if (!terms.length) return true;
      const hay = [t.full_name, t.summary_en, t.summary_pt, t.category, t.license, ...t.tags, ...t.targets, ...t.stages].join(" ").toLowerCase();
      return terms.every((term) => hay.includes(term));
    });
    el("result-count").textContent = `${filtered.length} of ${state.items.length} shown`;
    el("tools-grid").innerHTML = filtered.slice(0, 120).map((t) => `
      <article class="card">
        <div class="card-head">
          <a class="card-title" href="${esc(t.url)}" target="_blank" rel="noopener">${esc(t.full_name)}</a>
          <span class="card-stars">*${Number(t.stars).toLocaleString()}</span>
        </div>
        <p class="card-desc">${esc(t.summary_en)}</p>
        <div class="badges">
          <span class="badge">${esc(t.tier)}</span>
          <span class="badge">${esc(t.license)}</span>
          ${t.mcp_support !== "none" ? `<span class="badge badge-mcp">mcp:${esc(t.mcp_support)}</span>` : ""}
          ${t.status === "archived" ? `<span class="badge badge-archived">archived</span>` : ""}
          <a class="badge" href="./api/v1/tools/${encodeURIComponent(t.id)}.json">json</a>
        </div>
      </article>`).join("");
  }

  function routeHint() {
    const out = el("route-output");
    const result = window.REAtlasRouter.route(state.tree, el("route-input").value);
    if (!result) { out.hidden = true; return; }
    const byId = new Map(state.items.map((i) => [i.id, i]));
    const recs = result.recIds.map((id) => byId.get(id)).filter(Boolean);
    out.innerHTML = `
      <strong>Target:</strong> <code>${esc(result.targetId)}</code>
      &middot; <a href="./api/v1/targets/${encodeURIComponent(result.targetId)}.json">API JSON</a>
      <p class="muted" style="margin:6px 0">${esc(result.rationale)}</p>
      <ul>${recs.map((r) => `<li><a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.full_name)}</a> — ${esc(r.summary_en)}</li>`).join("")}</ul>`;
    out.hidden = false;
  }

  async function init() {
    const [stats, idx, cats, tgts, tree] = await Promise.all([
      "stats.json", "search-index.json", "categories.json", "targets.json", "decision-tree.json",
    ].map((f) => fetch(`./api/v1/${f}`).then((r) => r.json())));
    Object.assign(state, { items: idx.items, categories: cats.categories, targets: tgts.targets, tree });
    renderStats(stats); populateSelects(); renderTools();
    for (const id of ["search-input", "category-select", "target-select", "tier-select", "mcp-only"]) {
      el(id).addEventListener("input", renderTools); el(id).addEventListener("change", renderTools);
    }
    el("route-btn").addEventListener("click", routeHint);
    el("route-input").addEventListener("keydown", (e) => { if (e.key === "Enter") routeHint(); });
    document.addEventListener("keydown", (e) => {
      if (e.key === "/" && document.activeElement.tagName !== "INPUT") { e.preventDefault(); el("search-input").focus(); }
    });
  }

  init().catch((err) => { el("result-count").textContent = `Failed to load catalog: ${err.message}`; });
})();
