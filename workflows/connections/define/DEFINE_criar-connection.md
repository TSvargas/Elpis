# DEFINE: Criar Connection

> Define o workflow publico `criar-connection`, que produz uma decisao tecnica
> governada para uma Connection. A v1 avalia estrategia; nao instala, configura
> nem cria a integracao.

---

## Metadata

| Campo | Valor |
|-------|-------|
| **Processo** | `criar-connection` |
| **Data** | 2026-07-12 |
| **Autor** | @elpisArk |
| **Status** | `Pronto para Execução` |
| **Clarity Score** | 15/15 |
| **Departamento** | `connections` |
| **Workflow associado** | `workflows/connections/criar-connection.yaml` |

---

## Problem Statement

Nobel precisa de um ponto de entrada publico para decidir como uma Connection
deve ser implementada antes de construir qualquer integracao. Sem esse gate, a
Elpis pode pular direto para MCP, instalar CLI ou alterar configuracao sem
comparar custo, seguranca, runtime e retorno. O impacto e aumento de tool calls,
risco de credenciais, manutencao oculta e handoff tecnico ambíguo.

`criar-connection` v1 resolve apenas a decisao: CLI direta, wrapper fino, MCP ou
bloqueio. A implementacao fica para ativos futuros (`add-cli` ou `add-mcp`).

---

## Target Users

| Usuário | Papel | Pain Point |
|---------|-------|------------|
| Nobel | Operador unico da Orison | Precisa decidir integracoes sem inflar runtime nem expor secrets |
| elpisArk | Owner transitorio | Precisa conduzir o gate de estrategia antes de delegar implementacao |
| elpisSpencer | Owner futuro | Herdara a governanca de Connections e Token Economy |
| Agente implementador futuro | Executor de `add-cli` ou `add-mcp` | Precisa receber decisao, evidencias e pre-requisitos claros |

---

## Goals

| Prioridade | Objetivo |
|------------|----------|
| **MUST** | Criar ponto de entrada publico `connections:criar-connection` apontando para o workflow |
| **MUST** | Chamar a task interna `tasks/connections/avaliar-connection.md` sem duplicar sua logica |
| **MUST** | Aplicar CLI-first e tratar MCP como fallback justificado |
| **MUST** | Emitir exatamente uma decisao: `cli`, `wrapper`, `mcp` ou `blocked` |
| **MUST** | Produzir output contract, evidencias, I/O/C/R e handoff explicito |
| **MUST** | Parar antes de instalar, configurar, autenticar ou criar integracao |
| **SHOULD** | Aplicar defaults seguros para ambiente, criticidade, escrita, runtime e custo |
| **COULD** | Registrar pendencias de catalogacao Notion sem bloquear o ativo local correto |

---

## Success Criteria

- [ ] 100% das execucoes carregam `workflows/connections/criar-connection.yaml`.
- [ ] 100% das execucoes chamam `tasks/connections/avaliar-connection.md`.
- [ ] 100% das decisoes aprovadas avaliam CLI antes de MCP.
- [ ] 100% dos outputs aprovados contem exatamente uma decisao primaria.
- [ ] 0 instalacoes, configuracoes, autenticacoes ou secrets criados pela v1.
- [ ] 100% dos handoffs apontam para ativo futuro sem afirmar implementacao.

---

## Acceptance Tests

| ID | Cenário | Dado que | Quando | Então |
|----|---------|----------|--------|-------|
| AT-001 | Caminho feliz CLI | Inputs minimos completos e CLI viavel | O workflow executa | A task emite `decision.selected=cli` e handoff para futuro `add-cli` |
| AT-002 | Wrapper necessario | CLI existe mas output/auth/interface sao ruidosos | O workflow executa | A task emite `wrapper` com justificativa e handoff para `add-cli` com wrapper fino |
| AT-003 | MCP justificado | CLI nao existe ou nao cobre operacao essencial | O workflow executa | A task emite `mcp` com `why_cli_insufficient` preenchido e handoff para futuro `add-mcp` |
| AT-004 | Bloqueio seguro | Credenciais, autoridade ou evidencia sao insuficientes | O workflow executa | A task emite `blocked` e lista o insumo necessario |
| AT-005 | Tentativa de implementacao | Algum step tenta instalar CLI, adicionar MCP ou escrever secret | O gate avalia | Workflow interrompe e reporta violacao de escopo |

---

## Out of Scope

- Nao cria `add-cli`.
- Nao cria `add-mcp`.
- Nao instala CLI.
- Nao adiciona MCP.
- Nao autentica, solicita ou grava secret.
- Nao altera `.aiox-core/`, hooks, scripts, agents ou configs globais.
- Nao altera `kb/token-economy/`.
- Nao implementa a Connection.

---

## Constraints

