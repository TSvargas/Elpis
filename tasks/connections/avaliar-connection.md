---
# TASK DEFINITION

```yaml
task: avaliarConnection()

responsavel: elpisArk
departamento: connections
distrito: interno

atomic_layer: Config
# Decisao tecnica governada; nao instala, configura, autentica ou opera integracoes.

source_mode: local_kb_source
# Contratos tecnicos da Elpis usam o repository como fonte de verdade.

elicit: false
# Recebe inputs estruturados. O workflow publico faz a interacao quando necessaria.

inputs:
  - campo: required_inputs
    tipo: object
    origem: User Input
    obrigatorio: true
    descricao: Necessidade, sistema alvo, operacoes desejadas e restricoes de credenciais
    validacao: >-
      cada campo contem value, state em [confirmed, missing, ambiguous] e
      provenance em [user_provided, explicit_default]; nenhum obrigatorio aceita inferencia

  - campo: optional_inputs
    tipo: object
    origem: User Input
    obrigatorio: true
    descricao: Inputs opcionais e defaults explicitos aplicados pelo workflow
    validacao: "defaults somente nos campos opcionais definidos pelo workflow"

  - campo: execution_mode
    tipo: string
    origem: Sistema
    obrigatorio: true
    descricao: Modo que governa o tratamento de input incompleto
    validacao: "em [interactive, yolo, preflight]"

  - campo: inventory_snapshot
    tipo: object
    origem: Sistema
    obrigatorio: false
    descricao: Snapshot opcional produzido pelo inventario canônico
    validacao: "ausente ou source=recurring_inventory"

outputs:
  - campo: connection_assessment
    tipo: object
    destino: Console
    persistido: false
    descricao: Avaliacao normalizada e status de execucao

  - campo: input_validation
    tipo: object
    destino: Console
    persistido: false
    descricao: Proveniencia e confirmacao dos inputs obrigatorios

  - campo: operation_matrix
    tipo: array
    destino: Console
    persistido: false
    descricao: Capacidade, necessidade, autorizacao e disponibilidade por operacao

  - campo: surface_inventory
    tipo: object
    destino: Console
    persistido: false
    descricao: Snapshot e estados tecnicos independentes por superficie candidata

  - campo: architecture_decision
    tipo: object
    destino: Console
    persistido: false
    descricao: Exatamente uma estrategia entre cli, wrapper, mcp ou blocked

  - campo: implementation_readiness
    tipo: object
    destino: Console
    persistido: false
    descricao: Prontidao independente da decisao arquitetural

  - campo: cli_first_gate
    tipo: object
    destino: Console
    persistido: false
    descricao: Pesquisa CLI-first e pesquisa condicional de terceiros

  - campo: mcp_fallback_gate
    tipo: object
    destino: Console
    persistido: false
    descricao: Evidencias separadas do fallback MCP

  - campo: authority
    tipo: object
    destino: Console
    persistido: false
    descricao: Fonte tecnica, papel externo e ownership por operacao

  - campo: security
    tipo: object
    destino: Console
    persistido: false
    descricao: Credenciais, secrets, escopos protegidos e blockers

  - campo: token_economy
    tipo: object
    destino: Console
    persistido: false
    descricao: Medicoes, estimativas e premissas sem promover estimativa a fato

  - campo: handoff
    tipo: object
    destino: Console
    persistido: false
    descricao: Proximo ativo, operacoes autorizadas e candidato CLI instalavel quando comprovado

  - campo: facts
    tipo: array
    destino: Console
    persistido: false
    descricao: Claims sustentados diretamente por evidencia

  - campo: inferences
    tipo: array
    destino: Console
    persistido: false
    descricao: Deducoes explicitamente separadas dos fatos

  - campo: unverified
    tipo: array
    destino: Console
    persistido: false
    descricao: Claims que permanecem sem verificacao suficiente

  - campo: quality_gate
    tipo: object
    destino: Console
    persistido: false
    descricao: Qualidade da avaliacao, independente de readiness

  - campo: sucesso
    tipo: boolean
    destino: Return value
    persistido: false
    descricao: Igual a quality_gate.passed; blocked pode ser avaliacao valida
```

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] A KB token-economy existe e esta registrada
    blocker: true
    validacao: "kb/token-economy/index.md existe e kb/_index.yaml registra token-economy"
    error_message: "Pre-condicao falhou: KB token-economy ausente ou nao registrada"

  - [ ] Inputs obrigatorios foram validados sem inferencia
    blocker: true
    validacao: >-
      required_inputs possui necessidade, sistema_alvo, operacoes_desejadas e
      restricoes_credenciais; cada state=confirmed e provenance=user_provided
    error_message: "Pre-condicao falhou: input obrigatorio ausente, ambiguo ou inferido"

  - [ ] Execucao e estritamente read-only
    blocker: true
    validacao: >-
      nenhum passo instala, configura, autentica, opera, grava secret,
      altera sistema externo ou toca superficie protegida
    error_message: "Pre-condicao falhou: avaliar-connection nao implementa integracao"

  - [ ] Snapshot recebido ou inventario canônico disponivel
    blocker: true
    validacao: >-
      inventory_snapshot.source=recurring_inventory ou a task canônica sera
      executada target-specific, N0, sem persistencia e sem ler secrets
    error_message: "Pre-condicao falhou: inventario sem origem governada"
