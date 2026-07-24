# Superfícies de Economia

> **Propósito**: Classificar os pontos de consumo/custo que a Token Economy Layer governa.
> **Confiança**: 0.85
> **Validado em**: 2026-07-24

---

## Visão geral

Uma superfície é qualquer ponto onde a Elpis consome tokens, contexto, tool calls, tempo de execução ou atenção humana. Esta matriz separa fatos provados de decisões v2 e evita tratar uma ferramenta local, como RTK, como solução universal.

Owner transitório: `elpisArk`. Owner designado: `elpisSpencer` (pilar *conectar*).

---

## Matriz v2

| Superfície | Definição | Cobertura atual | Lacuna | Decisão | Evidência | I/O/C/R |
|------------|-----------|-----------------|--------|---------|-----------|---------|
| `terminal` | Saída de shell/CLI | RTK global + Codex best-effort | Sem hook RTK automático no Codex | adiar | `ARCHITECTURE.md:554-560`, `AGENTS.md:149-155` | I comando; O saída compacta; C baixo; R médio |
| `context` | Contexto injetado no agente | Synapse budget na engine | Sem política Elpis própria | adiar | `.codex/skills/synapse/references/brackets.md:79-100` | I prompt; O contexto; C médio; R médio |
| `mcp_tool_call` | Chamadas MCP/tools externas | Consulta dirigida em workflows | Sem limite ou contrato central | implementar agora | `ARCHITECTURE.md:303-315` | I fonte; O resposta mínima; C alto; R alto |
| `model_routing` | Escolha de modelo por tarefa | Exemplo em `squad-chief` | Não é convenção Elpis | não fazer | `.codex/agents/squad-chief.toml:505` | I tarefa; O modelo; C variável; R alto |
| `cache_snapshot` | Estado intermediário para delta/cache | Leitura e snapshot transitório do estado atual em updates | Sem cache/snapshot persistente de tool calls | adiar | `workflows/connections/atualizar-kb.yaml:118-138` | I estado; O delta; C médio; R médio |
| `telemetry` | Métricas de uso/economia | RTK tem métricas locais | Sem telemetry Elpis | adiar | `ARCHITECTURE.md:559` | I eventos; O métricas; C médio; R privacidade |
| `documentation` | Regras e memória canônica | KB `token-economy` v2 existe | Maturar e operacionalizar via task/workflow/command | implementar agora | `kb/token-economy/` | I evidência; O regra; C baixo; R baixo |
| `hooks` | Interceptores automáticos | Hooks Codex para Synapse/Git authority | Hook RTK automático no Codex ausente | não fazer | `.codex/hooks.json:3-23` | I evento; O ação; C alto; R alto |
| `scripts` | Auditores/conversores locais | Scripts de paridade | Sem auditor economy | adiar | `.codex/tools/build-agents-md.cjs:13-28` | I repo; O relatório; C médio; R médio |
| `commands` | Entrypoints humanos | `connections:auditar-token-economy` existe como command público; status `operacional` | Maturar uso contínuo e evitar bypass da task interna | implementar agora | `.claude/commands/connections/auditar-token-economy.md`, `.codex/prompts/connections-auditar-token-economy.md` | I demanda; O rotina; C baixo; R médio |
| `workflows` | Orquestração declarativa | `auditar-token-economy` existe como workflow público read-only; status `operacional` | Maturar uso contínuo e evidências de execução recorrente | implementar agora | `workflows/connections/auditar-token-economy.yaml`, `workflows/connections/define/DEFINE_auditar-token-economy.md` | I processo; O gates; C baixo; R médio |
| `agents` | Owners executores | `elpisArk` guarda a layer; `elpisSpencer` designado (pilar *conectar*) | `elpisSpencer` ainda não existe em disco — nascimento gated no `criar-agente` (3.1b) | adiar | `kb/roteamento/concepts/camada-de-orquestracao.md`, `workflows/connections/criar-agente.yaml` | I decisão; O rota; C baixo; R médio |
| `kbs` | Memória on-demand | Registry existe | `token-economy` madura para v2 (guarda anti-Spencer revogada) | implementar agora | `kb/_index.yaml` | I domínio; O referência; C baixo; R baixo |

---

## Leitura das decisões

`operacional` descreve estado corrente em **Cobertura atual**; não é decisão
arquitetural nem substitui o diagnóstico da auditoria.

| Decisão | Significado |
|---------|-------------|
| implementar agora | Cabe em KB/política v2 sem blast radius alto |
| adiar | Requer estabilizar política, task ou evidência antes |
| não fazer | Risco supera retorno nesta fase ou viola escopo |

---

## Fatos provados vs inferências

| Tipo | Exemplos |
|------|----------|
| Fato provado | RTK documentado, Synapse budget espelhado, hooks Codex existentes sem hook RTK automático, KB `token-economy` existente. A **designação** do `elpisSpencer` como owner (pilar *conectar*) é doutrina ratificada (5 pilares). |
| Inferência | Necessidade futura de auditor script, evidências de uso recorrente. Pendente é só a **existência em disco** do Spencer (gate técnico: `criar-agente`, 3.1b). |

## Relacionados

- [RTK](rtk.md)
- [MCP/tool-call economy](mcp-tool-call-economy.md)
- [Context budget](context-budget.md)
- [Decision matrix](../patterns/decision-matrix.md)
