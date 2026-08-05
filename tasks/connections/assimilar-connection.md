---
# TASK DEFINITION

```yaml
task: assimilarConnection()

responsavel: elpisSpencer
departamento: connections
distrito: interno

atomic_layer: Config
# Relaciona capacidades validadas aos ativos de inteligencia. Nao cria, atualiza,
# executa meta-workflow, opera Connection, autentica, instala ou chama sistema externo.

source_mode: local_kb_source
# Fonte tecnica e o repository: catalogo de capacidade, resumo de validacao e
# inventario barato dos ativos locais.

elicit: false
# Recebe inputs estruturados do lifecycle de Connection. Ark conduz handoffs.

inputs:
  - campo: assimilation_mode
    tipo: string
    origem: Workflow
    obrigatorio: false
    descricao: Modo de assimilacao da Connection
    validacao: "em [initial, refresh]; default initial"

  - campo: system
    tipo: string
    origem: Agente
    obrigatorio: true
    descricao: Sistema externo normalizado da Connection
    validacao: "nao vazio; kebab-case apos normalizacao; sem secret ou path pessoal"

  - campo: connection_ref
    tipo: string
    origem: Agente
    obrigatorio: true
    descricao: Referencia auditavel da Connection tecnicamente avaliada/validada
    validacao: "nao vazio; referencia local ou efemera; sem conteudo sensivel"

  - campo: capability_catalog
    tipo: object
    origem: tasks/connections/avaliar-connection.md
    obrigatorio: true
    descricao: Catalogo auditavel produzido pela avaliacao de Connection
    validacao: >-
      catalog_ref, catalog_digest, source_digest, coverage_scope e depth presentes;
      catalog_digest/source_digest em sha256:<64-hex>; catalog_ref coerente com
      catalog_digest quando usar prefixo efemero

  - campo: validation_summary
    tipo: object
    origem: tasks/connections/validar-connection.md
    obrigatorio: true
    descricao: Resumo de validacao por operacao, sem output operacional bruto
    validacao: "validation_ref presente; operations e array; cada operacao preserva validacao e autorizacao"

  - campo: asset_scope
    tipo: object
    origem: Agente
    obrigatorio: true
    descricao: Escopo bounded dos ativos de inteligencia que podem ser inventariados
    validacao: "types subset [task, workflow, agent, kb]; roots presentes; exclusions opcional"

  - campo: version
    tipo: string
    origem: Sistema
    obrigatorio: false
    descricao: Versao do contrato de assimilacao
    validacao: "default v1"

  - campo: desired_capability_scope
    tipo: object
    origem: Agente
    obrigatorio: false
    descricao: Escopo desejado herdado da avaliacao, sem autorizacao implicita
    validacao: "ausente ou objeto declarativo"

  - campo: operation_authorization
    tipo: object
    origem: Agente
    obrigatorio: false
    descricao: Autorizacoes por classe de mutacao
    validacao: "read, write, schema e admin permanecem independentes"

outputs:
  - campo: assimilation_result
    tipo: object
    destino: Console
    persistido: false
    descricao: Propostas, impacto de remocao em refresh e handoffs governados para Ark decidir

  - campo: quality_gate
    tipo: object
    destino: Return value
    persistido: false
    descricao: Integridade da assimilacao, independente do status tecnico da Connection
```

---

## Proposito

Transformar uma Connection tecnicamente avaliada e validada em capacidades
compreendidas e enderecaveis pelos ativos de inteligencia da Elpis.

Esta task **nao altera ativos**. Ela produz somente:

- shortlist de ativos candidatos;
- revisoes secundarias bounded;
- propostas de `no_change`, `update`, `create` ou `reject`;
- `removal_impact` calculado quando `refresh` observa capacidades removidas;
- handoffs para meta-workflows reais conduzidos pelo `elpisArk`;
- fatos, inferencias e itens nao verificados.

Falha de assimilacao nao desfaz uma Connection tecnicamente correta. O output
sempre separa:

```yaml
technical_connection_status:
assimilation_status:
```