```

Se a segunda pre-condicao falhar, nao executar pesquisa. No modo `interactive`,
interromper e solicitar somente o primeiro campo `missing` ou `ambiguous`. Nos
demais modos, retornar:

```yaml
execution_status: blocked_input
input_validation:
  passed: false
quality_gate:
  passed: false
research_started: false
decision_emitted: false
handoff_emitted: false
```

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] Exatamente uma decisao arquitetural foi emitida
    blocker: true
    validacao: "architecture_decision.selected em [cli, wrapper, mcp, blocked] e sem empate"
    error_message: "Post-condicao falhou: decisao ausente ou ambigua"

  - [ ] Readiness foi avaliada separadamente
    blocker: true
    validacao: "implementation_readiness.state em [ready, conditional, blocked]"
    error_message: "Post-condicao falhou: decisao foi confundida com readiness"

  - [ ] Handoff contem somente operacoes autorizadas
    blocker: true
    validacao: >-
      toda eligible_operation possui authorization.state=allowed; estados
      approval_required, forbidden e unconfirmed estao excluidos ou bloqueados
    error_message: "Post-condicao falhou: handoff inclui operacao nao autorizada"

  - [ ] Candidato CLI nao concede autorizacao de instalacao
    blocker: true
    validacao: >-
      quando presente, cli_install_candidate deriva apenas da pesquisa e
      approval_boundaries mantem installation/authentication/probe false
    error_message: "Post-condicao falhou: handoff CLI implicou autoridade operacional"

  - [ ] Nenhuma integracao ou sistema externo foi alterado
    blocker: true
    validacao: "relatorio confirma ausencia de install, config, auth, secret e write"
    error_message: "Post-condicao falhou: avaliacao extrapolou para implementacao"

  - [ ] Fatos, inferencias e nao verificados estao separados
    blocker: true
    validacao: "facts, inferences e unverified existem como blocos distintos"
    error_message: "Post-condicao falhou: evidencia e inferencia misturadas"
```

---

## Criterios de Aceite

