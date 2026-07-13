---
# ─── TASK DEFINITION ─────────────────────────────────────────────────────────

```yaml
task: avaliarConnection()
# assinatura invocavel — id no Metadata: connections-avaliar-connection;
# arquivo em tasks/connections/avaliar-connection.md

responsavel: elpisArk
# Owner transitorio. Owner futuro: elpisSpencer.

departamento: connections

distrito: interno
# Interna: nao gera command publico. Prompt Codex derivado e apenas superficie
# de compatibilidade/auditoria.

atomic_layer: Config
# Config → decisao tecnica governada, sem instalar, configurar ou criar integracao.

source_mode: local_kb_source
# Fonte tecnica primaria: kb/token-economy/. Notion e inventario/espelho, nao
# fonte de autoria desta task.

elicit: false
# Executa com inputs estruturados recebidos do workflow criar-connection.

# ─── INPUTS ───────────────────────────────────────────────────────────────────

inputs:
  - campo: necessidade
    tipo: string
    origem: User Input
    obrigatorio: true
    descricao: Problema operacional que exige uma Connection
    validacao: "nao vazio"

  - campo: sistema_alvo
    tipo: string
    origem: User Input
    obrigatorio: true
    descricao: Produto, servico ou plataforma a integrar
    validacao: "nao vazio"

  - campo: operacoes_desejadas
    tipo: array
    origem: User Input
    obrigatorio: true
    descricao: Leitura, escrita, busca, criacao, atualizacao, administracao etc.
    validacao: "lista nao vazia"

  - campo: ambientes
    tipo: array
    origem: User Input
    obrigatorio: true
    descricao: Ambientes pretendidos para uso da connection
    validacao: "lista nao vazia; default aplicado pelo workflow: [local]"

  - campo: restricoes_credenciais
    tipo: object
    origem: User Input
    obrigatorio: true
    descricao: Disponibilidade, tipo, armazenamento permitido e limitacoes de credenciais
    validacao: "sem secrets em claro; declarar disponibilidade e limites"

  - campo: criticidade
    tipo: string
    origem: User Input
    obrigatorio: true
    descricao: Criticidade operacional da connection
    validacao: "∈ [baixa, media, alta]"

  - campo: escopo_escrita
    tipo: string
    origem: User Input
    obrigatorio: true
    descricao: Autoridade de escrita pretendida
    validacao: "∈ [read-only, write limitado, administracao]"

  - campo: restricoes_runtime
    tipo: array
    origem: User Input
    obrigatorio: true
    descricao: Runtimes onde a connection deve funcionar
    validacao: "lista nao vazia; default aplicado pelo workflow: [codex, claude-code]"

  - campo: custo_esperado
    tipo: string
    origem: User Input
    obrigatorio: true
    descricao: Limite ou expectativa operacional, quando conhecido
    validacao: "texto curto; default unknown"

  - campo: cli_conhecida
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: CLI ja conhecida pelo operador
    validacao: "vazio ou texto curto"

  - campo: sdk_conhecido
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: SDK ja conhecido pelo operador
    validacao: "vazio ou texto curto"

  - campo: mcp_conhecido
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: MCP ja conhecido pelo operador
    validacao: "vazio ou texto curto"

  - campo: documentacao_referencia
    tipo: array
    origem: User Input
    obrigatorio: false
    descricao: URLs, paths ou IDs dirigidos usados como referencia
    validacao: "lista de referencias; sem busca aberta implicita"

  - campo: baseline_anterior
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Connection, decisao ou integracao anterior usada como baseline
    validacao: "vazio ou texto curto"

  - campo: conexao_substituida
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Conexao existente que a nova connection substituiria
    validacao: "vazio ou texto curto"

# ─── OUTPUTS ──────────────────────────────────────────────────────────────────

outputs:
  - campo: connection_assessment
    tipo: object
    destino: Console
    persistido: false
    descricao: Avaliacao normalizada da necessidade, superficie local, gates, decisao e handoff

  - campo: decision
    tipo: object
    destino: Console
    persistido: false
    descricao: Decisao primaria exatamente uma entre cli, wrapper, mcp ou blocked

  - campo: handoff
    tipo: object
    destino: Console
    persistido: false
    descricao: Proximo ativo futuro e pre-requisitos sem afirmar implementacao

  - campo: sucesso
    tipo: boolean
    destino: Return value
    persistido: false
    descricao: true se o quality gate da avaliacao passou
```

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] A KB token-economy existe e esta registrada
    blocker: true
    validacao: "kb/token-economy/index.md existe e kb/_index.yaml registra o dominio 'token-economy'"
    error_message: "Pre-condicao falhou: KB token-economy ausente ou nao registrada"

  - [ ] Inputs minimos foram fornecidos ou defaultados pelo workflow
    blocker: true
    validacao: "necessidade, sistema_alvo, operacoes_desejadas, ambientes, restricoes_credenciais, criticidade, escopo_escrita, restricoes_runtime e custo_esperado existem"
    error_message: "Pre-condicao falhou: inputs minimos incompletos"

  - [ ] Execucao e read-only
    blocker: true
    validacao: "nenhum passo planejado instala CLI, adiciona MCP, grava config, autentica, cria secret, edita hook ou altera .aiox-core/"
    error_message: "Pre-condicao falhou: avaliar-connection nao implementa integracao"

  - [ ] Pesquisa externa e opcional e declarada
    blocker: false
    validacao: "se nao houver acesso externo, registrar 'nao verificado externamente' sem inventar disponibilidade"
    error_message: "Aviso: disponibilidade externa nao verificada; reduzir confidence ou bloquear"
