# Workflows — Orison

Documentos declarativos de orquestração. Cada arquivo descreve uma sequência de agentes, tasks e gates que executa um processo de negócio Orison.

---

## Modelo de execução

Workflows Orison são **documentos declarativos lidos por agentes** — não há motor automático que os interpreta. Um agente orquestrador (tipicamente `@elpisArk` ou um agente de departamento) lê o YAML e conduz a sequência passo a passo.

Isso é diferente do motor ADE do `.aiox-core`, que usa hardcoded paths internos. Os workflows desta pasta existem fora dessa engine por design — são a camada de orquestração *da Orison*, não da engine genérica.

---

## Os workflows da Elpis hoje

A maquinaria *developer* da Elpis — workflows que constroem e atualizam inteligência, conduzidos pelo elpisArk — vive em `workflows/connections/`, organizada em dois eixos:

| Eixo | Workflows | O que fazem |
|------|-----------|-------------|
| **Criação** | `criar-agente` · `criar-kb` · `criar-task` · `criar-workflow` | Partem do zero: elicitam, destilam a fonte (Notion, ID dirigido), validam contra o molde, geram o ativo e sincronizam superfícies Codex derivadas quando aplicável. |
| **Atualização** | `atualizar-kb` · `atualizar-agente` | Partem de um ativo existente: leem o estado atual, determinam o delta (entra/sai/permanece), corrigem só o obsoleto. |
| **Roteamento** | `roteamento` | Transversal: o elpisArk decide quem executa cada demanda. |

Os meta-workflows de criação são invocáveis diretamente no Claude Code: `/connections:criar-agente`, `/connections:criar-kb`, `/connections:criar-task`, `/connections:criar-workflow`. Os workflows de atualização permanecem internos, conduzidos pelo elpisArk. A descrição completa dos eixos está em `ARCHITECTURE.md` §5.

**Workflow ponto de entrada → command Variante C + prompt Codex derivado.** Quando um workflow é uso diário (distrito "ponto de entrada"), ele ganha um command Claude na **Variante C** do molde de command — um shim mínimo que ativa o agente condutor e o aponta ao workflow nomeado. Workflows internos não ganham command Claude, mas ainda podem ter prompt Codex derivado para paridade/auditoria (`/prompts:{depto}-{processo}`) quando passam pelos conversores.

---

## DEFINE: pré-requisito obrigatório

Todo workflow referencia um documento DEFINE via o campo `define_ref`. Antes de executar qualquer workflow, o DEFINE correspondente deve existir e ter **Clarity Score ≥ 12/15**.

```yaml
# No workflow YAML:
define_ref: "workflows/{departamento}/define/DEFINE_{processo}.md"
```

O agente orquestrador **carrega o DEFINE completo** antes do primeiro step — colocando em contexto o Problem Statement, Acceptance Tests (Given/When/Then), Constraints e Integrações. Steps individuais declaram `define_sections:` para indicar quais seções do DEFINE consomem ativamente.

### O gate de Clarity Score

O DEFINE tem um Clarity Score Breakdown: 5 elementos pontuados de 0 a 3 (Problem, Users, Goals, Success, Scope). Soma máxima: 15.

**Regra:** `Clarity Score < 12 → workflow bloqueado.`

O agente não executa o workflow até que o DEFINE atinja 12/15. Se o score for insuficiente, o agente abre as perguntas em "Open Questions" do DEFINE e elicita clarificação antes de prosseguir. Este gate implementa o princípio I/O/C/R da Orison — nenhuma ação sem Input claro.

### Onde os DEFINEs vivem

```
workflows/
└── {departamento}/
    ├── {processo}.yaml          ← workflows reais (sem prefixo no nome)
    └── define/
        └── DEFINE_{processo}.md ← DEFINEs reais, lado a lado
```

O molde para criar novos DEFINEs está em `template/define/_TEMPLATE-define.md`.

---

## Convenção de nome

| Tipo | Padrão | Exemplo |
|------|--------|---------|
| Intra-departamento | `workflows/{departamento}/{processo}.yaml` | `workflows/aquisicao/pipeline-outbound.yaml` |
| Cross-department | `workflows/x/{processo}.yaml` | `workflows/x/closing-faturamento.yaml` |

Departamentos: `tatico` · `aquisicao` · `projetos` · `controladoria` · `connections`

O departamento é o **folder**; o nome do arquivo não repete o prefixo. O `id:` lógico dentro do YAML mantém a forma `{departamento}-{processo}` (identidade ≠ path).

