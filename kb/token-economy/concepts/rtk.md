# RTK

> **Propósito**: Definir o escopo real do Rust Token Killer dentro da Elpis.
> **Confiança**: 0.90
> **Validado em**: 2026-07-08

---

## Visão geral

RTK é uma camada global de ambiente do operador. Ele compacta saída de comandos de terminal antes de ela entrar no contexto do agente. Na Elpis, RTK ajuda a economia de output de shell; não governa MCP, contexto semântico, cache ou escolha de modelo.

---

## O que cobre

| Cobertura | Evidência |
|-----------|-----------|
| Binário global `/home/nobelhenrique/.local/bin/rtk` | discovery read-only, versão `0.43.0` |
| Compressão de comandos shell/CLI | `ARCHITECTURE.md:554-560` |
| Claude Code automático via hook global | `.claude/CLAUDE.md:141-148` |
| Codex best-effort por prefixo manual | `AGENTS.md:149-155` |
| Uso de debug sem compressão | `rtk proxy <cmd>`, citado em `AGENTS.md:153` |

---

## O que não cobre

| Fora de escopo | Motivo |
|----------------|--------|
| MCP/tool calls | Não há evidência de rewrite ou compressão de resposta MCP |
| Context budget | Synapse governa contexto em outra camada |
| Cache/snapshots | RTK não preserva estado semântico de ativos |
| Tool surface governance | RTK não decide quando usar MCP, CLI, hook ou script |
| Model routing | Não escolhe modelo por tarefa |

---

## Uso correto

- Prefixar comandos de shell no Codex quando o output pode crescer.
- Usar `rtk proxy <cmd>` quando a saída bruta for necessária para debug.
- Tratar economia reportada pelo RTK como métrica de terminal, não como métrica total da Elpis.
- Manter RTK fora do repo: instalação e config são ambiente do operador.

---

## Anti-padrões

**Errado:**

```text
Assumir que RTK reduz respostas de Notion/MCP ou tool calls da sessão.
```

**Correto:**

```text
Usar RTK para terminal e governar MCP por política: chamada dirigida, output contract e evidência mínima.
```

**Errado:**

```text
Criar hook Codex RTK sem rodada dedicada.
```

**Correto:**

```text
Manter Codex best-effort até existir rollback, teste e decisão explícita.
```

---

## Relacionados

- [Superfícies](surfaces.md)
- [CLI-first](../patterns/cli-first.md)
- [Output contracts](../patterns/output-contracts.md)
