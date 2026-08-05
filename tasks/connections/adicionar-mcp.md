---
# TASK DEFINITION

```yaml
task: adicionarMcp()

responsavel: elpisSpencer
departamento: connections
distrito: interno

atomic_layer: Infrastructure
# Registra uma superficie MCP existente; nao cria servidor nem instala dependencia.

source_mode: local_operational_sources
# Handoff, resolver de evidencia e targets injetados sao as fontes operacionais.

elicit: false
# Plan e execute usam request estruturado e falham fechados.

inputs:
  - campo: mcp_addition_request
    tipo: object
    origem: Agente
    obrigatorio: true
    descricao: Superficie MCP aprovada, referencias e evidencia sanitizadas
    validacao: >-
      schema_version=2; surface_path em local_process, remote_endpoint ou
      managed_bridge; runtime_targets suportados; rollback_required=true

  - campo: config_targets
    tipo: object
    origem: Sistema
    obrigatorio: true
    descricao: Paths JSON/TOML injetados fora do request e ocultos no output
    validacao: "um target por runtime, com digest SHA-256 do path normalizado"

  - campo: dependency_evidence_resolver
    tipo: function
    origem: Sistema
    obrigatorio: false
    descricao: Resolver deterministico injetado para local_process
    validacao: >-
      obrigatorio para prosseguir com local_process; retorna somente evidencia
      sanitizada e nunca executa binario, manager ou installer

outputs:
  - campo: mcp_addition
    tipo: object
    destino: Console
    persistido: false
    descricao: Plano, resultado, snapshots, rollback, estado e handoff

  - campo: quality_gate
    tipo: object
    destino: Console
    persistido: false
    descricao: Prova de integridade da operacao e falhas tipadas
```

---

## Proposito

Registrar ou comprovar uma configuracao MCP previamente aprovada em Claude Code
e/ou Codex. A task nao decide entre CLI e MCP, nao cria servidor MCP, nao
instala executavel, nao autentica e nao executa probe operacional.

O executor deterministico e `scripts/connections/adicionar-mcp.cjs`. Ele recebe resolver de
evidencia, filesystem e config targets por dependencia injetada. `plan` apenas
le e calcula; `execute` recalcula o mesmo plano, valida aprovacao exata e aplica uma
transacao `all_or_nothing` sobre fixtures ou targets deliberadamente injetados.

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] Candidato e avaliacao estao identificados
    blocker: true
    validacao: "system, candidate_ref, assessment_ref e surface_id presentes"
    error_message: "Pre-condicao falhou: handoff de avaliar-connection incompleto"

  - [ ] Surface path pertence a v2
    blocker: true
    validacao: "type em [local_process,remote_endpoint,managed_bridge]"
    error_message: "Pre-condicao falhou: surface path fora da v2"

  - [ ] Request contem somente referencias de credencial
    blocker: true
    validacao: "referencias em VAR ou ${VAR}; nenhum valor literal"
    error_message: "Pre-condicao falhou: secret literal no request"

  - [ ] Rollback e obrigatorio para escrita local
    blocker: true
    validacao: "rollback_required=true"
    error_message: "Pre-condicao falhou: rollback indisponivel"
```

---

## Superficies V2

### local_process

Aceita somente `transport=stdio`, escopo `user|project` e executavel direto
previamente instalado. Estar no PATH nao prova conformidade. O request declara
`dependency_evidence`, mas nao serve como prova: um resolver injetado precisa
retornar a mesma evidencia exata e sanitizada. A task nunca executa o binario,
manager, runner ou installer.

Sao proibidos como comando efetivo, inclusive quando aparecem em argv ou sob
shell wrapper:

```text
npx
npm exec
pnpm dlx
yarn dlx
bunx
curl
wget
bash
sh
```

Evidencia `installed_exact` exige correspondencia integral de:

```yaml
dependency_evidence:
  state: installed_exact
  executable_identifier:
  exact_version:
  manager_or_origin:
  identity_digest: sha256:<digest>
  receipt_ref:
```

Versao flutuante, evidencia para outro executavel, resolver ausente ou
`installed_unverified` bloqueiam para `decisao-humana`. Dependencia `missing`
produz:

```yaml
action: blocked
handoff:
  next_artifact: adicionar-cli
  resume_artifact: adicionar-mcp
```

### remote_endpoint

Aceita `transport=http|sse` e endpoint HTTPS absoluto, fixo, sem userinfo,
query string ou fragmento relevante. HTTP e permitido somente para fixture
localhost quando request e dependencia de teste o marcam explicitamente.

`auth_reference_names` contem no maximo uma referencia bearer. Headers extras
usam objetos `{header_name, reference_name}`. Claude recebe placeholders
`${VAR}`; Codex recebe `bearer_token_env_var`, `env_http_headers` ou ambos.
Nenhum valor de ambiente e lido.

### managed_bridge

Nao toca config local e nao requer aprovacao de escrita:

```yaml
action: operator_handoff
installation: not_applicable
configuration: not_applicable
handoff:
  next_artifact: operator-ui
