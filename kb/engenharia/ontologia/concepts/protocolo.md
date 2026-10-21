# Protocolo

> **Propósito**: o que a Ontology é na Orison: um protocolo operacional que
> liga representação, lógica, Action governada, authority, reconciliação e
> feedback, definido antes de qualquer ferramenta.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-03.md`, executive adjudication, MAP-GA-03-A,
> DC-GA-046, DC-GA-047, F-GA-03-01 e F-GA-03-02 (Gate A, fechada em 29-09-2026,
> versão pós-Closure)
>
> **Validado em**: 21-10-2026

---

## Visão geral

A DR-03 confirma que a Ontology entra na arquitetura da Orison, mas não como
"semantic layer", banco de dados universal ou clone de Foundry. O que transfere
é um contract operacional: realidade vira estado representado, lógica propõe,
a proposta atravessa Action e authority, a execução muda a representação e o
mundo, a reconciliação fecha a consistência e o feedback permite evolução.

Linguagem: Ontology, Action, Function e authority são TRADUZIDO no Léxico;
State, Object e write-back são CANDIDATO; "semantic layer" é NÃO TRADUZIDO e
aparece só como termo da fonte. "Contract", aqui, é contract técnico, não o
Contract jurídico das três unidades.

---

## O conceito

### Protocolo, não camada semântica

A Orison precisa de significado, mas o valor causal surge quando o significado
se liga a state, lógica, Action, authority, mutação e feedback (F-GA-03-01). A
Orison terá uma camada ou protocolo explícito de representação operacional +
lógica + Action governada + authority + reconciliação + feedback; não será
definida só como "semantic layer" (DC-GA-046 · CONVERTER/ADICIONAR).

### Protocolo antes do substrate

Primeiro se definem contracts e invariantes; só depois se escolhe como OrisonOS
e Umbrella implementam cada um (F-GA-03-02). Linguagem, contracts e lifecycle
vêm antes de decidir como Obsidian, OrisonOS, bancos ou Elpis materializam cada
parte (DC-GA-047 · ADAPTAR/ADICIONAR). Nenhuma ferramenta é automaticamente a
Ontology nem a fonte de verdade universal: o protocolo deve sobreviver a
Notion, Obsidian, banco, API ou outro substrate (Ground Truth da DR).

### A cadeia do contract (executive adjudication, reproduzida da fonte)

```text
REALITY / SOURCES
→ ACCESS / BINDINGS
→ REPRESENTED OPERATIONAL STATE
→ FUNCTION / LOGIC
→ PROPOSED CHANGE
→ ACTION CONTRACT
→ AUTHORITY ENVELOPE
→ EXECUTION
   ├─→ representation mutation
   └─→ external side effect / writeback
→ RECONCILIATION
→ NEW OPERATIONAL STATE
→ ADOPTION / OUTCOME
→ AUDIT / FEEDBACK
→ EVOLUTION
```

### MAP-GA-03-A · Ontology Loop Orison (reproduzido da fonte)

```text
REALITY / SOURCE SYSTEMS
        ↓
ACCESS / BINDINGS
        ↓
REPRESENTED OPERATIONAL STATE
Object Types · Objects · Properties · Links · State
        ↓
FUNCTION / LOGIC
rules · calculations · projections · models · agents
        ↓
PROPOSED CHANGE
        ↓
ACTION CONTRACT
        ↓
AUTHORITY ENVELOPE
legitimacy + principal + right + scope + conditions
        ↓
EXECUTION
   ├─→ Representation Mutation
   └─→ External Side Effect / Writeback
                 ↓
           RECONCILIATION
                 ↓
        NEW OPERATIONAL STATE
                 ↓
       ADOPTION / OUTCOME
                 ↓
       AUDIT / FEEDBACK
                 ↓
           EVOLUTION
```

Os "agents" do diagrama são termo da fonte (NÃO TRADUZIDO), não os agentes da
Elpis.

### OrisonOS não é a Ontology

OrisonOS pode hospedar linguagem, state e conhecimento, mas a Ontology não é
definida pela ferramenta (CT-GA-014, em
[abertos-na-origem.md](../abertos-na-origem.md)). Em 09-2026 não existia
protocolo formal com primitives, contracts e lifecycle independentes do
substrate (GP-GA-014).

---

## Referência rápida

| A Ontology é                              | A Ontology não é                 |
| ----------------------------------------- | -------------------------------- |
| Protocolo: estado + lógica + Action + ... | Só "semantic layer"              |
| Definida antes do substrate               | Definida pela ferramenta         |
| Contract que sobrevive a troca de tool    | Banco universal ou clone Foundry |

---

## Relacionados

- [Mecânica e semântica](mecanica-e-semantica.md) — a fronteira central
- [Engine e toolchain](engine-e-toolchain.md) — quem implementa o protocolo
- `kb/engenharia/arquitetura/concepts/loop-funcional.md` — o loop da DR-02
  que a DR-03 detalha
