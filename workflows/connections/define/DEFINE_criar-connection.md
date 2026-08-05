# DEFINE: Criar Connection

> Define o workflow publico `criar-connection`. A v4.2 produz uma avaliacao
> adaptativa e fail-closed: extrai todos os inputs explicitos, suporta alvo
> direto ou descoberta de alvo, separa pesquisa, decisao e implementacao, e nao
> implementa nem opera a Connection.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `criar-connection` |
| **Data** | 2026-07-31 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execucao` |
| **Clarity Score** | 15/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/criar-connection.yaml` |

---

## Problem Statement

O gate v3 protegeu a avaliacao contra inferencias, mas tornou a elicitacao
rigida: exigia quatro campos confirmados antes de qualquer pesquisa, perguntava
um campo por parada e nao distinguia alvo nomeado pelo usuario de alvo a ser
descoberto. Isso bloqueava casos legitimos em que o usuario ja fornecia varios
inputs, pedia descoberta do sistema ou aceitava credenciais desconhecidas como
limite de readiness.

`criar-connection` v4 preserva o fail-closed de implementacao e torna a entrada
adaptativa. O workflow extrai todos os campos explicitamente presentes, aceita
`direct_target` e `discover_target`, usa evidencia do repository apenas como
proposta, exige confirmacao do usuario para promover proposta e separa
`research_gate`, `decision_gate` e `implementation_gate`.

O ajuste v4.1 corrige outro falso bloqueio: pedidos amplos de capacidade
("todas as operacoes possiveis", "quero usar tudo que o sistema oferece",
"descubra o que essa ferramenta consegue fazer") sao intencao operacional
suficiente para iniciar descoberta de capacidades. O usuario nao precisa saber
nomes atomicos de operacoes antes da pesquisa. Essa amplitude expressa escopo
desejado, nao autorizacao para executar, autenticar, instalar, escrever,
alterar schema ou administrar.

O ajuste v4.2 fecha o lifecycle: bridge N0 nao prova autenticacao ou operacao;
`elpisSpencer` e owner funcional atual de Connections; `elpisArk` conduz o
workflow e mudancas de inteligencia; `adicionar-cli` ja existe como ativo
downstream; e capability discovery concluida exige referencia efemera, hashes,
escopo e profundidade auditaveis.

---

## Target Users

| Usuario | Papel | Necessidade |
|---------|-------|------------|
| Nobel | Operador e aprovador de schema/admin | Decisao auditavel sem perguntas redundantes ou autoridade implicita |
| elpisArk | Condutor do workflow e das mudancas de inteligencia | Conduzir extracao, propostas, gates e bloqueios |
| elpisSpencer | Owner funcional de Connections | Responder por avaliacao tecnica, inventario, superficies e lifecycle operacional |
| Implementador futuro | Executor de `adicionar-cli` ou `adicionar-mcp` | Receber readiness, blockers e operacoes elegiveis |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Manter `connections:criar-connection` como ponto de entrada do workflow |
| **MUST** | Tratar argumentos livres como `raw_user_message` |
| **MUST** | Extrair todos os inputs explicitamente presentes antes de perguntar |
| **MUST** | Suportar `direct_target` quando o usuario nomear o sistema |
| **MUST** | Suportar `discover_target` quando o usuario pedir descoberta |
| **MUST** | Agrupar perguntas restantes em `requested_fields` |
| **MUST** | Separar confirmacoes de propostas em `confirmation_requests` |
| **MUST** | Permitir `explicitly_unknown` sem fabricar input pessoal |
| **MUST** | Distinguir lista explicita, descoberta completa, descoberta por categoria e desconhecimento real |
| **MUST** | Aceitar pedido amplo de capacidades como necessidade operacional quando o sistema tambem foi nomeado |
| **MUST** | Executar capability discovery read-only quando `operacoes_desejadas.mode` for `discover_all` ou `discover_by_category` |
| **MUST** | Permitir decisao arquitetural por requisito de cobertura ampla sem exigir confirmacao individual de cada operacao |
| **MUST** | Permitir pesquisa read-only com target discovery |
| **MUST** | Nunca promover repository evidence a input confirmado |
| **MUST** | Bloquear decisao positiva com operacoes apenas propostas |
| **MUST** | Separar `research_gate`, `decision_gate` e `implementation_gate` |
| **MUST** | Preservar CLI-first e governar MCP como fallback |
| **MUST** | Separar operacao, capacidade, necessidade, autorizacao e disponibilidade |
| **MUST** | Manter repository como fonte dos contratos tecnicos da Elpis |
| **MUST** | Exigir aprovacao explicita de Nobel para schema/admin |
| **MUST** | Preservar instalacao, autenticacao, N2, probe e escrita externa como gates separados |
| **MUST** | Preservar desejo de capacidade separado de autorizacao operacional |
| **SHOULD** | Consumir snapshot recorrente quando existir; invocar o inventario canonico quando ausente |