---

## Tipos de workflow

### Intra-departamento (`workflows/{dept}/{processo}.yaml`)

Orquestra steps dentro de um único departamento. A seção `cross_department` é **omitida**.

Exemplos:
- `workflows/tatico/desenvolvimento-produto.yaml` — ciclo de desenvolvimento interno
- `workflows/aquisicao/qualificacao-leads.yaml` — pipeline de qualificação
- `workflows/projetos/onboarding-cliente.yaml` — onboarding de novo cliente
- `workflows/controladoria/fechamento-mensal.yaml` — processo de fechamento

### Cross-department (`workflows/x/{processo}.yaml`)

Orquestra uma transferência formal de contexto e responsabilidade entre departamentos. Requer a seção `cross_department` com o `handoff_schema` preenchido.

Exemplos:
- `workflows/x/closing-faturamento.yaml` — Aquisição entrega dados financeiros do cliente fechado para Controladoria
- `workflows/x/entrega-milestone.yaml` — Projetos entrega resultado de etapa para Controladoria faturar
- `workflows/x/requisicao-tatico.yaml` — qualquer departamento solicita recurso ao Tático

---

## Relação com os outros moldes

```
KB → Agente → Task → Skill → [Workflow] → Command
                                  ↑
                             este diretório
```

| Molde | Relação com Workflow |
|-------|----------------------|
| **KB** | Contexto de domínio que os agentes consultam durante os steps |
| **DEFINE** | Pré-requisito obrigatório; carregado via `define_ref` antes do primeiro step |
| **Agente** | Executor declarado no campo `agent:` de cada step |
| **Task** | Instrução atômica declarada no campo `task:` de cada step |
| **Skill** | Documentada em `skill_context:` (informativo) — carregada pelo agente, não pelo workflow |
| **Command** | Invoca o workflow a partir de uma instrução do usuário no Claude Code |
| **Prompt Codex** | Shim derivado em `.codex/prompts/`, invocado como `/prompts:{nome}` quando `CODEX_HOME=$(pwd)/.codex` |

---

## Pré-requisitos antes de executar um workflow

1. **DEFINE existe e tem Clarity Score ≥ 12/15** — o campo `define_ref` aponta para este arquivo; o agente o carrega antes do primeiro step. Clarity Score < 12 bloqueia a execução.
2. **Tasks referenciadas existem** — verifique que cada `task:` tem o arquivo correspondente em `tasks/`.
3. **Agentes disponíveis** — os agentes declarados nos steps estão configurados em `.claude/agents/`.
4. **Para x-workflows:** seção `cross_department` preenchida com `handoff_schema` completo.

---

## Estrutura da pasta

```
workflows/
├── README.md                            # este arquivo
├── template/
│   ├── _TEMPLATE-workflow.yaml          # molde de workflow — copie para criar novo workflow
│   └── define/
│       └── _TEMPLATE-define.md          # molde de DEFINE — copie para criar novo DEFINE
└── {departamento}/                      # ex: connections/, aquisicao/, x/
    ├── {processo}.yaml                  # workflows reais (sem prefixo no nome)
    └── define/
        └── DEFINE_{processo}.md         # DEFINEs reais, lado a lado
```

---

## Como criar um novo workflow

1. Crie o DEFINE: copie `template/define/_TEMPLATE-define.md` para `workflows/{departamento}/define/DEFINE_{processo}.md`
2. Preencha o DEFINE até Clarity Score ≥ 12/15 e Status = "Pronto para Execução"
3. Copie `template/_TEMPLATE-workflow.yaml` para `workflows/{departamento}/{processo}.yaml`
4. No workflow, aponte `define_ref:` para o DEFINE criado
5. Preencha (ou remova) cada seção do workflow conforme o processo
6. Valide que todas as tasks referenciadas existem em `tasks/`
7. Para x-workflows: preencha a seção `cross_department` com o schema de handoff
8. Regenerate a camada Codex derivada: `node .codex/tools/convert-claude-commands.cjs`
9. Valide paridade: `node .codex/tools/audit-codex-parity.cjs`

---

> **RTK ativo.** Comandos de shell nesta área passam pelo RTK (Rust Token Killer) — compressão de output ~60-90% via hook global. Detalhes na seção "RTK — Compressão de Output" do `.claude/CLAUDE.md` e do `AGENTS.md` na raiz. `rtk gain` mostra a economia.