```

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] Exatamente uma decisao primaria foi emitida
    blocker: true
    validacao: "decision.selected ∈ [cli, wrapper, mcp, blocked] e nao ha empate"
    error_message: "Post-condicao falhou: decisao ausente ou ambigua"

  - [ ] Nenhuma integracao foi instalada ou configurada
    blocker: true
    validacao: "relatorio declara comandos/ferramentas usados e confirma ausencia de install/config/auth/secret/write"
    error_message: "Post-condicao falhou: avaliacao extrapolou para implementacao"

  - [ ] Fatos, inferencias e lacunas de verificacao estao separados
    blocker: true
    validacao: "evidencias locais, inferencias e nao-verificados aparecem em campos distintos"
    error_message: "Post-condicao falhou: evidencia e inferencia misturadas"

  - [ ] Handoff aponta a ativo futuro sem cria-lo
    blocker: true
    validacao: "handoff.next_artifact ∈ [add-cli, add-mcp, decisao-humana] e out_of_scope declara que nada foi implementado"
    error_message: "Post-condicao falhou: handoff afirma implementacao inexistente"
```

---

## Critérios de Aceite

```yaml
acceptance-criteria:
  - [ ] Necessidade foi normalizada
    blocker: true
    validacao: "connection_assessment contem sistema, operacoes, ambientes, autoridade exigida, sensibilidade, frequencia, volume, automacao e interatividade"
    error_message: "Criterio nao atendido: necessidade nao normalizada"

  - [ ] Superficie local foi pesquisada
    blocker: true
    validacao: "surface_inventory contem CLI, wrapper, SDK, MCP, skills/configs e documentacao local, com evidencia quando possivel"
    error_message: "Criterio nao atendido: inventario local incompleto"

  - [ ] CLI foi avaliada primeiro
    blocker: true
    validacao: "cli_first_gate.cli_searched == true e result declarado antes do gate MCP"
    error_message: "Criterio nao atendido: MCP avaliado antes de CLI"

  - [ ] MCP, quando recomendado, possui justificativa explicita
    blocker: true
    validacao: "decision.selected != mcp OR mcp_fallback_gate.why_cli_insufficient nao vazio"
    error_message: "Criterio nao atendido: MCP recomendado por conveniencia"

  - [ ] Output contract foi preenchido
    blocker: true
    validacao: "todos os blocos do contrato obrigatorio existem e campos essenciais nao estao vazios"
    error_message: "Criterio nao atendido: contrato de output incompleto"

  - [ ] I/O/C/R foi aplicado as quatro alternativas
    blocker: true
    validacao: "CLI direta, wrapper fino, MCP e blocked/adiar possuem Input, Output, Custo, Retorno, risco e reversibilidade"
    error_message: "Criterio nao atendido: decisao sem comparacao I/O/C/R"

  - [ ] Secrets e superficies protegidas foram preservados
    blocker: true
    validacao: "nenhum secret exposto; .aiox-core/, hooks, scripts e configs globais intocados"
    error_message: "Criterio nao atendido: fronteira protegida violada"
```

