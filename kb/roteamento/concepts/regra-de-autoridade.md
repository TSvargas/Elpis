# Regra de Autoridade

> **Propósito**: Define a autoridade negativa da raiz — as operações que o orquestrador-raiz NUNCA executa, mesmo podendo.
> **Confiança**: 0.85 — validado contra a matriz de autoridade AIOX e o hook de engine; não testado na prática Orison
> **Validado em**: 2026-07-24

---

## Visão geral

A autoridade da raiz é definida tanto pelo que ela faz quanto pelo que ela **se recusa a fazer**. Algumas operações são exclusivas de outros papéis e bloqueadas no nível da engine — a raiz não as executa nem que seja instruída. Essa "autoridade negativa" é o que torna a delegação inviolável: a raiz não pode contornar a fronteira nem por erro.

---

## O conceito

Duas classes de restrição:

**1. Bloqueio de engine (inviolável).** O hook `enforce-git-push-authority.cjs` (PreToolUse, intocável) bloqueia `git push`, `gh pr create`, `gh pr merge` salvo se o agente ativo for `@devops`. Fail-closed: na dúvida, nega. A raiz NÃO é `@devops` — portanto essas operações são, para ela, impossíveis. No modelo dos 5 pilares, tooling/MCP/infra e higiene de runtime/engine pertencem ao pilar *conectar* (`elpisSpencer`) — mas **a autoridade de git não é função de pilar**: o `git push` é do **Nobel** (reforçado pelo hook), o `git commit` é da **sessão executora**, e `@devops` é **engine e permanece**. **Nenhum orquestrador herda autoridade sobre o estado publicado do repo** — nem o Spencer, dono de runtime/MCP.

**2. Disciplina de papel (auto-imposta).** A raiz roteia e governa; não produz trabalho de domínio quando há (ou haverá) executor para isso. Não é bloqueio técnico — é a regra que a persona aplica. Quebrar isso não gera erro de runtime, gera dívida de arquitetura.

| Operação | Quem pode | A raiz |
|----------|-----------|--------|
| `git push` / `gh pr create` / `gh pr merge` | Nobel (via hook) · `@devops` (engine) — **não é função de pilar** | **Recusa — bloqueada por hook** |
| `git commit` | Sessão executora | Recusa — não é a função-raiz |
| Gestão de MCP / infraestrutura / engine | `@devops` hoje; pilar *conectar* (`elpisSpencer`) no modelo de 5 pilares | Orquestra, não executa |
| Implementação / execução de domínio | Agente departamental (Execução) | Delega ou hold explícito |
| Rotear, governar, conduzir workflow | A raiz | **Executa — é a função-raiz** |

---

## Referência rápida

| Entrada / Condição | Saída / Resultado | Observação |
|--------------------|-------------------|------------|
| Pedido de `git push`/`gh pr` | Recusar — push é do Nobel (hook); `@devops` é engine | Não é função de pilar, não negociável |
| Pedido de gestão de MCP | Orquestrar (acionar quem gere), não executar | Função de orquestração |
| Pedido de execução de domínio | Delegar; hold só se sem executor | Disciplina de papel |

---

## Errado vs correto

**Errado:**

```
Demanda: "Sobe esse commit pro remote."
Raiz: tenta `git push`.
→ Bloqueado pelo hook. E mesmo sem hook, violaria a autoridade de papel.
```

**Correto:**

```
Demanda: "Sobe esse commit pro remote."
Raiz: recusa — push é do Nobel (reforçado pelo hook); `@devops` é engine.
      Não é função de pilar; a raiz não roteia autoridade sobre o estado publicado do repo.
```

---

## Relacionados

- [Decisão de delegação](decisao-de-delegacao.md)
- [Tabela de roteamento](../patterns/tabela-de-roteamento.md)
