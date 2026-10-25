# Loop causal Orison

> **Propósito**: o caminho causal que todo trabalho da Orison percorre, do
> problema operacional ao feedback, e os três ramos depois do outcome.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-00.1.md`, MAP-GA-00.1-A e DC-GA-004 (Gate
> A, versão pós-Closure de 01-10-2026); `~/Palantir/conversao/closure-check.md`,
> CT-GA-038, DC-GA-141, DC-GA-146 e DC-GA-147
>
> **Validado em**: 25-10-2026

---

## Visão geral

A Orison é modelada como um loop longitudinal, não como coleção de verticais
independentes (DC-GA-004 · ADAPTAR/REFINAR). O loop é o mapa causal que as DRs
seguintes especializam; ainda não é o processo final de nenhuma área. Serve para
localizar qualquer mecanismo: onde ele entra, o que exige antes e o que entrega
depois.

Linguagem: outcome, adoption e reuse são CANDIDATO; capability é NÃO TRADUZIDO e
aparece só citado no Léxico; termos do Gate usados no sentido da fonte, sem
tradução Orison aprovada (seção Linguagem do `index.md`).

---

## O conceito

### MAP-GA-00.1-A · versão constitucional (reproduzido da fonte)

```text
Problema operacional
→ Seleção / priorização
→ Discovery no campo
→ Representação operacional
→ Logic / proposta de decisão
→ Authority / legitimação
→ Action
→ Mutation / Writeback
→ Reconciliation
→ Estado operacional reconciliado
→ Adoção / incorporação à rotina
→ Outcome mensurável
→ Feedback
   ├─→ SUSTAIN · reconciliation contínua · revalidação semântica · stewardship técnico
   ├─→ DEEPEN · próximo problema / próximo loop da conta
   └─→ LEARN · aprendizado → reuse / Productization quando justificável
→ feedback sobre doutrina / seleção quando a evidência exigir
```

### Três invariantes do loop

- **Authority antes de Action** (F-GA-00.1-07). Capacidade de raciocinar ou
  propor não é legitimidade para executar; DR-03, DR-04 e DR-05 convergem nisso.
  O gate fica entre Logic/proposta e Action.
- **Adoption antes de Outcome** (F-GA-00.1-08). Mudança de estado ou capacidade
  em produção não garante incorporação à rotina (DR-04). Adoption fica entre o
  estado reconciliado e o outcome.
- **Sustain depois de Outcome** (F-GA-00.1-09). A Orison não só fecha loops e
  expande: mantém loops verdadeiros ao longo do tempo por reconciliation
  contínua, revalidação semântica, stewardship técnico e saúde operacional.

### Os três ramos

Depois de Outcome e Feedback o loop bifurca em ramos paralelos. Nenhum substitui
os outros nem depende deles:

- **SUSTAIN** mantém o loop verdadeiro e operacional.
- **DEEPEN** escolhe o próximo problema ou o próximo loop da conta.
- **LEARN** transfere aprendizado e pode, quando justificável, gerar reuse ou
  Productization.

Productization não é pré-condição para expansão, e crescimento não substitui
stewardship. Essa forma veio do Closure Check (CT-GA-038, DC-GA-141, DC-GA-146,
DC-GA-147), que corrigiu a versão linear anterior; o mapa mestre está em
[arquitetura-transversal.md](arquitetura-transversal.md).

### Aprendizado como parte do organismo

Em 09-2026, a Ground Truth tinha resultado mensurável, base modular e
personalização, mas não explicitava feedback → aprendizado → abstração/reuso →
expansão como parte do organismo (F-GA-00.1-04). A falta de uma formulação para
transformar outcome e field learning em "capability reutilizável" (texto de
GP-GA-001) segue como lacuna (GP-GA-001, em
[abertos-na-origem.md](../abertos-na-origem.md)).

---

## Referência rápida

| Pergunta sobre um mecanismo       | Onde olhar no loop                  |
| --------------------------------- | ----------------------------------- |
| Quem legitima a execução?         | Authority, antes de Action          |
| A mudança chegou ao sistema real? | Mutation/Writeback → Reconciliation |
| Virou rotina?                     | Adoção, antes de Outcome            |
| Quem mantém depois do resultado?  | SUSTAIN                             |
| Abre um próximo loop?             | DEEPEN                              |
| Gera algo reutilizável?           | LEARN, com promoção seletiva        |
| A evidência contradiz a doutrina? | Feedback sobre doutrina e seleção   |

---

## Errado vs correto

**Errado:**

```text
Feedback → Learning → Reuse/Productization → Expansion
```

Sequência linear: faz da Productization porta de entrada da expansão e omite a
manutenção do loop.

**Correto:**

```text
Outcome → Feedback ─┬─→ SUSTAIN
                    ├─→ DEEPEN
                    └─→ LEARN
```

---

## Relacionados

- [Quatro lentes](quatro-lentes.md)
- [Três unidades](tres-unidades.md)
- [Gates constitucionais](gates-constitucionais.md)
- `tasks/conselho/constituicao/verificar-completude.md`
