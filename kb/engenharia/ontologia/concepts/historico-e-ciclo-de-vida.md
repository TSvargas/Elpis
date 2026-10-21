# Histórico e ciclo de vida

> **Propósito**: o rastro que uma decisão material deixa, a governança que
> emerge dos contracts e o lifecycle mínimo de mudança da Ontology.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-03.md`, DC-GA-060 a 063, MC-03-005,
> MC-03-006, F-GA-03-15 a 17 e PG-GA-03-07 (Gate A, fechada em 29-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Audit e history registram decisão e efeito, não só logs técnicos: em loops
críticos é preciso reconstruir quem ou que principal propôs, autorizou,
executou, o que mudou e qual foi o resultado (F-GA-03-15).

Linguagem: Audit, Lineage, Provenance e Policy são CANDIDATO no Léxico; Audit
não é um ledger monolítico, e cada superfície cobre eventos distintos. Action
é TRADUZIDO.

---

## O conceito

### Decision capture proporcional

Execuções materiais geram history ou audit suficiente para reconstruir
proposal → authorization → execution → effect, sem exigir ledger monolítico
(MC-03-005 · CONVERTER/REFINAR). Capturar actor ou principal, proposal,
authorization, Action e versão, antes e depois relevante, side effect e
resultado quando material; escopo proporcional ao risco (DC-GA-060 ·
CONVERTER/REFINAR).

### Governança distribuída

Não criar um "Governance Service" abstrato agora: a governança emerge dos
contracts de identity, authority, Action, lifecycle e audit (F-GA-03-16).

### Sistema vivo sem SDLC completo

A Ontology é sistema vivo, mas não exige SDLC completo ao estilo Git: todo
resource semântico ou de Action precisa de lifecycle; branching, proposals e
migrações complexas só entram quando mudança concorrente ou risco justificar
(F-GA-03-17). Converte-se um lifecycle mínimo de mudança e adia-se a maquinaria
completa de branch, proposal e protected resource (MC-03-006 ·
ADAPTAR/ADICIONAR, com ADIAR da maquinaria).

### Ontology Change Lifecycle v0

`Create → Inspect → Validate → Change → Test → Approve → Activate/Execute →
Observe → Evolve/Deprecate` é o lifecycle comum; a toolchain implementa o que
for necessário (DC-GA-061 · ADAPTAR/ADICIONAR). Em 09-2026 não havia essa
sequência comum (GP-GA-020).

### O que fica adiado

A maquinaria completa de governança de mudança da Palantir (DC-GA-062) e a de
segurança fina (DC-GA-063) são ADIAR, com gatilhos em
[abertos-na-origem.md](../abertos-na-origem.md).

### PG-GA-03-07 · Ontology Change Gate

Para qualquer mudança de schema, significado ou Action: que loop exige a
mudança; quem é o semantic owner; ela quebra Objects, Functions ou Actions
existentes; como testar; quem aprova conforme o risco; como observar regressão;
que deprecation ou migração é realmente necessária. Tooling de branch ou
proposal só nasce se este gate não puder ser cumprido com mudança controlada
simples. Execução em `tasks/engenharia/ontologia/testar-mudanca-ontology.md`, cartão em
`artefatos/templates/ontologia/mudanca.md`.

### Na Elpis e no OrisonOS

Em 10-2026, mudanças na Elpis e no OrisonOS passam por Git, diff, validadores e
ratificação humana quando exigida: é a exceção transitória de direct write de
engenharia, registrada nos dois repositórios, e não Ontology Action.

---

## Referência rápida

| Etapa do lifecycle v0 | Pergunta do Change Gate                |
| --------------------- | -------------------------------------- |
| Change                | Que loop exige? Quem é semantic owner? |
| Test                  | Quebra algo existente? Como testar?    |
| Approve               | Quem aprova conforme o risco?          |
| Observe               | Como ver regressão?                    |
| Evolve/Deprecate      | Que migração é mesmo necessária?       |

I/O/C/R da fonte, Audit/History: input proposal, authorization, execution e
effect; output trace de decisão e mudança; custo storage e instrumentação;
retorno esperado debug, accountability, learning e compliance proporcional.

---

## Relacionados

- [Function e Action](function-e-action.md) — audit no Action Contract
- [Engine e toolchain](engine-e-toolchain.md) — os verbos da toolchain
