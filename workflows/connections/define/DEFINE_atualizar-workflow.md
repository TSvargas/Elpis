# DEFINE: Atualização de Workflow

> Define como o elpisArk atualiza um workflow Orison que JÁ EXISTE, junto com seu DEFINE par — lendo o estado atual (o `.yaml` + o DEFINE par) ANTES de agir, determinando o delta da ESTRUTURA procedural (steps, gates, fases — e se o DEFINE acompanha) tendo como âncora a INTENÇÃO DE DESIGN, aplicando a v2 no lugar da v1 PRESERVANDO as costuras C1/C2/M5 e mantendo o par coerente. Atualizar não é recriar: é cirúrgico e preserva o que a versão anterior tinha de bom. Meta-workflow que, sendo um workflow, respeita C1/C2/M5.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `atualizar-workflow` |
| **Data** | 2026-06-24 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 14/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/atualizar-workflow.yaml` |

---

## Problem Statement

A Elpis sabe criar workflows e atualizar KBs, agentes e tasks, mas não workflows — fechar o eixo de atualização exige o quarto e último. Quando a intenção de design de um workflow evolui (um step precisa entrar, um gate ficou frouxo, uma fase mudou), recriar do zero destrói o que estava calibrado: sequência testada, gates afinados, costuras válidas. Mas um workflow tem duas particularidades que o `atualizar-kb` não tem. (1) É ESTRUTURA PROCEDURAL emparelhada a um DEFINE — atualizar um sem o outro quebra a sincronia workflow↔DEFINE. (2) Respeita costuras estruturais (C1 define_ref, C2 agente flat, M5 define_sections válidas) que uma edição descuidada quebra silenciosamente. Sem um processo cirúrgico que leia o PAR, aplique só o delta e PRESERVE as costuras, ou os workflows estagnam na v1, ou são recriados perdendo calibração e dessincronizando o par. Este workflow fecha o eixo de ATUALIZAÇÃO (criar → usar → atualizar → depreciar).

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel (operador) | Decide qual workflow atualizar e fornece a motivação (intenção de design) | Sem processo, atualizar é recriar — perde calibração e dessincroniza o DEFINE par |
| elpisArk | Orquestrador-raiz (metade developer) | Tinha o eixo de atualização para KB/agente/task, mas não para workflow — eixo incompleto |
| Agentes executores | Conduzem/executam os steps em runtime | Ficam presos à v1 ou recebem uma v2 com costura quebrada ou par dessincronizado |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Ler o estado atual do PAR (o `.yaml` + o DEFINE par resolvido via define_ref + version) ANTES de determinar o delta |
| **MUST** | Determinar o delta da ESTRUTURA (novo/obsoleto/permanece em steps/gates/fases) E decidir se o DEFINE acompanha (quais seções) — ancorado na intenção de design |
| **MUST** | Aplicar a v2 PRESERVANDO as costuras: C1 define_ref aponta ao DEFINE par, C2 agentes flat, M5 define_sections do vocabulário válido |
| **MUST** | Manter o par workflow↔DEFINE coerente (se o DEFINE muda, Clarity ≥ 12 e Revision History atualizada) |
| **MUST** | Aplicar a v2 no MESMO path (substituição versionada — git é o histórico) e incrementar a version |
| **SHOULD** | Preservar steps, gates e seções que continuam válidos — corrigir só o delta (cirúrgico) |
| **COULD** | Apresentar o delta e o impacto no DEFINE par para aprovação antes de aplicar (modo interactive) |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

- [ ] 100% das atualizações leem o PAR (yaml + DEFINE) ANTES de determinar o delta (ordem obrigatória)
- [ ] 0 costuras quebradas após a v2 (C1 define_ref resolve, C2 todos agentes flat, M5 define_sections válidas)
- [ ] 0 pares dessincronizados — se o DEFINE foi tocado, Clarity ≥ 12 e Revision History atualizada
- [ ] 100% das atualizações incrementam a version do workflow (v_n → v_{n+1})

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz — novo step | Um workflow v1 existe e a intenção de design pede um step a mais | O elpisArk conduz o workflow | Lê o par → delta (novo/obsoleto/permanece) → aplica v2 preservando C1/C2/M5 → incrementa v1→v2; demais steps preservados |
| AT-002 | DEFINE acompanha | O novo step não tem cobertura em acceptance_tests do DEFINE par | O elpisArk determina o delta (step 3) | delta.define_acompanha.precisa==true; a v2 edita a seção, Clarity recalculado ≥ 12, Revision History atualizada |
| AT-003 | Preservação de costura | A edição arrisca apontar um agente para subpasta (não-flat) | O elpisArk verifica costuras (step 5) | costuras_ok==false → corrige; só conclui com C1/C2/M5 intactas |
| AT-004 | Workflow inexistente | O path informado não aponta para um workflow existente | O elpisArk valida (step 1) | Reporta que não é atualização e aponta `connections-criar-workflow` — não cria por aqui |

> AT-001 é obrigatório. O agente orquestrador usa estes testes para verificar se cada step foi concluído corretamente.

---

## Out of Scope

- Não cria workflow do zero (isso é `connections-criar-workflow`) — atualizar pressupõe um ativo existente
- Não mantém coexistência de versões (v1 e v2 lado a lado) — a v2 substitui; o histórico vive no git
- Não consulta fonte externa (workflow é estrutura procedural; a âncora é a intenção de design, não o Notion)
- Não quebra costuras ao atualizar — C1/C2/M5 são lei e a v2 as preserva (não é um workflow "livre")
- Não deprecia nem arquiva o workflow (isso é o eixo de depreciação, futuro)
- Não embute command (atualizar-workflow é interno, conduzido pelo elpisArk — como os outros do eixo)

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Processo | Ler o PAR (yaml + DEFINE) PRECEDE determinar o delta | Inverter a ordem dessincroniza o par ou vira reescrita total |
| Processo | A âncora é a intenção de design, não uma fonte externa | Workflow não tem Notion para comparar — a motivação do operador é a referência |
| Processo | Manter o par workflow↔DEFINE coerente | Estrutura e DEFINE cascateiam um no outro; tocar um pode exigir tocar o outro |
| Técnica | PRESERVAR as costuras C1/C2/M5 ao atualizar | Quebrar define_ref / agente flat / define_section invalida o workflow silenciosamente |
| Técnica | Substituição versionada no mesmo path | Sem coexistência; o git é o mecanismo de histórico/rollback |
| Técnica | O workflow já nasce com campo `version` (molde revisado — Lacuna J) | O incremento sempre lê e escreve o campo; sem caso legado |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `workflows/{depto\|x}/{processo}.yaml` + `workflows/{depto}/define/DEFINE_{processo}.md` — mesmos paths da v1 | A v2 ocupa o lugar; sem `-v2` no nome nem subpasta de versão |
| **KB Domains relevantes** | `workflows/template/_TEMPLATE-workflow.yaml` + `workflows/template/define/_TEMPLATE-define.md` (moldes revisados) | Referência de forma da v2 do workflow e do DEFINE |
| **Fonte de verdade** | A INTENÇÃO DE DESIGN (motivação do operador) + o DEFINE par — NÃO há fonte externa | Workflow é estrutura procedural; diferente de KB, não consulta o Notion |
| **Impacto em sistemas externos** | Nenhum | Não lê nem escreve no Notion; opera só sobre os arquivos locais do par |

**Por que esta seção importa:**
- **Ler o par antes** → o snapshot do workflow E do DEFINE é o que permite o delta e a coerência; sem ele, dessincronia ou recriação
- **Preservar costuras** → C1/C2/M5 são hardcoded no runtime/convenção; quebrá-las falha silenciosamente
- **Par coerente** → o DEFINE é o gate de entrada (Clarity ≥ 12) do workflow; uma estrutura nova sem cobertura no DEFINE viola a constituição

> **Nota sobre a natureza distinta:** task e workflow são ESTRUTURA PROCEDURAL, não conhecimento destilado. O `atualizar-kb` reconcilia com o Notion. O `atualizar-workflow` não tem fonte de verdade externa de conteúdo — a âncora é a intenção de design + o DEFINE par. A particularidade ante o `atualizar-task`: o workflow vem EMPARELHADO a um DEFINE e cercado de COSTURAS estruturais (C1/C2/M5). Por isso há um step dedicado a verificar costuras e par (step 5) que o `atualizar-task` não tem.

> **Nota meta (auto-referência):** este workflow é, ele mesmo, um workflow — e portanto respeita C1 (tem define_ref para este DEFINE), C2 (todos os steps usam `elpisArk`, flat) e M5 (todas as define_sections vêm do vocabulário válido). O que ele exige dos workflows que atualiza, ele cumpre.

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| (nenhum) | — | Operação puramente local sobre o par workflow + DEFINE | N/A — sem dependência externa |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| Criar workflow | Upstream | O par v1 (workflow + DEFINE) que este workflow atualiza | Sem ele, não há o que atualizar (cai em AT-004) |
| Atualizar task | Lateral | Se o delta mexe em steps que invocam tasks, as tasks podem precisar acompanhar | Workflow e tasks ficam dessincronizados |
| Contratos (`artefatos/contracts/`) | Lateral | Se cross-department, o handoff_schema deve continuar batendo com o contrato | Handoff inválido após a v2 |
| Depreciar workflow (futuro) | Downstream | Encerra o ciclo de vida quando o workflow não serve mais | Sem ele, workflows obsoletos não têm saída formal |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| workflow_path | User Input | path da raiz (`workflows/{depto\|x}/{processo}.yaml`) | Sim |
| motivacao | User Input | texto livre — o que mudou na intenção de design | Sim |
| elemento_alvo | User Input | steps \| gates \| fases \| especificacao-DEFINE | Não |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | O workflow a atualizar já existe com seu DEFINE par e campo `version` | A leitura do par não acha a base / o incremento não tem campo | [x] |
| A-002 | A âncora da atualização é a intenção de design + o DEFINE par, não uma fonte externa | O agente procuraria um Notion inexistente para workflows | [x] |
| A-003 | As costuras C1/C2/M5 são lei e a v2 as preserva (não é workflow livre) | Quebra silenciosa do workflow no runtime | [x] |
| A-004 | O git é mecanismo suficiente de histórico/rollback (sem coexistência) | Perde-se a v1 se o git não tiver o commit anterior | [x] |

> Premissas não validadas = riscos ativos. Todas validadas nesta rodada.

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Quem + impacto cristalinos (recriar destrói calibração; par + costuras são particularidades) |
| **Target Users** | 3 | Três usuários com pain points específicos |
| **Goals** | 3 | MUST/SHOULD/COULD priorizados; ler o par, preservar costuras e coerência são MUST |
| **Success Criteria** | 3 | Quatro critérios numéricos (100/0/0/100) |
| **Scope** | 2 | Out of Scope e Constraints claros; gap menor — eixo de depreciação ainda não existe (downstream) |
| **Total** | **14/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

Nenhuma — pronto para execução.

> Esta rodada entrega só o par workflow + DEFINE; não executa (não há alvo de teste óbvio, como no `atualizar-kb`). A validação do par fecha o eixo de atualização (KB ✅, agente ✅, task ✅, workflow ✅).

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-24 | @elpisArk | Versão inicial — atualização de workflow por delta da estrutura, par workflow↔DEFINE coerente, costuras C1/C2/M5 preservadas, fecha o eixo de atualização |

---

## Next Step

**Pronto para:** executar `workflows/connections/atualizar-workflow.yaml` (Fase B — quando um workflow existente precisar de refino real)

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions = "Nenhuma". ✅ Ambas atendidas. Execução adiada — validação do par basta nesta rodada.
