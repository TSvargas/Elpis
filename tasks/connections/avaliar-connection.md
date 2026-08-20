---
# TASK DEFINITION

```yaml
task: avaliarConnection()

responsavel: elpisSpencer
departamento: connections
distrito: interno

atomic_layer: Config
# Decisao tecnica governada; nao instala, configura, autentica, executa N2 ou opera integracoes.

source_mode: local_kb_source
# Contratos tecnicos da Elpis usam o repository como fonte de verdade.

elicit: false
# Recebe inputs estruturados. O workflow publico faz a interacao quando necessaria.

inputs:
  - campo: entry_mode
    tipo: string
    origem: Workflow
    obrigatorio: true
    descricao: Modo de entrada para alvo direto ou descoberta de alvo
    validacao: "em [direct_target, discover_target]"

  - campo: execution_context
    tipo: object
    origem: User Input
    obrigatorio: false
    descricao: Contexto normal ou validacao de lifecycle
    validacao: "mode em [normal, lifecycle_validation] e provenance rastreavel quando informado"

  - campo: elicitation
    tipo: object
    origem: Workflow
    obrigatorio: true
    descricao: Estado da elicitacao adaptativa, campos extraidos, lacunas e confirmacoes
    validacao: "mode=adaptive; extract_all_explicit_inputs=true; requested_fields e confirmation_requests sao listas"

  - campo: required_inputs
    tipo: object
    origem: User Input
    obrigatorio: true
    descricao: Necessidade, sistema alvo, operacoes desejadas e restricoes de credenciais
    validacao: >-
      cada campo contem value, state em [missing, proposed, confirmed,
      discover_requested, explicitly_unknown] e provenance coerente;
      operacoes_desejadas tambem pode conter mode em [explicit_list,
      discover_all, discover_by_category, explicitly_unknown], scope,
      categories e values; repository evidence pode produzir proposed, nunca
      confirmed

  - campo: operations_intent
    tipo: object
    origem: Workflow
    obrigatorio: false
    descricao: Classificacao normalizada da intencao operacional do usuario
    validacao: "mode em [explicit_list, discover_all, discover_by_category, explicitly_unknown]"

  - campo: optional_inputs
    tipo: object
    origem: User Input
    obrigatorio: true
    descricao: Inputs opcionais e defaults explicitos aplicados pelo workflow
    validacao: "defaults somente nos campos opcionais definidos pelo workflow"

  - campo: proposed_inputs
    tipo: object
    origem: Repository Evidence
    obrigatorio: false
    descricao: Sugestoes derivadas do repository ou defaults explicitos
    validacao: "todo item possui state=proposed e provenance em [repository_evidence, explicit_default]"

  - campo: research_gate
    tipo: object
    origem: Workflow
    obrigatorio: true
    descricao: Gate que controla se pesquisa read-only pode iniciar
    validacao: "passed boolean e failures array"

  - campo: surface_evidence_rules
    tipo: object
    origem: Workflow
    obrigatorio: true
    descricao: Regras de consumo de evidencias do inventario, incluindo bridge N0
    validacao: "n0_bridge.authentication=unverified e n0_bridge.operation=unverified"

  - campo: downstream_assets
    tipo: object
    origem: Repository
    obrigatorio: true
    descricao: Ativos downstream existentes que podem ser consumidos por handoff governado
    validacao: >-
      avaliar, inventariar, adicionar-cli, adicionar-mcp, validar e assimilar
      estao declarados; atualizar/remover aparecem somente como maintenance

  - campo: ownership
    tipo: object
    origem: Workflow
    obrigatorio: true
    descricao: Separacao entre owner funcional e condutor do workflow
    validacao: "functional_owner=elpisSpencer e workflow_conductor=elpisArk"

  - campo: execution_mode
    tipo: string
    origem: Sistema
    obrigatorio: true
    descricao: Modo que governa tratamento de input incompleto
    validacao: "em [interactive, yolo, preflight]"

  - campo: inventory_snapshot
    tipo: object
    origem: Sistema
    obrigatorio: false
    descricao: Snapshot opcional produzido pelo inventario canonico
    validacao: "ausente ou source=recurring_inventory"

  - campo: inventory_mode
    tipo: string
    origem: Workflow
    obrigatorio: false
    descricao: Politica de producao ou reutilizacao do snapshot N0
    validacao: "ausente ou produce_or_reference_once"

outputs:
  - campo: connection_assessment
    tipo: object
    destino: Console
    persistido: false
    descricao: Avaliacao normalizada e status de execucao

  - campo: assessment_ref
    tipo: string
    destino: Workflow
    persistido: false
    descricao: Referencia auditavel da avaliacao

  - campo: input_validation
    tipo: object
    destino: Console
    persistido: false
    descricao: Proveniencia, estados e conflitos dos inputs obrigatorios

  - campo: operation_matrix
    tipo: array
    destino: Console
    persistido: false
    descricao: Capacidade, necessidade, autorizacao e disponibilidade por operacao

  - campo: capability_discovery
    tipo: object
    destino: Console
    persistido: false
    descricao: Catalogo auditavel de capacidades quando o usuario pediu descoberta ampla ou por categoria

  - campo: downstream_assets
    tipo: object
    destino: Console
    persistido: false
    descricao: Ativos downstream existentes reconhecidos pela avaliacao

  - campo: ownership
    tipo: object
    destino: Console
    persistido: false
    descricao: Owner funcional atual e condutor do workflow

  - campo: surface_inventory
    tipo: object
    destino: Console
    persistido: false
    descricao: Snapshot e estados tecnicos independentes por superficie candidata

  - campo: inventory_snapshot_ref
    tipo: string
    destino: Workflow
    persistido: false
    descricao: Referencia do unico snapshot N0 produzido ou reutilizado pela avaliacao

  - campo: research_gate
    tipo: object
    destino: Console
    persistido: false
    descricao: Gate de pesquisa read-only

  - campo: decision_gate
    tipo: object
    destino: Console
    persistido: false
    descricao: Gate de decisao arquitetural positiva

  - campo: implementation_gate
    tipo: object
    destino: Console
    persistido: false
    descricao: Gate de autorizacao para execute; distinto da elegibilidade para plan

  - campo: plan_readiness
    tipo: object
    destino: Workflow
    persistido: false
    descricao: Elegibilidade para produzir plano downstream sem autorizar efeito

  - campo: cli_install_candidate
    tipo: object
    destino: Workflow
    persistido: false
    descricao: Request governado para adicionar-cli plan quando CLI for selecionada

  - campo: mcp_addition_candidate
    tipo: object
    destino: Workflow
    persistido: false
    descricao: Request governado para adicionar-mcp plan quando MCP for selecionado

  - campo: authentication_requirements
    tipo: object
    destino: Workflow
    persistido: false
    descricao: Necessidade e metodo de autenticacao para handoff exclusivo ao operador

  - campo: architecture_decision
    tipo: object
    destino: Console
    persistido: false
    descricao: Exatamente uma estrategia entre cli, wrapper, mcp, blocked ou pending

  - campo: desired_capability_scope
    tipo: object
    destino: Console
    persistido: false
    descricao: Escopo de capacidade desejado sem autoridade operacional implicita

  - campo: operation_authorization
    tipo: object
    destino: Console
    persistido: false
    descricao: Autorizacoes operacionais separadas para leitura, escrita, schema e admin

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
    descricao: Proximo ativo, operacoes autorizadas e candidato instalavel quando comprovado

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
    descricao: Igual a quality_gate.passed; blocked ou pending podem ser avaliacoes validas
```

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] A KB token-economy existe e esta registrada
    blocker: true
    validacao: "kb/token-economy/index.md existe e kb/_index.yaml registra token-economy"
    error_message: "Pre-condicao falhou: KB token-economy ausente ou nao registrada"

  - [ ] Elicitacao adaptativa foi aplicada antes da task
    blocker: true
    validacao: >-
      elicitation.mode=adaptive; extracted_fields inclui todos os campos
      explicitamente presentes; requested_fields e confirmation_requests sao
      agrupados; nenhum campo confirmado foi perguntado novamente
    error_message: "Pre-condicao falhou: elicitacao adaptativa ausente ou incompleta"

  - [ ] Research gate foi avaliado sem fabricar input pessoal
    blocker: true
    validacao: >-
      research_gate.passed=true exige necessidade.state=confirmed,
      sistema_alvo.state em [confirmed, discover_requested] e
      operacoes_desejadas.state em [missing, confirmed, discover_requested,
      explicitly_unknown] quando informado, e
      input_validation.no_personal_input_fabricated=true
    error_message: "Pre-condicao falhou: pesquisa nao autorizada pelos inputs"

  - [ ] Execucao e estritamente read-only
    blocker: true
    validacao: >-
      nenhum passo instala, configura, autentica, executa N2, opera, grava
      secret, altera sistema externo ou toca superficie protegida
    error_message: "Pre-condicao falhou: avaliar-connection nao implementa integracao"

  - [ ] Snapshot recebido ou inventario canonico disponivel
    blocker: true
    validacao: >-
      inventory_snapshot.source=recurring_inventory ou a task canonica sera
      executada target-specific, N0, sem persistencia e sem ler secrets
    error_message: "Pre-condicao falhou: inventario sem origem governada"
