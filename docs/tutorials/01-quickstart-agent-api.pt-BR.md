> Idioma: [English](./01-quickstart-agent-api.md) | **Portugues (BR)**

# Tutorial 01: Consultar o REAtlas de Qualquer Agente de Codigo

Este tutorial mostra como integrar a API v1 no GitHub Pages, `llms.txt`, CLI e servidor MCP zero-dependencia do REAtlas ao seu agente em menos de dois minutos.

## 1. Chamadas HTTP Diretas (Zero Instalacao)

Comece sempre em modo summary-first para economizar tokens:

```bash
# 1. Descobrir endpoints
curl -s https://pedrobrantes.github.io/reatlas/api/v1/index.json

# 2. Verificar atualizacao
curl -s https://pedrobrantes.github.io/reatlas/api/v1/health.json

# 3. Buscar fluxo resolvido para um arquetipo de alvo
curl -s https://pedrobrantes.github.io/reatlas/api/v1/targets/firmware-iot.json | jq '{id, first_pass: [.resolved.first_pass[].full_name], verify: [.resolved.runtime_verify[].full_name]}'

# 4. Baixar um playbook especifico
curl -s https://pedrobrantes.github.io/reatlas/api/v1/playbooks/native-binary-inference.json
```

Para agentes que preferem Markdown compacto, consuma `https://pedrobrantes.github.io/reatlas/llms.txt` ou `llms-full.txt`.

## 2. Roteamento Deterministico via CLI

```bash
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "app.asar"
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "global-metadata.dat"
uvx --from git+https://github.com/pedrobrantes/reatlas reatlas route "capture.pcapng"
```

O CLI usa cache condicional ETag (`If-None-Match`) em `$XDG_CACHE_HOME/reatlas/` com fallback offline automatico.

## 3. Conectar o Servidor MCP Stdio

Adicione este bloco na configuracao do seu cliente MCP:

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

Tools expostas: `reatlas_route_target`, `reatlas_search_tools`, `reatlas_get_tool`, `reatlas_get_playbook`, `reatlas_list_targets`, `reatlas_get_credits` e `reatlas_stats`.

## 4. Busca Offline em SQLite FTS5

Baixe `reatlas.sqlite` e `SHA256SUMS.txt` da ultima GitHub Release:

```bash
sha256sum -c SHA256SUMS.txt
sqlite3 reatlas.sqlite "SELECT full_name, license, stars FROM tools JOIN tools_fts USING(id) WHERE tools_fts MATCH 'decompiler type' ORDER BY stars DESC LIMIT 10;"
```
