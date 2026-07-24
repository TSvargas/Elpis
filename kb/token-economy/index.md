# Token Economy

> **Propósito**: Memória canônica da Elpis para governar consumo de terminal, contexto, tool calls, outputs, cache/snapshots e telemetry.
> **Validado em**: 2026-07-24

---

## Decisão-mãe

Token Economy Layer pertence a `connections`. O owner transitório é `elpisArk`; o owner designado é `elpisSpencer` — pilar *conectar* da camada de orquestração (5 pilares ratificados). A transferência é explícita quando o Spencer nascer; hoje a layer opera sob guarda transitória do Ark.

Esta KB não implementa hooks, scripts, commands, workflows, agents ou mudanças de engine. Ela define a política v2 que guia futuras construções controladas.

**Proveniência v2:** modo `technical_fallback`. A v1 destilou discovery RTK, arquitetura Token Economy e evidências do repo. A v2 **revoga a guarda que vetava o nascimento do `elpisSpencer`**: a condição "antes da camada de orquestradores existir" era circular para o primeiro nascimento. A arquitetura dos 5 pilares foi ratificada, o Spencer é o primeiro nascimento designado, e o bloqueio real passou a ser **técnico** — o `criar-agente` ainda não suporta orquestrador de 2ª camada (correção da rodada 3.1b). Notion é espelho/documentação, não fonte técnica primária desta KB.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo | O que cobre |
|---------|-------------|
| [concepts/surfaces.md](concepts/surfaces.md) | Matriz das 13 superfícies de custo e consumo |
| [concepts/rtk.md](concepts/rtk.md) | Escopo real do RTK e anti-padrões |
| [concepts/mcp-tool-call-economy.md](concepts/mcp-tool-call-economy.md) | Economia de MCP/tool calls e limites atuais |
| [concepts/context-budget.md](concepts/context-budget.md) | Relação entre Elpis e Synapse/context budget |

### Padrões (< 200 linhas cada)

| Arquivo | O que cobre |
|---------|-------------|
| [patterns/cli-first.md](patterns/cli-first.md) | Quando preferir CLI/local e quando usar MCP |
| [patterns/output-contracts.md](patterns/output-contracts.md) | Como reduzir output sem perder prova |
| [patterns/decision-matrix.md](patterns/decision-matrix.md) | Critérios para implementar agora, adiar ou não fazer |

### Referência rápida

| Arquivo | O que cobre |
|---------|-------------|
| [quick-reference.md](quick-reference.md) | Decisões operacionais e próximos ativos |

---

## Quando usar

- Ao decidir se uma otimização pertence a RTK, Synapse, MCP, docs ou artefato Connections.
- Ao executar a task interna `auditar-economia-tokens` via workflow público
  `auditar-token-economy`.
- Ao avaliar se uma proposta deve virar hook, script, command ou apenas regra documental.
- Ao revisar uma resposta grande demais e exigir output com evidência mínima.

## Quando não usar

- Para alterar `.aiox-core/`, hooks ou configs globais.
- Para prometer que RTK reduz respostas MCP/tool calls.
- Para criar `elpisSpencer` imediatamente: ele está **agendado** (nascimento designado), mas só é criável **após** a correção do `criar-agente` (rodada 3.1b) — não antes.
- Para duplicar documentação longa de `ARCHITECTURE.md`, Synapse ou RTK.

---

## Conceitos-chave do domínio

| Conceito | Descrição em uma linha |
|----------|------------------------|
| **Superfície** | Um ponto onde a Elpis consome contexto, tokens, tool calls, tempo ou atenção. |
| **Cobertura** | O que já existe de fato, provado por arquivo/linha ou discovery. |
| **Lacuna** | O que ainda não tem política, automação ou evidência suficiente. |
| **Decisão** | `implementar agora`, `adiar` ou `não fazer`, sempre auditável por I/O/C/R. |

---

## Ordem de carregamento

| Nível | Arquivos | Quando usar |
|-------|----------|-------------|
| **Básico** | `quick-reference.md` | Decisão rápida ou triagem |
| **Intermediário** | `concepts/surfaces.md` | Classificar uma superfície |
| **Avançado** | `patterns/decision-matrix.md` + padrão específico | Planejar próximo ativo |

---

## Uso por agente

| Agente | Arquivos primários | Quando carrega este domínio |
|--------|-------------------|-----------------------------|
| `elpisArk` | `quick-reference.md`, `concepts/surfaces.md` | Rodadas de arquitetura, auditoria ou criação de ativos Connections |
| `elpisSpencer` | Todos | Owner **designado** (pilar *conectar*); assume a layer quando nascer (após 3.1b) |

---

## Quality gate da layer

Passa se, e somente se, a mudança proposta:

- classifica a superfície afetada;
- declara owner transitório e futuro;
- separa fato provado de inferência;
- aponta evidência por path/linha quando existir;
- não toca engine, hooks ou scripts sem rodada explícita;
- registra decisão por I/O/C/R.

## Dependências externas

- `ARCHITECTURE.md` — fronteiras de engine, MCP, hooks e RTK.
- `AGENTS.md` — comportamento Codex e RTK best-effort.
- `.codex/skills/synapse/` — referência espelhada do orçamento de contexto Synapse.