---

## Passos de Implementação

### Passo 1: Carregar fonte primaria

Ler `kb/_index.yaml` para confirmar `token-economy`. Em seguida carregar, on-demand:

```text
kb/token-economy/index.md
kb/token-economy/quick-reference.md
kb/token-economy/patterns/cli-first.md
kb/token-economy/concepts/mcp-tool-call-economy.md
kb/token-economy/patterns/decision-matrix.md
kb/token-economy/patterns/output-contracts.md
kb/token-economy/concepts/context-budget.md
```

Se `context-budget.md` nao existir, registrar pendencia nao bloqueante e seguir com
os arquivos existentes. Nao alterar a KB durante esta task.

**Saida esperada:** politica CLI-first, MCP fallback, output contract e matriz I/O/C/R em contexto.

### Passo 2: Normalizar a necessidade

Transformar inputs em um bloco normalizado:

- sistema;
- operacoes;
- ambientes;
- autoridade exigida;
- sensibilidade;
- frequencia;
- volume;
- necessidade de automacao;
- necessidade interativa.

Separar fatos declarados pelo usuario de inferencias do agente. Se frequencia,
volume ou sensibilidade nao vierem nos inputs, registrar `unknown` e reduzir
confidence; nao inventar.

**Saida esperada:** `connection_assessment.necessidade_normalizada`.

### Passo 3: Verificar superficie local existente

Pesquisar, sem instalar nem autenticar:

- CLI ja instalada (`which`, `command -v`, `--version` quando seguro);
- wrapper/script existente no repo;
- SDK ja presente em manifests locais;
- MCP ja configurado em arquivos locais permitidos;
- skills e configs existentes;
- documentacao local.

Usar CLI/local primeiro e citar evidencia por path/linha ou comando quando
possivel. Se uma consulta puder gerar output grande, usar RTK.

**Saida esperada:** `surface_inventory` com `local_evidence`.

### Passo 4: Pesquisar CLI-first

Determinar:

- existe CLI oficial?
- existe CLI mantida/confiavel?
- cobre as operacoes necessarias?
- suporta output estruturado?
- suporta autenticacao segura?
- funciona nos ambientes desejados?
- pode ser encapsulada por wrapper?
- custo/contexto e aceitavel?

Quando acesso externo nao estiver disponivel, registrar `nao verificado externamente`.
Nao inferir existencia de CLI sem fonte.

**Saida esperada:** `cli_first_gate`.

### Passo 5: Avaliar wrapper fino

Se a CLI existir mas for ruidosa, inconsistente ou insegura para consumo direto,
avaliar wrapper fino. O wrapper so e valido quando reduz output, padroniza
contratos, melhora seguranca operacional ou isola detalhes instaveis. Nao
propor wrapper por estetica.

**Saida esperada:** alternativa `wrapper` com I/O/C/R, risco e reversibilidade.

### Passo 6: Avaliar MCP como fallback

MCP so pode ser recomendado quando ao menos uma condicao for verdadeira:

- CLI nao existe;
- CLI nao cobre operacoes essenciais;
- CLI e insegura ou inadequada ao runtime;
- MCP entrega capacidade estrutural que CLI nao entrega;
- custo total do MCP e justificadamente melhor.

Nunca recomendar MCP apenas por conveniencia. Se MCP exigir credencial, schema,
permissao ou runtime ausente, registrar bloqueio ou pre-requisito.

**Saida esperada:** `mcp_fallback_gate`.

### Passo 7: Avaliar bloqueio

Selecionar `blocked` quando:

- credenciais nao podem ser tratadas com seguranca;
- autoridade necessaria nao foi aprovada;
- solucao exige alteracao protegida;
- nao ha evidencia suficiente;
- risco operacional e maior que retorno;
- implementacao depende de decisao humana.

**Saida esperada:** alternativa `blocked` com insumo necessario para desbloquear.

### Passo 8: Emitir decisao exclusiva

Emitir exatamente uma decisao primaria:

```yaml
decision:
  selected: cli | wrapper | mcp | blocked
```

Pode haver alternativa secundaria, mas nao empate. Preencher `rationale`,
`rejected_alternatives` e `confidence`.

**Saida esperada:** `decision` sem ambiguidade.

### Passo 9: Produzir handoff

Mapear a decisao para o proximo ativo futuro:

