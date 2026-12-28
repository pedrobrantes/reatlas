> Idioma: [English](./launch-brief.md) | **Portugues (BR)**

# Brief de Lancamento e Posicionamento Open-Source (DevTools / PLG)

Adaptado da trilha `saas_plg` e do template de campanha de `~/projects/marketing`.

## 1. Produto e Posicionamento
- **Projeto**: `pedrobrantes/reatlas`
- **Proposta de valor em uma frase**: Atlas automantivel de engenharia reversa, API JSON estatica nativa do GitHub e servidor MCP zero-dependencia para fazer agentes de IA escolherem fluxos verificados e de alta precisao em qualquer software.
- **Regiao e idioma**: `GLOBAL (EN)` com espelho completo `PT-BR`.
- **Trilha**: `saas_plg` (utilitario open-source para devs, sem paywall e sem cookies de rastreio).

## 2. Publico-Alvo (ICP)
- **Quem adota**: Pesquisadores de seguranca, engenheiros reversos, desenvolvedores de interoperabilidade e usuarios de Claude Code, Cursor, Codex, opencode ou Gemini CLI.
- **Dor resolvida**: Agentes gastam tokens lendo assembly cru/bundles minificados e alucinam hipoteses estaticas em vez de usar o lifter, recuperacao de tipos e verificador deterministico corretos.
- **Anti-ICP**: Uso ofensivo nao autorizado ou quem procura descompiladores proprietarios redistribuidos.

## 3. Funil e Ativacao (TTFV)
- **Evento de ativacao**: Primeira chamada `reatlas route "<alvo>"` ou consulta a `/api/v1/targets/{slug}.json` entregando um fluxo acionavel em menos de 30 segundos.
- **Entradas sem atrito**: Explorer no GitHub Pages, API JSON v1 direta, `llms.txt`, `SKILL.md` e `uvx ... reatlas mcp-serve`.
- **Metricas sem invasao de privacidade**: Zero cookies/telemetria no cliente; acompanhamento por estrelas, forks, PRs, Issues de curadoria e downloads de Releases.

## 4. Canais de Distribuicao
1. **PRs em listas curadas**: Submeter apos validar API ao vivo e CI verde em `crowdere/Awesome-RE-MCP`, `zhuyansen/awesome-ai-reverse-engineering`, `ram-elgov/awesome-llm-reverse-engineering` e `reacher-z/Awesome-REA`.
2. **Artigo tecnico**: Comparativo pratico mostrando ganho entre assembly cru vs fluxo roteado (IR + recuperacao de tipos + verificacao deterministica) em comunidades tecnicas.
3. **Interoperabilidade com agentes**: Snippet MCP de 1 bloco e `SKILL.md` direto para registros de skills.

## 5. Checklist de Lancamento
- [ ] GitHub Pages ativo e `/api/v1/health.json` retornando HTTP 200.
- [ ] Social preview (`assets/social-preview.png`, 1280x640) configurada no repo.
- [ ] Topics configurados (`reverse-engineering`, `mcp`, `ai-agents`, `decompilation`, `ghidra`, `openapi`, `llms-txt`).
- [ ] Primeira Release snapshot publicada com checksums SHA-256.
- [ ] Workflows `ci.yml`, `pages.yml` e `refresh.yml` verdes na `main`.
