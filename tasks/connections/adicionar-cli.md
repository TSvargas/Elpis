---
# TASK DEFINITION

```yaml
task: adicionarCli()

responsavel: elpisArk
departamento: connections
distrito: interno

atomic_layer: Infrastructure
# Provisiona somente uma CLI previamente aprovada; nao decide arquitetura.

source_mode: local_operational_sources
# Handoff, inventory e estado local sao as fontes. Nao pesquisa candidatos.

elicit: false
# Plan e execute recebem JSON estruturado; input invalido falha antes de operar.

inputs:
  - campo: cli_install_request
    tipo: object
    origem: Agente
    obrigatorio: true
    descricao: Candidato CLI aprovado e evidencias herdadas de avaliar-connection
    validacao: >-
      schema_version=1; selected=cli; proveniencia proven; exact pin; manager
      npm ou pipx; scope user; package/binario presentes; rollback_required=true

  - campo: installation_approval
    tipo: object
    origem: User Input
    obrigatorio: false
    descricao: Autorizacao explicita de Nobel vinculada ao plano
    validacao: >-
      obrigatoria somente em execute; authorized=true, approved_by=Nobel,
      approved_at valido e plan_ref identico ao plano recalculado

  - campo: execution_phase
    tipo: string
    origem: Sistema
    obrigatorio: true
    descricao: Fase sem side effect ou fase autorizada
    validacao: "em [plan, execute]"

outputs:
  - campo: cli_installation
    tipo: object
    destino: Console
    persistido: false
    descricao: Acao, resultado e estado de implementacao

  - campo: installation_plan
    tipo: object
    destino: Console
    persistido: false
    descricao: Plano sanitizado, deterministico e identificado por plan_ref

  - campo: inventory_before
    tipo: object
    destino: Console
    persistido: false
    descricao: Baseline N0 target-specific e superficies relevantes

  - campo: inventory_after
    tipo: object
    destino: Console
    persistido: false
    descricao: Snapshot N0 posterior quando execute prossegue

  - campo: delta_validation
    tipo: object
    destino: Console
    persistido: false
    descricao: Comparacao entre delta esperado e observado

  - campo: rollback
    tipo: object
    destino: Console
    persistido: false
    descricao: Tentativa, exit code e restauracao do baseline

  - campo: authentication_handoff
    tipo: object
    destino: Console
    persistido: false
    descricao: Instrucao aprovada para o operador; nunca login executado

  - campo: validation_handoff
    tipo: object
    destino: Console
    persistido: false
    descricao: Pre-requisitos para futura validar-connection

  - campo: quality_gate
    tipo: object
    destino: Console
    persistido: false
    descricao: Integridade da execucao, independente do sucesso da instalacao
```

---

## Proposito

Consumir um candidato CLI produzido por `avaliar-connection`, provar o estado
before, construir um plano imutavel, exigir autorizacao vinculada ao hash e
executar somente npm ou pipx user-scope. O produtor operacional continua sendo
`scripts/connections/inventariar-connections.cjs`; o executor
`scripts/connections/adicionar-cli.cjs` governa plano, adapter, delta e rollback.

A v1 suporta `install` e `no_op`. Update, repair, troca de versao, migracao de
manager ou mudanca de escopo sao bloqueados e delegados para futura
`atualizar-connection`.

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] Handoff possui decisao CLI e candidato identificavel
    blocker: true
    validacao: "architecture_decision.selected=cli; system, assessment_ref, package e binario existem"
    error_message: "Pre-condicao falhou: candidato CLI ausente ou arquitetura diferente"

  - [ ] Proveniencia e versao permitem instalacao governada
    blocker: true
    validacao: >-
      provenance.state=proven; publisher/source/registry/repository/license/
      release_status/evidence presentes; version.policy=exact_pin
    error_message: "Pre-condicao falhou: proveniencia insuficiente ou versao flutuante"

  - [ ] Manager e escopo pertencem a v1
    blocker: true
    validacao: "manager em [npm,pipx], scope=user e nenhum privilegio elevado"
    error_message: "Pre-condicao falhou: manager ou escopo fora da allowlist"

  - [ ] Lifecycle scripts possuem politica fechada
    blocker: true
    validacao: >-
      nao requeridos usam disabled; requeridos usam reviewed_and_authorized
      com evidencia de revisao
    error_message: "Pre-condicao falhou: lifecycle script nao revisado"

  - [ ] Rollback e obrigatorio
    blocker: true
    validacao: "rollback_required=true e adapter possui uninstall deterministico"
    error_message: "Pre-condicao falhou: rollback indisponivel"
