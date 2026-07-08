# MCP Tool-call Economy

> **Propósito**: Governar chamadas MCP/tool sem confundir essa superfície com RTK.
> **Confiança**: 0.85
> **Validado em**: 2026-07-08

---

## Problema

MCP/tool calls podem consumir contexto, tempo e atenção mesmo quando a resposta é pequena. Elas também podem trazer ruído quando usadas como busca aberta. A Elpis já tem uma regra parcial: usar Notion por ID dirigido quando a fonte externa é necessária.

---

## Por que RTK não resolve diretamente

RTK atua sobre comandos de terminal/Bash e wrappers CLI. MCP/tool calls são executadas pela runtime de ferramentas da sessão, não pelo shell. Sem um gateway ou contrato específico, não há evidência de que RTK compacte respostas MCP.

| Fato | Evidência |
|------|-----------|
| Codex não herda automaticamente bridge MCP do Claude | `ARCHITECTURE.md:303-315` |
| Tasks acessam MCP como tool prefixada `mcp__*` | `ARCHITECTURE.md:313` |
| Workflows Connections usam Notion por ID dirigido | `workflows/connections/criar-kb.yaml:105` |

---

## Diretrizes atuais

1. Preferir KB/local/CLI quando suficiente.
2. Usar MCP somente quando a fonte externa for obrigatória.
3. Usar ID dirigido; evitar busca aberta.
4. Pedir apenas os campos necessários.
5. Resumir semanticamente; não copiar verbatim.
6. Registrar evidência por path/linha ou ID de fonte quando houver.
7. Se a fonte exigida estiver indisponível, bloquear explicitamente.

---

## Candidatos futuros

| Candidato | Função | Status |
|-----------|--------|--------|
| Gateway | Centralizar chamadas e limites | futuro |
| Macro-tools | Reduzir múltiplas calls em uma operação | futuro |
| Resource-first | Preferir recursos estáveis a chamadas exploratórias | futuro |
| Cache/snapshot | Reusar estado verificado em atualizações | futuro |
| Output contracts | Limitar formato de resposta de tools | implementar por política |

---

## Não implementar ainda

- Gateway MCP.
- Hook de interceptação.
- Cache automático.
- Script auditor.
- Command público de auditoria.
- Escrita no Notion fora de rodada deliberada.

---

## Errado vs correto

**Errado:**

```text
Buscar no workspace inteiro para descobrir uma página que deveria estar mapeada.
```

**Correto:**

```text
Consultar `kb/backlog-notion/` e usar fetch dirigido por ID quando a fonte for obrigatória.
```

## Relacionados

- [CLI-first](../patterns/cli-first.md)
- [Output contracts](../patterns/output-contracts.md)
- [Decision matrix](../patterns/decision-matrix.md)
