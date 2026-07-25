---
# ─── TASK DEFINITION ─────────────────────────────────────────────────────────

```yaml
task: catalogarAtivo()
# assinatura invocável — id no Metadata: connections-catalogar-ativo (kebab);
# arquivo em tasks/connections/catalogar-ativo.md

responsavel: sessão-topo
# EXECUTOR-AGNÓSTICA: a task define o QUÊ (upsert no Notion), não o QUEM.
# v1 = sessão de topo do Claude Code (tem MCP write). elpisAlfred herda em v2.
# NÃO rotear pelo elpisArk — ele é Read/Grep/Glob (decisor, sem write).
# Campo informacional — não restringe acesso.

departamento: connections

atomic_layer: Infrastructure
# Infrastructure → sincroniza o repo (fonte de verdade) com o espelho externo (Notion).
# Não produz artefato de negócio; mantém o inventário coerente.

elicit: false
# Executa autonomamente com os inputs declarados. Sem interação.

# ─── INPUTS ───────────────────────────────────────────────────────────────────

inputs:
  - campo: tipo-ativo
    tipo: string
    origem: Sistema
    obrigatorio: true
    descricao: Tipo do ativo a catalogar — resolve a database-alvo
    validacao: "∈ [agente, kb, task, workflow, command]"

  - campo: path
    tipo: string
    origem: Sistema
    obrigatorio: true
    descricao: Path do ativo no repo — CHAVE DE UPSERT (única e estável)
    validacao: "não vazio; path relativo da raiz (ex: .claude/agents/elpisArk.md)"

  - campo: colunas
    tipo: object
    origem: Sistema
    obrigatorio: true
    descricao: "Mapa {nome-de-coluna: valor} conforme a DB do tipo-ativo (ver databases-inventario.md). Colunas ausentes são derivadas por convenção v1 (Passo 2)."
    validacao: "Nome (title) obrigatório; demais opcionais (derivadas se ausentes)"

# ─── OUTPUTS ──────────────────────────────────────────────────────────────────

outputs:
  - campo: resultado-catalogacao
    tipo: object
    destino: Console
    persistido: false
    descricao: "{operacao: insert|update, page_id, data_source_id, path}"

  - campo: pendencia
    tipo: object
    destino: Console
    persistido: false
    descricao: "CONDICIONAL — só se o Notion falhou. {path, tipo-ativo, erro, timestamp}. Best-effort: registra e escala, não faz rollback do ativo local."

  - campo: sucesso
    tipo: boolean
    destino: Return value
    persistido: false
    descricao: "true = linha espelhada (insert|update). false = Notion indisponível (pendência registrada, ativo local INTACTO)."
```

---

## Pre-Conditions

O que deve ser verdade **antes** de executar.

```yaml
pre-conditions:
  - [ ] O mapa databases-inventario existe e é legível
    blocker: true
    validacao: "kb/backlog-notion/patterns/databases-inventario.md existe"
    error_message: "Pre-condição falhou: mapa de data source IDs ausente — não há como resolver a DB-alvo"

  - [ ] tipo-ativo e path fornecidos e válidos
    blocker: true
    validacao: "tipo-ativo ∈ conjunto válido; path não vazio"
    error_message: "Pre-condição falhou: tipo-ativo inválido ou path vazio"

  - [ ] O ativo já foi materializado no repo
    blocker: true
    validacao: "o arquivo em {path} existe (catalogação espelha o repo, não o antecede)"
    error_message: "Pre-condição falhou: nada a catalogar — o ativo não existe no repo"

  - [ ] MCP Notion (claude_ai_Notion) alcançável
    blocker: false
    validacao: "query/create/update respondem"
    error_message: "Aviso: Notion indisponível — seguir best-effort (registrar pendência + escalar, sem rollback)"
```

---

## Post-Conditions

O que deve ser verdade **depois** de executar com sucesso.