```

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] Plano executado e o mesmo plano aprovado
    blocker: true
    validacao: "execute recalculou plan_ref imediatamente antes do runner"
    error_message: "Post-condicao falhou: plano mudou depois da aprovacao"

  - [ ] Inventarios permanecem N0 e efemeros
    blocker: true
    validacao: "target_specific, probe_level=n0, snapshot.persistence=none"
    error_message: "Post-condicao falhou: probe ou persistencia indevida"

  - [ ] Resultado nao excede evidencia
    blocker: true
    validacao: >-
      installed prova somente presence/installation/version; auth e operation
      nao sao promovidos
    error_message: "Post-condicao falhou: claim tecnico indevido"

  - [ ] Falha parcial foi restaurada ou marcada insegura
    blocker: true
    validacao: >-
      rollback seguro prova baseline_restored=true; residual produz
      quality_gate=false e implementation_state=unsafe_residual_state
    error_message: "Post-condicao falhou: estado residual ocultado"
```

---

## Criterios de Aceite

```yaml
acceptance-criteria:
  - [ ] Plan nunca instala
    blocker: true
    validacao: "subcomando plan nao chama runner de manager"
    error_message: "Criterio nao atendido: plan produziu side effect"

  - [ ] Execute exige approval plan-bound
    blocker: true
    validacao: "authorized, Nobel, approved_at e plan_ref exato"
    error_message: "Criterio nao atendido: autorizacao ausente ou TOCTOU aberto"

  - [ ] Executor nao aceita comando fornecido pelo usuario
    blocker: true
    validacao: "argv e rollback argv sao construidos pelo adapter com shell=false"
    error_message: "Criterio nao atendido: input controla comando"

  - [ ] Somente npm e pipx user-scope executam
    blocker: true
    validacao: "outros managers, project/system, sudo, PATH e shell rc bloqueados"
    error_message: "Criterio nao atendido: fronteira v1 ampliada"

  - [ ] Rollback nunca remove preexistente
    blocker: true
    validacao: "before_proved_absent=true antes de qualquer uninstall automatico"
    error_message: "Criterio nao atendido: rollback inseguro"

  - [ ] Login e N2 permanecem handoff
    blocker: true
    validacao: "authentication.completed=false e validation.n2_authorized=false"
    error_message: "Criterio nao atendido: operacao externa executada"
```

---

## Contrato De Entrada

```yaml
cli_install_request:
  schema_version: "1"
  system:
  assessment_ref:
  architecture_decision:
    selected: cli
    evidence: []
  approved_cli:
    canonical_name:
    binary_names: []
    package_names: []
    provenance:
      state: proven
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
    integrity:
      state: proven | registry_managed | unavailable | unverified
      algorithm:
      value:
    installation:
      manager: npm | pipx
      scope: user
      lifecycle_scripts:
        required:
        state: disabled | reviewed_and_authorized
        evidence: []
  runtimes_required: []
  authorized_operations: []
  authentication:
    required:
    method:
    performed_by: operator
    prohibited_fallbacks: []
  rollback_required: true
```

Integridade `registry_managed`, `unavailable` ou `unverified` permanece honesta;
somente `proven` exige algoritmo e valor. Ausencia de digest nao substitui nem
invalida proveniencia oficial de registry. A v1 instala exatamente um package
principal e um ou mais binarios declarados.

Nao aceitar key de secret, token, password, command, argv, args, shell, env,
sudo ou equivalente. Package, versao e binario usam gramaticas fechadas por
manager; nenhum fragmento de shell e permitido.

---

## Interfaces

```bash
node scripts/connections/adicionar-cli.cjs plan \
  --request "/path/request.json"

node scripts/connections/adicionar-cli.cjs execute \
  --request "/path/request.json" \
  --approval "/path/approval.json"
```

Parametros invalidos retornam codigo nao zero e erro sanitizado. JSON de input
e limitado a 1 MiB. `plan` nao aceita approval; `execute` exige.

