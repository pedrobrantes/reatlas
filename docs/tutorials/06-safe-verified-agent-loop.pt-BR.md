> Idioma: [English](./06-safe-verified-agent-loop.md) | **Portugues (BR)**

# Tutorial 06: Construir um Loop de Agente de ER Seguro e Sem Alucinacao

Mesmo os melhores descompiladores geram conclusoes erradas se o agente esquecer fatos verificados, executar codigo nao confiavel no host ou misturar palpites com evidencias.

## 1. Mantenha um Ledger de Quatro Estados
Classifique toda afirmacao explicitamente (seguindo `morluto/rea` e `ktastic7/decomp-doctrine`):
- **Observado**: Bytes exatos, SHA-256, offsets, saida de descompilador, pacotes ou logs de runtime.
- **Derivado**: Calculos deterministicos sobre fatos observados (CRC, caminho no call graph, base64 decodificado).
- **Inferido**: Hipoteses do modelo (nomes de variaveis, semantica de campos, intencao arquitetural).
- **Desconhecido**: Saltos indiretos nao resolvidos, payloads criptografados, origens excluidas ou ramos nao testados.

Nunca promova um item **Inferido** para **Observado** sem anexar uma verificacao deterministica.

## 2. Submeta Hipoteses a Verificadores Deterministicos
- Adote o padrao propor-e-verificar de `2akouwu/reverify`.
- Reconstrua rotinas criticas e teste equivalencia diferencial (`Dryxio/reagent`, `LakoMoor/portcode`).
- Persista simbolos renomeados, structs recuperados e lacunas em arquivos versionados (`cyberkaida/reverse-engineering-assistant` / `ktastic7/decomp-doctrine`) em vez de depender do historico do chat.

## 3. Respeite Limites de Seguranca e Isolamento
- Analise binarios, APKs, ASARs e firmwares em VMs descartaveis, containers ou shells Nix isolados (`schlarpc/re-shell`).
- Trate toda ferramenta externa, skill e servidor MCP como **codigo nao confiavel** ate auditoria individual.
- Execute servidores MCP em modo somente leitura/sandbox sempre que disponivel (ex.: `radare2-mcp`).
- Nunca envie binarios proprietarios sensiveis para servicos externos sem autorizacao explicita.
