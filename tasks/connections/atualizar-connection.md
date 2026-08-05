---
# TASK DEFINITION

```yaml
task: atualizarConnection()

responsavel: elpisSpencer
departamento: connections
distrito: interno

atomic_layer: Infrastructure
# Atualiza somente Connections existentes; nao cria, remove, valida ou assimila.

source_mode: local_operational_sources
# Request, inventarios, evidencias e config targets sao sempre injetados.

elicit: false

inputs:
  - campo: connection_update_request
    tipo: object
    origem: Agente
    obrigatorio: true
    descricao: Estado atual, estado desejado, evidencia, approval e rollback
    validacao: "schema_version=1; surface_type em cli|mcp; rollback_required=true"

  - campo: runtime_dependencies
    tipo: object
    origem: Sistema
    obrigatorio: true
    descricao: Filesystem, inventory, runners, evidencias e targets injetados
    validacao: "nenhum fallback para rede, registry, secret, MCP ou config nao injetada"

outputs:
  - campo: connection_update
    tipo: object
    destino: Console
    persistido: false
    descricao: Plano ou resultado tecnico com snapshots, rollback e handoff

  - campo: validation_finalization
    tipo: object
    destino: Agente
    persistido: false
    descricao: Delta puro entre validacoes e eventual handoff de refresh
```

---

## Proposito

Atualizar uma Connection existente nas superficies CLI ou MCP sem confundir
mudanca tecnica, validacao operacional e assimilacao de capacidades. O executor
deterministico e `scripts/connections/atualizar-connection.cjs`.

A arquitetura e `task_plus_generic_executor`. O owner funcional e
`elpisSpencer`. A task e interna, nao possui command publico nem workflow
proprio.

---

## Fronteira

```yaml
may:
  - comparar estado atual e desejado
  - planejar update ou no_op
  - executar update aprovado
  - provar delta
  - restaurar estado anterior
  - produzir handoffs

may_not:
  - criar ou remover Connection
  - autenticar ou executar probe
  - promover authentication ou operation
  - alterar ativos de inteligencia
  - executar validar-connection
  - executar assimilar-connection
```

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] Connection atual esta identificada
    blocker: true
    validacao: >-
      connection_ref, surface_id, assessment_ref, current_inventory_ref,
      current_validation_ref e current_state.state_digest presentes
    error_message: "Pre-condicao falhou: estado atual incompleto"

  - [ ] Estado atual possui fingerprints materiais
    blocker: true
    validacao: "runtime_fingerprints correspondem ao inventario ou targets injetados"
    error_message: "Pre-condicao falhou: fingerprint atual divergente"

  - [ ] Estado desejado nao muda identidade estrutural
    blocker: false
    validacao: >-
      package/publisher/registry/manager/scope para CLI e
      server/transport/runtimes/scope/surface_path para MCP
    error_message: "Mudanca estrutural requer reassess em avaliar-connection"

  - [ ] Approval esta vinculado ao plano para execute
    blocker: true
    validacao: "approval.approved=true e approval.plan_ref igual ao plano recalculado"
    error_message: "Pre-condicao falhou: autorizacao ausente ou divergente"

  - [ ] Nenhum secret literal esta presente
    blocker: true
    validacao: "credenciais aparecem somente como nomes de referencias de ambiente"
    error_message: "Pre-condicao falhou: secret literal proibido"
```

---

## Request

```yaml
connection_update_request:
  schema_version: "1"
  system:
  connection_ref:
  surface_id:
  surface_type: cli | mcp
  assessment_ref:
  current_inventory_ref:
  current_validation_ref:

  current_state:
    state_digest:
    identity:
    version:
    runtime_fingerprints: []

  desired_state:
    identity:
    version:
    cli:
    mcp:

  reason:
    type: user_requested | drift | security | compatibility | capability_change
    evidence: []

  approval:
    plan_ref:
    approved: false

  rollback_required: true
