# DEFINE: Criação de Task

> Define como o elpisArk cria uma task Orison no formato do molde — elicitando requisitos (incluindo se a task é ponto de entrada ou interna), usando Notion-first quando o contexto de domínio vive no Notion ou fonte local-KB/técnica quando a task é interna repo-native, validando contra o molde de Task, ramificando para command Claude Variante C quando a task é invocável e sempre derivando o prompt Codex da task.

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
| **MUST** | Preservar Notion-first para contexto de domínio e aceitar `local_kb_source`/`technical_fallback` só como exceção controlada para task técnica interna |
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
- [ ] 100% dos fallbacks locais/técnicos declaram fonte local, ausência de Notion canônico, fatos/inferências e ferramentas permitidas/proibidas

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Task interna sem contexto | Distrito `interno`, `precisa_contexto_dominio: false` | O elpisArk conduz o workflow | Gera a task no molde + prompt Codex `*-task`, sem command Claude e sem tocar o Notion |
| AT-002 | Task ponto de entrada | Distrito `ponto-de-entrada` | O elpisArk gera a task | Gera a task + command Claude Variante C apontando à task + prompts Codex; registra ambos |
| AT-003 | Task que precisa de domínio, fonte indisponível | `precisa_contexto_dominio: true`, ID dirigido não retorna | O elpisArk consulta (step 2) | Reporta a falha de fonte e pede decisão — não inventa o conteúdo |
| AT-004 | Paridade Codex falha | A task existe, mas `/prompts:{depto}-{verbo-objeto}-task` não existe | O elpisArk roda o step Codex | Bloqueia conclusão até rodar conversor e auditoria com sucesso |
| AT-005 | Task técnica interna com KB local | Distrito `interno`, `source_mode: local_kb_source`, `requires_kb: token-economy` | O elpisArk conduz o workflow | Não consulta Notion como fonte de conteúdo; gera task read-only com fonte `kb/token-economy`, fatos/inferências separados, ferramentas permitidas/proibidas e quality gate |

> AT-001 é obrigatório. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- Não cria o agente que executa a task (workflow separado, já existente)
- Não cria o workflow que encadeia a task (workflow separado — `connections-criar-workflow`)
- Não escreve conteúdo/autoria da task no Notion. A task lê Notion quando este é fonte de conteúdo; catalogação no inventário Notion é espelho best-effort do ativo local.
- Não valida a task em execução real — apenas gera e registra; o agente testa ao executar

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Técnica | Consulta ao Notion é tool call DIRIGIDA por ID, nunca busca aberta, e CONDICIONAL | O step 2 só roda se a task precisa de contexto de domínio |
| Técnica | `local_kb_source`/`technical_fallback` é exceção, não conveniência | Só para task técnica, operacional, Connections-native ou repo-native, com fonte local declarada e ausência de Notion canônico |
| Técnica | Fallback local exige evidência e separação epistemológica | A task resultante declara `requires_kb` ou equivalente, path/linha quando possível, fato provado vs inferência, ferramentas permitidas/proibidas e quality gate |
| Técnica | Critérios de Aceite leves (regra de diluição do molde de Task) | NFR/Clarity/estratégia ficam no Workflow, não na Task |
| Técnica | `dependencies.tasks` da task = pré-requisitos (M4) | Semântica distinta do `dependencies.tasks` do agente (capacidades) |
| Processo | A pergunta de distrito é obrigatória | Sem ela, não há critério para gerar (ou não) o command |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `tasks/{depto}/{verbo-objeto}.md` (+ `.claude/commands/{depto}/{verbo}.md` se ponto de entrada) + `.codex/prompts/{depto}-{verbo-objeto}-task.md` sempre | Task flat em `tasks/`; command em subpasta de namespace; prompt Codex é superfície derivada |
| **KB Domains relevantes** | `tasks/_template/_TEMPLATE-task.md` (molde de validação) | O molde é a fonte da estrutura e da regra de diluição |
| **Fonte de verdade (Notion-first)** | ID dirigido — CONDICIONAL (só se a task precisa de contexto de domínio) | Resolução de ID via `kb/backlog-notion`; sem varredura |
| **Fonte local/técnica** | KB local, repo, discovery, workflow, config, hook, script, CLI, MCP ou output de auditoria | Exceção para task técnica interna/repo-native sem Notion canônico necessário |
| **Impacto em sistemas externos** | Leitura condicional + catalogação best-effort | Lê o Notion só quando necessário; inventário Notion espelha o ativo local e não é fonte de autoria |

**Por que esta seção importa:**
- **Localização** → a task é gravada onde o agente a referencia por path em `dependencies.tasks`
- **Distrito** → decide se o ativo vira command Claude (`/`) ou interno; protege o namespace de commands
- **Codex derivado** → toda task ganha prompt `*-task`; isso não promove task interna a command público no Claude Code
- **Fonte local** → tasks técnicas podem nascer de KB/repo quando a fonte técnica correta já está versionada
- **Molde** → a regra de diluição mantém a task leve e o peso estratégico no Workflow

> **Nota sobre o command da task ponto-de-entrada:** a Variante C foi canonizada apontando o agente condutor a um **workflow** nomeado. Uma task ponto-de-entrada aponta a uma **task** — generalização menor (ativo nomeado = task OU workflow). Registrada como questão aberta abaixo; não bloqueia.

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion (bridge MCP) | Fonte de conteúdo quando `notion_source`; espelho de inventário quando cataloga | Leitura por ID dirigido — CONDICIONAL; catalogação best-effort via `catalogar-ativo` | Sem SLA formal; se a leitura obrigatória falha, pedir decisão (AT-003); se catalogação falha, ativo local correto permanece |
| Repo/KB local | Fonte técnica excepcional | Leitura local/auditoria, com path/linha quando possível | Usar só quando Notion não é fonte canônica necessária |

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
| source_mode | User Input / Workflow | `notion_source` (default), `local_kb_source` ou `technical_fallback` | Sim |
| precisa_contexto_dominio | User Input | boolean | Sim |
| dependencies_tasks | User Input | lista de paths (pré-requisitos) | Não |
| notion_source_id | User Input | UUID dirigido | Sim se `source_mode=notion_source` e precisa contexto |
| requires_kb | User Input / Workflow | domínios KB locais | Sim quando a fonte primária é KB local |
| local_source_refs | User Input / Workflow | paths, comandos, discovery, logs ou auditorias | Sim em `local_kb_source`/`technical_fallback` |
| notion_absent_reason | User Input / Workflow | justificativa curta | Sim em `local_kb_source`/`technical_fallback` |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | Nem toda task precisa de contexto de domínio do Notion | Consulta desnecessária gasta tool calls e ruído | [x] |
| A-002 | O molde de Task é a fonte da estrutura e da regra de diluição | A task pode inflar Critérios de Aceite sem perceber | [x] |
| A-003 | O distrito é decidível na elicitação (operador sabe se é ponto de entrada) | Command gerado ou omitido sem critério | [x] |
| A-004 | Algumas tasks técnicas internas têm fonte primária correta no repo/KB local | Sem fallback, seriam forçadas a Notion falso ou bloqueadas sem necessidade | [x] |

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
| 1.2 | 2026-07-08 | Codex | Acrescenta fonte local-KB/técnica como exceção controlada e separa Notion fonte de conteúdo de Notion inventário |

---

## Next Step

**Pronto para:** executar `workflows/connections/criar-task.yaml`

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions não-bloqueantes. ✅ Ambas atendidas.
