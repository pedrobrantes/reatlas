> Language: **English** | [Portugues (BR)](./README.pt-BR.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg" />
    <img src="./assets/banner-dark.svg" alt="REAtlas — Reverse-Engineering Atlas, Cloud JSON API &amp; MCP Server" width="100%" />
  </picture>
</p>

<p align="center">
  <a href="https://github.com/pedrobrantes/reatlas/actions/workflows/ci.yml"><img src="https://github.com/pedrobrantes/reatlas/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/pedrobrantes/reatlas/actions/workflows/pages.yml"><img src="https://github.com/pedrobrantes/reatlas/actions/workflows/pages.yml/badge.svg" alt="Pages Deploy" /></a>
  <a href="https://github.com/pedrobrantes/reatlas/actions/workflows/refresh.yml"><img src="https://github.com/pedrobrantes/reatlas/actions/workflows/refresh.yml/badge.svg" alt="Metrics Refresh" /></a>
  <a href="https://pedrobrantes.github.io/reatlas/api/v1/index.json"><img src="https://img.shields.io/badge/API-v1_JSON-0EA5E9" alt="API v1 JSON" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/code-MIT-22C55E" alt="MIT License" /></a>
  <a href="./LICENSE-DATA"><img src="https://img.shields.io/badge/data-CC--BY--4.0-F59E0B" alt="CC-BY-4.0 License" /></a>
</p>

<p align="center">
  <strong>Stop feeding raw bytes and noisy bundles straight into LLMs.</strong><br />
  REAtlas synthesizes <strong>187 verified reverse-engineering repositories</strong> into a self-maintaining catalog, deterministic target router, GitHub Pages JSON API, OpenAPI 3.1 spec, <code>llms.txt</code> corpus, offline SQLite FTS5 snapshots, and a zero-dependency MCP server so any AI coding agent picks the highest-leverage workflow on the first try.
</p>

<p align="center">
  <a href="https://pedrobrantes.github.io/reatlas/">Live Explorer</a> &middot;
  <a href="https://pedrobrantes.github.io/reatlas/api/v1/index.json">API v1 Index</a> &middot;
  <a href="https://pedrobrantes.github.io/reatlas/openapi.json">OpenAPI 3.1</a> &middot;
  <a href="https://pedrobrantes.github.io/reatlas/llms.txt">llms.txt</a> &middot;
  <a href="./docs/tutorials/01-quickstart-agent-api.md">Tutorials</a> &middot;
  <a href="./CREDITS.md">Credits</a>
</p>

---

## Why REAtlas Exists

LLMs make predictable mistakes when analyzing compiled or obfuscated software:
1. They hallucinate semantics from raw assembly instead of lifting to structured IR and pseudocode.
2. They drown in minified JS bundles, firmware blobs, or framework wrappers instead of unpacking the real application layer first.
3. They guess pointer arithmetic and struct layouts on untyped pseudocode instead of running type/symbol recovery passes.
4. They confuse static hypotheses with observed runtime behavior instead of verifying claims deterministically.
5. They reinvent protocols and file formats that open-source reverse engineers already documented.

REAtlas turns those failure modes into a **machine-readable routing layer** hosted entirely on GitHub (zero external servers, zero paid cloud bills, weekly self-refreshing telemetry).

> **Independent Synthesis Notice:** REAtlas indexes metadata, taxonomies, and original playbooks with full attribution to upstream authors ([CREDITS.md](./CREDITS.md)). It does **not** redistribute third-party source code and is **not** affiliated with or endorsed by `morluto/rea` or any other indexed project.

## Quickstart (30 Seconds)

### Option 1: Direct HTTP API (zero install, any agent)

```bash
# Discover endpoints
curl -s https://pedrobrantes.github.io/reatlas/api/v1/index.json

# Fetch a resolved workflow for a target archetype
curl -s https://pedrobrantes.github.io/reatlas/api/v1/targets/android-apk.json

# Fetch compact searchable index for RAG / agent context
curl -s https://pedrobrantes.github.io/reatlas/api/v1/search-index.json

# Fetch agent-ready Markdown overview
curl -s https://pedrobrantes.github.io/reatlas/llms.txt
```

### Option 2: Zero-Dependency CLI & Stdio MCP Server

Requires Python 3.11+ only (zero third-party runtime dependencies; fetches from GitHub Pages with ETag caching and offline fallback):

```bash
# Route any artifact hint deterministically
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "app.asar"
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "libapp.so"
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "7f454c46"

# Search MCP-capable tools for native type recovery
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas search "type" --target native --mcp-only

# Start the stdio MCP server for Claude Code, Cursor, opencode, Codex, or Gemini CLI
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas mcp-serve
```

Example MCP client config:

```json
{
  "mcpServers": {
    "reatlas": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/pedrobrantes/reatlas", "reatlas", "mcp-serve"]
    }
  }
}
```

### Option 3: Installable Agent Skill

Copy [SKILL.md](./SKILL.md) into your agent's skills directory (for example `~/.agents/skills/reatlas/SKILL.md`) or fetch it live from `https://pedrobrantes.github.io/reatlas/SKILL.md`.

### Option 4: Offline Snapshots

Monthly GitHub Releases ship `reatlas-snapshot.json.gz`, `reatlas.sqlite` (FTS5 full-text indexed), and `SHA256SUMS.txt` for air-gapped or local RAG setups.

## Practical & Didactic Tutorials

| # | Tutorial | Focus |
| :--- | :--- | :--- |
| 01 | [Quickstart: Agent API, CLI & MCP](./docs/tutorials/01-quickstart-agent-api.md) | Query GitHub Pages API v1, `llms.txt`, CLI routing, and MCP setup |
| 02 | [Stripped Native Binary Inference](./docs/tutorials/02-native-binary-inference.md) | Triage (`DIE`/`capa`/`floss`), IR lifting, type recovery, and deterministic checks |
| 03 | [Electron, JS & WebAssembly](./docs/tutorials/03-electron-js-and-web.md) | ASAR unpacking, bundle splitting, deobfuscation, and origin-scoped capture |
| 04 | [Android, Flutter, React Native & Unity IL2CPP](./docs/tutorials/04-android-flutter-unity.md) | Runtime-first decompilation paired with Frida and eBPF verification |
| 05 | [Protocols, TLS Plaintext & Firmware](./docs/tutorials/05-protocols-tls-firmware.md) | eBPF TLS (`ecapture`), `SharkMCP`, Protobuf, Kaitai Struct, and `pyghidra-mcp` |
| 06 | [Safe, Low-Hallucination RE Agent Loop](./docs/tutorials/06-safe-verified-agent-loop.md) | Evidence ledgers, context-rot prevention, and untrusted-artifact isolation |

## How It Stays Self-Maintaining

REAtlas uses **100% GitHub-native cloud automation** with least-privilege permissions:

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| `ci.yml` | PR / Push | Validates JSON Schemas (Draft 2020-12), cross-refs, generated doc drift, `ruff`, `pytest`, API build, and snapshot build |
| `pages.yml` | Push / Dispatch / Call | Builds and deploys interactive explorer, JSON API v1, OpenAPI 3.1, `llms.txt`, schemas, and `SKILL.md` to GitHub Pages |
| `refresh.yml` | Weekly cron (Mon) | Refreshes stars, forks, `pushed_at`, `archived`, license, and descriptions via GitHub API, updates docs, commits, and redeploys Pages |
| `discover.yml` | Monthly cron | Scans GitHub for new high-signal RE/MCP/LLM-decompilation repos and opens a **curation Issue** (never blind auto-merge) |
| `link-check.yml` | Weekly cron (Sun) | Detects deleted/404 upstream repositories and files a report Issue |
| `release.yml` | Monthly cron / tag `v*` | Publishes `reatlas-snapshot.json.gz`, FTS5 `reatlas.sqlite`, and `SHA256SUMS.txt` |

## Documentation & Architecture

- [Architecture & GitHub-Native Pipeline](./docs/architecture.md)
- [API v1 Reference](./docs/api-reference.md)
- [Full Auto-Generated Catalog](./docs/generated/catalog.md)
- [Upstream Credits & Licenses (187 Repos)](./CREDITS.md)
- [Open-Source Launch Brief (DevTools/PLG)](./docs/launch-brief.md)
- [Agent Operating Guide (`AGENTS.md`)](./AGENTS.md)
- [Roadmap & Status (`PROGRESS.md`)](./PROGRESS.md)
- [Contributing Guide](./CONTRIBUTING.md) | [Security Policy](./SECURITY.md) | [Code of Conduct](./CODE_OF_CONDUCT.md)

## Security & Legal Boundaries

- Treat every external reverse-engineering repository as **untrusted** until individually audited. Never blindly execute `setup.sh`, `install.sh`, `npm install`, `pip install`, or prebuilt binaries.
- REAtlas is strictly for defensive analysis, interoperability research, auditing software you own or are authorized to test, and education.
- Code is licensed under [MIT](./LICENSE). Curated data, schemas, and docs are licensed under [CC-BY-4.0](./LICENSE-DATA). Upstream repositories retain their own licenses.

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md). Edit only source YAML files under `catalog/` — never hand-edit generated files under `docs/generated/` or `CREDITS*.md`. You can also open a structured issue using the templates in `.github/ISSUE_TEMPLATE/`.
