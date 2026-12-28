# Security Policy

## Scope

REAtlas is a read-only metadata catalog, static JSON API, and zero-dependency query CLI/MCP server. It does **not** redistribute or execute third-party reverse-engineering tools.

## Reporting a Vulnerability

If you discover a security issue in REAtlas scripts, GitHub Actions workflows, CLI/MCP parsing, or the static explorer site (such as XSS, workflow injection, SSRF, or path traversal), please report it privately using GitHub **Private Vulnerability Reporting** on this repository rather than opening a public issue.

## Safety Guidance for Indexed Tools

- All external repositories indexed in `catalog/tools/*.yaml` should be treated as untrusted third-party code until audited individually.
- Never pipe remote install scripts directly to a shell or run unreviewed `setup.sh` / MCP plugins with broad filesystem or network privileges.
- Analyze untrusted binaries, APKs, ASARs, and firmware inside isolated environments (VMs, containers, or sandboxes).