```yaml
acceptance-criteria:
  - [ ] Inputs obrigatorios confirmados e rastreaveis
    blocker: true
    validacao: "input_validation.passed=true e nenhum obrigatorio usa inferred"
    error_message: "Criterio nao atendido: input obrigatorio sem confirmacao"

  - [ ] Operacoes foram decompostas
    blocker: true
    validacao: >-
      cada operation_id possui technical_capability, operational_need,
      authorization e current_availability independentes
    error_message: "Criterio nao atendido: operacoes agregadas ou dimensoes misturadas"

  - [ ] Estados tecnicos possuem evidencia propria
    blocker: true
    validacao: >-
      presence, installation, configuration, authentication, operation e drift
      usam enums proprios e evidencias independentes
    error_message: "Criterio nao atendido: estado tecnico promovido sem prova"

  - [ ] CLI-first foi executado na ordem obrigatoria
    blocker: true
    validacao: >-
      local target-specific, CLI oficial, suficiencia, terceiro condicional e
      somente depois MCP fallback
    error_message: "Criterio nao atendido: ordem CLI-first violada"

  - [ ] Decisao, readiness e quality gate sao independentes
    blocker: true
    validacao: >-
      architecture_decision, implementation_readiness e quality_gate existem;
      selected diferente de blocked nao implica ready
    error_message: "Criterio nao atendido: estados decisorios acoplados"

  - [ ] Token Economy e honesta
    blocker: true
    validacao: "evidence.state em [measured, estimated, unverified] e numeros possuem medicao ou premissa"
    error_message: "Criterio nao atendido: estimativa promovida a metrica medida"

  - [ ] Fonte tecnica e autoridade foram preservadas
    blocker: true
    validacao: >-
      authority.technical_contracts.source_of_truth=repository e mudancas de
      schema ou administrativas exigem approval_required por Nobel
    error_message: "Criterio nao atendido: fonte tecnica ou autoridade violada"
```

---

## Passos de Implementacao

### Passo 1: Validar inputs antes de pesquisar

Construir `input_validation.required_inputs` com exatamente os quatro campos
obrigatorios. Cada campo registra `value`, `state` e `provenance`. Inputs
obrigatorios nao podem receber default nem inferencia nesta workflow.

Se algum campo estiver `missing` ou `ambiguous`, aplicar a saida fail-closed das
pre-conditions e parar. `operacoes_desejadas="todas"` e um valor confirmado,
mas ainda precisa ser decomposto depois do scan target-specific.

**Saida esperada:** `input_validation` ou `blocked_input`, sem pesquisa parcial.

### Passo 2: Carregar a politica local

Confirmar `token-economy` em `kb/_index.yaml` e carregar on-demand:

```text
kb/token-economy/index.md
kb/token-economy/quick-reference.md
kb/token-economy/patterns/cli-first.md
kb/token-economy/concepts/mcp-tool-call-economy.md
kb/token-economy/patterns/decision-matrix.md
kb/token-economy/patterns/output-contracts.md
```

Nao alterar a KB. Contratos tecnicos permanecem ancorados no repository.

**Saida esperada:** politica CLI-first, MCP fallback e I/O/C/R em contexto.

### Passo 3: Obter inventario target-specific

Se `inventory_snapshot.source=recurring_inventory` foi recebido, validar sua
estrutura e consumir sem nova varredura. Quando ausente, executar uma unica vez
`tasks/connections/inventariar-connections.md` em `target_specific`, N0 e sem
persistencia. Nao substituir o produtor canônico por scan ad hoc, varrer
indiscriminadamente dados privados ou ler secrets.

Para cada candidata, preencher estados independentes:

```yaml
surface_inventory:
  snapshot:
    source: recurring_inventory
    captured_at:
    snapshot_ref:
  surfaces:
    - surface_id:
      type: cli | wrapper | sdk | mcp | plugin | bridge
      scope: system | user | project | hosted | unverified
      provenance:
      presence:
        state: present | absent | unverified
        evidence: []
      installation:
        state: installed | absent | unverified | not_applicable
        evidence: []
      configuration:
        state: configured | absent | unverified | not_applicable
        evidence: []
      authentication:
        state: authenticated | unauthenticated | unverified | not_applicable
        evidence: []
      operation:
        state: operational | degraded | non_operational | unverified
        evidence: []
      drift:
        state: aligned | drifted | unverified
```

