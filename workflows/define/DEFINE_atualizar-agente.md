# DEFINE: Atualização de Agente

> Define como o elpisArk atualiza um agente Orison que JÁ EXISTE, em dois modos — CONTEÚDO (muda persona/capacidades, fonte = Notion) e RECONCILIAÇÃO (alinha a narrativa ao estado real de uma dependência, fonte = `kb/_index.yaml`). Operação cirúrgica herdada do `atualizar-kb`: ler o estado atual antes de agir, determinar o delta/drift, corrigir só o obsoleto preservando o resto.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `atualizar-agente` |
| **Data** | 2026-06-22 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 14/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections-atualizar-agente.yaml` |

---

## Problem Statement

A Elpis sabe atualizar KBs, mas não agentes. Dois cenários ficam descobertos. (1) A persona de um agente evolui (a Voz Orison ganha material novo, novas capacidades) — sem processo, recria-se do zero, perdendo o que estava calibrado. (2) Mais comum e mais sutil: o estado de uma **dependência** muda e a **narrativa do agente fica mentindo**. O `tatico-estrategista` declara `metodologia-orison` como "KB pendente / SILENCIOSA" com modificador de confidence negativo — mas a KB já existe (v1, registrada). O agente afirma um estado que o registro contradiz: drift entre narrativa e realidade. Sem um workflow de reconciliação, esses drifts se acumulam e o agente toma decisões sobre premissas falsas. O impacto: agentes que recriam (perdendo calibração) ou que operam mentindo sobre o próprio contexto.

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel (operador) | Decide qual agente atualizar e em que modo | Sem processo, atualizar agente é recriar — ou o drift nunca é corrigido |
| elpisArk | Orquestrador-raiz (metade developer) | Não tinha como reconciliar narrativa × estado real de dependência |
| Agente atualizado | Executor em runtime | Opera sobre premissa falsa (KB "pendente" que já existe) ou perde persona na recriação |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Ler o estado atual do agente (frontmatter, persona, kb_domains, seções) ANTES de consultar a fonte |
| **MUST** | Suportar dois modos com fonte de verdade correta: CONTEÚDO → Notion (ID dirigido); RECONCILIAÇÃO → `kb/_index.yaml` |
| **MUST** | Determinar o delta (conteúdo: novo/obsoleto/permanece) ou o drift (reconciliação: narrativa × registro) e corrigir SÓ o obsoleto |
| **MUST** | Preservar o que não está no delta/drift — persona destilada, capacidades, elicitação permanecem intactas |
| **SHOULD** | Aplicar a v2 no mesmo path (substituição versionada — git é o histórico) |
| **SHOULD** | Verificar a coerência do command shim (se houver) após a atualização |
| **COULD** | Incrementar a versão do agente quando o campo existir; se não existir, o git é o registro |

**Guia de prioridade:**
- **MUST** = sem isso, o processo não serve ao propósito
- **SHOULD** = agrega valor significativo; justifica esforço mas tem workaround
- **COULD** = nice-to-have; descarte sem culpa se necessário

---

## Success Criteria

- [ ] 100% das atualizações leem o estado atual ANTES de determinar a fonte (ordem obrigatória)
- [ ] 100% das reconciliações usam `kb/_index.yaml` como fonte (0 consultas ao Notion no modo reconciliação)
- [ ] 0 conteúdos fora do delta/drift tocados (persona, capacidades, elicitação preservadas)
- [ ] 0 pontos de drift remanescentes após a v2 (narrativa 100% alinhada ao registro)

> Critérios vagos como "melhora a eficiência" são inválidos. Se não tem número, não é critério.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Reconciliação — débito resolvido | `tatico-estrategista` diz "metodologia-orison pendente"; `_index.yaml` afirma que existe (v1, fora de pending_domains) | O elpisArk roda modo reconciliação | Lê o agente → lê o `_index.yaml` → lista os pontos de drift → corrige só eles; persona preservada |
| AT-002 | Reconciliação — sem drift | A narrativa do agente já bate com o registro | O elpisArk compara (step 4) | delta vazio; nada a corrigir; reporta "já coerente" |
| AT-003 | Conteúdo — persona evoluída | Modo conteúdo, a fonte Notion ganhou material novo | O elpisArk roda modo conteúdo | Delta novo/obsoleto/permanece; aplica preservando o válido (igual ao atualizar-kb) |
| AT-004 | Modo conteúdo, fonte indisponível | O ID dirigido não retorna | O elpisArk consulta (step 3) | Reporta a falha e pede decisão — a v1 permanece intacta, não inventa a v2 |

> AT-001 é obrigatório (é o caso testado nesta rodada — Lacuna F). O agente orquestrador usa estes testes para verificar cada step.

---

## Out of Scope

- Não cria agente do zero (isso é `connections-criar-agente`) — atualizar pressupõe um ativo existente
- Não mantém coexistência de versões (v1 e v2 lado a lado) — a v2 substitui; o histórico vive no git
- Não escreve no Notion (no modo conteúdo, lê a fonte; catalogação é rodada deliberada)
- Não deprecia o agente (eixo de depreciação, futuro)
- Não cria o campo de versão de agente onde não existe (decisão universal pendente — ver Open Questions)
- Não atualiza as tasks ou KBs do agente (workflows próprios: `atualizar-kb`, futuro `atualizar-task`)

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Processo | Ler o estado atual PRECEDE determinar a fonte e o delta | Inverter a ordem vira "reescrever a persona" e destrói o que é bom |
| Processo | A fonte de verdade depende do modo | RECONCILIAÇÃO usa `_index.yaml`, NUNCA o Notion; CONTEÚDO usa o Notion dirigido |
| Processo | Corrigir só o delta/drift | Tudo fora dele é preservado — atualização é cirúrgica, não recriação |
| Técnica | Substituição versionada no mesmo path | Sem coexistência; git é o mecanismo de histórico/rollback |
| Técnica | Reconciliação: silêncio do registro não apaga narrativa | Só corrige o que o registro CONTRADIZ, não o que ele não menciona |
| Técnica | Fidelidade semântica (modo conteúdo) | A v2 destila a fonte; copiar verbatim é violação |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `.claude/agents/{agente}.md` — mesmo path da v1 (substituição) | Agente flat; sem `-v2` nem subpasta de versão |
| **KB Domains relevantes** | `artefatos/templates/_TEMPLATE-agente.md` (molde) + `kb/_index.yaml` (fonte do modo reconciliação) | No modo reconciliação, o `_index.yaml` é a FONTE DE VERDADE, não só referência |
| **Fonte de verdade (por modo)** | CONTEÚDO: Notion por ID dirigido · RECONCILIAÇÃO: `kb/_index.yaml` | A escolha da fonte é o que separa os dois modos |
| **Impacto em sistemas externos** | Leitura (Notion só no modo conteúdo) | Modo reconciliação não toca o Notion. NÃO escreve em nenhum modo |

**Por que esta seção importa:**
- **Ordem ler→fonte** → o snapshot do agente é o que permite o delta/drift; sem ele, recriação
- **Fonte por modo** → reconciliação ancora no registro local (estado real verificável), não em fonte externa
- **Substituição versionada** → mesma localização + git mantém o agente resolvível e o passado recuperável

> **Nota sobre os dois modos:** CONTEÚDO é o gêmeo direto do `atualizar-kb` (delta contra o Notion). RECONCILIAÇÃO é novo: o drift não é sobre o que a persona *diz do domínio*, mas sobre o que ela *afirma do estado de suas dependências*. A fonte de verdade do estado de uma dependência da Elpis é o `kb/_index.yaml` (existe? pending? versão?), não o Notion. Confundir as fontes faria a reconciliação consultar o lugar errado.

> **Nota sobre o command (premissa "sem command"):** atualizar um agente é operação CONDUZIDA pelo elpisArk (diagnóstico de drift, decisão cirúrgica), não um ponto de entrada do dia a dia. Por isso este workflow é INTERNO (sem command próprio). Ver Open Questions — premissa a confirmar com Nobel.

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion (bridge MCP) | Fonte de verdade Orison | Leitura por ID dirigido — SÓ no modo conteúdo | Sem SLA formal; se falha, pedir decisão (AT-004) |
| `kb/_index.yaml` | Registro local (fonte do modo reconciliação) | Leitura do estado dos kb_domains | Sempre disponível (arquivo local) |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| Criar agente | Upstream | O agente v1 que este workflow atualiza | Sem ele, não há o que atualizar (AT-... análogo) |
| Criar/Atualizar KB | Lateral | Muda o estado em `_index.yaml` que dispara a necessidade de reconciliação | É o evento que gera o drift a reconciliar |
| `backlog-notion` (KB) | Lateral | Resolve ID→página no modo conteúdo | Sem ela, o ID fica hardcoded |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| agente | User Input | nome de agente existente | Sim |
| modo | User Input | conteudo \| reconciliacao | Sim |
| motivacao | User Input | texto livre | Não |
| notion_source_id | User Input | UUID do Notion | Só no modo conteúdo |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | O agente a atualizar já existe em `.claude/agents/` | A leitura do estado atual não acha a base | [x] |
| A-002 | A fonte de verdade do estado de uma dependência é o `kb/_index.yaml`, não o Notion | A reconciliação consultaria o lugar errado | [x] |
| A-003 | O git é mecanismo suficiente de histórico/rollback (sem coexistência) | Perde-se a v1 se o git não tiver o commit | [x] |
| A-004 | Atualizar agente é operação interna (sem command de ponto de entrada) | Se errada, falta um `/connections:atualizar-agente` — ajuste pequeno | [ ] |

> Premissas não validadas = riscos ativos. A-004 está em aberto (ver Open Questions).

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Quem + impacto cristalinos (recriar perde calibração; drift faz o agente mentir) |
| **Target Users** | 3 | Três usuários com pain points específicos |
| **Goals** | 3 | MUST/SHOULD/COULD priorizados; dois modos + cirurgia são MUST |
| **Success Criteria** | 3 | Quatro critérios numéricos (100/100/0/0) |
| **Scope** | 2 | Out of Scope e Constraints claros; gaps menores — versão de agente e premissa de command em aberto |
| **Total** | **14/15** | |

**Decisão:**
- [x] **≥ 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

- **Campo de versão de agente:** agentes legados (ex: `tatico-estrategista`) não têm campo de versão no frontmatter. A decisão de versão universal de agente está pendente para a revisão de moldes (item 5). Este workflow NÃO cria o campo unilateralmente — incrementa se existir, senão usa o git como registro.
- **Premissa "sem command" (A-004):** este workflow é tratado como interno (operação conduzida pelo elpisArk). A confirmar com Nobel se há valor em um `/connections:atualizar-agente` como ponto de entrada — leitura atual é que não há (atualização é diagnóstico cirúrgico, não tarefa de rotina).

> Nenhuma das aberturas bloqueia a execução do modo reconciliação (Fase B desta rodada).

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-06-22 | @elpisArk | Versão inicial — atualização de agente em dois modos (conteúdo/reconciliação); modo reconciliação testado via Lacuna F |

---

## Next Step

**Pronto para:** executar `workflows/connections-atualizar-agente.yaml` — modo reconciliação no `tatico-estrategista` (Fase B desta rodada)

> Pré-condição: Clarity Score ≥ 12/15 e Open Questions não-bloqueantes. ✅ Ambas atendidas.
