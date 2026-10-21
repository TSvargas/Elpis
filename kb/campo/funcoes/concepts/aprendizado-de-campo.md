# Aprendizado de campo

> **Propósito**: field learning como output de todo deployment, os quatro
> níveis L1–L4 e o Tacit → Explicit Gate, que impede o aprendizado de ficar
> preso na cabeça de alguém ou de virar regra antes de validado.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-05.md`, F-GA-05-18 a 20, DC-GA-099,
> DC-GA-100, DC-GA-104, MC-05-004, MAP-GA-05-E e PG-GA-05-03 (Gate A, fechada
> em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

O maior mecanismo de aprendizado da DR-05 é separar `L1 learning → L2
deployment artifact → L3 reuse → L4 productization`. Todo deployment produz
learning observável; reusable product é consequência possível, não quota.

Linguagem: adoption, outcome, operator e reuse são CANDIDATO; Productization é
TRADUZIDO.

---

## O conceito

### Tácito vira explícito por decisão

Se problem understanding, exception, semantic correction ou adoption insight
fica só na cabeça do operador ou do Founder, o deployment não acumula
(F-GA-05-18). Há quatro níveis de learning, que não se colapsam: individual,
deployment, organizational reuse e Productization (F-GA-05-19). Todo
deployment produz learning observável, não necessariamente reusable product; o
mínimo é registrar as correções relevantes (F-GA-05-20).

- **DC-GA-099 · Field Learning é output do deployment** (CONVERTER ·
  ADICIONAR): todo deployment registra learning material; reusable asset é
  opcional e depende de gate.
- **DC-GA-100 · Learning Levels v0** (ADAPTAR · ADICIONAR): `L1 Individual
  Learning → L2 Deployment Learning → L3 Organizational Reuse → L4
  Productization/Shared Ownership`. Avanço entre níveis exige evidência, não
  narrativa.
- **DC-GA-104 · Tacit→Explicit deliberado** (CONVERTER · ADICIONAR): insight
  material de campo é formalizado em artifact, decision ou history quando
  suficientemente entendido e validado; não codificar ambiguity falsa.

### MC-05-004 · Field Feedback Capture

CONVERTER · ADICIONAR. Friction, rejection, semantic correction, exception,
adoption signal e outcome viram learning observável no deployment. Não exigir
asset reusable em todo projeto.

### MAP-GA-05-E · Learning Ladder (reproduzido da fonte)

```text
L1 · INDIVIDUAL LEARNING
alguém entendeu
        ↓ formalize
L2 · DEPLOYMENT LEARNING
artifact / history / rule codifica
        ↓ reuse
L3 · ORGANIZATIONAL REUSE
outra equipe/contexto consome
        ↓ product decision
L4 · PRODUCTIZATION / SHARED OWNERSHIP
Orison assume interface + lifecycle + maintenance
```

### PG-GA-05-03 · Tacit → Explicit Gate

Quando surgir insight material:

1. O que aprendemos?
2. É observation, interpretation ou validated meaning?
3. Quem do cliente valida semantics quando aplicável?
4. Em qual artifact/history isso deve viver?
5. Esse aprendizado altera o deployment atual?
6. É apenas local ou possui reusable signal?

Não converter interpretação não validada em regra compartilhada. Execução em
`tasks/campo/funcoes/testar-aprendizado.md`; o registro do deployment é o
cartão `artefatos/templates/implantacao/field-learning-record.md`.

### Na Elpis

Regra local, não da fonte: o cartão `field-learning-record` testa a HP-GA-032
(artifact leve no deployment, sem "knowledge platform" antes da DR-11) e não a
confirma. A tabela "Feedback e rework" do First Loop Contract continua o
registro do evento e aponta para a entrada do cartão quando houver
aprendizado. L3 e L4 seguem para `testar-promocao`.

---

## Referência rápida

| Nível | Evidência que sustenta o avanço                      |
| ----- | ---------------------------------------------------- |
| L1    | alguém entendeu                                      |
| L2    | artifact, history ou rule do deployment              |
| L3    | outro contexto ou equipe consumiu                    |
| L4    | decisão de produto: interface, lifecycle, manutenção |

I/O/C/R da fonte, Field Learning Capture: input exceptions, failures,
corrections e outcome; output L2 deployment learning; custo small
documentation discipline; retorno esperado menos knowledge loss e melhor
rework.

Hipótese HP-GA-032 e lacuna GP-GA-033 em
[abertos-na-origem](../abertos-na-origem.md).

---

## Relacionados

- `kb/campo/implantacao/concepts/loop-operacional.md` — feedback e rework no
  lifecycle (DR-04)
- [Promoção seletiva](promocao-seletiva.md) — de L2 a L3 e L4
- `kb/engenharia/ontologia/concepts/estado-e-fonte.md` — revalidação quando o
  aprendizado muda meaning