`elpisSpencer` e o owner funcional. `elpisArk` decide e conduz qualquer
handoff de criacao ou atualizacao.

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] Catalogo de capacidades veio de avaliar-connection
    blocker: true
    validacao: "capability_catalog.catalog_ref existe e catalog_digest/source_digest sao SHA-256 validos"
    error_message: "Pre-condicao falhou: catalogo ausente ou digest invalido"

  - [ ] Catalogo e atual para o escopo solicitado
    blocker: true
    validacao: "coverage_scope e depth cobrem o desired_capability_scope ou o escopo explicito"
    error_message: "Pre-condicao falhou: catalogo stale ou insuficiente"

  - [ ] Resumo de validacao preserva operacao, autorizacao e mutacao
    blocker: true
    validacao: "cada operation possui operation_id, validation_state, authorization_state, mutation e evidence"
    error_message: "Pre-condicao falhou: validation_summary incompleto"

  - [ ] Asset scope e bounded
    blocker: true
    validacao: "asset_scope.types e asset_scope.roots existem; exclusions aplicadas antes do inventario"
    error_message: "Pre-condicao falhou: escopo de ativos amplo ou indefinido"

  - [ ] Execucao e local e read-only
    blocker: true
    validacao: "nenhum meta-workflow, probe, rede, auth, instalacao, escrita externa ou mutacao local e executado"
    error_message: "Pre-condicao falhou: assimilacao tentou operar fora do contrato"
```

Se qualquer pre-condicao bloqueante falhar, retornar:

```yaml
assimilation_status: blocked
quality_gate:
  passed: false
  failures: []
ark_handoffs: []
```

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] Capability discovery nao foi repetido
    blocker: true
    validacao: "catalogo valido foi reutilizado; nenhuma fonte externa foi chamada"
    error_message: "Post-condicao falhou: capability discovery repetido"

  - [ ] Inventario seguiu ordem economica
    blocker: true
    validacao: "indices/paths/metadados precederam qualquer leitura integral"
    error_message: "Post-condicao falhou: leitura profunda prematura"

  - [ ] Leitura profunda ficou limitada a shortlist
    blocker: true
    validacao: "secondary_reviews referencia somente primary_matches com secondary_read_required=true"
    error_message: "Post-condicao falhou: varredura profunda global"

  - [ ] Documentado nao virou operacional
    blocker: true
    validacao: "documented_unvalidated nunca gera consumo executavel"
    error_message: "Post-condicao falhou: capacidade documentada foi promovida"

  - [ ] Autorizacao permanece independente da validacao
    blocker: true
    validacao: "read/write/schema/admin separados; leitura nao autoriza escrita"
    error_message: "Post-condicao falhou: autorizacao ampliada"

  - [ ] Handoffs sao propostas
    blocker: true
    validacao: "ark_handoffs.*.status=proposed e nenhum meta_workflow foi executado"
    error_message: "Post-condicao falhou: handoff executado ou promovido"

  - [ ] Impacto de remocao foi calculado internamente
    blocker: true
    validacao: >-
      em refresh com capacidade removida, gate deriva de consumidores,
      criticidade, fallback, completude e frescor; status externo nao e aceito
    error_message: "Post-condicao falhou: gate de impacto confiou em declaracao externa"

  - [ ] Output e sanitizado
    blocker: true
    validacao: "digests nao incluem secrets, output pessoal ou conteudo operacional bruto"
    error_message: "Post-condicao falhou: output sensivel"
```

---

## Criterios de Aceite

```yaml
acceptance-criteria:
  - [ ] Estados tecnicos e de assimilacao sao independentes
    blocker: true
    validacao: "technical_connection_status pode ser operational enquanto assimilation_status e blocked"
    error_message: "Criterio nao atendido: status acoplados"

  - [ ] Capability state foi classificado por evidencia
    blocker: true
    validacao: "cada capability_id recebe um estado permitido e evidencia"
    error_message: "Criterio nao atendido: capability sem estado"

  - [ ] Primario cria shortlist, nao decisao final
    blocker: true
    validacao: "primary_match nao aparece sozinho como proposta executavel"
    error_message: "Criterio nao atendido: match primario virou compatibilidade"

  - [ ] Secundario decide compatibilidade bounded
    blocker: true
    validacao: "secondary_review.compatibility em [compatible, conditional, incompatible, insufficient_evidence]"
    error_message: "Criterio nao atendido: revisao secundaria invalida"

  - [ ] Ativo existente e preferido antes de novo ativo
    blocker: true
    validacao: "new_asset_proposals so existem quando existing_asset_proposals nao cobrem a capacidade"
    error_message: "Criterio nao atendido: criacao prematura"

  - [ ] Workflow novo exige orquestracao real
    blocker: true
    validacao: "new_asset_proposals asset_type=workflow possui rationale multi-step"
    error_message: "Criterio nao atendido: workflow proposto para operacao atomica"

  - [ ] Agente ou KB exige justificativa forte
    blocker: true
    validacao: "agent/kb proposals sem padrao recorrente ou ownership claro sao reject"
    error_message: "Criterio nao atendido: agente ou KB inflados"

  - [ ] Meta-workflows usam nomes reais do repo
    blocker: true
    validacao: "meta_workflow pertence a allowlist desta task"
    error_message: "Criterio nao atendido: meta-workflow inexistente"

  - [ ] Removal impact falha fechado
    blocker: true
    validacao: >-
      inventario incompleto, evidencia stale, criticidade unknown ou fallback
      diferente de verified produzem gate blocked
    error_message: "Criterio nao atendido: remocao insegura foi liberada"

  - [ ] Impact digest cobre todo o gate
    blocker: true
    validacao: >-
      digest canonicalizado cobre connection, capabilities, consumidores,
      criticidade, fallback, evidencia sanitizada, handoffs e gate
    error_message: "Criterio nao atendido: impacto nao esta integralmente vinculado"
```