```

Approval e qualquer timestamp ficam fora do hash. Secrets literais sao
proibidos em todos os campos.

---

## Superficie CLI v1

Somente `manager=npm`, identidade invariavel e versao `exact_pin`. Upgrade e
downgrade usam argv exato com `shell:false`.

O rollback exige prova local resolvida novamente:

```yaml
rollback_source:
  type: local_artifact | verified_local_source
  source_ref:
  source_digest: sha256:<digest>
  previous_exact_version:
```

Versao nominal, registry remoto ou cache nao comprovado nao constituem
rollback. `pipx`, versao flutuante, identidade divergente, lifecycle script nao
revisado e fonte local nao comprovada bloqueiam. Identidade divergente produz:

```yaml
action: reassess
handoff:
  next_artifact: avaliar-connection
```

Connection CLI ausente produz handoff para `adicionar-cli`.

---

## Superficie MCP v1

Mudancas permitidas dentro da mesma identidade:

```yaml
local_process:
  mutable:
    - executable_identifier
    - arguments
    - environment_reference_names

remote_endpoint:
  mutable:
    - endpoint_reference
    - auth_reference_names
    - header_reference_names
```

Novo executavel local exige evidencia `installed_exact` resolvida por
dependencia injetada. Runner legado pode migrar para executavel direto; o estado
desejado nunca pode usar `npx`, `npm exec`, `pnpm dlx`, `yarn dlx` ou `bunx`.

`${VAR}` e normalizado para o nome `VAR`. O executor nunca le o valor.

Servidor, transport, runtime targets, scope ou surface path divergentes produzem
`reassess`. MCP ausente produz handoff para `adicionar-mcp`. Managed bridge
produz `operator_handoff` para `operator-ui`.

---

## Plano

```yaml
connection_update_plan:
  plan_ref:
  plan_hash:
  action: update | no_op | blocked | reassess | operator_handoff
  current_state_digest:
  desired_state_digest:
  snapshot_before_ref:
  runtime_deltas: []
  expected_delta:
  exact_evidence:
  rollback_plan:
  validation_requirements: []
  blockers: []
```

O hash vincula identidade atual, fingerprints, estado desejado, deltas,
evidencias exatas, rollback e requisitos de validacao. `plan` e read-only.

---

## Resultado

```yaml
connection_update:
  plan_ref:
  action:
  status: planned | updated | no_op | blocked | reassess |
    operator_handoff | rolled_back
  connection_update_plan:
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
    state: pending_validation | none | detected
    added: []
    changed: []
    removed: []
  secret_values_read: false
  connection_state:
    authentication: unverified
    operation: unverified
  handoff:
    next_artifact:
    assimilation_mode:
  quality_gate:
    passed:
    failures: []
```

---

## Execucao e Rollback

`execute` rele o estado, recalcula o plano, valida `plan_ref` e aplica TOCTOU
imediatamente antes de cada efeito.

CLI executa update exato, reinventaria e prova a versao desejada. Qualquer
falha restaura a versao anterior usando a fonte local comprovada.

MCP usa transacao `all_or_nothing`. Cada target preserva bytes, existencia e
mode; falha posterior restaura todos os targets anteriores em ordem reversa.

```yaml
rollback_complete:
  technical_connection_status: restored_previous_state

rollback_incomplete:
  technical_connection_status: unsafe_residual_state
  quality_gate.passed: false