Referencia em arquivo nao prova instalacao; instalacao nao prova configuracao;
configuracao nao prova autenticacao; autenticacao nao prova operacao; operacao
nao prova autorizacao. Rota de autenticacao nao prova credencial disponivel.
Superficie hospedada pode usar `installation.state=not_applicable`.

**Saida esperada:** `surface_inventory` com snapshot explicito.

### Passo 4: Decompor operacoes

Converter `operacoes_desejadas` em entradas atomicas. Para pedido amplo, usar o
scan target-specific para enumerar a superficie; o pedido pode provar necessidade,
mas nunca autorizacao. Cada entrada usa:

```yaml
operation_matrix:
  - operation_id:
    description:
    technical_capability:
      state: proven | unsupported | unverified
      evidence: []
    operational_need:
      state: required | optional | unnecessary | unconfirmed
      provenance:
    authorization:
      state: allowed | approval_required | forbidden | unconfirmed
      approver:
      evidence: []
    current_availability:
      state: operational | degraded | non_operational | unverified
```

Operacoes de schema ou administrativas sempre recebem
`authorization.state=approval_required` e `approver=Nobel` ate aprovacao
explicita. Capacidade comprovada e ferramenta selecionada nao concedem autoridade.

**Saida esperada:** `operation_matrix` sem envelopes agregados.

### Passo 5: Aplicar CLI-first

Executar nesta ordem: scan local target-specific; pesquisa de CLI oficial;
avaliacao de cobertura, runtime e auth; pesquisa de CLI terceira somente quando
a oficial estiver ausente, insuficiente ou materialmente incerta; MCP fallback.

```yaml
cli_first_gate:
  local_surface_searched:
  official_cli_researched:
  official_cli_candidate:
    name:
    status: proven | unverified_candidate | absent
    binary_names: []
    package_names: []
    publisher:
    official_source:
    package_registry:
    repository:
    license:
    release_status:
    version:
    integrity:
    installation:
  coverage:
    state: proven | partial | insufficient | unverified
    evidence: []
  runtime_fit:
    state: proven | insufficient | unverified
    evidence: []
  auth_model:
    state: proven | unverified
    credential_available: true | false | unverified
    evidence: []
  third_party_research:
    required:
    performed:
    trigger:
  third_party_candidates:
    - name:
      status: unverified_candidate
      approved_fallback: false
  result:
```

Nao pesquisar terceiros por rotina quando a CLI oficial ja for suficiente.

**Saida esperada:** `cli_first_gate` com ordem e evidencia auditaveis.

### Passo 6: Avaliar wrapper e MCP

Wrapper fino so e candidato quando reduz ruido, padroniza contrato, melhora
seguranca ou isola interface instavel. MCP so pode ser selecionado se a
insuficiencia CLI ou ausencia de rota adequada estiver comprovada e houver fit
suficiente para a necessidade.

```yaml
mcp_fallback_gate:
  evaluated:
  config_reference:
    state: present | absent | unverified
    evidence: []
  installation:
    state: installed | absent | unverified | not_applicable
    evidence: []
  configuration:
    state: configured | absent | unverified
    evidence: []
  authentication:
    state: authenticated | unauthenticated | unverified
    evidence: []
  operation:
    state: operational | degraded | non_operational | unverified
    evidence: []
  why_cli_insufficient:
    state: proven | unverified | not_applicable
    evidence: []
  result:
```

Referencia em config nunca preenche automaticamente `operation=operational`.

**Saida esperada:** alternativas `wrapper` e `mcp` governadas por evidencia.

### Passo 7: Resolver autoridade e ownership

Derivar o papel do sistema externo e owners por operacao a partir dos inputs e
fontes canonicas. Nao aplicar owner departamental por default a todo sistema.

```yaml
authority:
  technical_contracts:
    source_of_truth: repository
  external_system_role:
    roles: []
    evidence: []
  operation_authority:
    source: operation_matrix.authorization
    eligible_state: allowed
  operation_owners: []
  ownership:
    resolved_by_operation: true
    defaults_applied: false
  schema_or_administrative_changes:
    authorization: approval_required
    approver: Nobel
```

