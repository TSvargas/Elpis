# Function e Action

> **Propósito**: a fronteira constitucional entre raciocinar e mudar: Function
> lê, calcula e propõe; só uma Action, com Action Contract e risk tier, muta
> estado ou o mundo externo.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-03.md`, DC-GA-052, DC-GA-053, MC-03-003,
> MAP-GA-03-C, MAP-GA-03-E, F-GA-03-08, F-GA-03-12, F-GA-03-19, PG-GA-03-03 e
> PG-GA-03-04 (Gate A, fechada em 29-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Function lê, calcula, infere e projeta mudança; Action é o contract governado
que permite mutação ou side effect; raciocínio não tem write implícito
(F-GA-03-08). Para a fonte, é um dos mecanismos mais importantes do programa:
lógica ou proposta nunca implica mutação por si (MC-03-003 ·
CONVERTER/REFINAR).

Linguagem: Function e Action são TRADUZIDO (Function propõe e nunca muta; Action
é a mutação técnica governada, não toda ação operacional); State, write-back e
Audit são CANDIDATO; agent é NÃO TRADUZIDO. "Action Contract" é contract
técnico.

---

## O conceito

### Function ≠ Action

Lógica lê, calcula, infere e projeta; mutação e writeback exigem Action
Contract (DC-GA-052 · CONVERTER/REFINAR).

### MAP-GA-03-C · Function → Action Boundary (reproduzido da fonte)

```text
STATE
  ↓
FUNCTION
read · calculate · infer · simulate
  ↓
PROPOSAL
  ╳  no mutation yet
  ↓
ACTION CONTRACT
  ↓
AUTHORITY
  ↓
EXECUTE
  ↓
STATE CHANGE / SIDE EFFECT
```

### PG-GA-03-03 · Function/Action Boundary Gate

A operação só lê, calcula ou infere? É Function. Muda estado operacional ou o
mundo externo? É Action. Se uma Function produz edits, eles seguem como proposta
até uma Action autorizada. Nenhum agent ou tool ganha write implícito por
conveniência. Execução em `tasks/engenharia/ontologia/testar-function-action.md`.

### Action Contract v0

Toda Action material declara (DC-GA-053 · CONVERTER/ADICIONAR): target e state;
inputs; preconditions; mutação proposta; execution principal; requisito de
authority; **risk tier definido no design**; side effects; postcondition
esperada; audit; e comportamento de reconciliação e falha. O risk tier deriva
principalmente de **reversibilidade × alcance**; writeback externo sobe um nível
por padrão, salvo justificativa explícita.

O risk tier nasce no desenho da Action: baixo risco pode executar sob delegação;
médio pode exigir proposta e aprovação; alto pode restringir a IA a análise e
recomendação. O writeback externo sobe um nível porque falha parcial e
reconciliação ampliam a consequência (F-GA-03-12).

### MAP-GA-03-E · Risk-based Action Model (reproduzido da fonte)

```text
RISK TIER = reversibility × reach
external writeback: +1 tier by default

LOW
reversible + narrow reach
→ agent/system may execute delegated Action
→ audit + observe

MEDIUM
partially reversible and/or broader reach
→ agent proposes
→ human approves
→ system executes

HIGH
irreversible, destructive, money-out, high-stakes or broad reach
→ agent analyzes/recommends
→ human decides
→ explicit execution path
```

### PG-GA-03-04 · Action Contract Gate

Nenhuma Action material entra em produção sem: target e mudança de estado
esperada; inputs e preconditions; execution principal; right ou authority
exigida; risk tier definido no design; writeback externo com +1 tier por
padrão, salvo justificativa; side effects declarados; postcondition esperada;
audit proporcional ao risco; caminho de falha e reconciliação. Execução em
`tasks/engenharia/ontologia/testar-action-contract.md`, cartão em
`artefatos/templates/ontologia/action-contract.md`.

### A Elpis já tem Actions em miniatura

Os meta-workflows de criação e atualização da Elpis (Execution Workflows, na
Elpis anterior à reforma) já se comportam como mutation contracts governados
para ativos internos; o padrão pode subir para Objects de negócio, sem copiar
cegamente a implementação (F-GA-03-19; HP-GA-021
em [abertos-na-origem.md](../abertos-na-origem.md)). Em 10-2026 a Elpis tem as
tasks `criar-*` e o `criar-capacidade` como porta única de mutação dos ativos,
e o campo `effect: read | write` das tasks separa leitura de escrita. São
direct writes de engenharia (Git, diff, validador), não Ontology Actions; o
`atualizar-*` e a separação Decisor × Produtor citados na DR são da Elpis
anterior à reforma (tag `base-pre-reforma`). Em 09-2026 não existia template
geral de Action Contract (GP-GA-016). Desde 21-10-2026 (moldes v3), toda task
`write` declara um Action Contract com os dez itens do gate e a Natureza da
escrita; é evidência para a HP-GA-021, que segue aberta.

---

## Referência rápida

| Tier   | Reversibilidade × alcance             | Quem executa                |
| ------ | ------------------------------------- | --------------------------- |
| LOW    | Reversível, alcance estreito          | Delegado, com audit         |
| MEDIUM | Parcialmente reversível ou mais amplo | Agent propõe, humano aprova |
| HIGH   | Irreversível, money-out, amplo        | Humano decide e executa     |

I/O/C/R da fonte, Function→Action boundary: input state + lógica + proposta;
output mutação governada; custo contracts explícitos; retorno esperado menos
writes arbitrários e raciocínio separado de authority.

---

## Relacionados

- [Authority](authority.md) — o envelope que a Action atravessa
- [Reconciliação](reconciliacao.md) — o que acontece depois do writeback
