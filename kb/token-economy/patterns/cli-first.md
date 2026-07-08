# CLI-first

> **Propósito**: Decidir quando usar leitura local/CLI antes de MCP/tool calls.
> **Confiança**: 0.82
> **Validado em**: 2026-07-08

---

## Quando usar

- A resposta está no repo.
- O objetivo é listar, buscar, contar ou validar arquivos.
- A evidência precisa ser path/linha.
- A fonte externa só espelharia algo técnico já versionado.
- O comando pode ser comprimido por RTK.

---

## Regra

Use CLI/local primeiro quando o repo é suficiente. Use MCP quando a fonte externa é a fonte de verdade necessária ou quando o dado não existe localmente.

---

## Implementação

1. Consulte `kb/_index.yaml` antes de abrir KBs.
2. Use `rg`, `find`, `sed -n`, `git status --short` e comandos read-only para evidência local.
3. Prefixe comandos com `rtk` quando a saída puder crescer.
4. Se a fonte externa for obrigatória, use MCP por ID dirigido.
5. Se MCP estiver indisponível e for obrigatório, bloqueie; não invente conteúdo.

---

## Quando usar MCP

| Condição | Exemplo |
|----------|---------|
| Fonte externa é primária | Notion define conteúdo de um ativo novo |
| Dado não existe no repo | Página ainda não destilada em KB |
| Operação depende de sistema externo | Catalogar ativo no Notion |
| Validação exige fonte live | Confirmar ID ou estado em serviço externo |

---

## Riscos de dogmatismo

| Risco | Mitigação |
|-------|-----------|
| Ignorar fonte primária | Declarar quando MCP é obrigatório |
| Usar local desatualizado | Checar `validated` e confidence no `_index.yaml` |
| Supercompactar prova | Manter path/linha e trecho mínimo |
| Confundir RTK com policy | Separar terminal de tool-call economy |

---

## Exemplos de decisão

| Caso | Decisão |
|------|---------|
| "Quais KBs existem?" | CLI/local: `find kb -maxdepth 1 -type d` |
| "Criar KB de domínio a partir do Notion" | MCP dirigido por ID |
| "Ver se hook Codex tem RTK" | CLI/local: ler `.codex/hooks.json` |
| "Catalogar ativo no Notion" | MCP write em rodada deliberada |

## Ver também

- [RTK](../concepts/rtk.md)
- [MCP tool-call economy](../concepts/mcp-tool-call-economy.md)
- [Output contracts](output-contracts.md)
