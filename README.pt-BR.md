> Idioma: [English](./README.md) | **Portugues (BR)**

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg" />
    <img src="./assets/banner-dark.svg" alt="REAtlas — Atlas de Engenharia Reversa, API JSON e Servidor MCP para Agentes de IA" width="100%" />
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
  <strong>Pare de jogar bytes crus e bundles ruidosos direto na janela de contexto de LLMs.</strong><br />
  O REAtlas sintetiza <strong>187 repositorios verificados de engenharia reversa</strong> em um catalogo automantivel, roteador deterministico de alvos, API JSON no GitHub Pages, especificacao OpenAPI 3.1, corpus <code>llms.txt</code>, snapshots SQLite FTS5 offline e um servidor MCP zero-dependencia para que qualquer agente de codigo escolha o melhor fluxo logo na primeira tentativa.
</p>

<p align="center">
  <a href="https://pedrobrantes.github.io/reatlas/">Explorer ao Vivo</a> &middot;
  <a href="https://pedrobrantes.github.io/reatlas/api/v1/index.json">Indice API v1</a> &middot;
  <a href="https://pedrobrantes.github.io/reatlas/openapi.json">OpenAPI 3.1</a> &middot;
  <a href="https://pedrobrantes.github.io/reatlas/llms.txt">llms.txt</a> &middot;
  <a href="./docs/tutorials/01-quickstart-agent-api.pt-BR.md">Tutoriais</a> &middot;
  <a href="./CREDITS.pt-BR.md">Creditos</a>
</p>

---

## Por que o REAtlas existe

LLMs falham de maneira previsivel ao analisar softwares compilados ou ofuscados:
1. Alucinam semantica lendo assembly cru em vez de elevar para IR estruturada e pseudocodigo.
2. Se perdem em bundles JS minificados, imagens de firmware ou wrappers em vez de desempacotar a camada real antes.
3. Adivinham aritmetica de ponteiros e layouts de structs em pseudocodigo sem tipos em vez de rodar recuperacao de tipos e simbolos.
4. Confundem hipoteses estaticas com comportamento observado em runtime em vez de verificar afirmacoes deterministicamente.
5. Reinventam protocolos e formatos ja documentados pela comunidade open-source.

O REAtlas transforma esses padroes em uma **camada de roteamento legivel por maquina** hospedada 100% no GitHub (zero servidores externos, zero custo de nuvem, telemetria atualizada automaticamente toda semana).

> **Aviso de Sintese Independente:** O REAtlas indexa metadados, taxonomias e playbooks originais com atribuicao integral aos autores upstream ([CREDITS.pt-BR.md](./CREDITS.pt-BR.md)). Ele **nao** redistribui codigo-fonte de terceiros e **nao** e afiliado nem endossado por `morluto/rea` ou qualquer outro projeto indexado.

## Inicio Rapido (30 Segundos)

### Opcao 1: API HTTP Direta (zero instalacao, qualquer agente)

```bash
# Descobrir todos os endpoints
curl -s https://pedrobrantes.github.io/reatlas/api/v1/index.json

# Buscar fluxo resolvido para um tipo de alvo
curl -s https://pedrobrantes.github.io/reatlas/api/v1/targets/android-apk.json

# Indice compacto para busca/RAG
curl -s https://pedrobrantes.github.io/reatlas/api/v1/search-index.json

# Resumo otimizado para LLMs
curl -s https://pedrobrantes.github.io/reatlas/llms.txt
```

### Opcao 2: CLI e Servidor MCP Stdio Zero-Dependencia

Requer apenas Python 3.11+ (sem dependencias externas de runtime; consome o GitHub Pages com cache ETag e fallback offline):

```bash
# Rotear qualquer dica de artefato deterministicamente
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "app.asar"
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "libapp.so"
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "7f454c46"

# Buscar ferramentas com MCP para recuperacao de tipos nativos
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas search "type" --target native --mcp-only

# Iniciar servidor MCP stdio (Claude Code, Cursor, opencode, Codex, Gemini CLI)
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas mcp-serve
```

Configuracao exemplo de cliente MCP:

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

### Opcao 3: Agent Skill Instalavel

Copie [SKILL.md](./SKILL.md) para o diretorio de skills do seu agente (por exemplo `~/.agents/skills/reatlas/SKILL.md`) ou consulte direto em `https://pedrobrantes.github.io/reatlas/SKILL.md`.

### Opcao 4: Snapshots Offline

GitHub Releases mensais publicam `reatlas-snapshot.json.gz`, `reatlas.sqlite` (indice FTS5) e `SHA256SUMS.txt` para ambientes offline ou RAG local.

