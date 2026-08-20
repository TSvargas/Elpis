---
# TASK DEFINITION

```yaml
task: validarConnection()

responsavel: elpisSpencer
departamento: connections
distrito: interno

atomic_layer: Infrastructure
# Valida operacao observavel; nunca instala, configura ou autentica.

source_mode: local_inventory_and_authorized_probes
# Inventario N0, definitions locais e resultados tipados sao as fontes tecnicas.

elicit: false
# Plan e execute recebem contratos estruturados e falham fechados.

inputs:
  - campo: connection_validation_request
    tipo: object
    origem: Agente
    obrigatorio: true
    descricao: Superficie selecionada, modo de validacao e contexto opcional de lifecycle
    validacao: >-
      schema_version=1; validation_mode em [standard, prove_absence];
      lifecycle_context ausente ou create somente em standard;
      sem comando, payload ou secret executavel

  - campo: connection_validation_approval
    tipo: object
    origem: User Input
    obrigatorio: false
    descricao: Aprovacao explicita de Nobel vinculada ao plan_ref
    validacao: "obrigatoria em execute; schema/admin permanece false"

  - campo: execution_phase
    tipo: string
    origem: Sistema
    obrigatorio: true
    descricao: Fase sem side effect ou fase autorizada
    validacao: "em [plan, execute]"

outputs:
  - campo: connection_validation
    tipo: object
    destino: Console
    persistido: false
    descricao: Resultado consolidado schema_version 1

  - campo: quality_gate
    tipo: object
    destino: Return value
    persistido: false
    descricao: Integridade da validacao, independente do sucesso operacional

  - campo: validation_summary
    tipo: object
    destino: Agente
    persistido: false
    descricao: Resumo por operacao emitido somente apos execute integro em lifecycle_context=create
```

---

## Proposito

Validar uma connection selecionada sem confundir configuracao, autenticacao,
autorizacao e operacao. Em `prove_absence`, provar somente a ausencia tecnica
por inventario N0. O script `scripts/connections/validar-connection.cjs` e o
unico produtor de plano, hash, dispatch, cleanup, consolidacao e JSON. Esta
task governa o contrato e os gates; nao reimplementa o runner em linguagem
natural.

A task e interna, sem workflow ou command publico. `elpisSpencer` conduz a
validacao como parte do lifecycle tecnico; `elpisArk` conduz o workflow macro.

`lifecycle_context=create` e uma extensao estreita de `standard`: vincula o
contexto ao `plan_ref` e, somente depois de execute integro, produz
`validation_summary` e handoff `assimilar-connection initial`. Ausencia do
campo preserva o contrato standard anterior; `prove_absence` rejeita o campo.

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] Handoff identifica uma superficie observada por inventario N0
    blocker: true
    validacao: "surface_id, type, runtime, scope, identifiers e snapshot_ref existem"
    error_message: "Pre-condicao falhou: identidade operacional ausente"

  - [ ] Operacoes standard possuem autorizacao explicita e independente
    blocker: true
    validacao: >-
      em standard, cada operation_id tem state=allowed e evidencia;
      em prove_absence, operacoes nao sao aceitas
    error_message: "Pre-condicao falhou: operacao nao autorizada"

  - [ ] Probes standard referenciam definitions locais imutaveis
    blocker: true
    validacao: >-
      em standard, adapter_id + definition_ref + SHA-256 resolvem no registry
      local; em prove_absence, probes nao sao aceitos
    error_message: "Pre-condicao falhou: probe nao confiavel"

  - [ ] Autenticacao permanece responsabilidade do operador
    blocker: true
    validacao: "runner nunca le secret, keychain, cookie ou executa login"
    error_message: "Pre-condicao falhou: fronteira de autenticacao violada"