```

Plugin, bridge e MCP permanecem superficies distintas. Manifest de plugin nao
e config target desta task.

---

## Contrato De Entrada

```yaml
mcp_addition_request:
  schema_version: "2"
  system:
  candidate_ref:
  assessment_ref:
  surface_id:

  runtime_targets:
    - claude-code
    - codex

  surface_path:
    type: local_process | remote_endpoint | managed_bridge

  connection:
    name:
    source:
    publisher:
    transport: stdio | http | sse
    scope: user | project | hosted

  local_process:
    executable_identifier:
    arguments: []
    environment_references: []
    dependency_evidence:
      state: installed_exact | installed_unverified | missing
      executable_identifier:
      exact_version:
      manager_or_origin:
      identity_digest:
      receipt_ref:

  remote_endpoint:
    endpoint_reference:
    auth_reference_names: []
    headers_or_auth_references:
      - header_name:
        reference_name:
    local_test_fixture: false

  managed_bridge:
    provider:
    operator_handoff:

  approval:
    plan_ref:
    approved: false

  rollback_required: true
```

Payloads de surface paths inativos devem estar ausentes. Campos desconhecidos
falham antes da leitura dos targets. Nenhum valor de secret pode entrar no
request, plano, hash, log ou output.

---

## Interfaces

```bash
node scripts/connections/adicionar-mcp.cjs plan \
  --request "/path/request.json" \
  --targets "/path/config-targets.json"

node scripts/connections/adicionar-mcp.cjs execute \
  --request "/path/approved-request.json" \
  --targets "/path/config-targets.json"
```

`config-targets.json` e uma dependencia operacional fora do request:

```json
{
  "claude-code": "/injected/fixture/claude.json",
  "codex": "/injected/fixture/config.toml"
}
```

O executor nunca escolhe `~/.claude.json` ou config Codex por default. Inputs
JSON sao limitados a 1 MiB. Paths nao aparecem no output; somente o digest do
path normalizado e emitido.

---

## Plan

### 1. Validar request e evidencia local

Aplicar schema v2 fechado, allowlists de runtime/transport/scope e gramatica de
referencias. Para `local_process`, comparar a evidencia declarada com o resolver
injetado. Somente `installed_exact` identico prossegue. Nenhum processo, MCP,
autenticacao, runner ou instalador pode executar.

### 2. Ler e classificar targets

Para cada runtime, capturar bytes, mode, digest de conteudo e digest do path
normalizado. JSON invalido, TOML MCP existente nao comparavel ou config
divergente bloqueiam. Config equivalente produz `no_op`; node/tabela ausente
produz `add`.

### 3. Construir plano canonico

```yaml
mcp_addition_plan:
  plan_ref: "mcp-addition-plan:sha256:<hash>"
  plan_hash: "sha256:<hash>"
  candidate_ref:
  action: add | no_op | operator_handoff | blocked
  runtime_deltas: []
  config_target_digests: []
  snapshot_before_ref:
  expected_delta:
    transaction: all_or_nothing
  dependency_evidence: {}
  rollback_plan:
    required: true
    transaction: all_or_nothing
    targets: []
  blockers: []
```

O hash vincula runtimes, target refs e digests de conteudo, server identifier,
transport, executable/argv ou endpoint, nomes de auth/header refs, scope,
evidencia exata resolvida para local_process,
expected delta e rollback. Nao inclui timestamp, approval, path pessoal, valor
secreto ou output volatil.

### 4. Encerrar sem side effect

`plan` emite `planned`, `blocked` ou `operator_handoff` e termina. Zero writes
antes de `approval.approved=true` e `approval.plan_ref` exatamente igual ao
plano recalculado.

---

## Execute

### 1. Recalcular e validar aprovacao

Revalidar request, evidencia resolvida e targets. Mudanca em runtime, target,
bytes, mode, argv, endpoint, transport, auth refs, scope ou evidencia exata muda
`plan_ref` e bloqueia.
A aprovacao e excluida do hash e valida apenas o hash exato.

### 2. Aplicar fingerprint imediato

Imediatamente antes de cada escrita, reler o target e comparar `exists`,
`content_digest` e `mode` com o snapshot planejado. Qualquer drift bloqueia e,
se outro runtime ja mudou, aciona rollback transacional.

### 3. Escrever por runtime

Claude Code:

- parse JSON;
- preservar todas as entradas nao relacionadas;
- alterar somente `mcpServers.<connection.name>` ausente;
- serializar o documento preservando a semantica das entradas existentes.

Codex:

- nao reserializar o TOML;
- comparar semanticamente tabela MCP existente;
- se ausente, anexar deterministicamente uma unica
  `[mcp_servers."<name>"]`;
- preservar integralmente os bytes anteriores, inclusive comentarios.

Cada escrita usa arquivo temporario no mesmo diretorio, mode preservado e
`rename`. Arquivo novo nasce `0600`.

### 4. Provar delta e snapshot after

Reler o target, confirmar mode e configuracao equivalente, e produzir
`snapshot_after_ref`. Somente `added` ou `no_op` comprovado promove:

```yaml
connection_state:
  presence: present
  configuration: configured
  authentication: unverified
  operation: unverified
