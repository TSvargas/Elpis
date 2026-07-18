---
# ─── TASK DEFINITION ─────────────────────────────────────────────────────────

```yaml
task: auditarEconomiaTokens()
# assinatura invocavel — id no Metadata: connections-auditar-economia-tokens;
# arquivo em tasks/connections/auditar-economia-tokens.md

responsavel: elpisArk
# Owner v1. Owner futuro: elpisSpencer, quando a segunda camada de
# orquestradores existir.

departamento: connections

distrito: interno
# Interna: nao gera command publico. Prompt Codex derivado e apenas superficie
# de compatibilidade/auditoria.

atomic_layer: Config
# Config → auditoria de governanca operacional, sem alterar ativos.

source_mode: local_kb_source
# Notion nao e fonte de conteudo desta task. A fonte primaria e a KB local.

elicit: false
# Executa autonomamente com os inputs declarados.

# ─── INPUTS ───────────────────────────────────────────────────────────────────

inputs:
  - campo: escopo
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Recorte da auditoria; se ausente, auditar todas as superficies obrigatorias
    validacao: "vazio ou texto curto"

  - campo: economy_scope
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Plano economico dos findings de implementacao; default factory
    validacao: "∈ [factory, product, projection]; default factory"

  - campo: superficies-alvo
    tipo: array
    origem: User Input
    obrigatorio: false
    descricao: Lista opcional de superficies para foco adicional
    validacao: "subconjunto das 13 superficies obrigatorias"

  - campo: baseline-ref
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Commit, branch, data ou contexto usado como baseline da auditoria
    validacao: "sem restricao"

  - campo: profundidade
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Nivel de detalhe do relatorio
    validacao: "∈ [rapida, normal, profunda]; default normal"

# ─── OUTPUTS ──────────────────────────────────────────────────────────────────

outputs:
  - campo: relatorio-auditoria
    tipo: object
    destino: Console
    persistido: false
    descricao: Relatorio estruturado com resumo, matriz, evidencias, riscos, decisoes e gate

  - campo: matriz-superficies
    tipo: array
    destino: Console
    persistido: false
    descricao: Uma linha por superficie obrigatoria, com cobertura, lacuna, risco e decisao

  - campo: pendencias
    tipo: array
    destino: Console
    persistido: false
    descricao: Lacunas, fontes ausentes, excecoes MCP/Notion ou evidencias nao verificadas

  - campo: sucesso
    tipo: boolean
    destino: Return value
    persistido: false
    descricao: true se o quality gate da auditoria passou
```

---

## Pre-Conditions

```yaml
pre-conditions:
  - [ ] A KB token-economy existe e esta registrada
    blocker: true
    validacao: "kb/token-economy/index.md existe e kb/_index.yaml registra o dominio 'token-economy'"
    error_message: "Pre-condicao falhou: KB token-economy ausente ou nao registrada"

  - [ ] O arquivo de superficies existe
    blocker: true
    validacao: "kb/token-economy/concepts/surfaces.md existe"
    error_message: "Pre-condicao falhou: matriz de superficies nao encontrada"

  - [ ] A execucao esta em modo read-only
    blocker: true
    validacao: "nenhuma acao planejada inclui editar, criar, deletar, formatar, commitar, pushar ou instalar"
    error_message: "Pre-condicao falhou: auditoria nao pode escrever no repo ou em servico externo"

  - [ ] Worktree pode ser inspecionada sem escrita
    blocker: false
    validacao: "git status --short executa e seu resultado sera reportado"
    error_message: "Aviso: estado git nao verificado; registrar pendencia"
```

---

## Post-Conditions

