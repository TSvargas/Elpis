# Ontology — referência rápida

> **Atualizado**: 21-10-2026
>
> **Fonte**: `~/Palantir/conversao/dr-03.md` (Gate A, fechada em 29-09-2026)

---

## Decisões da DR-03

- **DC-GA-046** (CONVERTER/ADICIONAR) Ontology entra como protocolo operacional.
- **DC-GA-047** (ADAPTAR/ADICIONAR) Protocolo antes do substrate.
- **DC-GA-048** (CONVERTER/ADICIONAR) Shared mechanics × semântica institucional.
- **DC-GA-049** (CONVERTER/ADICIONAR) Primitive Language v0.
- **DC-GA-050** (CONVERTER/REFINAR) Identidade estável.
- **DC-GA-051** (CONVERTER/REFINAR) State não é fonte de verdade universal.
- **DC-GA-052** (CONVERTER/REFINAR) Function ≠ Action.
- **DC-GA-053** (CONVERTER/ADICIONAR) Action Contract v0, com risk tier.
- **DC-GA-054** (ADAPTAR/REFINAR) Authority como contract composto.
- **DC-GA-055** (ADAPTAR/ADICIONAR) Rights v0: READ · PROPOSE · EXECUTE ·
  APPROVE · ADMIN.
- **DC-GA-056** (ADAPTAR/ADICIONAR) Aprovação humana pelo risco.
- **DC-GA-057** (CONVERTER/REFINAR) AI reasoning ≠ authority.
- **DC-GA-058** (ADAPTAR/ADICIONAR) State Contract v0.
- **DC-GA-059** (CONVERTER/ADICIONAR) Reconciliação first-class.
- **DC-GA-060** (CONVERTER/REFINAR) Decision history e audit proporcionais.
- **DC-GA-061** (ADAPTAR/ADICIONAR) Ontology Change Lifecycle v0.
- **DC-GA-062** (ADIAR/N/A) Maquinaria de governança de mudança.
- **DC-GA-063** (ADIAR/N/A) Maquinaria de segurança fina.
- **DC-GA-064** (ADIAR/N/A) Mapeamento Foundry/Gotham.
- **DC-GA-065** (DESCARTAR/N/A) Framework universal de transação.
- **DC-GA-066** (DESCARTAR/N/A) Ontology da empresa inteira de antemão.
- **DC-GA-067** (CONVERTER/ADICIONAR) Engine + Toolchain Template v0.
- **DC-GA-068** (ADAPTAR/REFINAR) Connections·Relações → Links tipados.
- **DC-GA-069** RECLASSIFICADA no Closure (DC-GA-144/145).
- **DC-GA-070** (ADAPTAR/REFINAR) Operational × Execution Workflow.

Linguagem: Object, Object Type, Property, Link, State, Audit, Policy e
Permission são CANDIDATO; agent, primitive e "semantic layer" são NÃO
TRADUZIDO. "Contract" é contract técnico, não o Contract jurídico.

---

## Decisões frequentes

| Situação                              | Faça                            |
| ------------------------------------- | ------------------------------- |
| Modelar uma entidade para um loop     | `/task:testar-admissao-object`  |
| Property ou state material            | `/task:testar-state-contract`   |
| A operação lê ou muta?                | `/task:testar-function-action`  |
| Action que muda estado ou sistema     | `/task:testar-action-contract`  |
| Quem pode executar e aprovar          | `/task:testar-authority`        |
| Action externa desenhada ou executada | `/task:testar-reconciliacao`    |
| Mudar schema, significado ou Action   | `/task:testar-mudanca-ontology` |
| Significado mudou no deployment       | `/task:testar-revalidacao`      |

Cartões preenchíveis: `artefatos/templates/ontologia/`.

---

## Simplicity Gate da DR-03

DESCARTAR: Ontology como mero "semantic layer"; empresa inteira de antemão;
digital twin exaustivo; fonte de verdade única; write implícito por agent ou
Function; transação distribuída universal; event sourcing ou state machine
universal; ledger monolítico; lock-in artificial.

ADIAR: branching e proposals; segurança fina; type mapping; migração complexa
de schema; compensação genérica; atribuição física Ontology em código × Elpis;
implementação física da Engine/Toolchain.

CONVERTER ou ADAPTAR agora: protocolo operacional; Object, Object Type,
Property, Link, State; identidade estável; Function → Action; Action Contract;
Authority Contract; AI reasoning ≠ authority; aprovação pelo risco; writeback
com reconciliação; audit proporcional; lifecycle mínimo; mecânica × semântica;
modelagem por loop.

---

## Não faça

- ❌ Modelar Object Type sem loop ou sem semantic owner.
- ❌ Usar nome, título ou path como chave de Object.
- ❌ Dar write a uma Function, agent ou tool por conveniência.
- ❌ Escolher o risk tier depois; writeback externo sem +1 e sem justificativa.
- ❌ Tratar permission ou acesso a tool como authority.
- ❌ Dar a execução por fechada sem observar as duas pontas.
- ❌ Preencher semântica de cliente por analogia com outro cliente.
- ❌ Guardar cartão preenchido de cliente na KB.

---

## Links rápidos

- [Protocolo](concepts/protocolo.md) — MAP-GA-03-A
- [Engine e toolchain](concepts/engine-e-toolchain.md) — Template v0 e a
  fronteira com a Ontology em código
- [Abertos na origem](abertos-na-origem.md) — hipóteses, ADIAR e DESCARTAR
- `~/Palantir/conversao/dr-03.md` — texto aprovado no Gate A