```

### 5. Rollback all_or_nothing

Se um runtime falhar, restaurar em ordem inversa todos os targets ja alterados.
Target preexistente recupera bytes e mode; target criado e removido. Rollback
completo produz `status=rolled_back`. Rollback incompleto produz:

```yaml
rollback:
  status: unsafe_residual_state
quality_gate:
  passed: false
  failures:
    - unsafe_residual_state
```

---

## Output Contract

```yaml
mcp_addition:
  plan_ref:
  action:
  status: planned | added | no_op | operator_handoff | blocked | rolled_back

  mcp_addition_plan: {}
  runtime_results: []
  snapshot_before_ref:
  snapshot_after_ref:
  expected_delta_proven:

  rollback:
    required:
    attempted:
    status:

  secret_values_read: false

  connection_state:
    presence:
    configuration:
    authentication: unverified
    operation: unverified

  handoff:
    next_artifact: validar-connection | adicionar-cli | atualizar-connection | decisao-humana | operator-ui
    resume_artifact:

  quality_gate:
    passed:
    failures: []
```

Handoffs obrigatorios:

| Estado | next_artifact | resume_artifact |
|---|---|---|
| `added` ou `no_op` | `validar-connection` | `null` |
| dependencia ausente | `adicionar-cli` | `adicionar-mcp` |
| dependencia instalada sem evidencia exata | `decisao-humana` | `adicionar-mcp` |
| evidencia divergente | `decisao-humana` | `adicionar-mcp` |
| config divergente | `atualizar-connection` | `null` |
| bridge gerenciado | `operator-ui` | `null` |
| aprovacao ausente/invalida | `decisao-humana` | `adicionar-mcp` |

---

## Matriz De Testes

`scripts/connections/adicionar-mcp.test.cjs` cobre:

| ID | Cenario | Resultado |
|---|---|---|
| M1 | plan add | zero writes |
| M2 | approval exata | node Claude adicionado |
| M3 | dependencia ausente | handoff adicionar-cli |
| M4 | config divergente | blocked, sem overwrite |
| M5 | config equivalente | no_op comprovado |
| M6 | secret literal em env | rejeitado antes do target |
| M7 | endpoint HTTPS | refs apenas |
| M8 | userinfo/query | rejeitado |
| M9 | managed bridge | operator-ui, zero write |
| M10 | dois runtimes | deltas independentes, uma transacao |
| M11 | primeira escrita falha | baseline intacto |
| M12 | TOCTOU no target | digest mismatch |
| M13 | add | authentication unverified |
| M14 | add | operation unverified |
| M15 | falha posterior | rollback completo |
| M16 | rollback falha | unsafe_residual_state |
| M17 | request muda apos approval | plan_ref mismatch |
| M18 | runner injetado | nunca chamado |
| M19 | hash/output | sem secret ou path pessoal |
| M20 | add | handoff validar-connection |
| M21 | runner dinamico | rejeitado, zero processo |
| M22 | target trocado | plan_ref mismatch |
| M23 | dois runtimes, segundo falha | bytes e mode restaurados |
| M24 | TOML com comentarios | bytes anteriores preservados |
| M25 | literal em env/header/URL/argv | rejeitado sem disclosure |
| M26 | dependencia installed_unverified | decisao-humana |
| M27 | request exato sem resolver | bloqueado |
| M28 | evidencia de outro executavel | bloqueada |
| M29 | versao resolvida flutuante | bloqueada |
| M30 | runner oculto em argv/wrapper | rejeitado, zero processo |
| M31 | request schema v1 | rejeitado sem fallback PATH |
| M32 | evidencia exata muda | plan_hash muda |

---

## Quality Gate

```yaml
quality-gate:
  - [ ] M1-M32 passam com filesystem e paths temporarios
  - [ ] node --check passa no executor e na suite
  - [ ] regressao de inventariar-connections passa
  - [ ] regressao de adicionar-cli passa
  - [ ] regressao de validar-connection passa
  - [ ] auditor Codex passa e os shims genericos permanecem sem diff
  - [ ] nenhum workflow, command, KB, manifest, hook ou engine foi alterado
  - [ ] nenhuma config real, rede, MCP, auth, processo ou secret foi acessado
```

---

## Error Handling

| Erro | Acao | Handoff |
|---|---|---|
| request invalido ou literal sensivel | falhar antes do plano | decisao-humana |
| dependencia local ausente | bloquear sem instalar | adicionar-cli |
| dependencia instalada sem prova exata | bloquear | decisao-humana |
| evidencia divergente ou flutuante | bloquear | decisao-humana |
| target invalido/incomparavel | bloquear sem escrever | decisao-humana |
| config divergente | bloquear update | atualizar-connection |
| approval ausente ou stale | bloquear | decisao-humana |
| fingerprint mudou | bloquear e rollback previo | decisao-humana |
| escrita/delta falhou | rollback reverso | decisao-humana |
| rollback incompleto | unsafe_residual_state | decisao-humana |

Zero retry cego em `execute`. Nova tentativa exige novo `plan_ref` e nova
aprovacao.