---

## Passos De Implementacao

### Passo 1: Validar request

Aplicar o schema completo antes do inventory. Rejeitar decisao nao CLI,
proveniencia insuficiente, pin flutuante, manager/escopo fora da allowlist,
package/binario ausente, lifecycle nao revisado, rollback falso, comando livre
ou campo sensivel.

**Saida esperada:** request normalizado ou falha sem inventory/runner.

### Passo 2: Capturar inventory before

Invocar o contrato canônico com:

```yaml
mode: target_specific
probe_level: n0
candidate_identifiers:
  canonical_name: approved_cli.canonical_name
  binary_names: approved_cli.binary_names
  package_names:
    "{manager}": approved_cli.package_names
```

Bloquear se o quality gate falhar, se `path` ou fonte do manager nao for
conclusiva, se houver colisao, scope diferente, procedencia desconhecida,
versao diferente ou package sem binario.

`no_op` exige package do mesmo manager, versao exata, scope user e todos os
binarios no PATH. Caso diferente pertence a update/repair.

**Saida esperada:** action `install`, `no_op` ou `blocked`.

### Passo 3: Construir plano deterministico

```yaml
installation_plan:
  plan_ref:
  action: install | no_op | blocked
  manager:
  manager_path:
  package:
  version:
  scope: user
  argv: []
  network_required:
  privilege_required: false
  lifecycle_scripts:
  expected_surface_ids: []
  expected_delta:
  expected_locations: []
  rollback_plan:
    available:
    argv: []
    safe_only_if_before_absent: true
    expected_delta:
```

`plan_ref=sha256:<hash>` cobre sistema, CLI, publisher/package, versao, action,
manager, scope, argv, lifecycle policy, superficies/delta esperados, rollback
argv, privilegio e rede. Nao cobre timestamp, path pessoal, approval, output
volatil ou secrets. Paths pessoais sao convertidos para `$HOME` antes do hash.

**Saida esperada:** plano estavel para os mesmos inputs e estado relevante.

### Passo 4: Fechar plan ou validar approval

Em `plan`, emitir o output e parar. Em `execute`, reconstruir request,
inventory before e plano; recalcular hash imediatamente antes do runner.

```yaml
installation_approval:
  authorized: true
  approved_by: Nobel
  approved_at:
  plan_ref:
```

Qualquer divergencia bloqueia com `quality_gate=false`. Aprovacao arquitetural
nao preenche autorizacao de instalacao, autenticacao ou probe.

**Saida esperada:** autorizacao exata ou nenhum side effect.

### Passo 5: Executar adapter allowlisted

| Manager | Install | Rollback | Regras |
|---------|---------|----------|--------|
| npm | `npm install --global package@version` | `npm uninstall --global package` | npm deve resolver em path user-owned; sem scripts por default |
| pipx | `pipx install package==version` | `pipx uninstall package` | Python e `$HOME/.local/bin` devem estar verificaveis |

Os comandos acima sao semantica; o executor usa arrays, executable resolvido e
`shell=false`. Npm adiciona `--ignore-scripts` quando scripts nao sao
necessarios. Pipx nunca chama `ensurepath`. Ambos usam timeout, ambiente minimo,
output limitado e redaction.

Bloqueados: pnpm, corepack, uv, cargo, brew, apt, dpkg, binary download, curl,
wget, pip direto, npx e install scripts remotos.

**Saida esperada:** exit code e resumos sanitizados.

### Passo 6: Capturar after e validar delta

Executar novamente o mesmo inventory N0. Para install:

```yaml
expected_delta:
  presence: {after: present}
  installation: {after: installed}
  version: {after: exact_approved_version}
```

Manager zero sem package/binario, package sem binario, versao divergente ou PATH
sem binario sao delta invalido. Nao editar PATH. `no_op` tambem recaptura after
e prova que a instalacao exata permaneceu.

**Saida esperada:** delta validado sem claim de config/auth/operation.

### Passo 7: Aplicar rollback somente quando seguro

```yaml
rollback_safety:
  before_proved_absent: true
  introduced_surface_identified: true
  manager_ownership_proven: true
  uninstall_cannot_remove_preexisting: true
  rollback_argv_deterministic: true
```

