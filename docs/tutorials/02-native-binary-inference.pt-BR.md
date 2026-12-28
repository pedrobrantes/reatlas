> Idioma: [English](./02-native-binary-inference.md) | **Portugues (BR)**

# Tutorial 02: Inferencia de Alta Precisao em Binarios Nativos Stripped

Jogar assembly cru stripped direto no LLM induz alucinacoes de tipos, offsets de structs e codigo de biblioteca. Use este pipeline em quatro etapas.

## Etapa 1: Triagem Estatica Rapida
1. Identifique compilador, linker e packer com `horsicq/Detect-It-Easy`.
2. Execute `mandiant/capa` para mapear capacidades (criptografia, rede, persistencia, IPC).
3. Execute `mandiant/flare-floss` para extrair strings estaticas, de pilha e ofuscadas.
4. Em binarios Go ou Rust, recupere metadados de compilacao e strings `(ptr, len)` primeiro (`goretk/redress` ou `morluto/rea`).

## Etapa 2: Elevar a Representacao (IR e Segunda Opiniao)
1. Eleve para pseudocodigo estruturado ou P-code (`bethington/ghidra-mcp`, `radareorg/r2ghidra`, `rizinorg/rz-ghidra` ou `lifting-bits/remill` para LLVM IR).
2. Simplifique ofuscacao MBA com `HexRaysSA/goomba` ou `mrphrazer/msynth` antes de enviar ao LLM.
3. Compare funcoes ambiguas entre descompiladores (`kadohack12/dogbolt-mcp` ou `rz-ghidra` vs `jsdec`).
4. Reduza ruido de bibliotecas conhecidas via binary diffing e similaridade (`joxeankoret/diaphora`, `google/bindiff`, `vul337/jTrans`).

## Etapa 3: Recuperar Tipos, Structs e Nomes
1. Com arquivo PDB disponivel, extraia tipos C/C++ exatos com `ergrelet/resym`.
2. Sem simbolos, aplique recuperacao local antes de raciocinar sobre arquitetura:
   - `Elfonie/TypePatchLLM` (structs C/C++ no Ghidra via MCP)
   - `CMUSTRUDEL/DIRTY` (Transformer para tipos e nomes de variaveis)
   - `sefcom/VarBERT` e `hgarrereyn/STRIDE` (recuperacao rapida)
   - `albertan017/LLM4Decompile` (modelos `-Ref`)
   - `PeiweiHu/DeGPT` (Refiner / Advisor / Operator)
   - `krxi/asmsense` (nomeacao compacta de funcoes x86-64)

## Etapa 4: Verificacao Deterministica
- Valide em runtime com debugger (`smadi0x86/MDB-MCP`, `RocketMaDev/pwndbg-mcp`, `rr-debugger/rr`).
- Resolva ramos complexos com execucao simbolica (`angr` / `karimodm/angrMCP`).
- Teste equivalencia comportamental (`2akouwu/reverify`, `Dryxio/reagent`, `LakoMoor/portcode`).
