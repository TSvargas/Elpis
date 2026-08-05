---
# TASK DEFINITION

```yaml
task: removerConnection()

responsavel: elpisSpencer
departamento: connections
distrito: interno

atomic_layer: Infrastructure
# Remove somente a superficie tecnica aprovada. Nao altera inteligencia.

source_mode: local_inventory_and_governed_impact
# Inventario N0, removal_impact e config targets injetados sao as fontes.

elicit: false
# Plan e execute usam envelopes estruturados; approval vincula o plan_ref.

inputs:
  - campo: connection_removal_request
    tipo: object
    origem: Agente
    obrigatorio: true
    descricao: Estado atual, impacto calculado, rollback e approval
    validacao: "schema_version=1; surface_type em [cli, mcp]; sem secret literal"

  - campo: execution_phase
    tipo: string
    origem: Sistema
    obrigatorio: true
    descricao: Fase read-only ou fase autorizada
    validacao: "em [plan, execute]"

outputs:
  - campo: connection_removal
    tipo: object
    destino: Console
    persistido: false
    descricao: Plano ou resultado tecnico com rollback e handoff tipado

  - campo: quality_gate
    tipo: object
    destino: Return value
    persistido: false
    descricao: Integridade da operacao, independente do refresh futuro
```

---

## Proposito

Remover de forma governada uma Connection CLI npm ou uma entrada MCP cuja
identidade, impacto e reversibilidade tenham sido provados. O executor unico e
`scripts/connections/remover-connection.cjs`.

Esta task pode:

- recalcular impacto e produzir plano deterministico;
- remover CLI npm ou MCP aprovado;
- provar o delta tecnico por inventario/config local;
- restaurar o estado tecnico anterior;
- produzir handoffs sem executa-los.

Esta task nao pode:

- alterar task, workflow, agent ou KB;
- apagar credencial ou ler seu valor;
- autenticar, executar probe, Connection, MCP ou chamada de rede;
- remover managed bridge ou executavel local de um MCP;
- executar `validar-connection`, `assimilar-connection` ou handoff Ark.

A task e interna. Nao possui command publico ou workflow proprio.

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] Estado atual e exato
    blocker: true
    validacao: >-
      state_digest, identity, version e runtime_fingerprints correspondem ao
      inventario N0 ou aos config targets injetados
    error_message: "Pre-condicao falhou: estado atual divergente"

  - [ ] Impacto foi integralmente vinculado
    blocker: true
    validacao: >-
      impact_digest e impact_ref sao recalculados; gate recebido equivale ao
      gate derivado de consumidores, criticidade, fallback, completude e frescor
    error_message: "Pre-condicao falhou: impacto divergente"

  - [ ] Remocao e reversivel
    blocker: true
    validacao: >-
      CLI possui artefato local exato; MCP possui snapshot de bytes, existencia
      e mode para todos os runtimes
    error_message: "Pre-condicao falhou: rollback nao comprovado"

  - [ ] Execute possui approval exato
    blocker: true
    validacao: "approval.approved=true e approval.plan_ref igual ao plano recalculado"
    error_message: "Pre-condicao falhou: approval ausente ou stale"

  - [ ] Nenhum secret literal foi recebido
    blocker: true
    validacao: "credenciais aparecem somente como nomes de referencias de ambiente"
    error_message: "Pre-condicao falhou: secret literal proibido"
```

---

## Request

```yaml
connection_removal_request:
  schema_version: "1"
  system:
  connection_ref:
  surface_id:
  surface_type: cli | mcp
  assessment_ref:
  current_inventory_ref:
  current_validation_ref:
  current_assimilation_ref:

  current_state:
    state_digest:
    identity:
    version:
    runtime_fingerprints: []

  removal_impact:
    impact_ref:
    impact_digest:
    connection_ref:
    capability_ids: []
    consumers: []
    inventory_complete:
    evidence_fresh:
    ark_handoffs: []
    gate:
      status: safe | conditional | blocked
      conditions: []
      blockers: []

  cli:
    rollback_source:
  mcp:
    expected_configuration:
    credential_reference_names: []

  reason:
    type: user_requested | deprecated | security | replacement | unavailable
    evidence: []

  approval:
    plan_ref:
    approved: false

  rollback_required: true
```

Para CLI, `mcp=null`. Para MCP, `cli=null`. Approval e timestamps ficam fora do
hash do plano. Secrets literais sao proibidos em qualquer campo.

---

## Impact Gate

O executor nunca confia em `impact_digest`, `impact_ref` ou `gate` recebidos.
Ele normaliza consumidores/handoffs, recalcula o digest e deriva o gate com
precedencia `blocked` -> `conditional` -> `safe`.

```yaml
safe:
  removal_candidate: true

conditional:
  removal_candidate: true
  condition_approval: approval exato do plano que contem conditions

blocked:
  removal_candidate: false
  next_artifact: decisao-humana