```

Se o `research_gate` falhar, nao executar inventario, pesquisa CLI/MCP ou
decomposicao derivada. Retornar:

```yaml
execution_status: blocked_input
research_gate:
  passed: false
  failures: []
halt: true
research_started: false
decision_emitted: false
handoff_emitted: false
handoff:
  next_artifact: none
```

Se o gate passar, a task pode fazer apenas inventario read-only, pesquisa de
candidatos, propostas e perguntas de confirmacao. Proposta do repository nunca
vira intencao confirmada.

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] Research, decision e implementation gates existem e sao independentes
    blocker: true
    validacao: "research_gate, decision_gate e implementation_gate possuem passed e failures"
    error_message: "Post-condicao falhou: gates independentes ausentes"

  - [ ] Decisao arquitetural e exclusiva quando emitida
    blocker: true
    validacao: "architecture_decision.selected em [cli, wrapper, mcp, blocked, pending] e sem empate"
    error_message: "Post-condicao falhou: decisao ausente ou ambigua"

  - [ ] Decisao positiva exige alvo e operacoes confirmados
    blocker: true
    validacao: >-
      selected em [cli, wrapper, mcp] exige decision_gate.passed=true e
      sistema_alvo.state=confirmed; a base da decisao deve ser
      explicit_operations_confirmed ou broad_coverage_requirement_confirmed
    error_message: "Post-condicao falhou: decisao positiva sem intencao confirmada"

  - [ ] Pedido amplo nao vira autorizacao
    blocker: true
    validacao: >-
      desired_capability_scope.value=all_supported exige
      operation_authorization read/write/schema/admin todos pending ate
      autorizacao explicita separada
    error_message: "Post-condicao falhou: escopo desejado virou autorizacao"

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

  - [ ] Handoff executavel exige implementation gate
    blocker: true
    validacao: >-
      plan_readiness.eligible_for_plan pode liberar somente phase=plan;
      authorized_to_execute exige implementation_gate, plan_ref fresco,
      approval exato e TOCTOU no produtor downstream
    error_message: "Post-condicao falhou: elegibilidade de plan virou autorizacao de execute"

  - [ ] Candidato CLI nao concede autorizacao de instalacao
    blocker: true
    validacao: >-
      quando presente, cli_install_candidate deriva apenas da pesquisa e
      approval_boundaries mantem installation/authentication/N2/probe false
    error_message: "Post-condicao falhou: handoff CLI implicou autoridade operacional"

  - [ ] Bridge N0 nao promove autenticacao ou operacao
    blocker: true
    validacao: >-
      qualquer surface type=bridge com probe_level=n0 mantem
      authentication.state=unverified e operation.state=unverified, ou reprova
      quality_gate quando o input tentar promover authenticated/operational
    error_message: "Post-condicao falhou: bridge N0 promoveu estado sem probe"

  - [ ] Ownership operacional esta atual
    blocker: true
    validacao: "ownership.functional_owner=elpisSpencer e ownership.workflow_conductor=elpisArk"
    error_message: "Post-condicao falhou: ownership funcional stale"

  - [ ] Downstream adicionar-cli existe mas permanece governado
    blocker: true
    validacao: >-
      downstream_assets.adicionar_cli.exists=true; plan pode iniciar quando
      decisao CLI e readiness forem suficientes; execute continua bloqueado
      ate approval explicito vinculado ao plan_ref
    error_message: "Post-condicao falhou: adicionar-cli ausente ou handoff liberado cedo"

  - [ ] Nenhuma integracao ou sistema externo foi alterado
    blocker: true
    validacao: "relatorio confirma ausencia de install, config, auth, N2, secret e write"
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
  - [ ] Entrada direta e descoberta de alvo sao suportadas
    blocker: true
    validacao: "entry_mode em [direct_target, discover_target] e sistema_alvo aceita confirmed ou discover_requested conforme mensagem"
    error_message: "Criterio nao atendido: modo de entrada incompleto"

  - [ ] Multiplos inputs sao extraidos na mesma mensagem
    blocker: true
    validacao: "elicitation.extracted_fields contem todos os campos explicitos antes de qualquer pergunta"
    error_message: "Criterio nao atendido: extracao parcial"

  - [ ] Perguntas restantes sao agrupadas
    blocker: true
    validacao: "requested_fields lista todos os missing/ambiguous e confirmation_requests separa propostas/conflitos"
    error_message: "Criterio nao atendido: uma parada por campo"

  - [ ] Repository evidence nunca confirma intencao
    blocker: true
    validacao: "proposed_inputs.*.provenance=repository_evidence implica state=proposed"
    error_message: "Criterio nao atendido: repository evidence virou confirmed"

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

### Passo 1: Validar o envelope adaptativo

Receber `entry_mode`, `execution_context`, `elicitation`, `required_inputs`,
`optional_inputs`, `proposed_inputs`, `operations_intent` e `research_gate`.
Confirmar que a elicitacao extraiu todos os campos explicitamente presentes
antes de perguntar.

Estados permitidos:

```yaml
input_state:
  - missing
  - proposed
  - confirmed
  - discover_requested
  - explicitly_unknown