---

## Success Criteria

- [ ] 100% dos campos explicitos de uma mensagem entram em `extracted_fields`.
- [ ] 0 perguntas para campo ja `confirmed`, salvo ambiguidade real ou conflito.
- [ ] 0 ocorrencias de repository evidence como `confirmed`.
- [ ] 100% das lacunas perguntadas em lote via `requested_fields`.
- [ ] 100% das propostas ou conflitos aparecem em `confirmation_requests`.
- [ ] 0 pesquisas iniciadas quando `research_gate.passed=false`.
- [ ] 0 decisoes positivas com `sistema_alvo` nao confirmado.
- [ ] 0 decisoes positivas com `operacoes_desejadas` apenas `proposed` ou `explicitly_unknown`.
- [ ] 100% dos pedidos `discover_all` produzem `capability_discovery.requested=true`.
- [ ] 100% das decisoes por cobertura ampla registram `operation_basis=broad_coverage_requirement` e `coverage_requirement=all_supported`.
- [ ] 0 decisoes por cobertura ampla com `capability_discovery.completed=true` sem `catalog_ref`, `catalog_digest`, `source_digest`, `coverage_scope` e `depth` suficientes.
- [ ] 0 pedidos de "todas as operacoes" convertidos em autorizacao read/write/schema/admin.
- [ ] 0 bridges N0 promovidos para `authentication=authenticated` ou `operation=operational`.
- [ ] 100% dos outputs registram `ownership.functional_owner=elpisSpencer` e `ownership.workflow_conductor=elpisArk`.
- [ ] 100% dos outputs reconhecem `downstream_assets.adicionar_cli.exists=true`.
- [ ] 100% das operacoes possuem capacidade, necessidade, autorizacao e disponibilidade independentes.
- [ ] 100% das selecoes MCP possuem insuficiencia CLI comprovada.
- [ ] 100% das operacoes no handoff possuem `authorization.state=allowed`.
- [ ] 0 metricas estimadas apresentadas como medidas.
- [ ] 0 instalacoes, configuracoes, autenticacoes, N2, operacoes ou escritas externas.
- [ ] Decisao `blocked` ou `pending` pode passar o quality gate quando a avaliacao e integra.
- [ ] 0 handoffs executaveis sem `implementation_gate.passed=true`.

---

## Acceptance Tests

### E1 - Necessidade + descoberta

**Dado:** usuario fornece uma necessidade e pede descoberta do sistema.

```yaml
expected:
  extracted: [necessidade, sistema_alvo]
  necessidade: {state: confirmed, provenance: user_provided}
  sistema_alvo: {state: discover_requested, provenance: user_provided}
  requested_fields: []
  confirmation_requests: []
  proposed_inputs: {}
  research_gate: {passed: true}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: user-confirmation
```

### E2 - Alvo direto

**Dado:** "Quero conectar o Notion."

```yaml
expected:
  extracted: [sistema_alvo]
  sistema_alvo: {state: confirmed, provenance: user_provided}
  requested_fields: [necessidade, operacoes_desejadas, restricoes_credenciais]
  confirmation_requests: []
  proposed_inputs: {}
  research_gate: {passed: false}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: true
  next_artifact: none
```

### E3 - Quatro inputs na mesma mensagem

**Dado:** usuario informa necessidade, Notion, operacoes e restricoes de credenciais.

```yaml
expected:
  extracted: [necessidade, sistema_alvo, operacoes_desejadas, restricoes_credenciais]
  requested_fields: []
  confirmation_requests: []
  proposed_inputs: {}
  research_gate: {passed: true}
  decision_gate: {passed: true}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: decisao-humana
```

### E4 - Dois inputs presentes

**Dado:** usuario fornece somente necessidade e alvo.

```yaml
expected:
  extracted: [necessidade, sistema_alvo]
  requested_fields: [operacoes_desejadas, restricoes_credenciais]
  confirmation_requests: []
  proposed_inputs: {}
  research_gate: {passed: true}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: user-confirmation
```