```

Bloqueadores:

- `inventory_complete=false`;
- `evidence_fresh=false`;
- consumidor sem evidencia;
- `criticality=unknown`;
- fallback `proposed`, `absent` ou `unknown`;
- consumidor critical sem fallback verified;
- fallback verified sem `capability_ref`;
- gate, digest ou ref divergente.

Todos os `ark_handoffs` devem permanecer `status=proposed`. O plano vincula o
payload integral de impacto, inclusive consumidores, evidencias sanitizadas,
handoffs e gate recalculado.

---

## CLI V1

Somente `manager=npm`, `scope=user`, identidade exata e versao `exact_pin`.
`pipx`, scope incerto e manager desconhecido bloqueiam.

```yaml
rollback_source:
  type: local_artifact | verified_local_source
  source_ref:
  source_digest: sha256:<64-hex>
  previous_exact_version:
```

O resolver injetado deve reverificar a mesma evidencia no plan, imediatamente
antes da remocao e antes do rollback. URL, registry, cache presumido ou versao
nominal nao constituem rollback.

Primitivas reutilizadas:

- `buildUninstallArgv`;
- `buildLocalRestoreArgv`;
- `executeArgv` com `shell:false`;
- `snapshotInstalledState`;
- `validateExactInstallationDelta`;
- `baselineAbsent`.

Uninstall e restore usam `--ignore-scripts`; nenhum lifecycle script e
executado. Ausencia integral produz `no_op`. Fingerprint, identidade ou
inventario divergente produz `reassess` para `avaliar-connection`.

---

## MCP V1

`mcp.expected_configuration` possui uma entrada semantica por
`identity.runtime_targets[]`. A entrada deve ser exatamente equivalente antes
de ser removida.

`prepareTargetRemoval`:

- retorna `absent` sem bytes de escrita quando a entrada nao existe;
- retorna `divergent` sem mutacao quando a configuracao difere;
- remove somente a entrada equivalente;
- preserva conteudo nao relacionado em JSON e TOML.

`executeTargetTransaction` preserva mode, usa escrita atomica, confere
fingerprint imediatamente antes de cada efeito e restaura bytes/existencia/mode
em ordem reversa. Dois runtimes formam uma transacao `all_or_nothing`.

Remover configuracao MCP nao remove seu executavel local. `managed_bridge`
produz `operator_handoff` para `operator-ui` e nenhuma escrita local.

---

## Credential Cleanup

Os nomes declarados devem corresponder exatamente as referencias presentes na
configuracao esperada. O executor nunca resolve seus valores.

```yaml
credential_cleanup:
  required: true | false
  owner: operator
  status: proposed
  reference_names: []
```

A task nao edita `mcp-secrets.env`, shell, keychain, token, credencial externa
ou provedor. Credential cleanup nao faz parte da transacao tecnica.

---

## Plano

```yaml
connection_removal_plan:
  plan_ref:
  plan_hash:
  action: remove | no_op | blocked | reassess | operator_handoff
  current_state_digest:
  impact_digest:
  impact_gate:
  snapshot_before_ref:
  runtime_deltas: []
  expected_delta:
  rollback_plan:
  post_removal_checks: []
  credential_cleanup:
  blockers: []
```

O hash vincula request sem approval, identidade, fingerprints, impacto
integral, gate calculado, deltas, rollback, credential cleanup e prova de
ausencia esperada. `plan` nao executa efeito.

---

## Execute, TOCTOU E Rollback

Sequencia obrigatoria:

1. validar e normalizar novamente o request;
2. recalcular impacto, gate e plano;
3. validar approval contra o novo `plan_ref`;
4. reverificar rollback local CLI;
5. reler inventario ou config target;
6. aplicar fingerprint TOCTOU imediatamente antes do efeito;
7. remover usando a primitiva da superficie;
8. reinventariar/reler e provar ausencia tecnica;
9. restaurar integralmente se comando, escrita ou prova falhar.

```yaml
rollback_complete:
  technical_connection_status: restored_previous_state

rollback_incomplete:
  technical_connection_status: unsafe_residual_state
  quality_gate.passed: false
  handoff.next_artifact: decisao-humana
```

Rollback cobre somente a transacao tecnica. Falha futura de validacao,
assimilacao ou Ark nao desfaz remocao tecnicamente concluida.

---

## Output

```yaml
connection_removal:
  plan_ref:
  action:
  status: planned | removed | no_op | blocked | reassess |
    operator_handoff | rolled_back
  connection_removal_plan:
  impact_ref:
  impact_gate:
  snapshot_before_ref:
  snapshot_after_ref:
  expected_delta_proven:
  previous_state:
  resulting_state:
  rollback:
    required:
    attempted:
    status:
  technical_connection_status:
  capability_delta:
    state: pending_validation
    removed: []
  credential_cleanup:
    required:
    owner: operator
    status: proposed
    reference_names: []
  secret_values_read: false
  connection_state:
    presence:
    installation:
    configuration:
    authentication:
    operation:
  handoff:
    next_artifact:
    validation_mode:
    assimilation_mode: null
  quality_gate:
    passed:
    failures: []