Sistema externo nao substitui o repository como fonte dos contratos tecnicos
sem decisao arquitetural separada e aprovacao de Nobel.

**Saida esperada:** `authority` e ownership por operacao.

### Passo 8: Emitir decisao e readiness independentes

```yaml
architecture_decision:
  selected: cli | wrapper | mcp | blocked
  rationale:
  confidence:
  evidence: []
  rejected_alternatives: []

implementation_readiness:
  state: ready | conditional | blocked
  blockers: []
  eligible_operations: []
  excluded_operations: []
```

Uma arquitetura selecionada pode ter readiness bloqueada por instalacao,
autenticacao, autorizacao, cobertura ou ownership. `selected=blocked` pode ser
conclusao valida e nao faz o quality gate falhar quando estiver bem sustentada.
Para CLI, evidencia insuficiente de proveniencia, pin, lifecycle scripts,
manager, escopo ou rollback entra em `implementation_readiness.blockers`; nao
impede a decisao arquitetural, mas impede handoff executavel.

**Saida esperada:** decisao exclusiva e readiness independente.

### Passo 9: Registrar Token Economy sem falsa precisao

```yaml
token_economy:
  evidence:
    state: measured | estimated | unverified
  benchmark_required:
  assumptions: []
  observations: []
  measurements: []
```

Sem benchmark, nao emitir numeros como fatos. CLI-first pode ser sustentado por
politica, seguranca, portabilidade ou runtime fit; vantagem quantitativa exige
medicao. Token Economy nao supera seguranca ou autorizacao.

**Saida esperada:** evidencia economica qualificada.

### Passo 10: Produzir handoff autorizado

```yaml
handoff:
  next_artifact: add-cli | add-mcp | decisao-humana | none
  owner_current:
  owner_future:
  eligible_operations: []
  excluded_operations: []
  prerequisites: []
  blockers: []
  out_of_scope: []
  approval_boundaries:
    architecture_approved:
    installation_authorized: false
    authentication_authorized: false
    operational_probe_authorized: false
  cli_install_candidate:
    system:
    assessment_ref:
    architecture_decision:
      selected: cli
      evidence: []
    cli:
      canonical_name:
      binary_names: []
      package_names: []
      provenance:
        state: proven | insufficient
        publisher:
        official_source:
        package_registry:
        package_name:
        repository:
        license:
        release_status:
        evidence: []
      version:
        policy: exact_pin
        value:
        evidence: []
      integrity:
        state: proven | registry_managed | unavailable | unverified
        algorithm:
        value:
        evidence: []
      installation:
        manager: npm | pipx | unsupported
        method:
        scope: user
        lifecycle_scripts:
          required:
          state: disabled | reviewed_and_authorized | unverified
      runtimes_required: []
    authorized_operations: []
    authentication:
      required:
      method:
      performed_by: operator
      prohibited_fallbacks: []
    rollback:
      manager_uninstall_supported:
      expected_identifiers: []
```

Somente operacoes com `authorization.state=allowed` entram em
`eligible_operations`. Estados `approval_required`, `forbidden` e `unconfirmed`
ficam excluidos ou bloqueados. Nenhum ativo e criado nesta task.

`cli_install_candidate` so existe quando `architecture_decision.selected=cli`.
Nao inventar campo ausente: usar `provenance.state=insufficient`, preservar
integrity honestamente e bloquear readiness. `latest`, range ou tag flutuante,
terceiro `unverified_candidate`, lifecycle script nao revisado, manager
unsupported ou rollback indefinido impedem `next_artifact=add-cli`.
Ausencia de digest nao bloqueia automaticamente package oficial gerenciado por
registry, mas nunca vira `integrity.state=proven` sem evidencia.

**Saida esperada:** `handoff` sem autoridade implicita.

### Passo 11: Fechar o quality gate

