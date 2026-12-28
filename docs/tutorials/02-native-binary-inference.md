> Language: **English** | [Portugues (BR)](./02-native-binary-inference.pt-BR.md)

# Tutorial 02: High-Accuracy Inference on Stripped Native Binaries

Feeding raw stripped assembly to an LLM forces the model to hallucinate variable lifetimes, struct offsets, and library boilerplate. Follow this four-stage pipeline instead.

## Stage 1: Fast Static Triage
1. Check compiler, linker, and packer signatures with `horsicq/Detect-It-Easy`.
2. Run `mandiant/capa` to map capabilities (crypto, networking, persistence, IPC) before inspecting individual functions.
3. Run `mandiant/flare-floss` to recover stack, tight, and decoded obfuscated strings.
4. For Go or Rust binaries, extract compiler metadata, module lists, and `(ptr, len)` strings first (`goretk/redress` or `morluto/rea`).

## Stage 2: Upgrade the Representation (IR & Multi-Decompiler Check)
1. Lift to structured pseudocode or P-code (`bethington/ghidra-mcp`, `radareorg/r2ghidra`, `rizinorg/rz-ghidra`, or `lifting-bits/remill` for LLVM IR). Research in `rub-softsec/irs-llm-decompilation` highlights how higher-level IRs significantly improve LLM accuracy.
2. Simplify Mixed Boolean-Arithmetic (MBA) expressions using `HexRaysSA/goomba` or `mrphrazer/msynth` before sending code to the LLM.
3. Cross-check ambiguous functions across multiple decompilers (`kadohack12/dogbolt-mcp` or `rz-ghidra` vs `jsdec`) so single-decompiler artifacts do not mislead inference.
4. Eliminate standard library noise using binary diffing and similarity search (`joxeankoret/diaphora`, `google/bindiff`, `vul337/jTrans`).

## Stage 3: Recover Types, Structs & Meaningful Names
1. If a PDB file exists, extract exact C/C++ types first using `ergrelet/resym`.
2. On stripped binaries, run local recovery before asking high-level architectural questions:
   - `Elfonie/TypePatchLLM` (local C/C++ struct recovery in Ghidra served via MCP)
   - `CMUSTRUDEL/DIRTY` (Transformer type + variable-name prediction)
   - `sefcom/VarBERT` and `hgarrereyn/STRIDE` (fast variable name/type recovery)
   - `albertan017/LLM4Decompile` (`-Ref` refinement models)
   - `PeiweiHu/DeGPT` (Refiner / Advisor / Operator cleanup preserving semantics)
   - `krxi/asmsense` (compact stripped x86-64 function naming)

## Stage 4: Verify Deterministically
- Test claimed function behavior with a debugger (`smadi0x86/MDB-MCP`, `RocketMaDev/pwndbg-mcp`, `rr-debugger/rr`).
- Solve complex branch conditions symbolically (`angr` / `karimodm/angrMCP`).
- Validate rewritten C/C++ or Rust equivalents against ground-truth outputs (`2akouwu/reverify`, `Dryxio/reagent`, `LakoMoor/portcode`).