```

Remocao ou `no_op` tecnicamente provado produz handoff para
`validar-connection` com `validation_mode=prove_absence`. Somente a validacao
posterior pode encaminhar `assimilar-connection refresh`.

Authentication nunca e promovida. Em superficie ausente fica
`not_applicable`; operation permanece `unverified`.

---

## Handoffs

| Condicao | next_artifact | validation_mode | assimilation_mode |
|---|---|---|---|
| Impacto bloqueado | `decisao-humana` | null | null |
| Drift estrutural/identidade | `avaliar-connection` | null | null |
| Managed bridge | `operator-ui` | null | null |
| Removido ou no_op provado | `validar-connection` | `prove_absence` | null |
| Rollback completo | null | null | null |
| Rollback incompleto | `decisao-humana` | null | null |

Handoffs nao sao executados por esta task.

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] O mesmo plano aprovado foi executado
    blocker: true
    validacao: "plan_ref foi recalculado e TOCTOU aplicado antes do efeito"
    error_message: "Post-condicao falhou: approval stale"

  - [ ] Delta ou rollback foi provado
    blocker: true
    validacao: >-
      expected_delta_proven=true ou rollback.status em
      [complete, unsafe_residual_state]
    error_message: "Post-condicao falhou: estado tecnico ambiguo"

  - [ ] Nenhum claim operacional foi promovido
    blocker: true
    validacao: "operation=unverified e nenhuma autenticacao foi executada"
    error_message: "Post-condicao falhou: claim excede evidencia"

  - [ ] Inteligencia e credenciais permaneceram intactas
    blocker: true
    validacao: >-
      nenhum ativo foi alterado e credential_cleanup.status permanece proposed
    error_message: "Post-condicao falhou: fronteira funcional violada"

  - [ ] Assimilacao permaneceu handoff futuro
    blocker: true
    validacao: "handoff.assimilation_mode=null em todos os outputs desta task"
    error_message: "Post-condicao falhou: refresh executado prematuramente"
```

---

## Criterios De Aceite

```yaml
acceptance-criteria:
  - [ ] R1-R20 passam somente com fixtures e dependencias injetadas
    blocker: true
    validacao: "node --test scripts/connections/remover-connection.test.cjs"
    error_message: "Cobertura governada incompleta"

  - [ ] Primitiva MCP permanece generica
    blocker: true
    validacao: "connection-mcp-transaction nao conhece remover-connection"
    error_message: "Responsabilidade de lifecycle vazou para transacao"

  - [ ] Produtores existentes permanecem inalterados
    blocker: true
    validacao: >-
      suites adicionar-cli, adicionar-mcp e atualizar-connection continuam verdes
    error_message: "Regressao em produtor existente"

  - [ ] Paridade Codex e idempotencia passam
    blocker: true
    validacao: "conversores sem diff na segunda execucao e audit verde"
    error_message: "Superficie Codex divergente"
```

---

## Walkthrough Deterministico R1-R20

```yaml
R1_absent: "no_op; handoff prove_absence"
R2_cli_npm_exact: "remove; shell false; rollback local"
R3_conditional: "approval do plan_ref com conditions obrigatorio"
R4_impact_blocked: "nenhum efeito; decisao-humana"
R5_identity_drift: "reassess; avaliar-connection"
R6_rollback_unproven: "blocked antes do runner"
R7_pipx_or_scope_unknown: "blocked"
R8_mcp_single_runtime: "remove somente entrada planejada"
R9_json_toml_preserved: "conteudo nao relacionado e mode preservados"
R10_mcp_two_runtimes: "all_or_nothing"
R11_second_runtime_failure: "primeiro restaurado byte a byte"
R12_toctou: "blocked antes da escrita stale"
R13_wrong_approval: "blocked antes do runner"
R14_rollback_incomplete: "unsafe_residual_state; gate false"
R15_managed_bridge: "operator-ui"
R16_credentials: "cleanup proposed; valores e arquivo intactos"
R17_intelligence_assets: "inalterados"
R18_final_handoff: "validar-connection prove_absence; auth/op nao promovidos"
R19_assimilation: "nao executada; Ark handoffs proposed"
R20_impact_recalculated: "digest/gate divergente bloqueia"
```

---

## Error Handling

**Estrategia:** `abort` antes do efeito; rollback integral apos qualquer efeito.

| Erro | Resultado |
|---|---|
| `impact_digest_mismatch` | blocked + `decisao-humana` |
| `impact_gate_mismatch` | blocked + `decisao-humana` |
| `current_fingerprint_mismatch` | reassess + `avaliar-connection` |
| `pipx_removal_unsupported` | blocked |
| `rollback_source_unproven` | blocked antes do runner |
| `configuration_divergent` | reassess sem escrita |
| `snapshot_changed_before_effect` | blocked sem efeito adicional |
| `unsafe_residual_state` | gate false + `decisao-humana` |

---

## Metadata

```yaml
task: connections-remover-connection
version: v1

agents:
  - elpisSpencer

requires_tasks:
  - tasks/connections/inventariar-connections.md
  - tasks/connections/validar-connection.md
  - tasks/connections/assimilar-connection.md

requires_kb: []

tags:
  - connections
  - removal
  - cli
  - mcp
  - rollback
  - internal

created_at: 2026-08-05
updated_at: 2026-08-05
```