```

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] Plano executado e exatamente o plano aprovado
    blocker: true
    validacao: "execute refaz N0, recompõe o plano e compara plan_ref"
    error_message: "Post-condicao falhou: drift ou TOCTOU ignorado"

  - [ ] Evidencia permanece por operacao
    blocker: true
    validacao: "uma operacao nao promove outra nem amplia permission scope"
    error_message: "Post-condicao falhou: cobertura global inferida"

  - [ ] Write temporario foi removido e verificado
    blocker: true
    validacao: "cleanup roda em finally; residual falha o quality gate"
    error_message: "Post-condicao falhou: estado residual inseguro"

  - [ ] Output e efemero e sanitizado
    blocker: true
    validacao: "persistence=none; nenhum secret, output ilimitado ou path pessoal"
    error_message: "Post-condicao falhou: output inseguro"

  - [ ] Prova de ausencia permaneceu N0
    blocker: true
    validacao: >-
      prove_absence nao resolveu adapter/definition, nao autenticou, nao executou
      probe e manteve operation=unverified
    error_message: "Post-condicao falhou: ausencia foi inferida por operacao externa"
```

---

## Criterios de Aceite

```yaml
acceptance-criteria:
  - [ ] Plan valida e calcula plan_ref sem executar N1 ou N2
    blocker: true
    validacao: "probe_execution.attempted=false"
    error_message: "Criterio nao atendido: plan executou probe"

  - [ ] CLI e MCP usam adapters distintos
    blocker: true
    validacao: "CLI usa executable+argv local com shell=false; MCP usa invocador"
    error_message: "Criterio nao atendido: transports colapsados"

  - [ ] N2 e write exigem aprovacoes proprias
    blocker: true
    validacao: "read_probe_authorized e write_probe_authorized sao gates separados"
    error_message: "Criterio nao atendido: probe executado sem aprovacao"

  - [ ] Schema e administracao permanecem impossiveis na v1
    blocker: true
    validacao: "definition schema_or_admin bloqueia; approval deve ser false"
    error_message: "Criterio nao atendido: escopo estrutural habilitado"

  - [ ] Quality gate nao e sinonimo de operacao bem-sucedida
    blocker: true
    validacao: "blocked ou non_operational corretos podem ter gate true"
    error_message: "Criterio nao atendido: integridade e resultado misturados"

  - [ ] Prove absence falha fechado
    blocker: true
    validacao: >-
      superficie remanescente, snapshot divergente, inventario inseguro ou gate
      de inventario falso produzem absence_proven=false e quality gate falso
    error_message: "Criterio nao atendido: ausencia nao comprovada foi promovida"

  - [ ] Standard permanece compativel
    blocker: true
    validacao: "validation_mode ausente equivale byte a byte a standard explicito"
    error_message: "Criterio nao atendido: contrato anterior sofreu regressao"

  - [ ] Create context e opt-in e plan-bound
    blocker: true
    validacao: >-
      lifecycle_context=create participa do plan_ref; plan nao executa probe;
      standard sem o campo nao recebe validation_summary nem novo handoff
    error_message: "Criterio nao atendido: create vazou para standard global"

  - [ ] Create execute produz resumo para assimilacao initial
    blocker: true
    validacao: >-
      quality gate integro produz validation_ref, operations,
      technical_connection_status e handoff assimilar-connection initial
    error_message: "Criterio nao atendido: resumo create incompleto"
```

---

## Contrato De Entrada

```yaml
connection_validation_request:
  schema_version: "1"
  validation_mode: standard
  lifecycle_context: create # opcional; unico valor permitido quando presente
  system:
  assessment_ref:
  installation_ref:
  selected_surface:
    surface_id:
    type: cli | wrapper | sdk | mcp | plugin | bridge
    runtime:
    scope:
    identifiers: []
    inventory_snapshot_ref:
  expected_version:
    value:
    state: proven | not_applicable
    evidence: []
  authorized_operations:
    - operation_id:
      requirement: required | optional
      authorization:
        state: allowed
        evidence: []
  authentication:
    required:
    operator_confirmed:
    confirmation_provenance: user_provided
    evidence_type:
    secret_storage_requirement:
  probes:
    - probe_id:
      operation_id:
      adapter_id:
      definition_ref:
      definition_hash:
      level: n1 | n2
      mutation: none | temporary_write
      resource_scope:
      expected_result:
        contract: adapter_status
        success_states: []
      cleanup_required:
```

`validation_mode` ausente normaliza para `standard` sem alterar plano, hash ou
output publico anterior quando `lifecycle_context` tambem esta ausente.
`lifecycle_context=create` participa do plano e do hash, impedindo que approval
de standard legado seja reutilizado no caminho create. `prove_absence` usa envelope reduzido e nao aceita
versao esperada, operacoes, autenticacao ou probes:

