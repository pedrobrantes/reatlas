---
name: reatlas
description: Route any reverse-engineering target (native ELF/PE/Mach-O, Electron/ASAR/JS, WASM, Android APK, Flutter, React Native Hermes, Unity IL2CPP, .NET/JVM, Python packaged, Go/Rust, firmware, TLS/protocols) to the highest-leverage verified tools, playbooks, and evidence rules using the REAtlas API, CLI, or MCP server.
metadata:
  version: "1.0"
---

# REAtlas Agent Skill

Use REAtlas whenever you need to choose reverse-engineering tools, MCP servers, deobfuscators, type-recovery models, or verification playbooks for an unfamiliar binary, app, package, firmware, or network protocol.

## Preferred Access Order

1. **MCP Server (when connected)**: call `reatlas_route_target`, `reatlas_search_tools`, `reatlas_get_tool`, `reatlas_get_playbook`, `reatlas_list_targets`, or `reatlas_get_credits`.
2. **Direct GitHub Pages API v1 (zero install)**:
   - Index: `https://pedrobrantes.github.io/reatlas/api/v1/index.json`
   - Compact LLM corpus: `https://pedrobrantes.github.io/reatlas/llms.txt`
   - Target profile: `https://pedrobrantes.github.io/reatlas/api/v1/targets/<target-id>.json`
   - Playbook: `https://pedrobrantes.github.io/reatlas/api/v1/playbooks/<playbook-id>.json`
   - Search index: `https://pedrobrantes.github.io/reatlas/api/v1/search-index.json`
   - OpenAPI 3.1: `https://pedrobrantes.github.io/reatlas/openapi.json`
3. **Zero-dependency CLI**: `uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "<filename-or-hint>"`.

## Core Inference Accuracy Rules

- Check prior work first (`alexgaoth--awesome-reverse-engineered`, `jammyfu--reverse-engineering-atlas`, `kaitai-io--kaitai_struct`).
- Unpack and deobfuscate the real application layer before sending code into LLM context.
- Prefer structured IR / pseudocode (Ghidra C/P-code, Binary Ninja MLIL/HLIL, LLVM IR) and cross-check ambiguous functions across multiple decompilers.
- Recover types, structs, and variable names (`resym`, `TypePatchLLM`, `DIRTY`, `VarBERT`, `DeGPT`) before high-level reasoning.
- Separate **observed evidence** (bytes, offsets, traces, captures), **derived facts**, **inferred hypotheses**, and **open unknowns**.
- Verify static claims deterministically (`reverify`, `reagent`, debugger, symbolic solver, eBPF TLS capture, or unit equivalence tests).
- Never execute untrusted target binaries or third-party setup scripts blindly.
