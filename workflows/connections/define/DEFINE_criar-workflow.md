# DEFINE: Criação de Workflow

> Define como o elpisArk cria um workflow Orison + seu DEFINE par — elicitando o processo e o distrito (ponto de entrada vs interno), gerando o DEFINE primeiro (Clarity ≥ 12), então o workflow no molde respeitando as costuras (define_ref correto, agente flat, define_sections válidos), ramificando para command Claude Variante C quando o workflow é invocável e sempre derivando o prompt Codex do workflow.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `criar-workflow` |
| **Data** | 2026-06-22 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 14/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/criar-workflow.yaml` |

---

## Problem Statement

A Elpis precisa de workflows reais — processos multi-step declarativos que o elpisArk conduz. Criá-los à mão é arriscado: o workflow pode referenciar um DEFINE que não existe ou está fraco (`define_ref` quebrado, Clarity < 12), apontar agentes em subpastas que o runtime não escaneia (não-flat), ou usar `define_sections` fora do vocabulário válido do DEFINE — falhas silenciosas que só aparecem em runtime. Além disso, sem decidir o distrito, gera-se (ou não) command Claude sem critério; e sem a camada Codex derivada, o workflow existe na Elpis mas não aparece como `/prompts:*`. O impacto: workflows que não executam, gates de entrada ausentes, poluição (ou lacuna) no namespace de `/`, e lacunas de uso no Codex.

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel (operador) | Decide qual processo orquestrar e seu distrito | Criar workflow à mão é lento e quebra costuras |
| elpisArk | Orquestrador-raiz (metade developer) | Sem processo, gera workflow sobre DEFINE fraco ou com costura violada |
| Agentes executores | Executam os steps em runtime | Recebem workflow que não resolve `define_ref` ou aponta agente não-flat |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Gerar o par `workflows/{depto\|x}/{processo}.yaml` + `workflows/{depto}/define/DEFINE_{processo}.md`, o DEFINE PRIMEIRO |
| **MUST** | O DEFINE gerado atinge Clarity ≥ 12/15 antes de gerar o workflow (gate de entrada do ativo gerado) |
| **MUST** | O workflow respeita as costuras: `define_ref` aponta ao DEFINE (C1), todo agente é flat (C2), `define_sections` ∈ vocabulário válido (M5) |
| **MUST** | Elicitar o DISTRITO e ramificar: ponto de entrada gera command Claude Variante C (forma canônica); interno não gera |
| **MUST** | Regenerar o prompt Codex do workflow (`/prompts:{depto-ou-x}-{processo}`) para todo distrito; se houver command, regenerar também mirror/prompt do command |
| **SHOULD** | Consultar o Notion (ID dirigido) apenas quando o processo precisa de contexto de domínio |
| **COULD** | Sugerir a criação das tasks que os steps referenciam, se ainda não existem |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

- [ ] 100% dos workflows gerados com `define_ref` resolvendo a um DEFINE existente (0 referências quebradas)
- [ ] 100% dos DEFINEs gerados com Clarity ≥ 12/15 antes da geração do workflow
- [ ] 0 agentes não-flat e 0 `define_sections` fora do vocabulário nos workflows gerados
- [ ] 100% dos workflows ponto-de-entrada com command Claude Variante C; 0 commands para workflows internos
- [ ] 100% dos workflows, internos ou ponto-de-entrada, com prompt Codex gerado e `audit-codex-parity` aprovado

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz — workflow interno | Processo bem-definido, distrito `interno`, sem contexto de domínio | O elpisArk conduz o workflow | Gera DEFINE (Clarity ≥12) + workflow com costuras intactas + prompt Codex, sem command Claude |
| AT-002 | Workflow ponto de entrada | Distrito `ponto-de-entrada` | O elpisArk gera o par | Gera DEFINE + workflow + command Claude Variante C apontando ao workflow + prompts Codex; registra |
| AT-003 | DEFINE fraco | O DEFINE gerado fica em Clarity 10/15 | O elpisArk avalia (step 3) | Bloqueia, retorna ao refino do DEFINE — não gera o workflow sobre base fraca |
| AT-004 | Paridade Codex falha | O workflow existe, mas `/prompts:{depto-ou-x}-{processo}` não existe | O elpisArk roda o step Codex | Bloqueia conclusão até rodar conversor e auditoria com sucesso |

> AT-001 é obrigatório. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- Não cria as tasks que os steps do workflow gerado referenciam (`connections-criar-task`)
- Não cria os agentes executores dos steps (`connections-criar-agente`)
- Não escreve no Notion (lê contexto quando precisa; catalogação é rodada deliberada)
- Não executa o workflow gerado — apenas cria e registra o par; a execução é rodada separada

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Técnica | O DEFINE é gerado ANTES do workflow | O workflow referencia o DEFINE via `define_ref` (C1); ordem é obrigatória |
| Técnica | Clarity ≥ 12/15 é gate do ativo gerado | Workflow não nasce sobre DEFINE fraco — retry no refino |
| Técnica | Costuras C1/C2/M5 são lei | `define_ref` resolve, agentes flat, `define_sections` do vocabulário válido |
| Técnica | Consulta ao Notion dirigida por ID e CONDICIONAL | Só roda se o processo precisa de contexto de domínio |
| Processo | A pergunta de distrito é obrigatória | Sem ela, não há critério para gerar (ou não) o command |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `workflows/{depto\|x}/{processo}.yaml` + `workflows/{depto}/define/DEFINE_{processo}.md` (+ command se ponto de entrada) + `.codex/prompts/{depto-ou-x}-{processo}.md` sempre | Par workflow+DEFINE; command em subpasta de namespace; prompt Codex é superfície derivada |
| **KB Domains relevantes** | `workflows/template/_TEMPLATE-workflow.yaml` + `workflows/template/define/_TEMPLATE-define.md` | Moldes-fonte da estrutura e do vocabulário de `define_sections` |
| **Fonte de verdade (Notion)** | ID dirigido — CONDICIONAL (só se o processo precisa de contexto) | Resolução via `kb/backlog-notion`; sem varredura |
| **Impacto em sistemas externos** | Leitura condicional | Lê o Notion só quando necessário; NÃO escreve |

**Por que esta seção importa:**
- **Ordem DEFINE→workflow** → garante `define_ref` resolvendo (C1) e gate de Clarity presente
- **Costuras** → C1/C2/M5 são as falhas silenciosas que este workflow existe para prevenir
- **Distrito** → decide command Claude; protege o namespace de commands
- **Codex derivado** → todo workflow ganha prompt Codex; isso não promove workflow interno a command público no Claude Code

> **Vocabulário válido de `define_sections` (M5):** `problem_statement`, `target_users`, `goals`, `success_criteria`, `acceptance_tests`, `out_of_scope`, `constraints`, `technical_context`, `integracoes_e_dependencias`, `assumptions`, `clarity_score`. Todo `define_sections` de step gerado DEVE pertencer a este conjunto.

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion (bridge MCP) | Fonte de verdade Orison | Leitura por ID dirigido — CONDICIONAL | Sem SLA formal; se a leitura falha quando exigida, pedir decisão (AT-003 análogo) |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| Criar task | Downstream | As tasks que os steps do workflow referenciam | Workflow gerado referencia tasks que talvez não existam ainda |
| Criar agente | Lateral | Os agentes executores dos steps | Steps apontam agentes que podem não existir ainda |
| `backlog-notion` (KB) | Lateral | Resolve ID→página para a consulta condicional | Sem ela, o ID fica hardcoded na consulta |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| escopo_departamental | User Input | intra (depto) \| cross (x-) | Sim |
| processo | User Input | kebab-case | Sim |
| tipo | User Input | sequential\|loop\|conditional\|cross-department | Sim |
| distrito | User Input | ponto-de-entrada\|interno | Sim |
| precisa_contexto_dominio | User Input | boolean | Sim |
| agente_condutor | User Input | nome de agente (default elpisArk) | Não |
| executores | User Input | lista de agentes | Não |
| notion_source_id | User Input | UUID dirigido | Não (só se precisa contexto) |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | O DEFINE deve preceder o workflow para que `define_ref` resolva | `define_ref` quebrado, workflow não executa | [x] |
| A-002 | Os moldes de Workflow e DEFINE são a fonte de estrutura e vocabulário | Workflow foge do molde ou usa `define_sections` inválido | [x] |
| A-003 | Nem todo processo precisa de contexto de domínio do Notion | Consulta desnecessária gasta tool calls e ruído | [x] |
| A-004 | O distrito é decidível na elicitação | Command gerado ou omitido sem critério | [x] |

> Premissas não validadas = riscos ativos.

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Quem + impacto cristalinos (define_ref quebrado, agente não-flat, DEFINE fraco) |
| **Target Users** | 3 | Três usuários com pain points específicos |
| **Goals** | 3 | MUST/SHOULD/COULD priorizados; ordem DEFINE→workflow e costuras são MUST |
| **Success Criteria** | 3 | Quatro critérios numéricos (100/100/0/100) |
| **Scope** | 2 | Out of Scope e Constraints claros; gap menor — tasks/agentes referenciados podem não existir no momento da geração |
| **Total** | **14/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

Nenhuma — pronto para execução.

> A abertura conhecida (o workflow gerado pode referenciar tasks/agentes que ainda não existem) é deliberada: a criação dos ativos referenciados é rodada separada (`connections-criar-task`, `connections-criar-agente`), sugerida em `next_steps`.

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-22 | @elpisArk | Versão inicial — criação de workflow + DEFINE par com costuras C1/C2/M5 e elicitação de distrito |
| 1.1 | 2026-07-03 | Codex | Acrescenta geração/auditoria de prompt Codex para todo workflow, preservando a decisão de command Claude pelo distrito |

---

## Next Step

**Pronto para:** executar `workflows/connections/criar-workflow.yaml`

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions = "Nenhuma". ✅ Ambas atendidas.
