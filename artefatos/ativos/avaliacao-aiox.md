# Avaliação da maquinaria AIOX 5.4.1 para a Elpis

> Avaliação de 2026-10-13, feita contra o Gate A Palantir (sobretudo DR-03, DR-05 e DR-06). Fontes: auditoria do runtime por Codex com evidência por arquivo e linha (`core/` e `workflow-intelligence/`, `monitor/`), classificação de moldes e dados de produto por Estagiário, e levantamento direto por Claude Code de tasks, scripts, CLI e padrões documentais. Referência para a conversão (`~/Palantir/plano-conversao-umbrella.md`); não altera a engine.

## Veredito

O AIOX é um framework de desenvolvimento de software orientado a stories. **Não é, e não vira por configuração, o motor da Orison** descrito em MAP-GA-03-G: nenhuma das responsabilidades do motor está implementada por inteiro — identidade estável independente de arquivo, Function sem escrita, Action Contract, risk tier, Authority Contract, mutação governada, reconciliação, revalidação semântica, audit da cadeia proposta → autorização → execução → efeito e lifecycle governado.

Até ser descartado, ele tem três papéis na Elpis:

1. **Toolkit da função Engenharia** (DR-05, DC-GA-093): os agentes `architect`, `dev`, `qa` e `devops`, com SDC, spec pipeline e QA loop, servem à construção de software — código de clientes e o próprio motor da Elpis. Fica na engine, intocado e atualizável.
2. **Biblioteca de padrões** para o motor nativo da Elpis: mecanismos extraídos e corrigidos (ADAPTAR).
3. **Utilitários** reaproveitáveis como estão (APROVEITAR).

O motor da Orison é construído de forma nativa na conversão, extraindo padrões daqui, não configurando o runtime do AIOX.

## Achados que impedem uso direto

O runtime de execução tem semântica permissiva ou quebrada, o que contradiz F-GA-03-14 (a representação não pode mentir sobre a realidade):

- `orchestration/parallel-executor`: inicia todas as tarefas antes do limitador e conta falhas como sucesso (lê `result.result` de `Promise.allSettled`). Verificado.
- `execution/wave-executor`: construção padrão quebrada (`WaveAnalyzer is not a constructor`).
- Defaults que aprovam: `gate_approved` nasce verdadeiro, item manual de checklist passa sozinho, check desconhecido passa, G5 libera em erro ou timeout.
- Sucesso simulado quando não há executor (`AgentInvoker`, autonomous build loop, wave executor).
- Rollback declara sucesso sem conferir o retorno; eventos falham em silêncio.
- `subagent-dispatcher` chama o Claude com `--dangerously-skip-permissions`.
- Estado espalhado em `.aiox/`, `docs/stories/` e `plan/`, sem escrita atômica em vários escritores.

Na ativação, os agentes AIOX mantidos são carregados por prompt; o JavaScript da engine só roda em comandos específicos (build autônomo, worktree, recuperação).

## APROVEITAR — utilitários como estão

| Peça | Uso na Elpis |
|---|---|
| `core/execution/rate-limit-manager` | Chamadas a APIs externas (bindings), só em operações idempotentes |
| `core/ids/circuit-breaker` | Contenção de falhas de serviços externos |
| `core/errors` (núcleo) | Erro estruturado com categoria, severidade e retryability |
| `core/config/config-cache`, `merge-utils` | Cache com TTL e merge de configuração |

## ADAPTAR — padrões para o motor e os meta-workflows

| Padrão | Origem no AIOX | Destino na Elpis | Âncora no Gate A |
|---|---|---|---|
| **Ciclo de vida de ativos** | tasks `create-agent/task/workflow`, `modify-*`, `deprecate-component`, `propose-modification`, `validate-agents/workflow`; scripts `transaction-manager`, `rollback-manager`, `backup-manager` | Meta-workflows `criar-*`, `atualizar-*` e `depreciar-*`, com transação local e rollback verificado | DC-GA-061, F-GA-03-19, HP-GA-021 |
| **Registro, relações e impacto** | `core/ids` (registry-loader, decision engine REUSE > ADAPT > CREATE, framework-governor com impacto transitivo); `asset-inventory`, `component-search` | Registro de ativos com ID estável e Three-Axis Model; checagem de reuso antes de criar; impacto alimentando o alcance do risk tier | DC-GA-050, DC-GA-113, DC-GA-101/125 |
| **Risco e aprovação de mudança** | `modification-risk-assessment`, `dependency-impact-analyzer`, `approval-workflow`, quality-gates `human-review`/`signoff` | Risk tier (reversibilidade × alcance) e direito APPROVE nos meta-workflows | DC-GA-053, 055, 056; PG-GA-03-07 |
| **Guardas técnicas** | `core/permissions` (operation, path, prompt, ssrf guards, dispatch-governance); hook `enforce-git-push-authority` | Pré-condições técnicas em hooks `PreToolUse`; prompt-guard para intents automatizados. Permissão técnica não é autoridade | F-GA-03-09, DC-GA-057, DC-GA-098 |
| **Execução declarativa** | `workflow-orchestrator`, `condition`/`gate-evaluator`, `sdc/wave-plan` (DAG com bloqueio transitivo), `wave-analyzer`, executor injetável | Condução dos Execution Workflows YAML com DEFINE como gate e `despachar` como transporte; gates sem default permissivo | DC-GA-070, DC-GA-080 |
| **Estado e retomada** | `context-manager` (handoffs), `session-state`, `build-state` (checkpoints), `agent-immortality` (deltas e fila de retomada), `lock-manager` | `resume.state_file` dos workflows, handoffs entre workflows, serialização de mutações | WORKFLOW_CONTRACTS (handoffs) |
| **Proveniência e audit** | `sdc/story-meta` (revisor, revisão, veredito, waiver), signoffs, `core/events`, `monitor/` hooks | History/audit proporcional ao risco, vinculado à versão exata do ativo e ao principal | DC-GA-060 |
| **Aprendizado de campo** | `gotchas-memory`, `workflow-intelligence/learning`, `pattern-extractor`, `gotchas-documenter` | Registro de aprendizado L1–L2 e sinais de reuso para promoção | DC-GA-099, 100, 102 |
| **Decisão de executor** | `docs/standards/EXECUTOR-DECISION-TREE` (Agente, Worker, Humano, Clone) | Classificação de trabalho por codificabilidade: Worker ≈ classe A; Agente ≈ B–C; Humano ≈ D–E. Clone descartado | DC-GA-094, 095, 110 |
| **Integridade** | `doctor`, `health-check`, `validate-agents`, `template-validator`, `yaml-validator`, `repair-agent-references` | Verificador de ativos da Elpis: IDs do Gate citados existem, KBs e tasks referenciadas resolvem | — |
| **Contexto por gatilho** | `core/synapse` | Roteador de KB (`artefatos/ativos/padrao-synapse.md`) | — |

