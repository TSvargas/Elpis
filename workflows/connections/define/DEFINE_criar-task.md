# DEFINE: Criação de Task

> Define como o elpisArk cria uma task Orison no formato do molde — elicitando requisitos (incluindo se a task é ponto de entrada ou interna), destilando contexto de domínio do Notion só quando necessário, validando contra o molde de Task, ramificando para command Claude Variante C quando a task é invocável e sempre derivando o prompt Codex da task.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `criar-task` |
| **Data** | 2026-06-22 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 13/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/criar-task.yaml` |

---

## Problem Statement

A Elpis precisa de tasks reais — instruções atômicas, repetíveis e auditáveis que os agentes executam de forma consistente. Hoje seriam escritas à mão, sem garantia de aderência ao molde de Task (Critérios de Aceite leves, `dependencies.tasks` como pré-requisitos, `atomic_layer` correto), e sem decidir conscientemente se a task é ponto de entrada (ganha command Claude) ou interna (sem command). No Codex, a task também precisa nascer com prompt derivado para uso direto/auditoria, mesmo quando for interna no Claude Code. O impacto: tasks inconsistentes, Critérios de Aceite inchados com peso de Workflow, commands criados (ou não) sem critério, e prompts Codex ausentes para ativos que existem na Elpis.

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel (operador) | Decide qual task criar e seu distrito | Criar task à mão é lento e foge do molde |
| elpisArk | Orquestrador-raiz (metade developer) | Sem processo, a task não respeita a diluição (Aceite leve) nem decide o distrito |
| Agente responsável | Executa a task em runtime | Recebe task fora do molde ou com `dependencies.tasks` mal-interpretado |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Gerar `tasks/{depto}/{verbo-objeto}.md` no formato do molde, com Critérios de Aceite leves (pass/fail de conclusão) |
| **MUST** | Elicitar o DISTRITO (ponto-de-entrada vs interno) e ramificar: ponto de entrada gera command Claude Variante C; interno não gera command |
| **MUST** | Regenerar o prompt Codex da task (`/prompts:{depto}-{verbo-objeto}-task`) para todo distrito; se houver command, regenerar também mirror/prompt do command |
| **MUST** | Tratar `dependencies.tasks` como PRÉ-REQUISITOS (M4), distinto do `dependencies.tasks` do agente (capacidades) |
| **SHOULD** | Consultar o Notion (ID dirigido) apenas quando a task precisa de contexto de domínio — não por padrão |
| **COULD** | Sugerir o encadeamento da task em um workflow quando ela compõe um processo maior |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

- [ ] 100% das tasks geradas dentro do molde (naming, `atomic_layer`, Critérios de Aceite leves)
- [ ] 0 Critérios de Aceite com NFR/Clarity/contexto estratégico (peso de Workflow) na task
- [ ] 100% das tasks ponto-de-entrada com command Claude Variante C; 0 commands para tasks internas
- [ ] 100% das tasks, internas ou ponto-de-entrada, com prompt Codex `*-task` gerado e `audit-codex-parity` aprovado
- [ ] 0 consultas ao Notion quando `precisa_contexto_dominio == false`

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Task interna sem contexto | Distrito `interno`, `precisa_contexto_dominio: false` | O elpisArk conduz o workflow | Gera a task no molde + prompt Codex `*-task`, sem command Claude e sem tocar o Notion |
| AT-002 | Task ponto de entrada | Distrito `ponto-de-entrada` | O elpisArk gera a task | Gera a task + command Claude Variante C apontando à task + prompts Codex; registra ambos |
| AT-003 | Task que precisa de domínio, fonte indisponível | `precisa_contexto_dominio: true`, ID dirigido não retorna | O elpisArk consulta (step 2) | Reporta a falha de fonte e pede decisão — não inventa o conteúdo |
| AT-004 | Paridade Codex falha | A task existe, mas `/prompts:{depto}-{verbo-objeto}-task` não existe | O elpisArk roda o step Codex | Bloqueia conclusão até rodar conversor e auditoria com sucesso |

> AT-001 é obrigatório. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- Não cria o agente que executa a task (workflow separado, já existente)
- Não cria o workflow que encadeia a task (workflow separado — `connections-criar-workflow`)
- Não escreve no Notion (a task lê contexto quando precisa; catalogação é rodada deliberada)
- Não valida a task em execução real — apenas gera e registra; o agente testa ao executar

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Técnica | Consulta ao Notion é tool call DIRIGIDA por ID, nunca busca aberta, e CONDICIONAL | O step 2 só roda se a task precisa de contexto de domínio |
| Técnica | Critérios de Aceite leves (regra de diluição do molde de Task) | NFR/Clarity/estratégia ficam no Workflow, não na Task |
| Técnica | `dependencies.tasks` da task = pré-requisitos (M4) | Semântica distinta do `dependencies.tasks` do agente (capacidades) |
| Processo | A pergunta de distrito é obrigatória | Sem ela, não há critério para gerar (ou não) o command |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `tasks/{depto}/{verbo-objeto}.md` (+ `.claude/commands/{depto}/{verbo}.md` se ponto de entrada) + `.codex/prompts/{depto}-{verbo-objeto}-task.md` sempre | Task flat em `tasks/`; command em subpasta de namespace; prompt Codex é superfície derivada |
| **KB Domains relevantes** | `tasks/_template/_TEMPLATE-task.md` (molde de validação) | O molde é a fonte da estrutura e da regra de diluição |
| **Fonte de verdade (Notion)** | ID dirigido — CONDICIONAL (só se a task precisa de contexto de domínio) | Resolução de ID via `kb/backlog-notion`; sem varredura |
| **Impacto em sistemas externos** | Leitura condicional | Lê o Notion só quando necessário; NÃO escreve |

**Por que esta seção importa:**
- **Localização** → a task é gravada onde o agente a referencia por path em `dependencies.tasks`
- **Distrito** → decide se o ativo vira command Claude (`/`) ou interno; protege o namespace de commands
- **Codex derivado** → toda task ganha prompt `*-task`; isso não promove task interna a command público no Claude Code
- **Molde** → a regra de diluição mantém a task leve e o peso estratégico no Workflow

> **Nota sobre o command da task ponto-de-entrada:** a Variante C foi canonizada apontando o agente condutor a um **workflow** nomeado. Uma task ponto-de-entrada aponta a uma **task** — generalização menor (ativo nomeado = task OU workflow). Registrada como questão aberta abaixo; não bloqueia.

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion (bridge MCP) | Fonte de verdade Orison | Leitura por ID dirigido — CONDICIONAL | Sem SLA formal; se a leitura falha quando exigida, pedir decisão (AT-003) |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| Criar agente | Upstream | O agente que referencia a task em `dependencies.tasks` | Sem ele, a task existe mas não tem executor declarado |
| Criar workflow | Lateral | Encadeia a task num processo maior | Task isolada ainda é válida; só não compõe orquestração |
| `backlog-notion` (KB) | Lateral | Resolve ID→página para a consulta condicional | Sem ela, o ID fica hardcoded na consulta |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| departamento | User Input | enum de departamento | Sim |
| verbo_objeto | User Input | kebab-case | Sim |
| responsavel | User Input | nome de agente | Sim |
| atomic_layer | User Input | Organism\|Infrastructure\|Config | Sim |
| distrito | User Input | ponto-de-entrada\|interno | Sim |
| precisa_contexto_dominio | User Input | boolean | Sim |
| dependencies_tasks | User Input | lista de paths (pré-requisitos) | Não |
| notion_source_id | User Input | UUID dirigido | Não (só se precisa contexto) |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | Nem toda task precisa de contexto de domínio do Notion | Consulta desnecessária gasta tool calls e ruído | [x] |
| A-002 | O molde de Task é a fonte da estrutura e da regra de diluição | A task pode inflar Critérios de Aceite sem perceber | [x] |
| A-003 | O distrito é decidível na elicitação (operador sabe se é ponto de entrada) | Command gerado ou omitido sem critério | [x] |

> Premissas não validadas = riscos ativos.

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Quem + impacto claros (task inchada, command sem critério) |
| **Target Users** | 3 | Três usuários com pain points específicos |
| **Goals** | 3 | MUST/SHOULD/COULD priorizados; distrito e diluição são MUST |
| **Success Criteria** | 2 | Quatro critérios numéricos; um depende de julgamento ("peso de Workflow") |
| **Scope** | 2 | Out of Scope e Constraints claros; gap menor — Variante C para task é generalização aberta |
| **Total** | **13/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

- **Variante C para task ponto-de-entrada:** a Variante C foi canonizada apontando a um workflow. Para uma task invocável, o command aponta à task. Resolução mínima proposta (não aplicada): generalizar a redação da Variante C para "workflow OU task nomeado", ou rotear task-ponto-de-entrada para Variante A (operacional, "executar task"). Decidir na revisão de moldes (item 5).

> A abertura não bloqueia: o workflow gera o command apontando à task; só a redação canônica do molde precisa de um ajuste menor.

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-22 | @elpisArk | Versão inicial — criação de task com elicitação de distrito e consulta Notion condicional |
| 1.1 | 2026-07-03 | Codex | Acrescenta geração/auditoria de prompt Codex para toda task, preservando a decisão de command Claude pelo distrito |

---

## Next Step

**Pronto para:** executar `workflows/connections/criar-task.yaml`

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions não-bloqueantes. ✅ Ambas atendidas.