```yaml
post-conditions:
  - [ ] Existe exatamente UMA linha na DB-alvo com Path == path
    blocker: false
    validacao: "query por Path retorna 1 linha (idempotência — nunca duplica)"
    error_message: "Post-condição falhou: 0 linhas (insert não persistiu) ou 2+ (duplicata)"

  - [ ] As colunas refletem o estado do ativo (com convenções v1 aplicadas)
    blocker: false
    validacao: "Nome, Path, Status e colunas específicas do tipo conferem"
    error_message: "Post-condição falhou: colunas divergentes do ativo"

  - [ ] Se o Notion falhou, a pendência foi registrada e escalada
    blocker: true
    validacao: "sucesso==false ⟹ output pendencia preenchido e escalado a Nobel"
    error_message: "Post-condição falhou: falha silenciosa — best-effort exige registro de pendência"
```

---

## Critérios de Aceite

```yaml
acceptance-criteria:
  - [ ] data_source_id resolvido do tipo-ativo pelo mapa
    blocker: true
    validacao: "tipo-ativo → data_source_id conforme databases-inventario.md"
    error_message: "Critério não atendido: DB-alvo não resolvida"

  - [ ] Upsert-por-Path executado (update se existe, insert se não) — sem duplicar
    blocker: true
    validacao: "query por Path decidiu o verbo; contagem final de linhas para o Path == 1"
    error_message: "Critério não atendido: duplicou ou não gravou"

  - [ ] Convenções v1 aplicadas às colunas ausentes — SÓ no INSERT
    blocker: true
    validacao: "INSERT: Status=Ativo default; Camada DO CAMPO recebido (fallback derivado + pendência só se ausente); Departamento-KB EM BRANCO + pendência (nunca connections falso); Eixo em branco se depto≠connections"
    error_message: "Critério não atendido: convenção v1 não aplicada no insert"

  - [ ] UPDATE não re-deriva — colunas curadas preservadas
    blocker: true
    validacao: "UPDATE: properties = só as colunas recebidas (payload parcial); Status/Camada/Departamento/Eixo não passados PERMANECEM (merge do update_properties)"
    error_message: "Critério não atendido: update sobrescreveu coluna curada (Departamento/Status/Camada/Eixo)"

  - [ ] Best-effort respeitado em falha de Notion
    blocker: true
    validacao: "falha ⟹ pendência + escala, ativo local NÃO revertido"
    error_message: "Critério não atendido: rollback indevido ou falha silenciosa"

  - [ ] Anomalia de convenção Camada escalada (não bloqueia)
    blocker: false
    validacao: "connections↔elpis* incoerente → registrar anomalia, seguir"
    error_message: "Aviso: anomalia de Camada não sinalizada"
```

---

## Passos de Implementação

### Passo 1: Resolver a database-alvo

Ler `kb/backlog-notion/patterns/databases-inventario.md`. Mapear `tipo-ativo` → `data_source_id`:

```
agente   → aa0a6c32-255b-465d-983c-2b7cc9f8c869
kb       → e944d338-c3c1-4e66-bf93-623979f4cb4d
task     → 7546bd70-efea-4052-a009-20cd269e9fb7
workflow → 115867a0-ca3f-4a68-8f55-f520ea261455
command  → e9b610b6-7b28-45c7-adfb-7d35748a59c6
```

No primeiro upsert de cada DB na sessão, confirmar os nomes exatos de propriedade e
opções de select com `mcp__claude_ai_Notion__notion-fetch` em `collection://{id}`
(o schema é a fonte de verdade dos nomes). Agentes já confirmado.

**Saída esperada:** `data_source_id` + schema da DB em contexto.

### Passo 2: Query por Path (decidir o verbo) — PRIMEIRO

```sql
SELECT url FROM "collection://{data_source_id}" WHERE Path = ?
-- params: [path]
```

`mcp__claude_ai_Notion__notion-query-data-sources` (modo sql). Vazio → **INSERT**;
1 linha → **UPDATE** (usar o `url`/page id retornado); 2+ linhas → anomalia de duplicata
pré-existente: atualizar a primeira, sinalizar as demais para deleção manual.