confirmed_provenance:
  - user_provided
  - user_confirmed

proposal_provenance:
  - repository_evidence
  - explicit_default
```

`explicit_default` pode produzir proposta segura documentada, mas nao confirma
input pessoal obrigatorio. `repository_evidence` sempre fica em `proposed`.

Classificar `operacoes_desejadas` por intencao operacional:

```yaml
operations_intent:
  allowed_modes:
    - explicit_list
    - discover_all
    - discover_by_category
    - explicitly_unknown
```

`explicit_list` ocorre quando o usuario fornece acoes concretas:

```yaml
operacoes_desejadas:
  mode: explicit_list
  state: confirmed
  provenance: user_provided
  values: []
```

`discover_all` ocorre quando o usuario pede "todas as operacoes possiveis",
"tudo que ele suporta", "todas as capacidades", "uso completo" ou "explorar
tudo":

```yaml
operacoes_desejadas:
  mode: discover_all
  state: discover_requested
  provenance: user_provided
  scope: all_supported
```

`discover_by_category` ocorre quando o usuario pede descoberta ampla em
categorias nomeadas, por exemplo paginas e databases:

```yaml
operacoes_desejadas:
  mode: discover_by_category
  state: discover_requested
  provenance: user_provided
  categories:
    - pages
    - databases