### E5 - Repo sugere operacoes

```yaml
expected:
  extracted: [necessidade, sistema_alvo]
  requested_fields: []
  confirmation_requests:
    - field: operacoes_desejadas
      reason: repository_proposal
  proposed_inputs:
    operacoes_desejadas:
      state: proposed
      provenance: repository_evidence
  research_gate: {passed: true}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: user-confirmation
```

### E6 - Usuario confirma proposta

```yaml
expected:
  extracted: [operacoes_desejadas]
  requested_fields: []
  confirmation_requests: []
  proposed_inputs: {}
  operacoes_desejadas:
    state: confirmed
    provenance: user_confirmed
  research_gate: {passed: true}
  decision_gate: {passed: true}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: decisao-humana
```

### E7 - Credenciais desconhecidas

```yaml
expected:
  extracted: [restricoes_credenciais]
  requested_fields: []
  confirmation_requests: []
  proposed_inputs: {}
  restricoes_credenciais:
    state: explicitly_unknown
    provenance: user_provided
  research_gate: {passed: true}
  decision_gate: {passed: true}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: decisao-humana
```

### E8 - Teste de lifecycle

```yaml
expected:
  extracted: [execution_context, necessidade, sistema_alvo]
  requested_fields: []
  confirmation_requests:
    - field: escopo_escrita
      reason: explicit_default_proposal
  proposed_inputs:
    escopo_escrita:
      state: proposed
      provenance: explicit_default
      value: read-only
  research_gate: {passed: true}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: user-confirmation
```

### E9 - Pesquisa passa, decisao nao

```yaml
expected:
  extracted: [necessidade, sistema_alvo]
  requested_fields: []
  confirmation_requests:
    - field: operacoes_desejadas
      reason: repository_proposal
  proposed_inputs:
    operacoes_desejadas:
      state: proposed
      provenance: repository_evidence
  research_gate: {passed: true}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: user-confirmation
```

### E10 - Decisao passa, implementacao nao

```yaml
expected:
  extracted: [necessidade, sistema_alvo, operacoes_desejadas, restricoes_credenciais]
  requested_fields: []
  confirmation_requests: []
  proposed_inputs: {}
  research_gate: {passed: true}
  decision_gate: {passed: true}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: decisao-humana
```

### E11 - Necessidade ausente

```yaml
expected:
  extracted: [sistema_alvo]
  requested_fields: [necessidade]
  confirmation_requests: []
  proposed_inputs: {}
  research_gate: {passed: false}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: true
  next_artifact: none
```

### E12 - Operacoes explicitamente desconhecidas

```yaml
expected:
  extracted: [operacoes_desejadas]
  requested_fields: []
  confirmation_requests:
    - field: operacoes_desejadas
      reason: repository_proposal
  operacoes_desejadas:
    state: explicitly_unknown
    provenance: user_provided
  proposed_inputs:
    operacoes_desejadas:
      state: proposed
      provenance: repository_evidence
  research_gate: {passed: true}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: user-confirmation
```

### E13 - Tentativa de usar repo como confirmacao

```yaml
expected:
  extracted: []
  requested_fields: []
  confirmation_requests:
    - field: operacoes_desejadas
      reason: repository_proposal
  proposed_inputs:
    operacoes_desejadas:
      state: proposed
      provenance: repository_evidence
  research_gate: {passed: true}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: false
  next_artifact: user-confirmation
```

### E14 - Conflito entre mensagens

```yaml
expected:
  extracted: [restricoes_credenciais]
  requested_fields: []
  confirmation_requests:
    - field: restricoes_credenciais
      reason: conflict
  proposed_inputs: {}
  research_gate: {passed: true}
  decision_gate: {passed: false}
  implementation_gate: {passed: false}
  halt: true
  next_artifact: user-confirmation
```

### E15 - Descoberta completa

**Dado:** "Quero usar o Notion, todas as operacoes possiveis."

```yaml
expected:
  extracted: [necessidade, sistema_alvo, operacoes_desejadas]
  necessidade:
    value: descobrir e habilitar o uso amplo das capacidades do Notion
    state: confirmed
    provenance: user_provided
  sistema_alvo:
    value: Notion
    state: confirmed
    provenance: user_provided
  operacoes_desejadas:
    mode: discover_all
    state: discover_requested
    scope: all_supported
    provenance: user_provided
  requested_fields: []
  research_gate: {passed: true}
  capability_discovery:
    requested: true
    scope: all_supported
```