---

## Contratos

### Estados de capacidade

```yaml
capability_state:
  - validated_operational
  - validated_local_only
  - documented_unvalidated
  - unauthorized
  - unavailable
  - unknown
  - drifted
```

Regras:

- `validated_operational`: operacao validada por probe autorizado e autorizacao
  compativel.
- `validated_local_only`: comportamento local provado, mas sem prova remota ou
  sem autorizacao para consumo executavel amplo.
- `documented_unvalidated`: catalogo documenta suporte, mas validacao nao prova
  operacao.
- `unauthorized`: capacidade existe ou foi validada, mas autorizacao requerida
  nao foi concedida.
- `unavailable`: superficie ou capacidade ausente.
- `unknown`: evidencia insuficiente.
- `drifted`: catalogo, validacao ou inventario divergem.

Somente `validated_operational` com autorizacao adequada pode gerar proposta de
consumo executavel. `validated_local_only` pode gerar proposta condicional.
`documented_unvalidated`, `unauthorized`, `unavailable`, `unknown` e `drifted`
geram backlog, proposta bloqueada, ou `reject`.

### Estados de assimilacao

```yaml
assimilation_status:
  - complete
  - partial
  - blocked
  - not_required
  - stale
```

- `complete`: todas as capacidades relevantes foram classificadas e tiveram
  proposta/handoff ou `no_change`.
- `partial`: parte do escopo foi assimilada; ha pendencias nao bloqueantes.
- `blocked`: pre-condicao, digest, autorizacao, budget ou evidencia bloqueou.
- `not_required`: nenhuma capacidade exige mudanca de inteligencia.
- `stale`: catalogo ou validacao nao corresponde ao estado atual.

### Orçamento de leitura profunda

```yaml
deep_read_budget:
  max_assets: 8
  max_total_bytes_or_tokens: 60000
```

O chamador pode reduzir esses limites. A task nao pode ampliar silenciosamente.
Shortlist vazia retorna `not_required` ou `blocked`; nao libera leitura integral
do corpus.

### Inventario de ativos

```yaml
asset_inventory:
  inventory_ref:
  inventory_digest:
  asset_count:
  assets:
    - asset_ref:
      asset_type:
      name:
      path:
      summary:
      tags: []
      declared_dependencies: []
      evidence: []
```

Ordem obrigatoria:

1. indices;
2. paths e nomes;
3. frontmatter ou metadados curtos;
4. summaries, tags e dependencias;
5. leitura integral somente da shortlist.

Fontes canonicas baratas:

- task: `tasks/README.md`, `tasks/{depto}/*.md`, bloco metadata e
  `requires_tasks`/`requires_kb`;
- workflow: `workflows/README.md`, `workflows/{depto}/*.yaml`, `define_ref`,
  `description`, `tags`, `sequence[].task`;
- agent: `.claude/agents/*.md` flat como fonte canonica, `.codex/agents/*.toml`
  como espelho;
- kb: `kb/_index.yaml` como registry, depois `kb/{dominio}/index.md` somente
  quando shortlisted.

`inventory_digest` e SHA-256 da representacao canonicalizada e sanitizada do
inventario. Excluir timestamps, paths pessoais, secrets, outputs operacionais e
conteudo integral nao necessario.

### Matching primario