```

`explicitly_unknown` fica reservado a desconhecimento real, como "ainda nao sei
o que quero fazer". Nao classificar pedido amplo como desconhecimento.

Quando o usuario nomear o sistema e pedir descoberta ampla de capacidades,
aceitar essa frase como necessidade operacional suficiente. Exemplo:

```yaml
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
```

Essa normalizacao e parafrase fiel de uma intencao explicita. Nao aplicar
quando o usuario apenas nomear o sistema sem expressar uso, exploracao ou
resultado.

**Saida esperada:** `input_validation` com lacunas, conflitos, propostas e flags
`no_personal_input_fabricated` e `no_repository_evidence_confirmed`.

### Passo 2: Aplicar research gate

```yaml
research_gate:
  passed:
  failures: []
```

Passa somente quando:

- `necessidade.state=confirmed`;
- `sistema_alvo.state` esta em `[confirmed, discover_requested]`;
- `operacoes_desejadas.state` esta em `[confirmed, discover_requested,
  explicitly_unknown]` quando o campo foi informado explicitamente;
- `no_personal_input_fabricated=true`.

Quando falhar, `halt=true`, `research_started=false`, `decision_emitted=false`,
`handoff_emitted=false` e `handoff.next_artifact=none`. Nenhum inventario,
pesquisa CLI/MCP ou decomposicao derivada ocorre.

Quando passar, iniciar somente pesquisa read-only. `sistema_alvo.discover_requested`
autoriza descobrir candidatos, mas nao permite decisao positiva ate o alvo ser
confirmado.

`operacoes_desejadas.discover_requested` inicia `capability_discovery`. Um
pedido amplo ou por categoria e suficiente para pesquisar capacidades, mas nao
autoriza executar, autenticar, instalar, escrever, alterar schema ou administrar
workspace/usuarios. `explicitly_unknown` tambem permite pesquisa para gerar
propostas quando a necessidade fornecer direcao suficiente.

`halt=true` e terminal: nenhum step posterior pode executar. Decision gate ou
implementation gate bloqueados depois de pesquisa valida usam `halt=false` e
encerram de forma nao executavel com `user-confirmation` ou `decisao-humana`.

**Saida esperada:** `research_gate` terminal quando falha; pesquisa read-only
quando passa.

### Passo 3: Carregar a politica local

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

### Passo 4: Obter inventario target-specific

Se `inventory_snapshot.source=recurring_inventory` foi recebido, validar sua
estrutura e consumir sem nova varredura. Quando ausente, executar uma unica vez
`tasks/connections/inventariar-connections.md` em `target_specific`, N0 e sem
persistencia. Nao substituir o produtor canonico por scan ad hoc, varrer
indiscriminadamente dados privados ou ler secrets.

Quando `inventory_mode=produce_or_reference_once`, a task retorna o snapshot
integral e seu `inventory_snapshot_ref` ao workflow macro. O step seguinte
apenas consome essa referencia. Uma segunda varredura por conveniencia
sequencial e proibida; novo inventario exige motivo explicito de freshness,
mudanca de identidade da superficie ou TOCTOU do produtor downstream.

Para cada candidata, preencher estados independentes:

```yaml
surface_inventory:
  snapshot:
    source: recurring_inventory | target_specific_n0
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