```yaml
connection_validation_request:
  schema_version: "1"
  validation_mode: prove_absence
  system:
  assessment_ref:
  installation_ref:
  selected_surface:
    surface_id:
    type: cli | mcp
    runtime:
    scope:
    identifiers: []
    inventory_snapshot_ref:
```

`installation_ref` pode ser omitido para hosted ou preexistente quando o
inventario prova a identidade. O request nao aceita `argv`, `command`, `shell`,
`tool_name`, `env`, `payload`, token, secret, password, cookie, session ou
credential value. Comportamento executavel vive somente na definition local.

---

## Aprovacao

```yaml
connection_validation_approval:
  authorized: true
  approved_by: Nobel
  approved_at:
  plan_ref:
  read_probe_authorized:
  write_probe_authorized:
  schema_or_admin_authorized: false
```

Confirmacao de login nao e aprovacao. Aprovacao nao prova autenticacao.
`schema_or_admin_authorized` diferente de `false` sempre bloqueia.

---

## Plan E Execute

### Plan

```bash
node scripts/connections/validar-connection.cjs plan --request "/path/request.json"
```

Valida input; coleta inventario N0; resolve adapter e definition; verifica
operacoes, hash, nivel, mutacao, expected result e cleanup; calcula `plan_ref`.
Nao executa probe.

Em `prove_absence`, `plan` e a operacao final: coleta apenas inventario N0,
calcula `absence-validation:<sha256>` e retorna a prova ou o bloqueio. Nao
resolve adapter/definition e nao requer `execute` ou approval.

### Execute

```bash
node scripts/connections/validar-connection.cjs execute \
  --request "/path/request.json" \
  --approval "/path/approval.json"
```

Refaz inventario e plano imediatamente antes da execucao. Divergencia de
identidade, versao, runtime, scope, binding, definition ou `plan_ref` bloqueia
antes do dispatch.

---

## Prove Absence

`prove_absence` suporta somente CLI e MCP. A evidencia e fresca apenas quando o
snapshot observado corresponde a `selected_surface.inventory_snapshot_ref`, o
inventario e `target_specific` para o mesmo system, ao menos uma fonte N0 foi
`checked`, o quality gate passou e `secret_values_read=false`. A cobertura de
fontes checked/skipped participa do fingerprint da prova.

Ausencia e comprovada quando nao existe superficie relevante ou quando todas as
superficies relevantes carregam explicitamente os estados de ausencia exigidos:

```yaml
cli:
  presence: absent
  installation: absent
  configuration: not_applicable
  authentication: not_applicable
  operation: unverified

mcp:
  presence: absent
  installation: not_applicable
  configuration: absent
  authentication: not_applicable
  operation: unverified
```

`unavailable` nao e estado operacional e nao deve ser introduzido. Nenhuma
evidencia N0 promove autenticacao ou operacao.

```yaml
absence_proven:
quality_gate:
  passed:
  failures: []
handoff:
  next_artifact: assimilar-connection | decisao-humana
  assimilation_mode: refresh | null
  blockers: []
  recommendations: []
```

Superficie ainda presente, snapshot divergente, inventario com gate falso ou
politica de secrets nao comprovada resultam em `absence_proven=false`, gate
falso e handoff para `decisao-humana`. Nesses casos, `presence` e o estado
tecnico aplicavel permanecem `unverified`; o output nao declara ausencia.

---

## Inventario, Definitions E Adapters

O inventario e sempre `target_specific`, `probe_level=n0` e efemero. Presenca
ou configuracao nao provam autenticacao nem operacao.

Cada definition declara familia `cli|mcp`, nivel, mutacao, operation ID,
`schema_or_admin=false`, timeout, output limit, expected result e cleanup. Seu
hash e SHA-256 da representacao canonica sanitizada.

CLI resolve um path ja evidenciado pelo inventario, usa argumentos apenas da
definition, ambiente minimo, timeout, output bounded e `shell:false`. MCP exige
binding explicito e invocador fornecido pelo runtime; tool e argumentos tambem
vem somente da definition. Adapter desconhecido bloqueia. A v1 nao hardcode
sistemas externos nem declara adapter N2 produtivo.

---

## Autenticacao E Cobertura

