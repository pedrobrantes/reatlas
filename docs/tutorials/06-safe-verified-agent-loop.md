> Language: **English** | [Portugues (BR)](./06-safe-verified-agent-loop.pt-BR.md)

# Tutorial 06: Build a Safe, Low-Hallucination RE Agent Loop

Even the best disassembler produces wrong conclusions if an agent forgets prior verified facts, executes untrusted code on the host, or mixes guesses with observations.

## 1. Keep a Four-Bucket Evidence Ledger
Track every conclusion in one of four explicit states (following `morluto/rea` and `ktastic7/decomp-doctrine`):
- **Observed**: Direct bytes, SHA-256 digests, offsets, decompiler output, packet frames, or runtime logs.
- **Derived**: Deterministic calculations from observed facts (e.g., CRC check, call graph path, decoded base64).
- **Inferred**: Model hypotheses such as variable names, protocol field meanings, or architectural intent.
- **Unknown**: Unresolved indirect jumps, encrypted payloads, excluded network origins, or untested branches.

Never promote an **Inferred** item to **Observed** without attaching a deterministic check.

## 2. Gate Hypotheses Through Deterministic Checkers
- Use the propose-then-verify pattern demonstrated by `2akouwu/reverify`.
- Reconstruct critical routines and test differential equivalence (`Dryxio/reagent`, `LakoMoor/portcode`).
- Keep long investigations modular: store renamed symbols, recovered structs, and open unknowns in persistent files (`cyberkaida/reverse-engineering-assistant` / `ktastic7/decomp-doctrine`) rather than relying on rolling chat history.

## 3. Respect Safety & Isolation Boundaries
- Analyze untrusted binaries, APKs, ASARs, and firmware inside disposable VMs, containers, or isolated Nix shells (`schlarpc/re-shell`).
- Treat every third-party RE tool, skill pack, and MCP server as **untrusted code** until audited.
- Run MCP servers with read-only or minimal-privilege flags whenever available (for example sandboxed mode in `radare2-mcp`).
- Never send sensitive proprietary binaries to external cloud decompilers or public APIs without explicit authorization.