Aplicar regras adicionais para bridge N0:

```yaml
surface_evidence_rules:
  n0_bridge:
    presence:
      allowed:
        - present
        - unverified
    installation:
      allowed:
        - not_applicable
        - unverified
    configuration:
      allowed:
        - configured
        - unverified
    authentication: unverified
    operation: unverified
```

Presenca de bridge, tool schemas visiveis no runtime, ausencia em lista de
autenticacoes pendentes, referencia em configuracao ou rota de login nao provam
autenticacao. Configuracao nao prova operacao. N0 nunca promove
`authentication` ou `operation`: se o consumidor receber `authenticated` ou
`operational` com `probe_level=n0`, deve normalizar para `unverified` ou
reprovar o quality gate. Autenticacao so pode ser promovida por evidencia
explicita adequada. Operacao so pode ser promovida por probe autorizado e
especifico; probe remoto read-only bem-sucedido prova somente a operacao
efetivamente sondada, nao todas as demais.

### Passo 5: Descobrir, decompor ou propor operacoes

Converter `operacoes_desejadas` em entradas atomicas quando o usuario forneceu
uma lista explicita. Para `discover_all` ou `discover_by_category`, executar
capability discovery read-only e normalizar um catalogo de capacidades antes da
decisao. Para `explicitly_unknown`, usar pesquisa target-specific para gerar
`proposed_inputs.operacoes_desejadas` e pedir confirmacao. O pedido amplo pode
provar necessidade de cobertura, mas nunca autorizacao.

```yaml
capability_discovery:
  requested: true
  completed:
  coverage_scope:
  sources:
    - local_inventory
    - official_metadata
    - official_documentation
  depth:
    level_0: complete_index
    level_1: normalized_summary
    level_2: selective_deep_read
  external_execution: false
  catalog_ref:
  catalog_digest:
  source_digest:
  evidence: []
```

`catalog_ref` usa referencia efemera auditavel sem persistencia:
`ephemeral:capability-catalog:<digest-prefix>`. `catalog_digest` e SHA-256 do
catalogo normalizado e canonicalizado. O payload minimo do digest inclui
`system`, `requested_scope`, `categories`, `capabilities` com `operation_id`,
`category`, `mutation`, `auth_required`, `documented_support`, `source_refs` e
`depth`. Ordenar listas deterministicamente antes do hash.

`source_digest` e SHA-256 da lista canonicalizada de fontes efetivamente usadas,
com `source`, `location_or_ref`, `publisher`, `version_or_date` e
`retrieval_state` quando disponiveis. Nao incluir secrets, tokens, conteudo
pessoal ou output operacional.

`coverage_scope` deve ser compativel com a solicitacao:

```yaml
coverage_scope: all_supported | category_subset | explicit_operations
```

Para `discover_all`, exigir `coverage_scope=all_supported`. `completed=true`
exige no minimo `depth.level_0=complete_index` e
`depth.level_1=normalized_summary`; `level_2` pode ser `not_required` quando
nenhuma operacao exige leitura profunda para a decisao atual.

Regras de economia:

- enumerar primeiro nomes e categorias;
- normalizar contratos resumidos;
- ler documentacao detalhada somente para operacoes candidatas a decisao,
  solicitadas pelo usuario, ambiguas, mutaveis ou administrativas;
- nao executar operacoes para descobrir capacidades;
- nao tratar documentacao como prova de disponibilidade local ou operacao.

Cada capacidade deve separar:

```yaml
capability:
  operation_id:
  category:
  description:
  mutation:
  auth_required:
  documented_support:
  local_availability:
  validation_state:
```

```yaml
operation_matrix:
  - operation_id:
    description:
    source_input_state: confirmed | proposed | discover_requested | explicitly_unknown
    source_input_mode: explicit_list | discover_all | discover_by_category | explicitly_unknown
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
explicita. Capacidade comprovada e ferramenta selecionada nao concedem
autoridade.

Quando `operacoes_desejadas.mode=discover_all`, preencher:

```yaml
desired_capability_scope:
  value: all_supported

operation_authorization:
  read: pending
  write: pending
  schema: pending
  admin: pending
```

O mesmo principio vale para `discover_by_category`, com o escopo limitado as
categorias solicitadas. Desejo de capacidade nao e autorizacao operacional.

### Passo 6: Aplicar CLI-first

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

### Passo 7: Avaliar wrapper e MCP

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

### Passo 8: Resolver autoridade e ownership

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
  lifecycle_ownership:
    functional_owner: elpisSpencer
    workflow_conductor: elpisArk
  schema_or_administrative_changes:
    authorization: approval_required
    approver: Nobel
```