```yaml
post-conditions:
  - [ ] As 13 superficies obrigatorias foram classificadas
    blocker: true
    validacao: "matriz-superficies contem terminal, context, mcp_tool_call, model_routing, cache_snapshot, telemetry, documentation, hooks, scripts, commands, workflows, agents e kbs"
    error_message: "Post-condicao falhou: alguma superficie obrigatoria ficou sem classificacao"

  - [ ] Nenhuma escrita foi realizada
    blocker: true
    validacao: "o relatorio declara comandos executados e confirma ausencia de edicao/commit/push/install/MCP write"
    error_message: "Post-condicao falhou: auditoria violou read-only"

  - [ ] O relatorio separa fatos provados de inferencias
    blocker: true
    validacao: "achados relevantes aparecem em secoes ou campos distintos de fato provado e inferencia"
    error_message: "Post-condicao falhou: evidencia e inferencia misturadas"

  - [ ] O output segue o contrato minimo da Token Economy Layer
    blocker: true
    validacao: "contem decisao, evidencia, cobertura, lacuna, risco e I/O/C/R"
    error_message: "Post-condicao falhou: output contract incompleto"

  - [ ] Findings de economia de implementacao foram classificados e adjudicados
    blocker: true
    validacao: "cada finding aplicavel registra economy_scope, substituicao concreta, equivalencia funcional, saldo liquido e preservacao de contrato"
    error_message: "Post-condicao falhou: finding de reducao sem adjudicacao"

  - [ ] Nenhuma recomendacao foi aplicada automaticamente
    blocker: true
    validacao: "relatorio apenas recomenda; nenhuma reducao, instalacao ou alteracao ocorreu durante a auditoria"
    error_message: "Post-condicao falhou: auditoria aplicou recomendacao"
```

---

## Critérios de Aceite

```yaml
acceptance-criteria:
  - [ ] Todas as 13 superficies foram auditadas
    blocker: true
    validacao: "matriz final lista exatamente as 13 superficies obrigatorias"
    error_message: "Criterio nao atendido: cobertura de superficies incompleta"

  - [ ] Cada achado relevante tem evidencia por path/linha quando possivel
    blocker: true
    validacao: "achados usam formato path:linha ou registram 'Nao verificado' com motivo"
    error_message: "Criterio nao atendido: achado sem evidencia verificavel"

  - [ ] Fato provado e inferencia estao separados
    blocker: true
    validacao: "relatorio contem campos/secoes separados para fatos e inferencias"
    error_message: "Criterio nao atendido: mistura epistemica"

  - [ ] I/O/C/R foi aplicado as decisoes
    blocker: true
    validacao: "cada decisao diagnostica e arquitetural declara Input, Output, Custo e Retorno"
    error_message: "Criterio nao atendido: decisao sem I/O/C/R"

  - [ ] Nenhum MCP/Notion foi usado por conveniencia
    blocker: true
    validacao: "qualquer MCP/Notion aparece como excecao justificada; default e leitura local/KB"
    error_message: "Criterio nao atendido: chamada externa sem necessidade"

  - [ ] Engine e fronteiras protegidas permaneceram intactas
    blocker: true
    validacao: "relatorio confirma que .aiox-core/, hooks, scripts, commands, workflows e agents nao foram alterados"
    error_message: "Criterio nao atendido: fronteira protegida violada"

  - [ ] O plano economico foi respeitado
    blocker: true
    validacao: "economy_scope in [factory, product, projection]; product/projection sem benchmark proprio nao recebem regra factory como conclusao provada"
    error_message: "Criterio nao atendido: heuristica extrapolada entre planos"

  - [ ] Findings de reducao possuem substituicao concreta
    blocker: true
    validacao: "cada reducao proposta aponta path/linha, estrutura atual, substituicao, equivalencia funcional e impacto esperado"
    error_message: "Criterio nao atendido: recomendacao de reducao abstrata"

  - [ ] Contratos, paridade e configuracao declarativa foram protegidos
    blocker: true
    validacao: "nenhuma superficie derivada e duplicacao sem prova; nenhuma config declarativa e removida sem prova de ausencia de consumidor; gates e output contract permanecem"
    error_message: "Criterio nao atendido: simplificacao ameaca contrato operacional"

  - [ ] Resultado sem finding seguro foi aceito
    blocker: true
    validacao: "a auditoria pode concluir manter/ativo enxuto sem forcar recomendacao"
    error_message: "Criterio nao atendido: finding artificial para justificar revisao"
```

---

## Passos de Implementação

### Passo 1: Carregar a fonte primaria

Ler `kb/_index.yaml` para confirmar o dominio `token-economy`. Em seguida, carregar
apenas os arquivos necessarios:

```text
kb/token-economy/index.md
kb/token-economy/quick-reference.md
kb/token-economy/concepts/surfaces.md
kb/token-economy/concepts/rtk.md
kb/token-economy/concepts/mcp-tool-call-economy.md
kb/token-economy/concepts/context-budget.md
kb/token-economy/patterns/cli-first.md
kb/token-economy/patterns/output-contracts.md
kb/token-economy/patterns/decision-matrix.md
```