| Decisao | Handoff |
|---------|---------|
| `cli` | futuro ativo `add-cli` |
| `wrapper` | futuro `add-cli` com wrapper fino |
| `mcp` | futuro `add-mcp` |
| `blocked` | decisao/insumo necessario para desbloquear |

Esses ativos nao devem ser criados nesta task. Registrar `owner_current:
elpisArk` e `owner_future: elpisSpencer`.

**Saida esperada:** `handoff`.

### Passo 10: Fechar o output contract e quality gate

Emitir o contrato obrigatorio:

```yaml
connection_assessment:
  necessidade:
  sistema_alvo:
  operacoes:
  ambientes:
  criticidade:
  escopo_escrita:

surface_inventory:
  cli_existing:
  wrapper_existing:
  sdk_existing:
  mcp_existing:
  local_evidence:

decision:
  selected: cli | wrapper | mcp | blocked
  rationale:
  rejected_alternatives:
  confidence:

cli_first_gate:
  cli_searched:
  cli_found:
  coverage:
  structured_output:
  auth_model:
  runtime_fit:
  result:

mcp_fallback_gate:
  evaluated:
  justification:
  why_cli_insufficient:
  result:

security:
  secrets_required:
  authority_required:
  write_scope:
  protected_surfaces:
  blockers:

token_economy:
  expected_tool_calls:
  expected_output_profile:
  context_cost:
  cache_snapshot_opportunity:
  io_cr:

handoff:
  next_artifact:
  owner_current:
  owner_future:
  prerequisites:
  out_of_scope:

quality_gate:
  passed:
  failures:
```

**Quality gate passa se, e somente se:**

- necessidade foi normalizada;
- superficie local foi pesquisada;
- CLI foi avaliada primeiro;
- MCP recomendado, quando recomendado, tem justificativa explicita;
- exatamente uma decisao foi emitida;
- fatos, inferencias e nao-verificados estao separados;
- evidencias por path/linha ou comando estao presentes quando possivel;
- secrets nao foram expostos;
- nenhuma instalacao, configuracao, autenticacao ou escrita de integracao ocorreu;
- `.aiox-core/` permaneceu intocada;
- output contract foi preenchido;
- I/O/C/R foi aplicado;
- handoff nao afirma implementacao que nao aconteceu.

**Saida esperada:** `sucesso=true` ou `sucesso=false` com falhas.

---

## Anti-padrões

- Criar `add-cli` nesta rodada.
- Criar `add-mcp` nesta rodada.
- Instalar CLI, adicionar MCP, autenticar ou escrever secret.
- Recomendar MCP por conveniencia.
- Tratar CLI nao verificada como existente.
- Copiar ou depender de `.aiox-core/development/tasks/add-mcp.md`.
- Alterar `.aiox-core/`, hooks, scripts ou configs globais.
- Confundir catalogacao Notion com fonte tecnica da decisao.
- Emitir empate entre `cli`, `wrapper`, `mcp` e `blocked`.

---

## Error Handling

**Estratégia:** `abort`

**Erros comuns:**

| Erro | Causa | Resolução |
|------|-------|-----------|
| KB token-economy ausente | Fonte tecnica primaria nao encontrada | Abort; nao substituir por Notion nem inventar politica |
| Inputs minimos ausentes | Workflow nao defaultou ou usuario nao forneceu campo obrigatorio | Abort; pedir input especifico |
| CLI nao verificavel externamente | Sem rede, docs ou referencia confiavel | Registrar `nao verificado externamente`; reduzir confidence ou selecionar `blocked` |
| MCP parece conveniente | CLI ainda nao foi descartada por evidencia | Recusar recomendacao MCP e completar gate CLI-first |
| Credencial insegura | Secret seria exposto ou armazenado fora de politica | Selecionar `blocked` com pre-requisito de seguranca |
| Solucao exige superficie protegida | Implementacao tocaria `.aiox-core/`, hooks, scripts ou config global | Selecionar `blocked` ou escalar rodada dedicada |

---

## Metadata

```yaml
task: connections-avaliar-connection
version: v1

agents:
  - elpisArk
  # Owner futuro: elpisSpencer.

requires_tasks: []
requires_kb:
  - token-economy

tags:
  - connections
  - connection
  - cli-first
  - mcp-fallback
  - read-only

created_at: 2026-07-12
updated_at: 2026-07-12
```