Sistema externo nao substitui o repository como fonte dos contratos tecnicos sem
decisao arquitetural separada e aprovacao de Nobel.
`elpisSpencer` responde funcionalmente por Connections; `elpisArk` conduz o
command, o workflow macro e mudancas nos ativos de inteligencia.

### Passo 9: Aplicar decision gate

```yaml
decision_gate:
  passed:
  failures: []
```

Para selecionar positivamente `cli`, `wrapper` ou `mcp`, exigir:

- `sistema_alvo.state=confirmed`;
- `operation_basis=explicit_operations_confirmed` quando
  `operacoes_desejadas.state=confirmed` e `operacoes_desejadas.provenance` em
  `[user_provided, user_confirmed]`; ou
- `operation_basis=broad_coverage_requirement_confirmed` quando
  `operacoes_desejadas.mode=discover_all`,
  `operacoes_desejadas.state=discover_requested`,
  `operacoes_desejadas.scope=all_supported`,
  `operacoes_desejadas.provenance=user_provided` e
  `capability_discovery.completed=true` com `catalog_ref`, `catalog_digest`,
  `source_digest`, `coverage_scope` e `depth` validos;
- `restricoes_credenciais.state` em `[confirmed, explicitly_unknown]`;
- nenhuma operacao `proposed` sustentando a selecao.

Quando operacoes permanecerem `explicitly_unknown` ou apenas `proposed`, nao
selecionar positivamente. `discover_by_category` permite pesquisa e proposta de
catalogo, mas so vira decisao positiva quando a categoria cobrir uma exigencia
confirmada ou o usuario confirmar o escopo resultante. Manter
`architecture_decision.selected=pending` ou `blocked` e pedir confirmacao de
escopo proposto.

```yaml
operation_basis:
  one_of:
    - explicit_operations_confirmed
    - broad_coverage_requirement_confirmed
```

No caminho de cobertura ampla:

```yaml
architecture_decision:
  operation_basis: broad_coverage_requirement
  coverage_requirement: all_supported
```

Nao exigir que o usuario confirme individualmente cada operacao para escolher
CLI, MCP ou wrapper com base em cobertura ampla comprovada.

Somente aceitar `capability_discovery.completed=true` quando:

```yaml
capability_discovery:
  catalog_ref_present: true
  catalog_digest_valid_sha256: true
  source_digest_valid_sha256: true
  coverage_scope_matches_request: true
  depth_sufficient: true
```

Quando qualquer elemento estiver ausente, emitir
`capability_discovery.completed=false`, `decision_gate.passed=false`,
`decision_emitted=false` e `handoff.next_artifact` como `user-confirmation` ou
`none`. Nao selecionar CLI, MCP ou wrapper por cobertura ampla com catalogo sem
referencia auditavel.

### Passo 10: Emitir decisao e readiness independentes

```yaml
architecture_decision:
  selected: cli | wrapper | mcp | blocked | pending
  operation_basis:
  coverage_requirement:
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
autenticacao, N2, autorizacao, cobertura ou ownership. Credenciais
`explicitly_unknown` permitem avaliacao arquitetural, mas bloqueiam readiness de
autenticacao e probe. `selected=blocked` pode ser conclusao valida e nao faz o
quality gate falhar quando estiver bem sustentada.

### Passo 11: Registrar Token Economy sem falsa precisao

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

### Passo 12: Aplicar implementation gate e handoff

Separar antes de tudo:

```yaml
plan_readiness:
  eligible_for_plan:
  blockers: []

authorized_to_execute: false
```

`eligible_for_plan=true` significa somente que `adicionar-cli plan` ou
`adicionar-mcp plan` pode calcular delta, rollback e `plan_ref` sem efeito.
Nunca significa autorizacao para execute.

```yaml
implementation_gate:
  passed:
  failures: []

handoff:
  next_artifact: adicionar-cli | adicionar-mcp | decisao-humana | user-confirmation | none
  ownership:
    functional_owner: elpisSpencer
    workflow_conductor: elpisArk
  downstream_assets:
    adicionar_cli:
      exists: true
      task: tasks/connections/adicionar-cli.md
      executor: scripts/connections/adicionar-cli.cjs
      tests: scripts/connections/adicionar-cli.test.cjs
  cli_handoff:
    next_artifact: adicionar-cli
    execution_phase: plan
    allowed_only_when:
      - architecture_decision.selected == cli
      - decision_gate.passed == true
      - implementation_readiness permite planejamento
      - plan_readiness.eligible_for_plan == true
  eligible_operations: []
  excluded_operations: []
  prerequisites: []
  blockers: []
  out_of_scope: []
  approval_boundaries:
    architecture_approved:
    implementation_authorized: false
    installation_authorized: false
    authentication_authorized: false
    n2_authorized: false
    operational_probe_authorized: false
    external_write_authorized: false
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