```yaml
connection_assessment:
  execution_status: assessed | blocked_input
  necessidade_normalizada:

input_validation:
  passed:
  required_inputs:
    necessidade: {value:, state: confirmed | missing | ambiguous, provenance: user_provided | explicit_default}
    sistema_alvo: {value:, state: confirmed | missing | ambiguous, provenance: user_provided | explicit_default}
    operacoes_desejadas: {value:, state: confirmed | missing | ambiguous, provenance: user_provided | explicit_default}
    restricoes_credenciais: {value:, state: confirmed | missing | ambiguous, provenance: user_provided | explicit_default}
  missing_inputs: []
  ambiguous_inputs: []

operation_matrix: []
surface_inventory: {}
architecture_decision: {}
implementation_readiness: {}
cli_first_gate: {}
mcp_fallback_gate: {}
authority: {}
security:
  secrets_required:
  credential_constraints: []
  protected_surfaces: []
  blockers: []
token_economy: {}
handoff: {}
facts: []
inferences: []
unverified: []

quality_gate:
  passed:
  failures: []
  checks:
    required_inputs_confirmed:
    operations_decomposed:
    evidence_states_precise:
    capability_need_authorization_separated:
    architecture_decision_exclusive:
    readiness_independent:
    cli_first_preserved:
    mcp_fallback_governed:
    token_economy_honest:
    source_of_truth_preserved:
    handoff_authorized_only:
    cli_candidate_evidence_bound:
    approval_boundaries_independent:
```

O quality gate avalia integridade da avaliacao, nao readiness. Falha se input
obrigatorio foi inferido, claim excede evidencia, operacao nao autorizada entra
no handoff, ha mais de uma arquitetura, MCP foi escolhido sem insuficiencia CLI
provada, estimativa virou medicao, fonte tecnica foi promovida externamente sem
aprovacao ou o contrato esta incompleto.

**Saida esperada:** `sucesso=quality_gate.passed`.

---

## Anti-padroes

- Inferir ou defaultar input obrigatorio.
- Iniciar pesquisa com input obrigatorio ausente ou ambiguo.
- Agrupar operacoes diferentes em um unico envelope de autoridade.
- Confundir capacidade, necessidade, autorizacao e disponibilidade.
- Tratar referencia em config como instalacao, autenticacao ou operacao.
- Tratar rota de login como credencial disponivel.
- Pesquisar terceiros quando a CLI oficial ja e suficiente.
- Aprovar candidato terceiro sem validacao dedicada.
- Tratar decisao arquitetural como readiness.
- Tratar sistema externo como fonte dos contratos tecnicos sem aprovacao.
- Incluir operacao nao autorizada no handoff.
- Transformar candidato CLI incompleto em readiness de instalacao.
- Tratar decisao CLI como autorizacao para instalar, autenticar ou executar N2.
- Apresentar estimativa como metrica medida.
- Instalar, configurar, autenticar, operar ou escrever em sistema externo.

---

## Error Handling

**Estrategia:** `abort`

| Erro | Resolucao |
|------|-----------|
| Input obrigatorio ausente ou ambiguo | Parar antes da pesquisa; solicitar somente o campo em modo interativo |
| KB primaria ausente | Abort; nao substituir por fonte externa nem inventar politica |
| Evidencia externa indisponivel | Marcar `unverified`; reduzir confidence ou selecionar blocked |
| CLI sem cobertura provada | Bloquear readiness ou continuar para fallback governado |
| MCP conveniente sem prova contra CLI | Recusar selecao MCP |
| Credencial ou autorizacao ausente | Bloquear readiness e excluir operacoes do handoff |
| Superficie protegida exigida | Selecionar blocked ou escalar rodada dedicada |

---

## Metadata

```yaml
task: connections-avaliar-connection
version: v3

agents:
  - elpisArk

requires_tasks:
  - tasks/connections/inventariar-connections.md
requires_kb:
  - token-economy

tags:
  - connections
  - connection
  - cli-first
  - mcp-fallback
  - fail-closed
  - read-only

created_at: 2026-07-12
updated_at: 2026-07-23
```
