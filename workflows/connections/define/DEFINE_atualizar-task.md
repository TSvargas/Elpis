# DEFINE: Atualização de Task

> Define como o elpisArk atualiza uma task Orison que JÁ EXISTE — lendo o estado atual ANTES de agir, determinando o delta da ESTRUTURA procedural (passos, critérios, requires) tendo como âncora a INTENÇÃO DE DESIGN (não uma fonte externa), aplicando a v2 no lugar da v1 (substituição versionada) e incrementando a versão. Atualizar não é recriar: é cirúrgico e preserva o que a versão anterior tinha de bom.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `atualizar-task` |
| **Data** | 2026-06-24 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 14/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/atualizar-task.yaml` |

---

## Problem Statement

A Elpis sabe criar tasks e atualizar KBs e agentes, mas não tinha como atualizar tasks. Quando a intenção de design de uma task evolui (um passo precisa mudar, um critério de aceite ficou frouxo, um pré-requisito `requires_tasks`/`requires_kb` mudou), a única opção seria recriar a task do zero — destruindo o que estava calibrado: passos testados, critérios afinados, estrutura validada. Mas há uma distinção de NATUREZA: uma task é ESTRUTURA PROCEDURAL, não conhecimento destilado. Uma KB se atualiza reconciliando com uma fonte externa (o Notion evoluiu); uma task NÃO tem fonte externa de conteúdo — a âncora da atualização é a intenção de design (o que a task deve fazer), trazida pela motivação do operador. Sem um processo cirúrgico que parta da task existente e aplique só o delta, ou as tasks estagnam na v1, ou são recriadas perdendo a calibração. Este workflow é o terceiro do eixo de ATUALIZAÇÃO (criar → usar → atualizar → depreciar).

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel (operador) | Decide qual task atualizar e fornece a motivação (intenção de design) | Sem processo, atualizar é recriar — perde o que estava calibrado |
| elpisArk | Orquestrador-raiz (metade developer) | Tinha o eixo de atualização para KB e agente, mas não para task |
| Agente responsável | Executa a task em runtime | Fica preso à v1 ou recebe uma v2 que perdeu passos válidos |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Ler o estado atual da task (passos, critérios, pre/post-conditions, requires, version) ANTES de determinar o delta |
| **MUST** | Determinar o delta da ESTRUTURA: o que é NOVO (entra), o que ficou OBSOLETO (sai), o que PERMANECE válido (preserva) — ancorado na intenção de design, não em fonte externa |
| **MUST** | Aplicar a v2 no MESMO path (substituição versionada — sem coexistência; git preserva o histórico) |
| **MUST** | Incrementar a versão no Metadata (v_n → v_{n+1}) + atualizar `updated_at` |
| **SHOULD** | Preservar passos, critérios e requires que continuam válidos — corrigir só o delta (cirúrgico) |
| **SHOULD** | Manter os Critérios de Aceite LEVES (checklist pass/fail) — sem inflar para peso de Workflow |
| **COULD** | Apresentar o delta para aprovação antes de aplicar (modo interactive) |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

- [ ] 100% das atualizações leem o estado atual ANTES de determinar o delta (ordem obrigatória)
- [ ] 0 passos/critérios/requires válidos descartados — só sai o que a intenção de design invalida
- [ ] 0 elementos fora do delta tocados (estrutura válida preservada — cirúrgico)
- [ ] 100% das atualizações incrementam a version (v_n → v_{n+1}) e atualizam `updated_at`

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz — refinar passo | Uma task v1 existe e um passo de implementação precisa mudar | O elpisArk conduz o workflow | Lê v1 → delta (novo/obsoleto/permanece) → aplica v2 no mesmo path → incrementa v1→v2 + `updated_at`; demais passos preservados |
| AT-002 | Preservação cirúrgica | A motivação altera só um critério de aceite | O elpisArk determina e aplica o delta | Só o critério-alvo muda; passos, requires e demais critérios PERMANECEM intactos |
| AT-003 | Task inexistente | O path informado não aponta para uma task existente | O elpisArk valida (step 1) | Reporta que não é atualização e aponta `connections-criar-task` — não cria por aqui |
| AT-004 | Eco de reconciliação (requires) | Um `requires_kb` da task mudou de estado (a KB passou a existir) | O elpisArk determina o delta (step 3) | Corrige o requires como parte do delta — modo único, sem virar segundo modo; se exigir tratamento próprio, SINALIZA |

> AT-001 é obrigatório. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- Não cria task do zero (isso é `connections-criar-task`) — atualizar pressupõe um ativo existente
- Não mantém coexistência de versões (v1 e v2 lado a lado) — a v2 substitui; o histórico vive no git
- Não consulta fonte externa (task é estrutura procedural; a âncora é a intenção de design, não o Notion)
- Não vira um segundo modo por causa do eco de reconciliação em requires — mantém modo único; sinaliza se necessário
- Não deprecia nem arquiva a task (isso é o eixo de depreciação, futuro)
- Não embute command (atualizar-task é interno, conduzido pelo elpisArk — como os outros do eixo)

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Processo | Ler o estado atual PRECEDE determinar o delta | Inverter a ordem vira "reescrever a task" e destrói o que é bom |
| Processo | A âncora é a intenção de design, não uma fonte externa | Task não tem Notion para comparar — a motivação do operador é a referência |
| Processo | Modo único — o eco de reconciliação em requires não cria um segundo modo | Se exigir tratamento especial, SINALIZAR, não construir um modo novo |
| Técnica | Substituição versionada no mesmo path | Sem coexistência; o git é o mecanismo de histórico/rollback |
| Técnica | Critérios de Aceite leves (regra de diluição do molde) | NFR/Clarity/contexto estratégico pertencem ao Workflow, não à Task |
| Técnica | A task já nasce com campo `version` (molde revisado — Lacuna J) | O incremento sempre lê e escreve o campo; sem caso legado |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `tasks/{depto}/{verbo-objeto}.md` — mesmo path da v1 (substituição) | A v2 ocupa o lugar; sem `-v2` no nome nem subpasta de versão |
| **KB Domains relevantes** | `tasks/_template/_TEMPLATE-task.md` (molde revisado: `version`, `requires_tasks`, `requires_kb`) | O molde é a referência de forma da v2 |
| **Fonte de verdade** | A INTENÇÃO DE DESIGN (motivação do operador) — NÃO há fonte externa | Task é estrutura procedural; diferente de KB/agente-conteúdo, não consulta o Notion |
| **Impacto em sistemas externos** | Nenhum | Não lê nem escreve no Notion; opera só sobre o arquivo local |

**Por que esta seção importa:**
- **Ordem ler→delta** → o snapshot do estado atual é o que permite o delta; sem ele não há atualização, só recriação
- **Âncora = intenção de design** → task não tem fonte externa; confundir isso levaria a buscar um Notion que não existe para tasks
- **`version` no Metadata** → o incremento é a marca formal de que a task evoluiu (v_n → v_{n+1})

> **Nota sobre a natureza distinta:** task e workflow são ESTRUTURA PROCEDURAL, não conhecimento destilado. O `atualizar-kb` reconcilia com o Notion; o `atualizar-agente` (modo reconciliação) reconcilia com o `_index.yaml`. O `atualizar-task` não tem uma fonte de verdade externa de conteúdo — a âncora é a intenção de design. O eco de reconciliação aparece SÓ quando um `requires_tasks`/`requires_kb` muda de estado no registro; mesmo aí, mantém-se o modo único (corrige o requires como parte do delta), sem inventar um segundo modo.

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| (nenhum) | — | Operação puramente local sobre o arquivo da task | N/A — sem dependência externa |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| Criar task | Upstream | A task v1 que este workflow atualiza | Sem ela, não há o que atualizar (cai em AT-003) |
| Atualizar KB / Criar task | Lateral | Muda o estado de um `requires_kb`/`requires_tasks` que dispara o eco de reconciliação | É o evento que gera o delta nos requires |
| Atualizar workflow | Downstream | Se a task compõe um workflow, o delta pode exigir atualizar o workflow | Sem ele, o workflow fica dessincronizado da task |
| Depreciar task (futuro) | Downstream | Encerra o ciclo de vida quando a task não serve mais | Sem ele, tasks obsoletas não têm saída formal |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| task_path | User Input | path da raiz (`tasks/{depto}/{verbo-objeto}.md`) | Sim |
| motivacao | User Input | texto livre — o que mudou na intenção de design | Sim |
| elemento_alvo | User Input | passos \| criterios \| requires \| inputs-outputs | Não |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | A task a atualizar já existe com campo `version` (molde revisado) | A leitura do estado atual não acha a base / o incremento não tem campo | [x] |
| A-002 | A âncora da atualização é a intenção de design, não uma fonte externa | O agente procuraria um Notion inexistente para tasks | [x] |
| A-003 | O git é mecanismo suficiente de histórico/rollback (sem coexistência) | Perde-se a v1 se o git não tiver o commit anterior | [x] |
| A-004 | O eco de reconciliação em requires cabe no modo único (corrigir como parte do delta) | Se exigir tratamento próprio, seria preciso um segundo modo — daí o SINALIZAR | [ ] |

> Premissas não validadas = riscos ativos. A-004 fica em aberto deliberadamente (ver Open Questions).

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Quem + impacto cristalinos (recriar destrói calibração; task é estrutura, não conhecimento) |
| **Target Users** | 3 | Três usuários com pain points específicos |
| **Goals** | 3 | MUST/SHOULD/COULD priorizados; ordem ler→delta e âncora de design são MUST |
| **Success Criteria** | 3 | Quatro critérios numéricos (100/0/0/100) |
| **Scope** | 2 | Out of Scope e Constraints claros; gap menor — eco de reconciliação (A-004) em aberto |
| **Total** | **14/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

- **Eco de reconciliação em requires (A-004):** quando um `requires_tasks`/`requires_kb` muda de estado no registro, o delta corrige o requires dentro do modo único. Se a prática mostrar que isso merece tratamento próprio (como o modo reconciliação do `atualizar-agente`), o ajuste é promovê-lo a modo — mas SÓ após sinal real, não por antecipação. Mantido simples por ora.

> A abertura não bloqueia a execução. Esta rodada entrega só o par workflow + DEFINE; não executa (não há alvo de teste óbvio, como no `atualizar-kb`).

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-24 | @elpisArk | Versão inicial — atualização de task por delta da estrutura, âncora na intenção de design, modo único, substituição versionada |

---

## Next Step

**Pronto para:** executar `workflows/connections/atualizar-task.yaml` (Fase B — quando uma task existente precisar de refino real)

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions não-bloqueantes. ✅ Ambas atendidas. Execução adiada — validação do par basta nesta rodada.