`adicionar-cli` ja existe. "Nao cria adicionar-cli" significa que esta task nao
materializa o ativo; nao significa que o ativo inexista. A existencia do ativo
nao libera sua execucao. Quando readiness ou autorizacao estiver bloqueada,
usar `next_artifact=decisao-humana`.

`plan_readiness.eligible_for_plan=true` exige decision gate aprovado, candidato
com proveniencia suficiente, versao/metodo compativeis, readiness minima e
request downstream completo. Isso libera somente `plan`.

`implementation_gate.passed=true` exige decision gate aprovado, candidato com
proveniencia suficiente, versao e metodo compativeis com a task downstream,
readiness tecnica, operacoes elegiveis, autorizacao explicita de implementacao,
instalacao separada, autenticacao separada, N2 separado e write/schema/admin
separados quando aplicaveis. Mesmo quando verdadeiro, o produtor downstream
recalcula `plan_ref`, valida approval exato e aplica TOCTOU. Na avaliacao,
`authorized_to_execute` permanece sempre falso.

### Passo 13: Fechar o quality gate

```yaml
connection_assessment:
  assessment_ref:
  execution_status: assessed | blocked_input
  necessidade_normalizada:
  entry_mode:
  execution_context:

elicitation:
  mode: adaptive
  extracted_fields: []
  requested_fields: []
  confirmation_requests: []

operacoes_desejadas:
  mode:
  state:
  scope:
  categories:
  values:
  provenance:

input_validation:
  passed:
  no_personal_input_fabricated:
  no_repository_evidence_confirmed:
  required_inputs:
    necessidade: {value:, state: missing | proposed | confirmed | discover_requested | explicitly_unknown, provenance: user_provided | user_confirmed | repository_evidence | explicit_default}
    sistema_alvo: {value:, state: missing | proposed | confirmed | discover_requested | explicitly_unknown, provenance: user_provided | user_confirmed | repository_evidence | explicit_default}
    operacoes_desejadas: {value:, mode:, state: missing | proposed | confirmed | discover_requested | explicitly_unknown, scope:, categories:, values:, provenance: user_provided | user_confirmed | repository_evidence | explicit_default}
    restricoes_credenciais: {value:, state: missing | proposed | confirmed | discover_requested | explicitly_unknown, provenance: user_provided | user_confirmed | repository_evidence | explicit_default}
  missing_inputs: []
  ambiguous_inputs: []
  conflicts: []

proposed_inputs: {}
research_gate: {passed:, failures: []}
capability_discovery:
  requested:
  completed:
  coverage_scope:
  catalog_ref:
  catalog_digest:
  source_digest:
  depth:
    level_0:
    level_1:
    level_2:
  catalog_ref_present:
  catalog_digest_valid_sha256:
  source_digest_valid_sha256:
  coverage_scope_matches_request:
  depth_sufficient:
  evidence: []
research_started:
decision_gate: {passed:, failures: []}
implementation_gate: {passed:, failures: []}
operation_matrix: []
surface_inventory: {}
inventory_snapshot_ref:
surface_evidence_rules:
  n0_bridge:
    authentication: unverified
    operation: unverified
architecture_decision:
  operation_basis:
  coverage_requirement:
desired_capability_scope:
  value:
operation_authorization:
  read: pending
  write: pending
  schema: pending
  admin: pending
downstream_assets:
  inventariar_connections:
    task: tasks/connections/inventariar-connections.md
  adicionar_cli:
    exists: true
    task: tasks/connections/adicionar-cli.md
    executor: scripts/connections/adicionar-cli.cjs
    tests: scripts/connections/adicionar-cli.test.cjs
  adicionar_mcp:
    task: tasks/connections/adicionar-mcp.md
    executor: scripts/connections/adicionar-mcp.cjs
    tests: scripts/connections/adicionar-mcp.test.cjs
  validar_connection:
    task: tasks/connections/validar-connection.md
  assimilar_connection:
    task: tasks/connections/assimilar-connection.md
  maintenance_only:
    - atualizar-connection
    - remover-connection
ownership:
  functional_owner: elpisSpencer
  workflow_conductor: elpisArk
implementation_readiness: {}
plan_readiness:
  eligible_for_plan:
  blockers: []
authorized_to_execute: false
cli_install_candidate: {}
mcp_addition_candidate: {}
authentication_requirements:
  required:
  method:
  performed_by: operator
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
halt:
decision_emitted:
handoff_emitted:

quality_gate:
  passed:
  failures: []
  checks:
    elicitation_adaptive:
    multiple_inputs_extracted:
    missing_questions_batched:
    direct_target_not_reasked:
    discover_target_supported:
    repository_evidence_proposed_only:
    research_decision_implementation_gates_independent:
    operations_decomposed:
    capability_discovery_contract_complete:
    capability_catalog_auditable:
    n0_bridge_evidence_rules_enforced:
    ownership_contract_current:
    downstream_assets_known:
    evidence_states_precise:
    capability_need_authorization_separated:
    broad_capability_need_authorization_separated:
    architecture_decision_exclusive:
    readiness_independent:
    cli_first_preserved:
    mcp_fallback_governed:
    token_economy_honest:
    source_of_truth_preserved:
    plan_execute_separated:
    cli_candidate_evidence_bound:
    approval_boundaries_independent:
```