**Saída esperada:** fonte primaria em contexto e lista das 13 superficies obrigatorias.

### Passo 2: Confirmar modo read-only

Declarar explicitamente as ferramentas permitidas e proibidas antes da auditoria.

**Ferramentas permitidas:**
- leitura local;
- `rg`;
- `find`;
- `sed -n`;
- `cat`;
- `wc -l`;
- `git status --short`;
- leitura de KB;
- leitura de arquivos de workflow, task, agent e command quando necessario.

**Ferramentas proibidas:**
- edicao de arquivos;
- criacao de arquivos;
- delecao de arquivos;
- commit;
- push;
- install;
- hooks;
- scripts novos;
- commands novos;
- workflows novos;
- agents novos;
- alteracao de engine;
- MCP/Notion aberto por default;
- Notion write durante a execucao normal da task.

**Saída esperada:** declaracao read-only incluida no relatorio.

### Passo 3: Auditar as superficies obrigatorias

Classificar cada superficie da matriz v1:

```text
terminal
context
mcp_tool_call
model_routing
cache_snapshot
telemetry
documentation
hooks
scripts
commands
workflows
agents
kbs
```

Para cada superficie, registrar:
- cobertura atual;
- lacuna;
- risco;
- decisao diagnostica operacional (`manter`, `ajustar` ou `investigar`);
- decisao arquitetural (`implementar agora`, `adiar` ou `nao fazer`);
- evidencia por path/linha quando possivel;
- I/O/C/R.

Use os dois vocabularios sem mistura:
- **Diagnostico operacional** responde o que fazer com o estado observado agora:
  `manter` quando a cobertura atual basta, `ajustar` quando existe correcao
  pequena e evidente, `investigar` quando falta prova local suficiente.
- **Decisao arquitetural** responde se uma nova construcao deve avançar:
  `implementar agora`, `adiar` ou `nao fazer`, conforme a decision matrix.

Cuidados de leitura obrigatorios:
- `hooks`: existem hooks Codex para Synapse e Git authority; a lacuna da
  Token Economy e a ausencia de hook RTK automatico no Codex, nao ausencia de
  hooks em geral.
- `documentation`: a KB `token-economy` ja existe; lacunas restantes sao
  maturacao, atualizacao e operacionalizacao via task/workflow/command, nao
  ausencia de dominio.

**Saída esperada:** `matriz-superficies` completa.

### Passo 4: Auditar economia de implementacao

Classificar o alvo antes de aplicar qualquer heuristica:

- `factory`: maquinaria, KBs, tasks, workflows, commands, prompts e documentacao
  institucional da Elpis. Este e o plano validado pela evidencia atual.
- `product`: codigo e sistemas produzidos pelos departamentos. Registrar que
  exige benchmark proprio e encaminhar qualidade de codigo aos agentes
  departamentais ou Wesker.
- `projection`: entregaveis externos governados por Zeno. Registrar que exige
  benchmark proprio e encaminhar destilacao e saida externa para Zeno.

Economia de implementacao e uma dimensao transversal. Nao adicionar superficie
a lista obrigatoria de 13. Quando aplicavel, verificar:

- aliases e traducoes evitaveis; um alias legitimo declara termo canonico,
  justificativa, consumidores, owner e estrategia de depreciacao ou permanencia;
- reuse antes de nova abstracao, dependencia ou superficie;
- dependencia ou abstracao sem retorno operacional comprovado;
- duplicacao acidental versus paridade derivada necessaria;
- configuracao declarativa com consumidor ou contrato real;
- substituicao concreta e equivalencia funcional de cada reducao;
- saldo de linhas, arquivos, dependencias, hooks, superficies, contexto,
  manutencao, risco, reversibilidade e carga cognitiva;
- preservacao de comportamento, seguranca, quality gates, output contracts,
  evidencia, rastreabilidade, paridade, ownership e handoff;
- ausencia de aplicacao automatica.

Registrar cada finding dentro de `achados`, `riscos`, `Decisoes I/O/C/R` e
`Recomendacoes`, sem criar campo top-level obrigatorio:

```yaml
finding_economia_implementacao:
  economy_scope: factory | product | projection
  path_linha:
  estrutura_atual:
  substituicao_concreta:
  equivalencia_funcional:
  impacto_esperado:
  saldo_liquido:
  veredito: manter | reduzir | substituir | adiar | rejeitar
```