```

Authentication e operation permanecem `unverified` em todos os resultados.

---

## Handoffs

| Condicao | next_artifact | assimilation_mode |
|---|---|---|
| CLI ausente | `adicionar-cli` | null |
| MCP ausente | `adicionar-mcp` | null |
| Mudanca estrutural | `avaliar-connection` | null |
| Managed bridge | `operator-ui` | null |
| Approval ausente/divergente | `decisao-humana` | null |
| Updated ou no_op | `validar-connection` | null |
| Delta relevante pos-validacao | `assimilar-connection` | `refresh` |

Os handoffs nao executam os artefatos seguintes automaticamente.

---

## Finalizacao Pos-Validacao

A funcao pura `finalizePostValidation` compara validation refs, operacoes e
capability states antes/depois.

Sem delta relevante, retorna `capability_delta.state=none` e nenhum handoff.
Com delta relevante, retorna `detected` e handoff `assimilar-connection` em
modo `refresh`. Falha futura da assimilacao nao desfaz o update tecnico.

---

## Passos de Implementacao

1. Validar e normalizar o request; rejeitar secrets e versoes flutuantes.
2. Reler inventario ou config targets injetados e conferir fingerprints.
3. Comparar identidade atual e desejada.
4. Resolver evidencias locais exatas para executavel e rollback.
5. Produzir plano e hash canônicos sem approval.
6. Em execute, recalcular o plano e validar approval.
7. Aplicar TOCTOU e executar a transacao apropriada.
8. Provar o delta ou restaurar integralmente o estado anterior.
9. Emitir resultado com auth/operation `unverified` e handoff tipado.
10. Apos validacao externa, executar somente a comparacao pura de capacidades.

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] O mesmo plano aprovado foi executado
    blocker: true
    validacao: "plan_ref recalculado imediatamente antes do efeito"
    error_message: "Post-condicao falhou: approval stale"

  - [ ] Delta tecnico foi provado ou rollback foi classificado
    blocker: true
    validacao: "expected_delta_proven=true ou rollback.status tipado"
    error_message: "Post-condicao falhou: estado tecnico ambiguo"

  - [ ] Nenhum claim operacional foi promovido
    blocker: true
    validacao: "authentication=unverified e operation=unverified"
    error_message: "Post-condicao falhou: claim excede evidencia"

  - [ ] Assimilacao permanece handoff
    blocker: true
    validacao: "assimilation_executed=false"
    error_message: "Post-condicao falhou: refresh executado automaticamente"
```

---

## Criterios de Aceite

```yaml
acceptance-criteria:
  - [ ] U1-U20 passam somente com fixtures e dependencias injetadas
    blocker: true
    validacao: "node --test scripts/connections/atualizar-connection.test.cjs"
    error_message: "Cobertura governada incompleta"

  - [ ] Primitivas CLI e MCP permanecem genericas
    blocker: true
    validacao: "modulos transacionais nao conhecem adicionar ou atualizar"
    error_message: "Responsabilidade de lifecycle vazou para primitiva"

  - [ ] Produtores de adicao permanecem byte a byte inalterados
    blocker: true
    validacao: "git diff nao inclui adicionar-cli.cjs nem adicionar-mcp.cjs"
    error_message: "Regressao de produtor fora do escopo"

  - [ ] Paridade Codex e idempotencia aprovadas
    blocker: true
    validacao: "conversores sem diff na segunda execucao e audit-codex-parity verde"
    error_message: "Superficie Codex divergente"
```

---

## Error Handling

**Estrategia:** `abort`

| Erro | Resultado |
|---|---|
| `connection_absent` | blocked + handoff para produtor de adicao |
| `structural_identity_change` | reassess + `avaliar-connection` |
| `approval_plan_ref_mismatch` | blocked + `decisao-humana` |
| `snapshot_changed_before_effect` | blocked sem efeito adicional |
| `rollback_source_unproven` | blocked antes do update CLI |
| `unsafe_residual_state` | quality gate false + escalamento humano |

---

## Metadata

```yaml
task: connections-atualizar-connection
version: v1

agents:
  - elpisSpencer

requires_tasks:
  - tasks/connections/avaliar-connection.md
  - tasks/connections/inventariar-connections.md

requires_kb: []

tags:
  - connections
  - lifecycle
  - update
  - rollback

created_at: 2026-08-05
updated_at: 2026-08-05
```
