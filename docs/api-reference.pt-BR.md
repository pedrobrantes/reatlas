> Idioma: [English](./api-reference.md) | **Portugues (BR)**

# Referencia da API v1

URL base: `https://reatlas.is-a.bot/api/v1`

Todos os endpoints sao documentos JSON estaticos, cacheados em CDN e somente leitura, gerados automaticamente de `catalog/` e validados por `schemas/`.

| Endpoint | Funcao |
| :--- | :--- |
| `/index.json` | Manifesto e diretorio de todos os endpoints |
| `/health.json` | Data de atualizacao, status e versao da API |
| `/stats.json` | Totais por tier, categoria, suporte MCP, status e licencas |
| `/tools.json` | Lista completa dos repositorios indexados |
| `/tools/{id}.json` | Detalhe de um repositorio (`owner--repo` em minusculas) |
| `/categories.json` | Lista de categorias com contagens e URLs |
| `/categories/{slug}.json` | Repositorios de uma categoria especifica |
| `/targets.json` | Todos os 12 arquetipos de alvo |
| `/targets/{slug}.json` | Perfil do alvo com objetos de ferramentas resolvidos (`first_pass`, `inference_boost`, `runtime_verify`) |
| `/playbooks.json` | Todos os playbooks estruturados |
| `/playbooks/{slug}.json` | Detalhe de um playbook com passos e verificacoes |
| `/decision-tree.json` | Regras deterministicas de roteamento (extensoes, magics, palavras-chave) |
| `/search-index.json` | Indice compacto otimizado para busca e RAG de agentes |
| `/credits.json` | Tabela de atribuicao upstream com autores, licencas SPDX e URLs |

## Arquivos Complementares

- `https://reatlas.is-a.bot/openapi.json` — Especificacao OpenAPI 3.1.0
- `https://reatlas.is-a.bot/llms.txt` — Ponto de entrada conciso para LLMs
- `https://reatlas.is-a.bot/llms-full.txt` — Corpus completo compacto
- `https://reatlas.is-a.bot/SKILL.md` — Agent Skill instalavel
- `https://reatlas.is-a.bot/schemas/tool.schema.json` — JSON Schema Draft 2020-12
