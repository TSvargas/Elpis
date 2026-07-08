# Output Contracts

> **Propósito**: Reduzir output sem perder prova, decisão ou auditabilidade.
> **Confiança**: 0.82
> **Validado em**: 2026-07-08

---

## Quando usar

- Resultado de discovery, auditoria ou arquitetura.
- Resposta baseada em múltiplas evidências.
- Tool output grande demais para entrar inteiro no contexto.
- Quality gate exige prova verificável.

---

## Contrato mínimo

| Campo | Conteúdo |
|-------|----------|
| Decisão | `implementar agora`, `adiar` ou `não fazer` |
| Evidência | path/linha, ID de fonte ou comando read-only |
| Cobertura | o que existe de fato |
| Lacuna | o que falta |
| Risco | baixo, médio ou alto |
| I/O/C/R | Input, Output, Custo, Retorno |

---

## Como reduzir sem perder prova

1. Resumir semanticamente em vez de copiar blocos longos.
2. Citar path/linha para permitir reabertura cirúrgica.
3. Usar tabelas para matrizes de decisão.
4. Separar fato provado de inferência.
5. Manter exemplos só quando mudam a decisão.
6. Encerrar com gate binário quando houver próxima fase.

---

## Evidência por path/linha

Formato preferido:

```text
`ARCHITECTURE.md:554-560` — RTK como camada de ambiente.
```

Quando a evidência vem de comando:

```text
`git status --short` — sem saída; worktree limpa.
```

Quando a evidência não foi encontrada:

```text
Não verificado: sem path/linha local nesta rodada.
```

---

## Relação com quality gates

Um quality gate deve validar outputs, não volume de texto. Para Token Economy Layer, o gate mínimo é:

- superfície classificada;
- decisão explícita;
- owner declarado;
- evidência verificável;
- escopo preservado.

---

## Errado vs correto

**Errado:**

```text
Colar uma página inteira do Notion ou saída completa de comando para provar um ponto.
```

**Correto:**

```text
Destilar o ponto, citar path/linha ou ID, e manter o restante fora do contexto.
```

## Ver também

- [Superfícies](../concepts/surfaces.md)
- [CLI-first](cli-first.md)
- [Decision matrix](decision-matrix.md)
