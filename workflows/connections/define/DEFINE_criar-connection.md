# DEFINE: Criar Connection

> Contrato do ponto de entrada publico `connections:criar-connection`. A v5.0
> consolida o lifecycle governado de criacao sem criar workflow global, state
> store, autenticacao por agente ou mutacao automatica de inteligencia.

---

## Metadata

| Campo | Valor |
|---|---|
| Processo | `criar-connection` |
| Versao | `v5.0` |
| Data | 2026-08-20 |
| Autor | @elpisArk |
| Status | `Pronto para Execucao` |
| Clarity Score | 15/15 |
| Departamento | `connections` |
| Workflow | `workflows/connections/criar-connection.yaml` |

---

## Problem Statement

A v4.2 encerrava depois da avaliacao. As tasks de inventario, adicao CLI/MCP,
validacao e assimilacao existiam, mas o ponto de entrada publico nao conduzia o
lifecycle completo. Continuidades dependiam de handoffs heterogeneos e de um
`state_file`, sem contrato terminal macro nem separacao entre sucesso tecnico e
assimilacao.

A v5.0 conecta os ativos existentes sob um unico workflow publico. O macro
reutiliza o inventario N0 produzido ou referenciado por `avaliar-connection`,
separa plan de execute, pausa para approvals e operador, valida em contexto
`create`, assimila em modo `initial` e termina com propostas para Ark.

---

## Target Users

| Usuario | Papel | Responsabilidade |
|---|---|---|
| Nobel | Operador e aprovador | Autorizar planos e executar login/operator-ui |
| elpisSpencer | Owner funcional | Conduzir lifecycle tecnico de Connections |
| elpisArk | Condutor macro | Conduzir workflow e receber propostas de inteligencia |

---

## Goals

- Manter `/connections:criar-connection` como unico ponto de entrada publico.
- Preservar entrada natural e elicitacao adaptativa.
- Avaliar antes de planejar qualquer mutacao.
- Produzir ou referenciar um unico inventario N0 durante a avaliacao.
- Separar `eligible_for_plan` de `authorized_to_execute`.
- Usar apenas `adicionar-cli`, `adicionar-mcp` e `validar-connection` existentes.
- Pausar para authorization, login/OAuth e operator-ui.
- Executar `validar-connection standard` somente com `lifecycle_context=create`.
- Executar `assimilar-connection initial` somente com inputs integros.
- Emitir `ark_handoffs` apenas como `proposed` e nunca executa-los.
- Reconhecer manutencao e terminar com handoff independente.
- Transportar status tecnico e de assimilacao separadamente.

---

## Topology

```text
entrada natural
→ elicitacao adaptativa
→ avaliar-connection
→ consumir inventory_snapshot_ref da avaliacao
→ decisao de superficie
   ├─ CLI → adicionar-cli plan → approval → execute
   ├─ MCP → adicionar-mcp plan → approval → execute
   ├─ managed bridge → operator-ui → novo N0
   ├─ wrapper → decision_required
   ├─ blocked/pending → blocked | decision_required
   └─ maintenance → handoff + terminal
→ autenticacao pelo operador quando necessaria
→ validar-connection standard/create plan → approval → execute
→ assimilar-connection initial
→ ark_handoffs proposed
→ terminal
```

---

## Constitutional Safety

```yaml
ownership:
  functional_owner: elpisSpencer
  workflow_conductor: elpisArk

safety:
  install_without_explicit_authorization: false
  authentication_by_agent: false
  secret_reading: false
  automatic_meta_workflow_execution: false
  automatic_intelligence_mutation: false
```

Research e repository evidence informam; nunca autorizam. N0 nunca promove:

```yaml
authentication: unverified
operation: unverified
```

---

## Inventory Contract

`avaliar-connection` e o owner do inventario inicial. Ele consome snapshot
recorrente integro ou executa uma unica coleta `target_specific`, N0 e efemera.
O macro recebe:

```yaml
assessment_ref:
inventory_snapshot_ref:
surface_inventory:
```

O step seguinte usa `action=consume_reference`. Nova coleta so e permitida com
um destes motivos explicitos:

- snapshot stale;
- identidade da superficie mudou;
- produtor downstream exige nova leitura para TOCTOU;
- retorno de `operator-ui` exige provar o novo estado local.

Executar segunda coleta apenas para representar a seta do YAML e regressao.

---

## Plan And Execute

```yaml
plan_readiness:
  eligible_for_plan:
  blockers: []

authorized_to_execute: false
```

Plan e read-only. Execute exige cumulativamente readiness, `plan_ref` integro e
fresco, approval explicito para o hash exato e TOCTOU imediatamente antes do
efeito. Approval stale nunca e reutilizado; o workflow volta a plan e solicita
novo approval.

Autorizacao arquitetural, confirmacao de login, referencia de credencial e
presenca em config nao autorizam instalacao, probe ou escrita.

---

## Pause And Resume

Toda pausa retorna:

```yaml
resume_artifact:
  schema_version: "1"
  workflow_id: connections-criar-connection
  resume_at:
  trigger:
  required_inputs: []
  refs:
    assessment_ref:
    inventory_snapshot_ref:
    plan_ref:
    connection_ref:
    validation_ref:
  freshness_checks: []
  completed_steps: []
  persistence: none
```

