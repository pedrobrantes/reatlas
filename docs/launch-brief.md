> Language: **English** | [Portugues (BR)](./launch-brief.pt-BR.md)

# Open-Source Launch & Positioning Brief (DevTools / PLG)

Adapted from the `saas_plg` track and campaign brief template in `~/projects/marketing`.

## 1. Product & Positioning
- **Project**: `pedrobrantes/reatlas`
- **One-sentence value proposition**: A self-maintaining, GitHub-native reverse-engineering atlas, static JSON API, and zero-dependency MCP server that helps AI coding agents pick verified, high-accuracy workflows on any software target.
- **Primary region & language**: `GLOBAL (EN)` with first-class `PT-BR` mirror.
- **Primary track**: `saas_plg` (open-source developer utility, zero paywall, zero tracking cookies).

## 2. Target Audience (ICP)
- **Who adopts**: Security researchers, reverse engineers, interoperability builders, and AI agent developers using Claude Code, Cursor, Codex, opencode, or Gemini CLI.
- **Primary pain solved**: Agents waste tokens reading raw assembly/minified bundles and hallucinating static guesses instead of using the right lifter, type-recovery tool, and deterministic verifier.
- **Anti-ICP**: Offensive exploitation requests, unauthorized cracking, or users expecting bundled proprietary decompilers.

## 3. Funnel & Activation (TTFV)
- **Activation ("Aha") event**: First successful `reatlas route "<target>"` call or first HTTP fetch to `/api/v1/targets/{slug}.json` that returns an actionable, cited workflow in under 30 seconds.
- **Zero-friction entry points**: Live GitHub Pages Explorer, direct JSON API v1, `llms.txt`, `SKILL.md`, and `uvx ... reatlas mcp-serve`.
- **Analytics stance**: Privacy-first, zero cookies, zero client telemetry; measure adoption via GitHub stars, forks, PRs, curation Issues, and Release downloads.

## 4. Distribution Channels (High-Signal, Non-Spam)
1. **GitHub PRs to curated lists**: Submit concise PRs (only after verifying live Pages API and CI green) to `crowdere/Awesome-RE-MCP`, `zhuyansen/awesome-ai-reverse-engineering`, `ram-elgov/awesome-llm-reverse-engineering`, and `reacher-z/Awesome-REA`.
2. **Technical write-up**: Publish a concrete benchmark/walkthrough post comparing naive assembly prompting vs REAtlas-routed IR + type recovery + deterministic verification (`r/ReverseEngineering`, `r/LocalLLaMA`, Hacker News Show HN).
3. **Ecosystem interoperability**: Add an explicit "Install with one JSON block" MCP snippet and `SKILL.md` link for coding-agent registries.

## 5. Checklist Before Launching Publicly
- [ ] GitHub Pages live and `/api/v1/health.json` returns HTTP 200.
- [ ] Social preview PNG (`assets/social-preview.png`, 1280x640) uploaded in repository Settings.
- [ ] Repository topics configured (`reverse-engineering`, `mcp`, `ai-agents`, `decompilation`, `ghidra`, `openapi`, `llms-txt`).
- [ ] First snapshot GitHub Release published with SHA-256 checksums.
- [ ] CI, Pages, and Refresh workflows green on `main`.