> **Por que o verbo vem ANTES de derivar:** a derivação de convenção (Status=Ativo, Camada,
> Departamento-KB=branco, Eixo) só vale na CRIAÇÃO. No UPDATE, re-derivar sobrescreveria
> colunas curadas à mão — Departamento preenchido pela v1.1, Status manual (ex: Depreciado),
> Camada corrigida pós-anomalia. Decidir o verbo primeiro é o que separa "preencher o novo"
> de "não tocar o curado". (Gap fechado na Fase 3b — antes a derivação rodava para ambos.)

**Saída esperada:** decisão INSERT|UPDATE + page id (se UPDATE).

### Passo 3: Montar o `properties` — RAMIFICA POR VERBO

**INSERT** → deriva as colunas ausentes por convenção v1 (payload COMPLETO):

- **Status** → default `"Ativo"` (todas as DBs). "Pendente"/"Planejado" NÃO implementado nesta v1 (KB e todo ativo nascem Ativo).
- **Camada** (só `tipo-ativo==agente`): **o CAMPO governa**. Se `colunas.Camada` veio no payload (`Orquestração`|`Execução`), **usar o valor recebido — não derivar**. O agente declara `camada:` no frontmatter e o workflow a repassa; a fonte da verdade é o ativo, não uma inferência.
  - *Fallback legado:* se `Camada` **não** veio (agente criado antes do campo existir no molde), derivar como na v1 — `departamento=="connections"` → `"Orquestração"`; senão → `"Execução"` — **e registrar pendência** (o ativo precisa ganhar `camada:` no frontmatter). Esta derivação classifica **errado** um orquestrador fora de `connections` ou um agente de Execução dentro dela: é rede de segurança para o legado, não regra.
  - *Cross-check de convenção (mantido):* se (`departamento==connections` E o Nome NÃO começa com `"elpis"`) OU (Nome começa com `"elpis"` E `departamento!=connections`) → **anomalia**: registrar e escalar a Nobel, mas **seguir** (best-effort, não bloqueia). Vale nos dois caminhos (campo e fallback) — é guarda-corpo de nomenclatura, independente da origem da Camada.
- **Departamento** de `tipo-ativo==kb` → deixar **em branco** + registrar pendência (best-effort). NÃO defaultar `"connections"`: escreveria um dado sabidamente falso numa fonte-da-verdade (ex: `metodologia-orison` pertence a `tatico` via `primary_agent`). Branco é honesto sobre a ignorância; o campo fica vazio e a pendência sinaliza a lacuna.
  - *Débito v1.1 (mora aqui, ao lado da lógica que o resolve):* derivar o Departamento de KB a partir de `agentes_consumidores` (que `criar-kb` elicita) ou do `primary_agent` do `_index.yaml`, substituindo o branco. Enquanto não implementado, branco+pendência é o placeholder honesto.
- **Eixo** (só `tipo-ativo==workflow`): deixar **em branco** se `departamento!=connections` (Eixo Criação/Atualização/Roteamento só se aplica aos meta-workflows connections).
- Demais colunas (Tier, Distrito, Variante, Versão, Ativa, Nome, Path) vêm de `colunas` — não derivar; se ausentes e obrigatórias ao tipo, escalar.
- → `properties` = `colunas` recebidas **+** os derivados acima (mapa completo).

**UPDATE** → `properties` = **SOMENTE as colunas recebidas em `colunas`** (payload parcial do
workflow, tipicamente `{Versão}`). **NÃO re-derivar** Status/Camada/Departamento/Eixo — o merge
nativo do `update_properties` preserva o resto ("omitted properties are left unchanged"),
inclusive as colunas curadas à mão.

> **Recebida ≠ re-derivada.** Se `Camada` vier explícita no payload de um UPDATE, ela É gravada —
> é coluna recebida, e o campo do ativo governa. O que a regra proíbe é a task **inferir** Camada
> por conta própria no UPDATE (de `departamento`) e sobrescrever com isso um valor curado. Mesma
> distinção vale para Status/Departamento/Eixo: passar é intencional, inferir é que é proibido.