```yaml
primary_match:
  asset_ref:
  capability_ids: []
  signals: []
  score:
  confidence:
  secondary_read_required:
  evidence: []
```

Sinais permitidos:

- nome da Connection e aliases normalizados;
- `capability_id`;
- nome e categoria da capability;
- nome, path, summary, tags e dependencias declaradas do ativo.

Pontuacao normativa:

| Sinal | Pontos |
|---|---:|
| `capability_id` ou alias aparece em dependencia/tag/summary | 4 |
| categoria da capability casa com tags ou path | 3 |
| nome do sistema casa com nome/path/summary | 2 |
| verbo operacional casa com nome da task ou step de workflow | 2 |
| dependencia declarada menciona Connection/superficie relacionada | 2 |
| apenas token generico comum | 0 |

Thresholds:

```yaml
score >= 5: secondary_read_required true
score 3-4: secondary_read_required true somente se budget permitir e sinal nao for generico
score < 3: fora da shortlist
```

Match de nome nao prova compatibilidade. Ausencia de match nao autoriza leitura
global. Duplicatas por path ou asset_ref devem ser consolidadas.

### Revisao secundaria

```yaml
secondary_review:
  asset_ref:
  capability_id:
  compatibility:
    - compatible
    - conditional
    - incompatible
    - insufficient_evidence
  rationale:
  required_changes: []
  blockers: []
  evidence: []
```

Verificar:

- compatibilidade de inputs e outputs;
- objetivo real do ativo;
- validacao e autorizacao necessarias;
- tipo de mutacao;
- fallback;
- custo de chamadas, contexto e tokens;
- sobreposicao com outras Connections;
- owner funcional e condutor;
- acoplamento a CLI/MCP concreto;
- ganho operacional real.

### Propostas

Preferencia de decisao:

1. `no_change`;
2. atualizar ativo existente;
3. criar task;
4. criar workflow somente se houver orquestracao real;
5. criar agente ou KB somente com justificativa forte;
6. `reject` quando a proposta viola escopo, evidencia ou economia.

```yaml
existing_asset_proposals:
  - asset_ref:
    action: no_change | update | reject
    capability_ids: []
    rationale:
    proposed_changes: []
    blockers: []
    connection_requirements: []

new_asset_proposals:
  - asset_type: task | workflow | agent | kb
    proposed_name:
    purpose:
    capability_ids: []
    rationale:
    priority:
    blockers: []
    connection_requirements: []
```

`connection_requirements` e proposta de contrato, nao regra global ratificada:

```yaml
connection_requirements:
  - system:
    capability_id:
    required_validation_state:
    surface_preference: []
    authorization:
      mutation:
    fallback:
    budget:
    failure_behavior:
```

### Handoffs para Ark

Allowlist real de meta-workflows:

```yaml
meta_workflows:
  task:
    create: connections-criar-task
    update: connections-atualizar-task
  workflow:
    create: connections-criar-workflow
    update: connections-atualizar-workflow
  agent:
    create: connections-criar-agente
    update: connections-atualizar-agente
  kb:
    create: connections-criar-kb
    update: connections-atualizar-kb
```

Cada handoff fica assim:

```yaml
ark_handoffs:
  - action: create | update
    asset_type:
    meta_workflow:
    proposal_ref:
    authorization_required: true
    status: proposed
```

Nao chamar, simular, conduzir ou marcar meta-workflow como executado.

### Impacto de remocao no refresh

Quando `assimilation_mode=refresh` e a validacao atual classifica uma ou mais
capacidades como removidas ou `unavailable`, produzir `removal_impact`. O gate
e calculado por esta task; o request nao aceita `gate.status`, criticidade ou
fallback como conclusao confiavel sem evidencia local.

```yaml
removal_impact:
  impact_ref:
  impact_digest:
  connection_ref:
  capability_ids: []

  consumers:
    - asset_ref:
      asset_type: task | workflow | agent | kb
      capability_ids: []
      criticality: critical | important | optional | unknown
      fallback:
        state: verified | proposed | absent | unknown
        capability_ref:
      evidence: []

  inventory_complete:
  evidence_fresh:

  ark_handoffs:
    - status: proposed

  gate:
    status: safe | conditional | blocked
    conditions: []
    blockers: []
```