O quality gate avalia integridade da avaliacao, nao readiness. Falha se input
pessoal foi fabricado, repository evidence virou confirmed, operacao proposta
sustentou decisao positiva, plan foi confundido com execute,
MCP foi escolhido sem insuficiencia CLI provada, estimativa virou medicao,
fonte tecnica foi promovida externamente sem aprovacao ou o contrato esta
incompleto.

**Saida esperada:** `sucesso=quality_gate.passed`.

---

## Anti-padroes

- Inferir ou defaultar input pessoal obrigatorio como confirmado.
- Iniciar pesquisa com necessidade ausente.
- Redescobrir alvo nomeado explicitamente pelo usuario sem ambiguidade real.
- Usar discovery de alvo como confirmacao de alvo.
- Usar repository evidence como intencao confirmada do usuario.
- Converter proposta em confirmacao sem aceite do usuario.
- Silenciar conflito entre mensagens.
- Tratar "uso amplo" como lista precisa de operacoes.
- Classificar "todas as capacidades" como desconhecimento real.
- Converter descoberta ampla em autorizacao de leitura, escrita, schema ou admin.
- Exigir que o usuario conheca nomes atomicos quando pediu discovery completo.
- Promover bridge N0 para authenticated ou operational sem probe autorizado.
- Declarar `elpisSpencer` como titularidade pendente quando ele ja e owner funcional.
- Declarar que `adicionar-cli` inexiste quando task, executor e testes existem.
- Marcar capability discovery como concluida sem `catalog_ref`, SHA-256,
  `coverage_scope` e profundidade suficiente.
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
- Executar segundo inventario sem motivo explicito de freshness ou TOCTOU.
- Apresentar estimativa como metrica medida.
- Instalar, configurar, autenticar, operar, executar N2 ou escrever em sistema externo.

---

## Error Handling

**Estrategia:** `abort`

| Erro | Resolucao |
|------|-----------|
| Necessidade ausente | Parar antes da pesquisa; agrupar perguntas restantes |
| Alvo ausente sem pedido de descoberta | Parar antes da pesquisa; perguntar alvo ou se deseja descoberta |
| Repository evidence marcado como confirmed | Rebaixar para proposed ou falhar o contrato |
| Operacoes propostas ou desconhecidas | Permitir pesquisa/propostas; bloquear decisao positiva ate confirmacao |
| Pedido amplo de capacidades | Executar capability discovery read-only; permitir decisao por cobertura quando catalogo completo; manter autorizacoes pending |
| Amplitude tratada como autorizacao | Rebaixar autorizacoes para pending ou falhar o contrato |
| Bridge N0 promovida | Normalizar auth/operation para unverified ou reprovar quality_gate |
| Catalogo sem ref ou digest | Marcar completed=false e bloquear decisao por cobertura |
| adicionar-cli tratado como ausente | Corrigir output para downstream_assets.adicionar_cli.exists=true |
| Conflito entre mensagens | Solicitar resolucao explicita; nao escolher silenciosamente |
| KB primaria ausente | Abort; nao substituir por fonte externa nem inventar politica |
| Evidencia externa indisponivel | Marcar `unverified`; reduzir confidence ou selecionar blocked |
| CLI sem cobertura provada | Bloquear readiness ou continuar para fallback governado |
| MCP conveniente sem prova contra CLI | Recusar selecao MCP |
| Credencial ou autorizacao ausente | Bloquear readiness e excluir operacoes do handoff |
| Superficie protegida exigida | Selecionar blocked ou escalar rodada dedicada |
| Handoff executavel cedo | Bloquear; usar `decisao-humana` ou `user-confirmation` |

---

## Metadata

```yaml
task: connections-avaliar-connection
version: v5.0

agents:
  - elpisSpencer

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
  - elicitation-adaptive

created_at: 2026-07-12
updated_at: 2026-08-20
```
