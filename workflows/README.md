# Workflows — Orison

Documentos declarativos de orquestração. Cada arquivo descreve uma sequência de agentes, tasks e gates que executa um processo de negócio Orison.

---

## Modelo de execução

Workflows Orison são **documentos declarativos lidos por agentes** — não há motor automático que os interpreta. Um agente orquestrador (tipicamente `@aiox-master` ou um agente de departamento) lê o YAML e conduz a sequência passo a passo.

Isso é diferente do motor ADE do `.aiox-core`, que usa hardcoded paths internos. Os workflows desta pasta existem fora dessa engine por design — são a camada de orquestração *da Orison*, não da engine genérica.

---

## DEFINE: pré-requisito obrigatório

Todo workflow referencia um documento DEFINE via o campo `define_ref`. Antes de executar qualquer workflow, o DEFINE correspondente deve existir e ter **Clarity Score ≥ 12/15**.

```yaml
# No workflow YAML:
define_ref: "workflows/define/DEFINE_{PROCESSO}.md"
```

O agente orquestrador **carrega o DEFINE completo** antes do primeiro step — colocando em contexto o Problem Statement, Acceptance Tests (Given/When/Then), Constraints e Integrações. Steps individuais declaram `define_sections:` para indicar quais seções do DEFINE consomem ativamente.

### O gate de Clarity Score

O DEFINE tem um Clarity Score Breakdown: 5 elementos pontuados de 0 a 3 (Problem, Users, Goals, Success, Scope). Soma máxima: 15.

**Regra:** `Clarity Score < 12 → workflow bloqueado.`

O agente não executa o workflow até que o DEFINE atinja 12/15. Se o score for insuficiente, o agente abre as perguntas em "Open Questions" do DEFINE e elicita clarificação antes de prosseguir. Este gate implementa o princípio I/O/C/R da Orison — nenhuma ação sem Input claro.

### Onde os DEFINEs vivem

```
workflows/
└── define/
    └── DEFINE_{PROCESSO}.md    ← DEFINEs reais ficam aqui
```

O molde para criar novos DEFINEs está em `_template/_TEMPLATE-define.md`.

---

## Convenção de nome

| Tipo | Padrão | Exemplo |
|------|--------|---------|
| Intra-departamento | `{departamento}-{processo}.yaml` | `aquisicao-pipeline-outbound.yaml` |
| Cross-department | `x-{processo}.yaml` | `x-closing-faturamento.yaml` |

Departamentos: `tatico` · `aquisicao` · `projetos` · `controladoria`

---

## Tipos de workflow

### Intra-departamento (`{dept}-{processo}.yaml`)

Orquestra steps dentro de um único departamento. A seção `cross_department` é **omitida**.

Exemplos:
- `tatico-desenvolvimento-produto.yaml` — ciclo de desenvolvimento interno
- `aquisicao-qualificacao-leads.yaml` — pipeline de qualificação
- `projetos-onboarding-cliente.yaml` — onboarding de novo cliente
- `controladoria-fechamento-mensal.yaml` — processo de fechamento

### Cross-department (`x-{processo}.yaml`)

Orquestra uma transferência formal de contexto e responsabilidade entre departamentos. Requer a seção `cross_department` com o `handoff_schema` preenchido.

Exemplos:
- `x-closing-faturamento.yaml` — Aquisição entrega dados financeiros do cliente fechado para Controladoria
- `x-entrega-milestone.yaml` — Projetos entrega resultado de etapa para Controladoria faturar
- `x-requisicao-tatico.yaml` — qualquer departamento solicita recurso ao Tático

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
| **Command** | Invoca o workflow a partir de uma instrução do usuário |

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
├── README.md                        # este arquivo
├── _template/
│   ├── _TEMPLATE-workflow.yaml      # molde de workflow — copie para criar novo workflow
│   └── _TEMPLATE-define.md          # molde de DEFINE — copie para criar novo DEFINE
├── define/
│   └── DEFINE_{PROCESSO}.md         # DEFINEs reais ficam aqui
└── {workflows reais aqui}
```

---

## Como criar um novo workflow

1. Crie o DEFINE: copie `_template/_TEMPLATE-define.md` para `workflows/define/DEFINE_{PROCESSO}.md`
2. Preencha o DEFINE até Clarity Score ≥ 12/15 e Status = "Pronto para Execução"
3. Copie `_template/_TEMPLATE-workflow.yaml` para `workflows/{nome}.yaml`
4. No workflow, aponte `define_ref:` para o DEFINE criado
5. Preencha (ou remova) cada seção do workflow conforme o processo
6. Valide que todas as tasks referenciadas existem em `tasks/`
7. Para x-workflows: preencha a seção `cross_department` com o schema de handoff