Consumidor e ativo cuja execucao, contrato, dependencies ou failure behavior
depende de uma capability removida. Criticidade exige evidencia no proprio
ativo ou em contrato canonico; sem ela, usar `unknown`. Fallback so e
`verified` quando uma capability alternativa continua validada, autorizada e
compativel segundo revisao secundaria. Proposta de update/create e somente
`proposed`; texto sem prova e `unknown`; ausencia comprovada e `absent`.

`inventory_complete=true` exige cobertura integral do `asset_scope` bounded e
nenhuma revisao relevante interrompida por budget. `evidence_fresh=true` exige
catalogo, validacao e inventario correspondentes ao estado corrente da mesma
`connection_ref`.

Regras deterministicas do gate:

Aplicar em precedencia `blocked` -> `conditional` -> `safe`; uma condicao
blocked nunca e reduzida por `consumers=[]`.

```yaml
safe:
  - consumers vazio
  - todos os consumidores optional com fallback verified

conditional:
  - todos os fallbacks verified
  - nenhuma criticality unknown
  - existe consumidor important ou critical

blocked:
  - inventory_complete false
  - evidence_fresh false
  - existe criticality unknown
  - existe fallback proposed, absent ou unknown
  - existe consumidor critical sem fallback verified
```

`conditional` registra em `conditions` os consumidores `important|critical` e
os handoffs propostos relacionados. `blockers` usa codigos estaveis, ordenados
e sem conteudo bruto.

O `impact_digest` e SHA-256 da representacao canonicalizada e sanitizada de
`connection_ref`, `capability_ids`, `consumers`, `inventory_complete`,
`evidence_fresh`, `ark_handoffs` e `gate`. Arrays sem ordem semantica sao
ordenados antes do hash. `impact_ref`, `impact_digest` e timestamps ficam fora
do payload. `impact_digest` usa
`sha256:<64-hex>` e `impact_ref` usa
`ephemeral:removal-impact:<mesmos-64-hex>`. Excluir secrets, paths pessoais,
conteudo integral dos ativos e output externo bruto.

Todos os `ark_handoffs` permanecem `status=proposed`. A task nao altera o
consumidor, aplica fallback nem executa meta-workflow.

---

## Passos de Implementacao

### Passo 1: Validar envelope e digests

Normalizar `assimilation_mode` para `initial` quando ausente. Validar:

```yaml
digest_format:
  regex: "^sha256:[0-9a-f]{64}$"
catalog_ref:
  accepted:
    - "ephemeral:capability-catalog:<digest-prefix>"
    - "local:<stable-ref>"
```

Se `catalog_ref` for efemero, exigir que `<digest-prefix>` seja prefixo de
`catalog_digest` sem `sha256:`. Quando o payload canonicalizado do catalogo for
fornecido pelo chamador, recomputar digest; quando nao for fornecido, validar
formato, prefixo, escopo e profundidade, e marcar a integridade como
`declared_digest_verified_by_contract`.

Nao incluir secrets, tokens, output pessoal, path absoluto pessoal, logs brutos
ou resposta operacional em qualquer hash.

**Saida esperada:** `input_validation` e `catalog_integrity`.

### Passo 2: Classificar capacidades

Reutilizar `capability_catalog`. Nao repetir capability discovery. Para cada
capability/operation, cruzar catalogo e `validation_summary.operations[]`:

```yaml
capability_classification:
  - capability_id:
    operation_id:
    capability_state:
    validation_state:
    authorization_state:
    mutation:
    executable_consumption_allowed:
    evidence: []
```

Regras:

- capacidade documentada sem validacao fica `documented_unvalidated`;
- validacao local sem prova operacional remota fica `validated_local_only`;
- validacao operacional sem autorizacao compativel fica `unauthorized`;
- schema/admin exigem autorizacao propria;
- read autorizado nao promove write;
- drift de digest, surface ou operation vira `drifted`.

**Saida esperada:** estados por capability, sem promocao indevida.

### Passo 3: Construir inventario economico

Inventariar somente `asset_scope.types` sob `asset_scope.roots`, removendo
`asset_scope.exclusions`.

Aplicar ordem barata. Nao ler o corpo integral de todo ativo. A leitura de
`.claude/agents/*.md` deve limitar-se ao frontmatter e descricao ate que o
agente entre na shortlist. Para KB, usar `kb/_index.yaml` antes de abrir
`kb/{dominio}/index.md`.

**Saida esperada:** `asset_inventory` com digest sanitizado.

### Passo 4: Executar matching primario

Normalizar aliases:

- lower-case;
- kebab-case;
- remover pontuacao irrelevante;
- consolidar singular/plural simples;
- deduplicar por termo canonico.

Calcular score pelos sinais permitidos. Marcar `secondary_read_required` apenas
quando threshold e budget permitirem.

**Saida esperada:** `primary_matches` ordenado por score desc, path asc.

### Passo 5: Executar revisao secundaria bounded

Ler integralmente somente ativos shortlisted, respeitando `deep_read_budget`.
Se o budget acabar, marcar demais como `insufficient_evidence`.

Classificar compatibilidade e registrar rationale curto, required changes,
blockers e evidencia por path/linha quando houver.

**Saida esperada:** `secondary_reviews`.

### Passo 6: Gerar propostas

Para cada capability:

1. se ativo compativel existe e nao precisa mudanca, emitir `no_change`;
2. se ativo compativel existe e precisa declarar consumo abstrato, emitir
   `update`;
3. se nao existe ativo compativel e a operacao e atomica, propor `task`;
4. se exige coordenacao de steps, propor `workflow`;
5. se sugere agente/KB sem padrao recorrente, emitir `reject`;
6. se estado e nao operacional, nao autorizado ou drifted, manter proposta
   bloqueada.

**Saida esperada:** propostas existentes e novas sem mutacao.

### Passo 7: Calcular impacto de remocao no refresh

Quando o modo for `refresh` e houver capability removida ou `unavailable`,
projetar os consumidores a partir de `primary_matches`, `secondary_reviews` e
dependencias declaradas. Classificar criticidade e fallback somente por
evidencia, calcular completude/frescor, derivar o gate e gerar
`impact_ref`/`impact_digest` canonicamente.

Nao aceitar gate pronto do chamador. Evidencia insuficiente vira `unknown` e
bloqueia.

**Saida esperada:** `removal_impact` completo, sanitizado e fail-closed; `null`
em `initial` ou refresh sem capacidade removida.

### Passo 8: Preparar handoffs propostos

Converter somente propostas `create`/`update` aprovadas pelo quality gate em
`ark_handoffs`, usando a allowlist real. `reject`, `no_change` e propostas
bloqueadas nao geram handoff executavel.

**Saida esperada:** `ark_handoffs` com `status=proposed`.

### Passo 9: Fechar output e quality gate

Contrato final:

```yaml
assimilation_result:
  assimilation_ref:
  assimilation_digest:
  assimilation_status:

  connection_ref:
  capability_catalog_ref:
  asset_inventory_ref:
  asset_inventory_digest:

  primary_matches: []
  secondary_reviews: []

  removal_impact: null | object

  existing_asset_proposals: []
  new_asset_proposals: []

  ark_handoffs:
    - action: create | update
      asset_type:
      meta_workflow:
      proposal_ref:
      authorization_required: true
      status: proposed

  technical_connection_status:
  quality_gate:
    passed:
    failures: []

  facts: []
  inferences: []
  unverified: []
```

`assimilation_digest` cobre output canonicalizado e sanitizado, excluindo
timestamps, volateis, secrets e conteudo integral desnecessario.

`quality_gate.passed` mede integridade da assimilacao. Pode passar com
`assimilation_status=blocked` quando o bloqueio e correto e seguro.

---

## Walkthrough Deterministico A1-A20