| Tipo | Restrição | Impacto no Processo |
|------|-----------|---------------------|
| Arquitetural | Command aponta ao workflow, nao a task | Interface publica fica governada e task permanece interna |
| Fonte | `kb/token-economy/` e a fonte tecnica primaria | CLI-first, MCP fallback e output contract vem da KB local |
| Seguranca | Nenhum secret em claro e nenhuma autenticacao | Se credencial for necessaria para decidir, usar `blocked` ou referencia segura |
| Runtime | Codex nao deve assumir bridge MCP do Claude | MCP so e recomendado por evidencia e disponibilidade real |
| Escopo | v1 para antes da implementacao | Handoff e explicito para ativos futuros |
| Evidencia | Fatos e inferencias separados | Decisao nao promove suposicao a fato |

---

## Technical Context

| Aspecto | Valor | Notas |
|---------|-------|-------|
| **Localização dos artefatos** | `workflows/connections/criar-connection.yaml`, `workflows/connections/define/DEFINE_criar-connection.md`, `.claude/commands/connections/criar-connection.md` | Workflow e command ponto de entrada |
| **Task chamada** | `tasks/connections/avaliar-connection.md` | Task interna, read-only, decisoria |
| **KB Domains relevantes** | `kb/token-economy/` | Fonte primaria para CLI-first, MCP fallback, output contracts e I/O/C/R |
| **Impacto em sistemas externos** | Nenhum na execucao normal | Catalogacao Notion e best-effort de inventario, nao autoria |
| **Owner transitorio** | `elpisArk` | Conduz v1 |
| **Owner futuro** | `elpisSpencer` | Nao criado nesta rodada |

---

## Integrações e Dependências

### Sistemas e APIs

| Sistema | Tipo | Operação | SLA / Disponibilidade |
|---------|------|----------|----------------------|
| Notion | Espelho/inventario | Catalogacao best-effort do ativo criado | Falha externa nao reverte arquivos locais corretos |
| Sistema alvo da Connection | Variavel | Apenas pesquisa/avaliacao | Nenhuma instalacao ou autenticacao na v1 |

### Dependências de Processos

| Processo dependente | Tipo | O que fornece | Impacto se indisponível |
|--------------------|------|---------------|------------------------|
| `avaliar-connection` | Task interna | Decisao tecnica, evidencias, gates e handoff | Workflow nao executa |
| `token-economy` | KB | Politica CLI-first, MCP fallback, output contract | Workflow nao executa |
| `convert-claude-commands.cjs` | Script de paridade | Mirror/prompt Codex derivados | Commit de construcao nao passa gate |

### Dados de Entrada Esperados

| Campo | Fonte | Formato | Obrigatório? |
|-------|-------|---------|--------------|
| necessidade | User Input | string | Sim |
| sistema_alvo | User Input | string | Sim |
| operacoes_desejadas | User Input | array | Sim |
| ambientes | User Input / default | array; default `[local]` | Nao |
| restricoes_credenciais | User Input | object | Sim |
| criticidade | User Input / default | `baixa`, `media`, `alta`; default `media` | Nao |
| escopo_escrita | User Input / default | `read-only`, `write limitado`, `administracao`; default `read-only` | Nao |
| restricoes_runtime | User Input / default | array; default `[codex, claude-code]` | Nao |
| custo_esperado | User Input / default | string; default `unknown` | Nao |
| cli_conhecida | User Input | string | Nao |
| sdk_conhecido | User Input | string | Nao |
| mcp_conhecido | User Input | string | Nao |
| documentacao_referencia | User Input | array | Nao |
| baseline_anterior | User Input | string | Nao |
| conexao_substituida | User Input | string | Nao |

---

## Assumptions

| ID | Premissa | Se errada, impacto | Validada? |
|----|----------|-------------------|-----------|
| A-001 | A primeira versao deve decidir estrategia antes de implementar | Sem gate, integrações nascem por conveniencia | [x] |
| A-002 | CLI/local deve ser avaliado antes de MCP | A Connection pode inflar tool calls e manutencao | [x] |
| A-003 | `elpisArk` pode conduzir transitoriamente ate `elpisSpencer` existir | Owner futuro ainda nao existe | [x] |
| A-004 | Handoff para `add-cli`/`add-mcp` e suficiente nesta rodada | Implementacao fica para rodada futura | [x] |

---

## Clarity Score Breakdown

| Elemento | Pontuação (0–3) | Justificativa |
|----------|----------------|---------------|
| **Problem Statement** | 3 | Problema, risco e limite v1 estao explicitos |
| **Target Users** | 3 | Nobel, owner transitorio, owner futuro e executor futuro identificados |
| **Goals** | 3 | MUST/SHOULD/COULD cobrem cadeia, CLI-first, decisao e handoff |
| **Success Criteria** | 3 | Criterios verificaveis e mensuraveis |
| **Scope** | 3 | Out of Scope e Constraints impedem implementacao indevida |
| **Total** | **15/15** | |

**Decisão:**
- [x] **>= 12/15 — Pronto para execução.** Status no Metadata = "Pronto para Execução".
- [ ] **< 12/15 — Bloqueado.**

---

## Open Questions

Nenhuma — pronto para execucao.

---

## Revision History

| Versão | Data | Autor | Alterações |
|--------|------|-------|------------|
| 1.0 | 2026-07-12 | @elpisArk | Versao inicial do DEFINE para workflow publico criar-connection |

---

## Next Step

**Pronto para:** executar `workflows/connections/criar-connection.yaml`