O artefato nao e session engine. Ele carrega apenas refs, blockers, inputs e o
ponto de retomada. Etapas concluidas nao se repetem. Antes de qualquer efeito,
freshness e plano sao recalculados.

| Pausa | Terminal | Resume |
|---|---|---|
| Approval de install/config | `decision_required` | execute do produtor correspondente |
| Approval de validacao | `decision_required` | `validar-connection execute` |
| Login/OAuth | `operator_action_required` | `validar-connection plan` |
| Managed bridge | `operator_action_required` | novo inventario N0, depois validacao |
| Wrapper/pending | `decision_required` | decisao de superficie |

Confirmacao humana de login nao e prova tecnica. Autenticacao e operacao so
mudam por resultado tipado de validacao autorizada.

---

## Validation Create Context

O request usa:

```yaml
validation_mode: standard
lifecycle_context: create
```

Plan continua sem probe. Execute autorizado produz:

```yaml
validation_summary:
  validation_ref:
  operations: []
  technical_connection_status:

handoff:
  next_artifact: assimilar-connection
  assimilation_mode: initial
```

Ausencia de `lifecycle_context` preserva standard legado. `prove_absence` nao
aceita o campo e permanece rota de removal.

---

## Assimilation And Ark

Assimilacao exige catalogo com refs/digests SHA-256, coverage e depth, alem de
`validation_summary` e `asset_scope` bounded. Usa sempre:

```yaml
assimilation_mode: initial
```

O resultado nao altera inteligencia. Todos os handoffs obedecem:

```yaml
status: proposed
authorization_required: true
```

O macro nao chama `connections-criar-*` nem `connections-atualizar-*`. Ark
recebe as propostas e somente as conduz em operacao posterior autorizada.

---

## Maintenance

```yaml
maintenance_handoff:
  next_artifact: atualizar-connection | remover-connection
  status: proposed
```

Ao emitir esse contrato, `criar-connection` termina. Update e removal nao sao
steps do caminho create.

---

## Status And Terminals

```yaml
technical_connection_status:
  state: operational | partially_operational | degraded | non_operational | blocked
  source_ref:

assimilation_status:
  state: complete | partial | blocked | not_required | stale
  source_ref:

terminal:
  - success
  - partial_success
  - blocked
  - decision_required
  - operator_action_required
  - failed
```

- `success`: tecnico operational e assimilacao complete/not_required.
- `partial_success`: estado tecnico valido preservado, mas validacao ou
  assimilacao partial, degraded, blocked ou stale.
- `blocked`: nenhum caminho executavel imediato.
- `decision_required`: falta escolha ou autorizacao humana.
- `operator_action_required`: login/OAuth/operator-ui ou acao externa manual.
- `failed`: contrato, quality gate ou safety violado; inclui residual inseguro.

Falha de assimilacao, handoff Ark ainda nao autorizado ou falha posterior de
meta-workflow nunca faz rollback de Connection tecnicamente correta. Handoff
Ark `proposed` nao reduz `success`.

---

## Acceptance Tests

1. Command descreve lifecycle completo e aponta ao workflow existente.
2. Elicitacao adaptativa continua extraindo todos os inputs antes de perguntar.
3. Avaliacao precede plan e execute.
4. Snapshot da avaliacao e reutilizado; duplicacao sem motivo falha.
5. CLI e MCP possuem plan, approval exato e execute separado.
6. Managed bridge e login terminam em acao do operador.
7. Wrapper, blocked e pending nunca avancam automaticamente.
8. Validacao create produz resumo sem alterar standard legado ou prove_absence.
9. Assimilacao initial exige catalogo, resumo e asset scope integros.
10. Ark recebe somente propostas; nenhum meta-workflow executa.
11. Status tecnico e de assimilacao permanecem independentes.
12. Existem exatamente seis terminais, sem sinonimos.
13. Maintenance termina em handoff e nao executa update/remove.
14. Resume e efemero, sem arquivo de estado persistido ou novo state store.
15. N0, ownership e safety constitucional permanecem fail-closed.
16. Nenhum path depende do parent Umbrella ou do sibling OrisonOs.

---

## Out Of Scope

- Criar workflow global adicional.
- Criar nova engine de sessao ou persistencia.
- Alterar produtores de CLI, MCP, inventario, assimilacao, update ou removal.
- Executar login, OAuth, secret read ou configuracao real pelo agente.
- Executar meta-workflow ou mutar inteligencia automaticamente.
- Transformar update/remove em etapas sequenciais de create.

---

## Clarity Score Breakdown

| Elemento | Pontuacao | Evidencia |
|---|---:|---|
| Problem Statement | 3 | Gap v4.2 e objetivo v5.0 explicitos |
| Target Users | 3 | Operador, owner funcional e condutor separados |
| Goals | 3 | Lifecycle, safety, resume e maintenance cobertos |
| Success Criteria | 3 | Contratos binarios e auditaveis |
| Scope | 3 | Protected scope e proibicoes explicitos |
| Total | **15/15** | Pronto para execucao |

---

## Open Questions

Nenhuma. O teste macro real e a eventual autorizacao dos handoffs Ark pertencem
a rodadas posteriores.