## DESCARTAR — fora da inteligência Orison

Permanecem na engine, dormentes, para a função Engenharia; não entram no motor nem nos novos ativos:

- **Orquestração e execução de desenvolvimento:** master orchestrator, Bob, `workflow-executor`, build e autonomous loop, `semantic-merge-engine`, `execution/parallel-executor` (consenso textual entre LLMs), ciclo SDC, quality gates de código, IDS G1–G4, `workflow-intelligence` (sugestões de próximo comando), code-intel, graph-dashboard.
- **Personas por cargo:** `pm`, `po`, `sm`, `analyst`, `ux-design-expert`, `data-engineer`, `aiox-master`, `squad-creator`, agent-teams e squads (preservados na tag `base-pre-reforma`). DC-GA-110 descarta agentes espelhando cargos; o AIOX é exatamente esse modelo.
- **Formato de agente AIOX:** YAML de activation-instructions, greeting, comandos `*`, Voice DNA, tier system, Agent Personalization Standard (persona stacking). Os agentes Orison seguem os moldes v2/v3, definidos por contrato, ferramentas e contexto.
- **Integrações e MCP do AIOX:** registro de ferramentas (`infrastructure/tools`), tasks de MCP via Docker, adaptadores de PM (ClickUp, Jira), provedores de IA, llm-routing, sync de IDE. Conflitam com a política de MCP e segredos da Orison (sem runners dinâmicos, segredos por `secret-run`) ou duplicam o que a Orison já tem (`despachar`, wrappers CLI, `docs/services.md`).
- **Artefatos do próprio AIOX:** registry de workers, Pro e licenciamento, port-denylist, migração de config legada, paleta de cores, Livro de Ouro, Story Template spec.

## Genéricos úteis como insumo

Sem valor de runtime, mas aproveitáveis como insumo de KB ou molde: `elicitation-methods`, `brainstorming-techniques`, `roi-calculation-guide` (próximo de I/O/C/R), templates de `project-brief`, `market-research` e `competitor-analysis` (subordinados à Selection Function da DR-01), tasks `advanced-elicitation` e `create-deep-research-prompt`, e a especificação de quality gates em camadas. `execute-checklist` já existe como skill (`checklist-runner`).

## Constituição AIOX × Orison

| Artigo AIOX | Relação |
|---|---|
| I · CLI First | Alinhado ao ambiente da Orison |
| II · Agent Authority (push exclusivo do @devops) | Vale dentro dos agentes AIOX; nas sessões principais a autoridade de push é do Nobel |
| III · Story-Driven, V · Quality First | Só para a função Engenharia |
| IV · No Invention | Alinhado à regra de fidelidade ao Gate A |
| XI · Squad-First Portability (fonte única → projeções) | Alinhado: `AGENTS.md` canônico e skills com fonte única |
| XII · Model Governance (orçamento, vínculo, varredura de injeção) | Relevante para automações e despachos sem supervisão; prompt-guard como candidato |

## Decisões de Nobel (13/10/2026)

1. O AIOX é o **espelho de padrões** da Elpis: nada é usado exatamente como está. Os padrões são extraídos para a `elpis-core`, o núcleo nativo, e o AIOX é descartado depois.
2. Até lá, `.aiox-core/` e suas projeções não são editados; os agentes `architect`, `dev`, `qa` e `devops` seguem disponíveis para desenvolvimento de software.
3. Todas as regras de `.claude/rules/` e `.codex/rules/` foram removidas: eram compensação para modelos antigos. As convenções que importam (segredos) foram para o `AGENTS.md`.
4. Na conversão, o Codex extrai os padrões da tabela ADAPTAR para a `elpis-core`, com semântica de falha estrita (nada de sucesso simulado ou default que aprova); Claude Code revisa.