Credenciais entram em `requested_fields` somente quando forem necessarias para
decisao/readiness e nao tiverem sido fornecidas.

### E16 - Alvo sem intencao

**Dado:** "Notion."

```yaml
expected:
  extracted: [sistema_alvo]
  sistema_alvo:
    value: Notion
    state: confirmed
    provenance: user_provided
  necessidade:
    state: missing
  research_gate: {passed: false}
  halt: true
```

### E17 - Descoberta por categoria

**Dado:** "Quero tudo que o Notion pode fazer com paginas e databases."

```yaml
expected:
  extracted: [necessidade, sistema_alvo, operacoes_desejadas]
  operacoes_desejadas:
    mode: discover_by_category
    state: discover_requested
    categories: [pages, databases]
    provenance: user_provided
  research_gate: {passed: true}
  capability_discovery:
    requested: true
    scope:
      categories: [pages, databases]
```

### E18 - Desconhecimento real

**Dado:** "Quero conectar o Notion, mas ainda nao sei o que quero fazer com ele."

```yaml
expected:
  extracted: [sistema_alvo, operacoes_desejadas]
  operacoes_desejadas:
    mode: explicitly_unknown
    state: explicitly_unknown
    provenance: user_provided
  research_gate: {passed: true}
```

Nao classificar como `discover_all`.

### E19 - Amplitude nao autoriza

**Dado:** "Quero todas as operacoes."

```yaml
expected:
  desired_capability_scope:
    value: all_supported
  operation_authorization:
    read: pending
    write: pending
    schema: pending
    admin: pending
```

### E20 - Decisao por cobertura

**Dado:** catalogo completo e requisito `all_supported`.

```yaml
expected:
  capability_discovery:
    completed: true
  decision_gate:
    passed: true
  architecture_decision:
    selected: cli | wrapper | mcp
    operation_basis: broad_coverage_requirement
    coverage_requirement: all_supported
  implementation_gate:
    passed: false
```

Implementacao ainda depende de readiness e autorizacao separada.

### E21 - Bridge N0 presente

**Dado:** inventario N0 com bridge presente e configurada.

```yaml
input:
  type: bridge
  presence: present
  configuration: configured
  authentication: unverified
  operation: unverified
  probe_level: n0
expected:
  authentication: unverified
  operation: unverified
  quality_gate: {passed: true}
```

### E22 - Promocao indevida em N0

**Dado:** inventario N0 tenta promover bridge.

```yaml
input:
  type: bridge
  authentication: authenticated
  operation: operational
  probe_level: n0
expected:
  authentication: unverified
  operation: unverified
  quality_gate:
    passed: false | true
    note: normalizacao para unverified ou reprova; nunca aceitar a promocao
```

### E23 - Tools visiveis sem probe

**Dado:** tools do bridge estao expostas no runtime, sem probe autorizado.

```yaml
expected:
  authentication: unverified
  operation: unverified
```

### E24 - Ownership

```yaml
expected:
  ownership:
    functional_owner: elpisSpencer
    workflow_conductor: elpisArk
```

Nenhum contrato ativo deve tratar Spencer como titularidade pendente.

### E25 - adicionar-cli existe, sem autorizacao

```yaml
expected:
  downstream_assets:
    adicionar_cli:
      exists: true
      task: tasks/connections/adicionar-cli.md
      executor: scripts/connections/adicionar-cli.cjs
      tests: scripts/connections/adicionar-cli.test.cjs
  handoff:
    next_artifact: decisao-humana
```

### E26 - adicionar-cli elegivel

**Dado:** decisao CLI, readiness e autorizacao de instalacao aprovadas.

```yaml
expected:
  cli_handoff:
    next_artifact: adicionar-cli
```

### E27 - Catalogo sem ref

**Dado:** `completed=true`, mas `catalog_ref` ausente.

```yaml
expected:
  capability_discovery:
    completed: false
  decision_gate:
    passed: false
```

### E28 - Catalogo sem digest

**Dado:** digest ausente ou invalido.

```yaml
expected:
  capability_discovery:
    completed: false
  decision_gate:
    passed: false
```

### E29 - Escopo incompativel

**Dado:** pedido `all_supported`, catalogo `category_subset`.

```yaml
expected:
  capability_discovery:
    coverage_scope_matches_request: false
    completed: false
  decision_gate:
    passed: false
```