## Tutoriais Praticos e Didaticos

| # | Tutorial | Foco |
| :--- | :--- | :--- |
| 01 | [Quickstart: API para Agentes, CLI e MCP](./docs/tutorials/01-quickstart-agent-api.pt-BR.md) | Consultar a API v1 no GitHub Pages, `llms.txt`, roteamento CLI e configuracao MCP |
| 02 | [Inferencia em Binarios Nativos Stripped](./docs/tutorials/02-native-binary-inference.pt-BR.md) | Triagem (`DIE`/`capa`/`floss`), IR, recuperacao de tipos e validacao deterministica |
| 03 | [Electron, JS e WebAssembly](./docs/tutorials/03-electron-js-and-web.pt-BR.md) | Extracao ASAR, divisao de bundles, desofuscacao e captura escopada |
| 04 | [Android, Flutter, React Native e Unity IL2CPP](./docs/tutorials/04-android-flutter-unity.pt-BR.md) | Descompilacao da camada certa com verificacao Frida e eBPF |
| 05 | [Protocolos, TLS em Texto Claro e Firmware](./docs/tutorials/05-protocols-tls-firmware.pt-BR.md) | TLS via eBPF (`ecapture`), `SharkMCP`, Protobuf, Kaitai Struct e `pyghidra-mcp` |
| 06 | [Loop Seguro e Sem Alucinacao](./docs/tutorials/06-safe-verified-agent-loop.pt-BR.md) | Ledgers de evidencias, prevencao de perda de contexto e isolamento |

## Como o Projeto se Mantem Automaticamente

O REAtlas usa **automacao 100% nativa do GitHub** com permissoes minimas:

| Workflow | Gatilho | Funcao |
| :--- | :--- | :--- |
| `ci.yml` | PR / Push | Valida JSON Schemas (Draft 2020-12), referencias cruzadas, drift de docs, `ruff`, `pytest`, build da API e snapshot |
| `pages.yml` | Push / Dispatch / Call | Gera e publica o explorer, API JSON v1, OpenAPI 3.1, `llms.txt`, schemas e `SKILL.md` no GitHub Pages |
| `refresh.yml` | Cron semanal (seg) | Atualiza estrelas, forks, `pushed_at`, `archived`, licenca e descricoes via API do GitHub e republica o Pages |
| `discover.yml` | Cron mensal | Busca novos repositorios relevantes de ER/MCP/LLM e abre uma **Issue de curadoria** (sem auto-merge cego) |
| `link-check.yml` | Cron semanal (dom) | Detecta repositorios removidos/404 e abre relatorio via Issue |
| `release.yml` | Cron mensal / tag `v*` | Publica `reatlas-snapshot.json.gz`, `reatlas.sqlite` FTS5 e `SHA256SUMS.txt` |

## Documentacao e Arquitetura

- [Arquitetura e Pipeline Nativo GitHub](./docs/architecture.pt-BR.md)
- [Referencia da API v1](./docs/api-reference.pt-BR.md)
- [Catalogo Completo Gerado](./docs/generated/catalog.pt-BR.md)
- [Creditos e Licencas Upstream (187 Repos)](./CREDITS.pt-BR.md)
- [Plano de Lancamento Open-Source (DevTools/PLG)](./docs/launch-brief.pt-BR.md)
- [Guia para Agentes (`AGENTS.pt-BR.md`)](./AGENTS.pt-BR.md)
- [Status e Roadmap (`PROGRESS.pt-BR.md`)](./PROGRESS.pt-BR.md)
- [Guia de Contribuicao](./CONTRIBUTING.pt-BR.md) | [Seguranca](./SECURITY.md) | [Codigo de Conduta](./CODE_OF_CONDUCT.md)

## Seguranca e Limites Legais

- Trate todo repositorio externo de engenharia reversa como **nao confiavel** ate revisao individual. Nunca execute `setup.sh`, `install.sh`, `npm install`, `pip install` ou binarios prontos sem auditoria.
- Uso voltado exclusivamente para analise defensiva, interoperabilidade, auditoria de software proprio ou autorizado e educacao.
- Codigo licenciado sob [MIT](./LICENSE). Dados curados, schemas e documentacao sob [CC-BY-4.0](./LICENSE-DATA). Repositorios upstream mantem suas proprias licencas.

## Contribuicao

Veja [CONTRIBUTING.pt-BR.md](./CONTRIBUTING.pt-BR.md). Edite apenas os arquivos YAML de origem em `catalog/` — nunca edite diretamente `docs/generated/` ou `CREDITS*.md`.
