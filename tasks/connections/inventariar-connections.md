---
# TASK DEFINITION

```yaml
task: inventariarConnections()

responsavel: elpisSpencer
departamento: connections
distrito: interno

atomic_layer: Infrastructure
# Produz evidencia operacional read-only; nao instala, configura, autentica ou opera.

source_mode: local_operational_sources
# Maquina, runtimes Claude/Codex e configuracao do repository sao fontes.
# Notion nao e fonte operacional deste inventario.

elicit: false
# Inputs sao estruturados pelo chamador; argumentos invalidos falham antes da coleta.

inputs:
  - campo: target
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Sistema alvo do scan target-specific
    validacao: "obrigatorio quando mode=target_specific; kebab-case apos normalizacao"

  - campo: mode
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Escopo governado da coleta
    validacao: "em [target_specific, full]; default target_specific"

  - campo: probe_level
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Nivel maximo de probe permitido
    validacao: "em [n0, n1]; default n0; n2 e invalido"

  - campo: project_root
    tipo: string
    origem: Sistema
    obrigatorio: false
    descricao: Raiz do projeto para fontes project-scoped
    validacao: "default cwd; path somente para acesso, nunca identidade"

  - campo: candidate_identifiers
    tipo: object
    origem: Sistema
    obrigatorio: false
    descricao: Identificadores aprovados para restringir descoberta target-specific
    validacao: >-
      canonical_name e binary_names usam nomes simples; package_names aceita
      somente listas npm e pipx; maximo 16 valores por lista

  - campo: timeout_ms
    tipo: number
    origem: Sistema
    obrigatorio: false
    descricao: Timeout para adapter N1 allowlisted
    validacao: "inteiro >= 50; default 1500"

  - campo: max_surfaces
    tipo: number
    origem: Sistema
    obrigatorio: false
    descricao: Limite superior de superficies no output
    validacao: "inteiro >= 1; default 100"

outputs:
  - campo: surface_inventory
    tipo: object
    destino: Console
    persistido: false
    descricao: Snapshot sanitizado schema_version 2 com compliance MCP

  - campo: sucesso
    tipo: boolean
    destino: Return value
    persistido: false
    descricao: Igual a surface_inventory.quality_gate.passed
```

---

## Proposito

Produzir a fonte operacional comum do lifecycle de Connections. O script
`scripts/connections/inventariar-connections.cjs` e o unico produtor da varredura,
normalizacao, redaction, identidade e JSON. Esta task governa inputs, fronteiras,
interpretacao e gates; nao reimplementa coletores em linguagem natural.

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] Worktree pode ser inspecionada read-only
    blocker: true
    validacao: "repository e project_root existem"
    error_message: "Pre-condicao falhou: raiz do projeto indisponivel"

  - [ ] Node.js esta disponivel
    blocker: true
    validacao: "node resolve no PATH; nenhuma instalacao e tentada"
    error_message: "Pre-condicao falhou: runtime Node ausente"

  - [ ] Inputs foram validados antes da coleta
    blocker: true
    validacao: >-
      target existe para target_specific; mode, probe_level, format,
      timeout_ms e max_surfaces pertencem aos dominios declarados
    error_message: "Pre-condicao falhou: argumentos invalidos"

  - [ ] Execucao e estritamente local e read-only
    blocker: true
    validacao: >-
      sem install, auth, login, OAuth, N2, escrita externa, snapshot em disco,
      history, logs privados, keychain ou arquivo completo de credenciais
    error_message: "Pre-condicao falhou: fronteira de seguranca violada"
```

Argumento invalido retorna codigo diferente de zero, erro sanitizado em stderr e
nenhum snapshot parcial em stdout.

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] Output primario e somente surface_inventory
    blocker: true
    validacao: "schema_version=2 e connection_inventory nao existe"
    error_message: "Post-condicao falhou: schema paralelo ou wrapper incorreto"

  - [ ] Snapshot permanece efemero
    blocker: true
    validacao: "snapshot.persistence=none e nenhum arquivo foi criado"
    error_message: "Post-condicao falhou: inventario foi persistido"

  - [ ] Estados tecnicos permanecem independentes
    blocker: true
    validacao: >-
      presence, installation, configuration, authentication, operation,
      compliance_state, update_candidate e drift usam contratos proprios
    error_message: "Post-condicao falhou: claim excedeu evidencia"

  - [ ] Seguranca foi preservada
    blocker: true
    validacao: >-
      security.secret_values_read=false; output nao contem secret, username,
      hostname ou path pessoal absoluto
    error_message: "Post-condicao falhou: output sensivel"

  - [ ] Fatos, inferencias e nao verificados estao separados
    blocker: true
    validacao: "facts, inferences e unverified existem"
    error_message: "Post-condicao falhou: evidencia e inferencia misturadas"
```