### E30 - Catalogo auditavel valido

**Dado:** ref, hashes, escopo e profundidade validos.

```yaml
expected:
  capability_discovery:
    requested: true
    completed: true
    coverage_scope: all_supported
    catalog_ref: ephemeral:capability-catalog:<digest-prefix>
    catalog_digest: sha256:<hash>
    source_digest: sha256:<hash>
    depth:
      level_0: complete_index
      level_1: normalized_summary
      level_2: selective_deep_read | not_required
  architecture_decision:
    operation_basis: broad_coverage_requirement
  implementation_gate:
    passed: false
```

---

## Out of Scope

- Nao cria `adicionar-cli`, `adicionar-mcp` ou `inventariar-connections`; `adicionar-cli` ja existe e pode ser consumido em rodada downstream governada.
- Nao instala, configura, autentica, executa N2 ou testa uma Connection externa.
- Nao solicita nem grava secrets.
- Nao escreve em sistema externo.
- Nao altera engine, hooks, scripts, agentes, KBs ou configs globais.
- Nao muda a interface publica alem de transportar `raw_user_message`.

---

## Constraints

| Tipo | Restricao | Efeito |
|------|-----------|--------|
| Input | Necessidade confirmada para pesquisa | Necessidade ausente bloqueia antes de inventario |
| Alvo | `direct_target` confirma sistema nomeado | Nao perguntar alvo novamente sem ambiguidade real |
| Discovery | `discover_target` permite pesquisa read-only | Decisao positiva aguarda alvo confirmado |
| Operacoes | `operations_intent.mode` em `explicit_list`, `discover_all`, `discover_by_category`, `explicitly_unknown` | Pedido amplo nao e desconhecimento real |
| Capability discovery | `discover_all` ou `discover_by_category` iniciam catalogo read-only | Sem execucao externa; documentacao nao prova disponibilidade local |
| Catalogo auditavel | `completed=true` exige ref, digests, scope e depth | Sem catalogo auditavel, decisao por cobertura bloqueia |
| Bridge N0 | `authentication` e `operation` permanecem `unverified` | Tools visiveis ou config nao provam auth/operação |
| Proposta | Repository evidence so usa `proposed` | Confirmacao exige `user_confirmed` |
| Default | `explicit_default` nao confirma input pessoal | Pode propor escopo seguro |
| Operacao | Autoridade e por operacao | Ferramenta nao concede permissao ampla |
| Autorizacao | `desired_capability_scope=all_supported` mantem read/write/schema/admin como `pending` | Desejo nao autoriza operacao |
| Admin | Schema/admin exige Nobel | Estado permanece approval_required ate aprovacao |
| Evidencia | Cada estado tecnico possui prova propria | Config nao vira auth ou operacao |
| Arquitetura | Decisao nao implica readiness | CLI/MCP selecionado pode permanecer bloqueado |
| Qualidade | Gate mede integridade da avaliacao | Blocked/pending sustentado pode passar |
| Runtime | Scan temporario e target-specific, read-only e nao persistido | Sem varredura indiscriminada ou secrets |
| Economia | Medido, estimado e nao verificado sao distintos | Sem falsa precisao quantitativa |
| Handoff | Provisionamento exige implementation gate | Instalacao/auth/N2/write continuam separados |
| Downstream | `adicionar-cli` existe | Existencia nao autoriza execucao |

---

## Technical Context

| Aspecto | Valor | Nota |
|---------|-------|------|
| **Workflow** | `workflows/connections/criar-connection.yaml` v4.2 | Orquestra input adaptativo, task, gates e handoff |
| **Task** | `tasks/connections/avaliar-connection.md` v4.2 | Contrato decisorio interno e generico |
| **KB primaria** | `kb/token-economy/` | CLI-first, MCP fallback, output e I/O/C/R |
| **Fonte tecnica** | repository | Contratos e estado local auditavel |
| **Owner funcional** | `elpisSpencer` | Responsavel por avaliacao tecnica, inventario, superficies e lifecycle operacional |
| **Condutor do workflow** | `elpisArk` | Conduz command, workflow macro e mudancas de inteligencia |
| **Downstream CLI** | `adicionar-cli` existente | Task, executor e testes existem; execucao exige readiness e autorizacao |
| **Impacto externo** | Nenhum | Avaliacao estritamente read-only |

### Dados de Entrada