O auditor e consultivo. Se nao houver reducao segura, registrar `manter` e
declarar que o ativo ja esta enxuto; nao forcar finding.

**Saída esperada:** findings de economia integrados ao relatorio existente.

### Passo 5: Separar fatos provados e inferencias

Separar achados em dois blocos:

- **Fatos provados:** evidenciados por path/linha, comando read-only ou fonte local.
- **Inferencias:** conclusoes derivadas que ainda precisam de validacao, owner ou gate.

Nunca promover inferencia a fato. Quando a evidencia nao existir, registrar pendencia.

**Saída esperada:** blocos de fatos e inferencias no relatorio.

### Passo 6: Produzir o output contract

Emitir o relatorio com esta estrutura minima:

```text
Resumo executivo
Matriz das superficies
Evidencias por path/linha
Fatos provados
Inferencias
Riscos
Decisoes I/O/C/R
Desvios
Recomendacoes
Quality gate
Pendencias
```

**Saída esperada:** `relatorio-auditoria` completo, conciso e verificavel.

### Passo 7: Fechar o quality gate

Passa se, e somente se:

- nenhuma escrita foi realizada;
- todas as superficies obrigatorias foram classificadas;
- cada achado relevante tem evidencia por path/linha quando possivel;
- fato provado e inferencia estao separados;
- I/O/C/R foi aplicado as decisoes;
- o relatorio separa decisao diagnostica operacional de decisao arquitetural;
- output segue contrato minimo;
- qualquer MCP/Notion foi evitado ou justificado como excecao;
- `.aiox-core/` permaneceu intocada.
- cada finding de reducao aponta substituicao concreta e equivalencia funcional;
- reducoes preservam contratos, evidencia e paridade de runtimes;
- superficies derivadas nao foram tratadas como duplicacao sem prova;
- configuracao declarativa nao foi removida sem prova de ausencia de consumidor;
- nenhuma recomendacao foi aplicada automaticamente;
- ausencia de finding seguro foi aceita como resultado valido.

**Saída esperada:** `sucesso=true` se todos os criterios passarem; caso contrario,
`sucesso=false` com pendencias bloqueantes.

---

## Anti-padrões

- Transformar auditoria em workflow nesta task.
- Criar command publico.
- Criar script.
- Criar hook.
- Chamar MCP por conveniencia.
- Duplicar a KB `token-economy`.
- Tratar RTK como solucao universal.
- Alterar arquivos durante auditoria.
- Aprovar sem evidencia.
- Usar Notion como fonte de conteudo quando a KB local resolve.
- Aplicar regra `factory` a `product` ou `projection` sem benchmark proprio.
- Remover superficie derivada como duplicacao sem provar equivalencia de runtime.
- Tratar defaults, modos, resume/checkpoints ou metadata como codigo morto por aparencia.
- Recomendar reducao sem substituicao concreta e saldo liquido positivo.
- Aplicar recomendacao automaticamente ou forcar finding em ativo ja enxuto.

---

## Error Handling

**Estratégia:** `abort`

**Erros comuns:**

| Erro | Causa | Resolução |
|------|-------|-----------|
| KB token-economy ausente | Fonte primaria local nao encontrada | Abort; nao substituir por Notion nem inventar conteudo |
| Superficie obrigatoria ausente | Matriz local incompleta ou nao carregada | Abort; registrar qual superficie faltou |
| Evidencia nao encontrada | Path/linha nao localizado | Registrar pendencia; nao transformar inferencia em fato |
| Pedido de escrita durante auditoria | Escopo violaria read-only | Recusar a acao e manter auditoria somente leitura |
| MCP/Notion solicitado por conveniencia | Fonte local ja resolve | Recusar chamada externa; usar KB/local |
| Plano `product` sem benchmark | Evidencia atual cobre apenas `factory` | Registrar nao verificado e encaminhar qualidade de codigo aos agentes departamentais/Wesker |
| Plano `projection` sem benchmark | Evidencia atual nao cobre entregavel externo | Registrar nao verificado e encaminhar destilacao/saida para Zeno |

---

## Metadata

```yaml
task: connections-auditar-economia-tokens
version: v1

agents:
  - elpisArk
  # Owner futuro: elpisSpencer.

requires_tasks: []
requires_kb:
  - token-economy

tags:
  - token-economy
  - auditoria
  - read-only
  - connections

created_at: 2026-07-08
updated_at: 2026-07-18
```