`operator_confirmed`, credential reference e sessao local nao promovem
autenticacao remota. Sucesso N2 prova apenas o escopo observado; falha tipada
como auth prova `unauthenticated`; erro ambiguo permanece `unverified`. N1 prova
somente comportamento local e carrega a limitacao `local_probe_only`.

Cada `operation_id` produz estado independente:

```yaml
result:
  state: operational | degraded | non_operational | unverified
```

Search nao promove outras leituras; read nao promove write; create nao promove
schema; acesso de workspace nao autoriza administracao.

---

## Write E Cleanup

Write e desabilitado por default. `temporary_write` exige operacao autorizada,
`write_probe_authorized=true`, recurso explicito, definition e cleanup hashados,
baseline, mutacao minima e cleanup deterministico.

Sequencia obrigatoria:

```text
baseline -> temporary write -> validate -> cleanup em finally
-> verify cleanup -> inventory after
```

Create sem cleanup, cleanup manual ou recurso nao delimitado bloqueiam. Residual
produz `quality_gate.passed=false` e handoff `decisao-humana` com
`unsafe_residual_state`. Schema, usuarios, permissoes administrativas e
alteracoes estruturais permanecem bloqueados.

---

## Consolidacao E Output

Estados finais: `operational`, `partially_operational`, `degraded`,
`non_operational`, `blocked`.

- `operational`: todas as operacoes required foram provadas operational.
- `partially_operational`: uma operacao e operational e outra required nao e.
- `degraded`: limitacoes conhecidas impedem o contrato integral.
- `non_operational`: todas as required falharam conclusivamente.
- `blocked`: gates impediram conclusao suficiente.

Resultados individuais nunca sao apagados. O output inclui
`connection_validation`, input, approval, inventarios before/after,
autenticacao, plano, execucao, operacoes, estado, cleanup, drift,
fatos/inferencias/nao verificado, handoff e quality gate.

O quality gate mede integridade da validacao. Resultado `operational`,
`non_operational` ou `blocked` pode passar quando a conclusao e correta e
nenhuma execucao indevida ocorreu.

Em `lifecycle_context=create`, execute integro acrescenta:

```yaml
validation_summary:
  validation_ref: validation:sha256:<hash>
  operations:
    - operation_id:
      validation_state:
      authorization_state:
      mutation:
      evidence: []
  technical_connection_status:
```

O hash cobre `plan_ref`, operacoes normalizadas e estado tecnico. Plan nao
produz o resumo e nenhuma confirmacao humana substitui evidencia de probe.

---

## Handoffs

```yaml
handoff:
  next_task: atualizar-connection | remover-connection | decisao-humana | none
  blockers: []
  recommendations: []
```

Residual ou ambiguidade de autorizacao vai para `decisao-humana`. Resultado
incompleto sem estado inseguro pode seguir para `atualizar-connection`.

Somente em `standard + lifecycle_context=create`, execute com quality gate
integro produz:

```yaml
handoff:
  next_artifact: assimilar-connection
  assimilation_mode: initial
  blockers: []
  recommendations: []
```

Esse handoff nao executa a assimilacao. Standard sem contexto continua usando
`next_task`; update/remove nao sao reclassificados como create.

Em `prove_absence`, ausencia comprovada produz `next_artifact=assimilar-connection`
com `assimilation_mode=refresh`. Qualquer evidencia remanescente ou inventario
inconclusivo produz `next_artifact=decisao-humana`. O handoff nao executa a
assimilacao.

---

## Anti-Patterns

- Usar configuracao, login confirmado ou credential ref como prova operacional.
- Aceitar argv, tool, env, payload ou secret no request.
- Executar N2 sem aprovacao read ou write correspondente.
- Inferir cobertura global de um probe.
- Fazer create sem cleanup automatico e verificavel.
- Tratar schema/admin como write comum.
- Persistir output, plano, inventario ou evidencia sensivel.
- Usar adapter, autenticacao, N1, N2 ou rede para provar ausencia.
- Emitir `unavailable` como estado operacional.
- Aplicar o handoff de create a todo standard ou a prove_absence.
- Tratar `elpisArk` como executor tecnico da validacao.

---

## Fatos, Inferencias E Nao Verificado

`facts` contem apenas inventario e resultados observados. `inferences` explicita
deducoes limitadas pelo escopo. `unverified` preserva claims sem evidencia
suficiente. Nenhum dos tres substitui autorizacao.