Se `colunas` (fora Nome/Path) vier vazio — ex: agente legado sem campo de versão — o conjunto
mutado é vazio → update no-op (nada muda), comportamento aceito.

**Saída esperada:** mapa `properties` — completo (INSERT) ou parcial (UPDATE).

### Passo 4: Gravar

- **INSERT:** `mcp__claude_ai_Notion__notion-create-pages`, `parent = {type: data_source_id, data_source_id}`, `properties` COMPLETO do Passo 3.
- **UPDATE:** `mcp__claude_ai_Notion__notion-update-page`, `command: update_properties`, `page_id` do Passo 2, `properties` PARCIAL do Passo 3.

**Cuidado de markdown (achado do reach-test):** campos title/text são interpretados como
Notion-markdown na escrita — `__x__` vira **negrito** e os `__` somem; `*x*` vira itálico.
Paths reais (barras, pontos, hífens, underscore isolado como `kb/_index.yaml`) são preservados;
o risco é só `__` pareado ou `*`. Se um path contiver esses, escapar antes de gravar E antes
de comparar na query, para o upsert-por-Path continuar batendo.

**Saída esperada:** `resultado-catalogacao` = {operacao, page_id, data_source_id, path}.

### Passo 5: Verificar idempotência e fechar

Re-query por Path → confirmar **exatamente 1 linha**. Compor `resultado-catalogacao`.
Se qualquer chamada Notion falhou (Passos 3–4): NÃO reverter o ativo local; preencher
`pendencia = {path, tipo-ativo, erro, timestamp}`, `sucesso=false`, e escalar a Nobel.

**Saída esperada:** `sucesso` + (`resultado-catalogacao` | `pendencia`).

---

## Error Handling

**Estratégia:** `retry` (2×, backoff 1s→3s) nas chamadas Notion; depois **best-effort** (não `abort` do ativo local).

**Erros comuns:**

| Erro | Causa | Resolução |
|------|-------|-----------|
| Notion indisponível / classifier down | Bridge ou serviço fora | Retry 2×; se persistir → pendência + escala, `sucesso=false`, ativo local intacto |
| Duplicata pré-existente (2+ linhas para o Path) | Insert anterior sem query | Atualizar a 1ª; reportar as demais (page ids) para deleção manual |
| Path mangled por markdown | `__`/`*` no path | Escapar na escrita E na query; se persistir divergência, registrar pendência |
| Select fora do domínio | Valor não ∈ opções da coluna | Escalar anomalia de dados; gravar as colunas válidas, deixar a inválida em branco |
| tipo-ativo sem data_source_id | Mapa desatualizado | Abort — pre-condição do mapa falhou |

---

## Metadata

```yaml
task: connections-catalogar-ativo
version: v1
# Base consciente. Primeira task Orison real dos workflows developer (salda a Lacuna E:
# até aqui todo step era task: inline). Git é o histórico.

agents:
  - sessão-topo
  # Executor-agnóstica. v1 = sessão de topo do Claude Code; elpisAlfred herda em v2.
  # NÃO o elpisArk (decisor read-only).

requires_tasks: []
# Sem pré-requisito de task — é chamada pelos steps de Registro dos workflows de
# criação/atualização, após a materialização do ativo.
requires_kb:
  - backlog-notion
  # Consome patterns/databases-inventario.md para resolver o data_source_id por tipo.

tags:
  - catalogacao
  - notion
  - inventario
  - integracao
  - upsert

created_at: 2026-07-02
updated_at: 2026-07-25
# 2026-07-25 (rodada 3.1b): Camada passa a vir do CAMPO do agente (frontmatter `camada:`),
# com fallback à derivação por departamento + pendência para agentes legados. Cross-check
# elpis*↔connections e merge cirúrgico do UPDATE preservados.
```