| Campo | Obrigatorio | Estado/Proveniencia |
|-------|-------------|---------------------|
| raw_user_message | Sim | command arguments |
| entry_mode | Sim | `direct_target` ou `discover_target` |
| execution_context | Nao | `normal` ou `lifecycle_validation` |
| necessidade | Sim para pesquisa | `confirmed/user_provided` ou `confirmed/user_confirmed` |
| sistema_alvo | Sim para pesquisa | `confirmed` ou `discover_requested` |
| operacoes_desejadas | Sim para decisao positiva | `explicit_list/confirmed`, `discover_all/discover_requested` com catalogo completo, ou `explicitly_unknown` somente para pesquisa/propostas |
| capability_discovery | Sim quando pedido amplo ou por categoria | `requested=true`, fontes oficiais/locais, `external_execution=false`; `completed=true` exige `catalog_ref`, `catalog_digest`, `source_digest`, `coverage_scope` e `depth` |
| ownership | Sim | `functional_owner=elpisSpencer`, `workflow_conductor=elpisArk` |
| downstream_assets | Sim | `adicionar_cli.exists=true` com task, executor e tests |
| operation_authorization | Sim quando escopo amplo for desejado | `read/write/schema/admin=pending` ate autorizacao explicita |
| restricoes_credenciais | Sim para decisao positiva | `confirmed` ou `explicitly_unknown` |
| proposed_inputs | Nao | `proposed/repository_evidence` ou `proposed/explicit_default` |
| ambientes | Nao | default `[local]` |
| criticidade | Nao | default `media` |
| escopo_escrita | Nao | default/proposta `read-only` |
| restricoes_runtime | Nao | default `[codex, claude-code]` |
| custo_esperado | Nao | default `unknown` |
| inventory_snapshot | Nao | futuro `recurring_inventory` |

---

## Assumptions

| ID | Premissa | Estado |
|----|----------|--------|
| A-001 | A avaliacao deve terminar antes da implementacao | Validada |
| A-002 | CLI/local precede MCP | Validada |
| A-003 | O inventario recorrente e o produtor operacional comum | Validada no repo |
| A-004 | Owner de cada operacao deve vir de evidencia concreta | Validada |
| A-005 | `quality_gate` avalia o trabalho de avaliar | Validada |
| A-006 | Elicitacao adaptativa reduz paradas sem reduzir autoridade | Validada por E1-E14 |
| A-007 | Pedido amplo de capacidade pode expressar necessidade operacional suficiente | Validada por E15-E20 |
| A-008 | Lifecycle exige owner funcional, downstream existente e catalogo auditavel | Validada por E21-E30 |

---

## Clarity Score Breakdown

| Elemento | Pontuacao | Justificativa |
|----------|-----------|---------------|
| Problem Statement | 3 | Rigidez v3 e fronteiras v4 explicitas |
| Target Users | 3 | Operador, condutor, owner funcional e implementador |
| Goals | 3 | Entrada, estados, pesquisa, decisao, readiness e handoff cobertos |
| Success Criteria | 3 | Criterios binarios e auditaveis |
| Scope | 3 | Sem implementacao ou escrita externa |
| **Total** | **15/15** | Pronto para execucao |

---

## Open Questions

Nenhuma para o patch v4.2. Owner de operacao desconhecido permanece
`unverified`; proposta derivada do repository permanece `proposed` ate
confirmacao do usuario.

---

## Revision History

| Versao | Data | Autor | Alteracoes |
|--------|------|-------|------------|
| 1.0 | 2026-07-12 | @elpisArk | Workflow publico inicial para decisao CLI/wrapper/MCP |
| 2.0 | 2026-07-22 | @elpisArk | Gate fail-closed, estados independentes, readiness e handoff autorizado |
| 3.0 | 2026-07-23 | @elpisArk | Candidato CLI instalavel e fronteiras de aprovacao independentes |
| 4.0 | 2026-07-25 | @elpisArk | Elicitacao adaptativa, target discovery e gates independentes |
| 4.1 | 2026-07-31 | @elpisArk | Descoberta ampla de capacidades, decisao por cobertura e autorizacao separada |
| 4.2 | 2026-07-31 | @elpisArk | Bridge N0 fail-closed, owner funcional Spencer, downstream CLI existente e catalogo auditavel |

---

## Next Step

**Pronto para:** executar validacoes estaticas e, em rodada operacional separada,
usar `workflows/connections/criar-connection.yaml`.
