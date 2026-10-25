# Reconciliação

> **Propósito**: como a Orison evita que a representação minta sobre a
> realidade depois de uma Action: reconciliação técnica entre o esperado e o
> observado, e revalidação semântica quando o significado muda.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-03.md`, DC-GA-059, DC-GA-065, MC-03-004,
> MAP-GA-03-F, F-GA-03-13, F-GA-03-14, F-GA-03-24 e PG-GA-03-06 (Gate A,
> fechada em 29-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Uma Action pode tocar dois estados: a mutação da representação e o writeback
externo são caminhos distintos, e o sistema precisa observar e reconciliar, sem
presumir atomicidade distribuída (F-GA-03-13). A reconciliação é primitiva
funcional da Orison, mesmo sem ser uma primitiva Palantir singular: sem ela, a
representação pode mentir sobre a realidade depois de side effects ou falhas
parciais (F-GA-03-14).

Linguagem: write-back, State, Audit e Policy são CANDIDATO; Action é
TRADUZIDO. Reconciliação técnica e revalidação semântica são coisas diferentes.

---

## O conceito

### Writeback externo declarado

Actions podem chamar APIs, MCPs e CLIs ou alterar sistemas externos, mas o
contract declara os side effects e a reconciliação; não se promete atomicidade
distribuída (MC-03-004 · ADAPTAR/ADICIONAR). Toda Action externa com
possibilidade de divergência declara como observar e reconciliar representação
× realidade (DC-GA-059 · CONVERTER/ADICIONAR).

### MAP-GA-03-F · Reality ↔ Representation Reconciliation (reproduzido da fonte)

```text
ACTION
 ├─ internal mutation succeeds
 ├─ external effect succeeds/fails
 └─ representation update succeeds/fails
            ↓
OBSERVE BOTH SIDES
            ↓
COMPARE EXPECTED POSTCONDITION
            ↓
consistent?
 ├─ YES → close execution
 └─ NO  → pending reconciliation / compensation / human escalation
            ↓
update operational state + audit
```

### PG-GA-03-06 · Reconciliation Gate

**A · Reconciliação técnica.** Depois de Action externa: observar o resultado
real no sistema-alvo; observar o estado da representação; comparar com a
postcondition esperada; marcar `consistent / pending / failed`; reconciliar,
compensar ou escalar; só então considerar a execução tecnicamente fechada.

**B · Revalidação semântica.** Mesmo com estados tecnicamente consistentes,
reabrir o significado quando houver gatilho registrado no State Contract:
mudança de processo, regra, owner, policy, definição operacional ou exceção
recorrente. Consistência técnica não prova correção semântica (F-GA-03-24).

Execução em `tasks/engenharia/ontologia/testar-reconciliacao.md`, que inspeciona a
evidência e propõe o tratamento; compensar e fechar a execução exigem executor
autorizado.

### Sem framework universal de transação

Um framework universal de transação distribuída e rollback é DESCARTAR
(DC-GA-065), razão e premissa em
[abertos-na-origem.md](../abertos-na-origem.md). Em 09-2026 havia práticas
locais, como a conciliação com o Asaas, mas não protocolo transversal
(GP-GA-019), nem protocolo de revalidação semântica (GP-GA-022).

### Na Elpis

Em 10-2026, a diretriz de criação já exige ler de volta o que se gravou ("a
verdade é a leitura de volta, não a resposta da tool") e não repetir às cegas
uma escrita que falhou: é a reconciliação técnica em miniatura, para wrappers
de sistema externo.

---

## Referência rápida

Convenção local da Elpis, não da fonte: a fonte enumera as três marcas e os
tratamentos (reconciliar, compensar, escalar) sem definir a correspondência.

| Marca      | Leitura local                                      | Tratamento possível    |
| ---------- | -------------------------------------------------- | ---------------------- |
| consistent | Postcondition observada nas duas pontas            | Fechar a execução      |
| pending    | Observação incompleta ou divergência reconciliável | Reconciliar ou escalar |
| failed     | Efeito esperado não ocorreu ou não se reconcilia   | Compensar ou escalar   |

I/O/C/R da fonte, Reconciliation: input efeito esperado + estados observados;
output representação coerente ou pendência explícita; custo observabilidade e
tratamento de exceção; retorno esperado evitar estado operacional mentiroso.

O Closure Check pôs Reconciliation no mapa mestre como parte constitucional do
runtime, `Action → Mutation/Writeback → Reconciliation → Reconciled State`,
não detalhe de implementação (DC-GA-146, CT-GA-041).

---

## Relacionados

- [Estado e fonte](estado-e-fonte.md) — gatilhos de revalidação no State
  Contract
- [Function e Action](function-e-action.md) — caminho de falha no Action
  Contract
