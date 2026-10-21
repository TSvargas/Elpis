# Gates constitucionais

> **Propósito**: os três gates da DR-00.1 — Structural Claim, Simplicity e
> Completeness — e quando cada um se aplica.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-00.1.md`, DC-GA-005, DC-GA-006,
> F-GA-00.1-06 e PG-GA-00.1-01 a 03 (Gate A, versão pós-Closure de 01-10-2026)
>
> **Validado em**: 19-10-2026

---

## Visão geral

A DR-00.1 fixa três gates que valem para toda afirmação, mecanismo ou
complexidade proposta na Orison. Cada um responde a uma pergunta diferente e tem
uma task que o executa. Os passos de cada gate vivem na task; aqui fica o porquê
e a relação entre eles.

Linguagem: State, Adoption e Outcome são CANDIDATO no Léxico; termos do Gate
usados no sentido da fonte, sem tradução Orison aprovada (seção Linguagem do
`index.md`).

---

## O conceito

### Structural Claim Gate (DC-GA-005 · CONVERTER/ADICIONAR)

Toda afirmação arquitetural forte passa por Descrição → Execução → Resultado →
Adversarial antes de ser canonizada. Afirmação elegante sem execução nem
resultado continua hipótese. Task:
`tasks/conselho/constituicao/testar-afirmacao-estrutural.md` (PG-GA-00.1-01).

### Simplicity Gate e Complexity Budget (DC-GA-006 · ADAPTAR/ADICIONAR)

A pesquisa Palantir dá a disciplina causal; a Orison acrescenta uma restrição
explícita de simplicidade: identificar a função e escolher a implementação
mínima capaz de preservá-la. Complexidade adicional exige problema real,
benefício esperado e owner. Simplicidade é restrição constitucional: a Orison
não importa a complexidade necessária à escala e ao contexto Palantir; preserva
a função causal pela implementação mínima suficiente (F-GA-00.1-06). Sem
resposta suficiente, a proposta é ADIAR com gatilho objetivo; DESCARTAR exige
razão causal ou econômica e a premissa que reabriria a decisão. Task:
`tasks/conselho/constituicao/testar-simplicidade.md` (PG-GA-00.1-02).

### Completeness Check (PG-GA-00.1-03)

Nenhum mecanismo importante está completo só por existir tecnicamente. Ele é
localizado nas quatro lentes e conectado, quando aplicável, à cadeia
Representation → Logic/Proposal → Authority → Action → Mutation/Writeback →
Reconciliation → State Change → Adoption → Outcome → Feedback →
Sustain/Deepen/Learn. Authority é gate constitucional independente: capacidade
técnica de calcular ou propor não equivale a legitimidade para executar. A forma
concreta desse envelope é adjudicada nas DR-03/04. Task:
`tasks/conselho/constituicao/verificar-completude.md`.

### Ordem natural

```text
proposta de mecanismo ──> Simplicity Gate  (deve existir? qual o mínimo?)
mecanismo construído  ──> Completeness Check (está completo nas 4 lentes e no loop?)
afirmação arquitetural ─> Structural Claim Gate (pode virar canon?)
```

Os gates não se substituem: um mecanismo simples pode estar incompleto, e um
mecanismo completo ainda precisa de evidência para virar afirmação canônica.

---

## Referência rápida

| Situação                                | Gate             | Saída                        |
| --------------------------------------- | ---------------- | ---------------------------- |
| Nova camada, agente, binding, mecanismo | Simplicity       | Prosseguir, ADIAR, DESCARTAR |
| "O mecanismo está pronto"               | Completeness     | Completo ou lacunas          |
| "A arquitetura da Orison é X"           | Structural Claim | Apta ou não à canonização    |

---

## Errado vs correto

**Errado:**

```text
A Palantir tem esse mecanismo; vamos construir o nosso igual.
```

**Correto:**

```text
Qual função causal o mecanismo cumpriria na Orison? Qual o mínimo que a
preserva? Que problema real paga a diferença, e quem é owner do custo? Sem
resposta: ADIAR, com gatilho objetivo.
```

---

## Relacionados

- [Quatro lentes](quatro-lentes.md)
- [Método do Gate](metodo-do-gate.md)
- [Loop causal](loop-causal.md)