---

## Criterios de Aceite

```yaml
acceptance-criteria:
  - [ ] target_specific e N0 sao os defaults
    blocker: true
    validacao: "ausencia de flags opcionais nao amplia scan nem executa binarios"
    error_message: "Criterio nao atendido: default inseguro"

  - [ ] N1 e opt-in, allowlisted e fail-closed
    blocker: true
    validacao: >-
      adapter_allowlisted=true, network_expected=false,
      installation_possible=false, timeout e redaction ativos
    error_message: "Criterio nao atendido: N1 sem politica completa"

  - [ ] N2 e runners remotos sao impossiveis
    blocker: true
    validacao: >-
      n2 e rejeitado; npx, npm exec, pnpm dlx, yarn dlx, bunx, uvx,
      pip install e curl|shell nao executam
    error_message: "Criterio nao atendido: rota remota habilitada"

  - [ ] Identidade e estavel e sanitizada
    blocker: true
    validacao: >-
      surface_id=system:type:runtime:scope:identifier em kebab-case, sem
      username, hostname, secret ou path pessoal
    error_message: "Criterio nao atendido: surface_id instavel ou sensivel"

  - [ ] Runtime bindings permanecem distintos
    blocker: true
    validacao: "Claude Code e Codex produzem surface_id diferentes"
    error_message: "Criterio nao atendido: bindings colapsados"

  - [ ] Snapshot ref e deterministico
    blocker: true
    validacao: >-
      ephemeral:<hash> usa conteudo canonico sanitizado e ignora captured_at
    error_message: "Criterio nao atendido: hash volatil ou sensivel"

  - [ ] Resultado vazio e valido
    blocker: true
    validacao: "surfaces=[] pode ter quality_gate.passed=true"
    error_message: "Criterio nao atendido: ausencia tratada como erro"

  - [ ] Compliance MCP e derivada sem execucao
    blocker: true
    validacao: >-
      runner dinamico vira legacy_dynamic_runner; executavel direto exige
      evidencia installed_exact; PATH isolado permanece unverified
    error_message: "Criterio nao atendido: compliance excedeu evidencia"

  - [ ] Bridge permanece externo
    blocker: true
    validacao: >-
      compliance_state=not_applicable; update_candidate=false;
      drift=aligned/managed_bridge_external; handoff=operator-ui
    error_message: "Criterio nao atendido: bridge tratado como config local"

  - [ ] Identificadores aprovados precedem aliases internos
    blocker: true
    validacao: >-
      binary_names limitam PATH/bins; package_names limitam o manager
      correspondente; target continua sendo a identidade system
    error_message: "Criterio nao atendido: candidato explicito ignorado ou identidade alterada"
```

---

## Execucao Do Coletor

### Passo 1: Validar e normalizar inputs

Aplicar defaults sem ampliar o escopo:

```yaml
mode: target_specific
probe_level: n0
format: json
timeout_ms: 1500
max_surfaces: 100
```

`target` e obrigatorio em `target_specific`. `full` exige chamada explicita e
continua bounded pelas fontes governadas, timeout e limite de superficies.

**Saida esperada:** argumentos validos ou falha antes da coleta.

### Passo 2: Executar o produtor deterministico

Comando canônico:

```bash
node scripts/connections/inventariar-connections.cjs \
  --mode "{mode}" \
  --probe-level "{probe_level}" \
  --format json \
  --project-root "{project_root}" \
  --timeout-ms "{timeout_ms}" \
  --max-surfaces "{max_surfaces}"
```

Adicionar `--target "{target}"` quando `mode=target_specific`; omitir a flag em
`full`.

Quando o chamador possuir candidato aprovado, adicionar flags repetiveis:

```bash
--candidate-name "{canonical_name}" \
--candidate-bin "{binary_name}" \
--candidate-package "npm:{package_name}" \
--candidate-package "pipx:{package_name}"
```

Somente emitir flags presentes. Identificadores explicitos precedem aliases
internos nos coletores de CLI/package. Eles nunca alteram `target`, ampliam o
scan, executam binarios ou consultam registry/rede.