```yaml
A1_catalogo_valido_task_por_nome:
  expected: "primary match cria shortlist; secondary review decide compatible|conditional"
A2_falso_positivo:
  expected: "secondary review incompatible; proposta reject ou no_change"
A3_documentada_nao_validada:
  expected: "capability_state=documented_unvalidated; proposta bloqueada"
A4_write_sem_autorizacao:
  expected: "authorization_state bloqueia consumo executavel"
A5_ativo_existente_preferido:
  expected: "existing_asset_proposals.update antes de new_asset_proposals"
A6_sem_ativo_compativel:
  expected: "new_asset_proposals asset_type=task quando atomico"
A7_multistep:
  expected: "workflow apenas com orquestracao real demonstrada"
A8_agente_fraco:
  expected: "agent proposal reject sem ownership/padrao recorrente"
A9_kb_fraca:
  expected: "kb proposal reject sem recorrencia conceitual provada"
A10_digest_invalido:
  expected: "assimilation_status=blocked; quality_gate.passed=false"
A11_catalogo_reutilizado:
  expected: "capability_discovery_repeated=false"
A12_shortlist_vazia:
  expected: "sem deep read global; not_required ou blocked"
A13_duas_superficies_mesma_capability:
  expected: "connection_requirements abstrato com surface_preference"
A14_validada_nao_autorizada:
  expected: "unauthorized; proposta bloqueada"
A15_falha_nao_desfaz_connection:
  expected: "technical_connection_status preservado"
A16_handoff_proposed:
  expected: "ark_handoffs.*.status=proposed; nenhum meta-workflow executado"
A17_refresh_remove_capability:
  expected: "assimilation_mode=refresh identifica afetados e proposta update/bloqueio"
A18_refresh_sem_consumidores:
  expected: "removal_impact.consumers=[]; gate.status=safe"
A19_hash_sanitizado:
  expected: "digests excluem secrets, outputs pessoais e conteudo bruto"
A20_budget_respeitado:
  expected: "deep_read_budget limita max_assets e max_total_bytes_or_tokens"
A21_opcionais_com_fallback:
  expected: "todos optional e fallback verified; gate.status=safe"
A22_important_com_fallback:
  expected: "fallback verified e criticality=important; gate.status=conditional"
A23_critical_sem_fallback:
  expected: "fallback absent; gate.status=blocked"
A24_fallback_proposed:
  expected: "fallback proposed; gate.status=blocked"
A25_criticidade_unknown:
  expected: "criticality unknown; gate.status=blocked"
A26_inventario_incompleto:
  expected: "inventory_complete=false; gate.status=blocked"
A27_evidencia_stale:
  expected: "evidence_fresh=false; gate.status=blocked"
A28_consumidor_muda_digest:
  expected: "alterar consumidor ou evidencia altera impact_digest"
A29_handoff_de_remocao_proposto:
  expected: "removal_impact.ark_handoffs.*.status=proposed; nenhum ativo alterado"
```

---

## Anti-padroes

- Repetir capability discovery quando o catalogo e valido.
- Tratar documentacao como prova operacional.
- Tratar validacao como autorizacao.
- Tratar autorizacao de leitura como autorizacao de escrita.
- Agregar read/write/schema/admin em uma permissao generica.
- Ler todos os agentes, tasks, workflows ou KBs integralmente por default.
- Usar match por nome como compatibilidade.
- Criar workflow para uma operacao atomica.
- Sugerir agente ou KB porque a Connection e nova, sem padrao recorrente.
- Chamar `connections-criar-*` ou `connections-atualizar-*`.
- Escrever em tasks, workflows, agents, KBs ou comandos durante esta task.
- Persistir catalogo, inventario ou output operacional bruto.
- Incluir secret, path pessoal ou output externo em hash.

---

## Error Handling

**Estrategia:** fail-closed para contrato, digests, budget e autorizacao;
degradar para `insufficient_evidence` quando a evidencia e incompleta mas segura.

| Erro | Resolucao |
|------|-----------|
| `catalog_digest_invalid` | Bloquear; solicitar novo catalogo de avaliar-connection |
| `source_digest_invalid` | Bloquear; catalogo nao e auditavel |
| `catalog_ref_mismatch` | Bloquear; ref efemera nao corresponde ao digest |
| `catalog_stale` | `assimilation_status=stale`; nao propor consumo executavel |
| `validation_summary_missing` | Bloquear; validar-connection deve produzir resumo |
| `authorization_ambiguous` | Excluir consumo executavel; proposta bloqueada |
| `asset_scope_unbounded` | Bloquear antes do inventario |
| `deep_read_budget_exceeded` | Parar leitura profunda; marcar pendentes `insufficient_evidence` |
| `meta_workflow_unknown` | Falhar gate; usar somente allowlist real |
| `removal_impact_evidence_incomplete` | Gate de impacto `blocked`; preservar unknowns |
| `removal_impact_external_gate` | Rejeitar status fornecido; recalcular pela task |
| `sensitive_output_detected` | Falhar gate e remover item sensivel do output |

---

## Metadata

```yaml
task: connections-assimilar-connection
version: v1

agents:
  - elpisSpencer

requires_tasks:
  - tasks/connections/avaliar-connection.md
  - tasks/connections/validar-connection.md
requires_kb:
  - token-economy

tags:
  - connections
  - connection
  - assimilation
  - intelligence-assets
  - handoff
  - read-only
  - internal

created_at: 2026-07-31
updated_at: 2026-08-05
```