Com todos verdadeiros, rollback pode responder a falha parcial, delta invalido,
versao divergente, binario inacessivel ou residual atribuivel. Depois executar
terceiro inventory N0 e exigir baseline vazio restaurado.

Sem prova completa, nao desinstalar. Residual fica
`implementation_state=unsafe_residual_state` e `quality_gate=false`. Nunca
remover path compartilhado, cache, shell rc ou instalacao preexistente.

**Saida esperada:** `rolled_back` com baseline restaurado ou falha explicita.

### Passo 8: Emitir handoffs

`authentication_handoff` copia method e fallbacks proibidos do request. Nao
inventa comando nem executa login. `validation_handoff` aponta para
`validar-connection`, mantem N2 falso e exige delta valido e auth do operador
quando aplicavel.

**Saida esperada:** proxima responsabilidade separada da instalacao.

---

## Output Contract

```yaml
cli_installation:
  schema_version: "1"
  system:
  cli:
  action: install | no_op | blocked
  installation_result: installed | already_present | rolled_back | failed | blocked
  implementation_state:
input_validation:
  passed:
  failures: []
approval:
  architecture_approved:
  installation_authorized:
  authentication_authorized: false
  operational_probe_authorized: false
  plan_ref:
inventory_before:
  snapshot_ref:
  expected_surface_ids: []
  relevant_surfaces: []
installation_plan: {}
execution:
  attempted:
  exit_code:
  stdout_summary:
  stderr_summary:
  sensitive_values_redacted: true
  changed_locations: []
inventory_after:
  snapshot_ref:
  relevant_surfaces: []
delta_validation:
  passed:
  expected:
  observed:
  discrepancies: []
rollback:
  attempted:
  exit_code:
  preserved_preexisting:
  baseline_restored:
  safety:
  discrepancies: []
authentication_handoff:
  required:
  performed_by: operator
  method:
  instructions:
  prohibited_fallbacks: []
  completed: false
validation_handoff:
  next_task: validar-connection
  n2_authorized: false
  prerequisites: []
facts: []
inferences: []
unverified: []
quality_gate:
  passed:
  failures: []
```

O gate mede integridade. Podem passar `already_present`, `blocked` governado,
`failed` sem mudanca e `rolled_back` com baseline restaurado. Devem falhar hash
ou autorizacao invalidos, claim excessiva, rollback incompleto, residual
inseguro, preexistente alterado, operacao externa, secret ou schema incompleto.

---

## Seguranca

- Nunca executar shell, sudo, auth, OAuth, API, N1/N2 ou runner remoto.
- Nunca aceitar comandos, args, env ou paths de instalacao do request.
- Nunca emitir input bruto, secret, token, username, hostname ou path pessoal.
- Nunca persistir inventory, request, approval ou output.
- Npm/pipx podem exigir rede apenas em `execute` autorizado.
- Tests e smoke de build usam mocks ou `plan`; nenhum manager real executa.

---

## Error Handling

**Estrategia:** fail-closed; sem retry automatico de install.

| Erro | Resolucao |
|------|-----------|
| `INVALID_REQUEST` | Corrigir campo sem ampliar schema |
| `ARCHITECTURE_NOT_CLI` | Retornar ao avaliador |
| `PROVENANCE_INSUFFICIENT` | Completar evidencia no avaliador |
| `VERSION_NOT_PINNED` | Produzir exact pin |
| `MANAGER_NOT_ALLOWLISTED` | Delegar manager futuro |
| `SCOPE_NOT_ALLOWED` | Delegar mudanca de escopo |
| `LIFECYCLE_REVIEW_REQUIRED` | Revisar scripts em rodada separada |
| `approval_plan_ref_mismatch` | Gerar e aprovar novo plano |
| `preexisting_*` | Delegar update/repair; nunca sobrescrever |
| `unsafe_residual_state` | Parar e corrigir blocker sem remocao ampla |

---

## Metadata

```yaml
task: connections-adicionar-cli
version: v1

agents:
  - elpisArk
  # Owner futuro: elpisSpencer quando existir.

requires_tasks:
  - tasks/connections/avaliar-connection.md
  - tasks/connections/inventariar-connections.md
requires_kb: []

tags:
  - connections
  - cli
  - installation
  - rollback
  - security
  - internal

created_at: 2026-07-23
updated_at: 2026-07-23
```