Nao substituir o script por scan ad hoc. Nao adicionar flags ou comandos que
instalem, resolvam packages remotamente ou iniciem autenticacao.

**Saida esperada:** JSON com a chave unica `surface_inventory`.

### Passo 3: Interpretar fontes e estados

Cada adapter retorna:

```yaml
source:
status: checked | skipped | unsupported
surfaces: []
warnings: []
```

Uma fonte falha ou insegura entra em `sources_skipped`; claims das demais fontes
nao sao promovidas. Referencia estrutural prova apenas presenca/configuracao.
Configuracao nao prova autenticacao, e autenticacao nao prova operacao.

Para MCP local, interpretar passivamente `command` e argv do JSON/TOML:

- `npx`, `npm exec`, `pnpm dlx`, `yarn dlx` e `bunx` produzem
  `compliance_state=legacy_dynamic_runner`, `update_candidate=true` e
  `drift={state: drifted, reason: legacy_dynamic_runner}`;
- package sem versao exata ou com `@latest` adiciona
  `floating_package_reference`, sem inferir versao desejada;
- executavel direto so produz `compliant` quando o resolver injetado retorna
  executavel, versao exata, manager/origem, identity digest e receipt ref;
- PATH, configuracao ou request isolados mantem `unverified`,
  `update_candidate=true` e reason `exact_dependency_evidence_missing`.

Nenhum runner ou executavel e invocado durante essa classificacao.

Hosted pode usar `installation.state=not_applicable`. `authorization` nao
pertence ao inventario e sera resolvida pelo avaliador por operacao.

**Saida esperada:** estados independentes e warnings fail-closed.

### Passo 4: Aplicar limites de probe

```yaml
n0:
  executes_candidate_binary: false
  external_connection: false
n1:
  opt_in: true
  adapter_allowlisted: true
  network_expected: false
  installation_possible: false
  timeout_enforced: true
  output_sanitized: true
n2:
  permitted: false
  owner: validar-connection
```

Se a seguranca read-only de N1 nao estiver comprovada, pular a fonte, manter
`operation.state=unverified` e `probe_required=true`.

**Saida esperada:** nenhum probe acima do nivel solicitado.

### Passo 5: Validar contrato e fechar gate

Contrato canônico resumido:

```yaml
surface_inventory:
  schema_version: "2"
  snapshot:
    source: recurring_inventory
    captured_at:
    snapshot_ref: ephemeral:<hash>
    persistence: none
  capture_mode: target_specific | full
  target:
  host: {os:, architecture:}
  runtimes:
    claude_code: {version: {}}
    codex: {version: {}}
  sources_checked: []
  sources_skipped: []
  surfaces:
    - surface_id:
      system:
      type: cli | wrapper | sdk | mcp | plugin | bridge
      runtime: local | claude-code | codex | hosted
      scope: system | user | project | hosted | unverified
      identifier:
      provenance:
      version: {}
      presence: {}
      installation: {}
      configuration: {}
      authentication: {}
      operation: {}
      compliance_state: compliant | legacy_dynamic_runner | unverified | not_applicable
      update_candidate: true | false
      drift:
        state: aligned | drifted | unverified
        reason:
      probe_required:
      credential_reference:
        present:
        mechanism: environment_variable | keychain | file_reference | unverified
        reference_names: []
      mcp_binding:
        transport:
        executable_identifier:
        dynamic_runner:
        package_reference:
        floating_package_reference:
      dependency_evidence:
        state: installed_exact | installed_unverified
        executable_identifier:
        exact_version:
        manager_or_origin:
        identity_digest:
        receipt_ref:
      handoff: operator-ui
      evidence: []
      warnings: []
  facts: []
  inferences: []
  unverified: []
  security:
    secret_values_read: false
    sensitive_sources_accessed: []
  quality_gate:
    passed:
    failures: []
```

O `surface_id` e diretamente compativel com `avaliar-connection` v2. Nao existe
`connection_inventory`, projection ou adapter paralelo.

**Saida esperada:** `sucesso=surface_inventory.quality_gate.passed`.

---

## Seguranca E Redaction

- Nunca ler history, logs privados, keychain ou arquivos de credenciais.
- Nunca emitir token, secret, password, API key, cookie, session, credential,
  authorization, bearer, private key ou client secret.
- Emitir somente identificador de comando, package sanitizado, transport,
  endpoint sanitizado, nomes de referencias e digests/receipts sem valores.
