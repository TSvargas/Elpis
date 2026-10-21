# Cliente, humano e sistema

> **Propósito**: a fronteira `CLIENT × ORISON HUMAN × ORISON SYSTEM`, o maior
> output da DR-05: o que pertence ao cliente, o que exige humano Orison e o
> que o sistema Orison executa, e o Field Function Coverage Gate.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-05.md`, F-GA-05-04 a 08, F-GA-05-17,
> DC-GA-094, DC-GA-097, DC-GA-098, MC-05-001 a 003, MAP-GA-05-C e PG-GA-05-01
> (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

A boundary funcional aprovada provisoriamente pela DR-05: o cliente fornece
reality, access, meaning legitimacy, authority e adoption; o humano Orison
descobre, negocia, interpreta, desafia, valida e facilita mudança; o sistema
Orison formaliza, constrói, executa, testa, monitora, documenta e acumula; a
Productization Function seleciona, abstrai, testa reuse e assume lifecycle
quando justificado.

Linguagem: adoption, operator e SME são CANDIDATO; authority é TRADUZIDO
(Authority Stack); Action é TRADUZIDO.

---

## O conceito

### O que pertence ao cliente

- **Access** é customer-owned: a Orison identifica o que precisa; a
  instituição concede consent, credentials, network/data rights e
  disponibilidade de pessoas (F-GA-05-04).
- **Meaning** é jointly formalized, customer-legitimized: o builder propõe
  Objects, rules e definitions; o semantic owner do cliente legitima o que
  governa a instituição (F-GA-05-05).
- **Authority** é customer-owned: tooling e permissions implementam
  delegation; não decidem quem deveria poder agir (F-GA-05-06).
- **Adoption** é customer-owned behavior change: a Orison facilita, treina,
  mede e ajusta; não "adota" em nome da operação (F-GA-05-07).

Engineering é função, não necessariamente headcount: representation,
integration, logic, Actions, production e troubleshooting podem ser executados
por humano e/ou Umbrella conforme codifiability (F-GA-05-08).

- **DC-GA-094 · Client × Human × System Boundary** (CONVERTER · ADICIONAR):
  cliente fornece reality, access, semantic legitimacy, authority e adoption;
  humano Orison descobre, negocia, interpreta, valida e facilita mudança;
  sistema formaliza, constrói, executa, testa, monitora, documenta e acumula.
- **DC-GA-097 · Access, meaning, authority e adoption continuam
  customer-owned** (CONVERTER · REFINAR): a Orison não ocupa decision rights
  institucionais do cliente.

### MAP-GA-05-C · Client × Human × System (reproduzido da fonte)

```text
CLIENT
owns reality / access / meaning legitimacy / authority / adoption

ORISON HUMAN
handles ambiguity / negotiation / interpretation / judgment / change

ORISON SYSTEM
handles codifiable formalization / build / execution / monitoring / memory
```

O registro de fechamento da DR declara que esta boundary e o Promotion
Candidate Gate governam a leitura de Projetos daqui em diante.

### Os três mecanismos de campo

- **MC-05-001 · Field Discovery** (CONVERTER · ADICIONAR): observation,
  questioning e decomposition junto a operators e owners entram como função
  explícita do deployment. A Umbrella prepara dados, perguntas e artifacts;
  discovery de realidade permanece joint/humano.
- **MC-05-002 · Semantic Translation** (CONVERTER · ADICIONAR): SMEs e owners
  do cliente fornecem legitimacy e meaning; a Orison formaliza em
  representation, rules e artifacts. O builder nunca ganha semantic authority
  por competência técnica.
- **MC-05-003 · Joint Build** (ADAPTAR · REFINAR): joint não significa que o
  cliente programa; o build técnico depende de inputs, validation e authority
  institucionais do cliente, enquanto humano e sistema Orison realizam grande
  parte da engenharia.

### Credential ceiling

Technical capability respeita credential ceiling: tool ou runtime não pode ter
credential scope maior que a authority institucional delegada, ou o contract
vira só barreira lógica (F-GA-05-17). **DC-GA-098 · Credential Ceiling**
(CONVERTER · ADICIONAR): scope da credencial técnica usada por
Umbrella/automation ≤ scope efetivamente delegado no Authority Contract. O
contract e o teste estão em `kb/engenharia/ontologia/concepts/authority.md`;
enforcement além do contract lógico é handoff da DR-13.

### PG-GA-05-01 · Field Function Coverage Gate

Para cada first loop:

1. Quem no cliente concede access?
2. Quem legitima meaning?
3. Quem possui operational authority?
4. Quem será operator/adopter?
5. Que ambiguidade exige humano Orison?
6. Que trabalho é codificável/assistível pela Umbrella?
7. Quem responde por engineering outcome?

Função institucional órfã **não pode ser preenchida pela Orison**. Execução em
`tasks/campo/implantacao/testar-atores.md`, junto do Actor Coverage Gate da
DR-04 (decisão do Nobel em 21-10-2026), cada gate com o seu resultado.

---

## Referência rápida

| Lado           | Faz                                                       |
| -------------- | --------------------------------------------------------- |
| Cliente        | reality, access, meaning legitimacy, authority, adoption  |
| Humano Orison  | ambiguidade, negociação, interpretação, judgment, mudança |
| Sistema Orison | formalização, build, execução, monitoramento, memória     |

Tensão CT-GA-025 (automação máxima × authority e meaning customer-owned) em
[abertos-na-origem](../abertos-na-origem.md).

---

## Relacionados

- [Sistema de campo](sistema-de-campo.md) — o Field System inteiro
- `kb/campo/implantacao/concepts/cobertura-institucional.md` — as quatro
  funções do Actor Coverage (DR-04)
- `kb/engenharia/ontologia/concepts/authority.md` — Authority Contract e
  credential ceiling