- Ler somente estrutura allowlisted de configs/manifests necessarios ao target.
- Registrar referencia de credencial sem valor.
- Substituir home por `$HOME` e project root por `$PROJECT`.
- Omitir username e hostname; host contem somente OS e arquitetura.
- Limitar tamanho de evidencias e aplicar redaction final no objeto completo.

---

## Integracao Futura Do Lifecycle

```yaml
avaliar-connection:
  mode: target_specific
  consumes: surface_inventory
adicionar-cli:
  inventory_before: required
  inventory_after: required
adicionar-mcp:
  inventory_before: required
  inventory_after: required
validar-connection:
  inventory_input: required
  n2_probe: permitted_when_authorized
atualizar-connection:
  inventory_before: required
  inventory_after: required
remover-connection:
  inventory_before: required
  inventory_after: required
```

Modelo: snapshot before -> operacao governada -> snapshot after -> delta
esperado -> probe autorizado -> estado consolidado.

---

## Fail-Closed

- Input invalido: exit code nao zero, stderr sanitizado, sem snapshot parcial.
- Fonte ausente: `unsupported` ou `skipped`, nunca claim inventada.
- Parser invalido: pular somente a fonte e registrar warning.
- Limite atingido: truncar de forma explicita e registrar `source_skipped`.
- N1 sem allowlist: nao executar.
- Side effect detectado: interromper probe e manter estado nao verificado.
- Qualquer N2: rejeitar antes de executar.
- Violacao de schema, identidade ou redaction: `quality_gate.passed=false`.

---

## Anti-Patterns

- Executar binario em N0.
- Usar `npx`, `npm exec`, `pnpm dlx`, `yarn dlx`, `bunx` ou `uvx`.
- Tratar occurrence em config como operacao.
- Tratar PATH ou request como evidencia exata de dependencia.
- Executar runner dinamico para classifica-lo.
- Colapsar bindings Claude Code e Codex.
- Usar substring ampla para matching de target.
- Tratar identificador candidato como comando, path ou argumento livre.
- Percorrer `$HOME` ou filesystem inteiro.
- Ler valor de env, credential store, cookie ou session.
- Persistir snapshot para habilitar drift prematuramente.
- Reimplementar coletores nesta task ou nas futuras tasks do lifecycle.
- Adicionar workflow ou command publico sem frequencia operacional comprovada.

---

## Quality Gate

```yaml
quality_gate:
  passed:
  failures: []
  checks:
    primary_schema_is_surface_inventory:
    no_parallel_schema:
    target_specific_default:
    n0_default:
    n1_allowlisted:
    n2_forbidden:
    remote_runners_forbidden:
    independent_states:
    governed_mcp_compliance:
    exact_dependency_evidence_required:
    managed_bridge_external:
    surface_id_stable:
    runtime_bindings_distinct:
    snapshot_ephemeral:
    secret_values_read_false:
    personal_paths_sanitized:
    facts_inferences_unverified_separated:
    candidate_identifiers_bounded:
    explicit_identifiers_take_precedence:
```

O gate mede integridade do inventario. Resultado vazio pode passar. Superficie
nao operacional ou nao verificada nao faz o gate falhar quando representada com
evidencia honesta.

---

## Error Handling

**Estrategia:** fail-closed por fonte; abort para input, schema ou seguranca.

| Erro | Causa | Resolucao |
|------|-------|-----------|
| `INVALID_ARGUMENTS` | Input fora do contrato | Corrigir apenas o argumento |
| `invalid candidate` | Nome, manager ou limite inseguro | Rejeitar antes da coleta |
| `collector_failed` | Fonte invalida/indisponivel | Pular fonte e registrar warning |
| `n1_adapter_not_allowlisted` | Comando sem prova read-only | Nao executar; manter unverified |
| `n1_side_effect_detected` | Cache, rede ou escrita observada | Interromper probe |
| `max_surfaces_truncated` | Limite bounded atingido | Resumir e registrar source skipped |
| `quality_gate=false` | Contrato, identidade ou redaction falhou | Nao consumir snapshot |

---

## Metadata

```yaml
task: connections-inventariar-connections
version: v3

agents:
  - elpisSpencer

requires_tasks: []
requires_kb: []

tags:
  - connections
  - inventory
  - runtime
  - security
  - cli-first

created_at: 2026-07-23
updated_at: 2026-08-04
```
