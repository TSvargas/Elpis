---
id: testar-atores
version: v4
executor: chief
perfil: padrao
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [implantacao, funcoes, competencia-decisoria]
effect: read
integrations: []
---

# Testar cobertura de atores

Aplica o Actor Coverage Gate (PG-GA-04-02) e o Field Function Coverage Gate
(PG-GA-05-01) ao first loop, antes do build: confere se as funções
institucionais estão cobertas por pessoas do cliente, quem concede access, o que
exige humano Orison e o que a Umbrella codifica, e preenche o cartão de Actor
Coverage.

Origem: PG-GA-04-02, DC-GA-074, MAP-GA-04-C, F-GA-04-05, F-GA-04-06 e
F-GA-04-27, em `~/Palantir/conversao/dr-04.md`; PG-GA-05-01, DC-GA-094,
DC-GA-097, MAP-GA-05-C e F-GA-05-04 a 08, em `~/Palantir/conversao/dr-05.md`;
PG-GC-10-04 (item 1), F-GC-10-05 e DC-GC-10-002, em
`~/Palantir/conversao/dr-10.md`; decisão provisória do Nobel em 06-12-2026, item
3 da Fila em `~/Orison/Tatico/marketplace-design/AGENTS.md`.

Linguagem: operator, adoption, outcome e SME são CANDIDATO no Léxico; FDE é
TRADUZIDO como Field System e não aparece como papel.

## Entradas

| Entrada                                  | Origem           | Obrigatória |
| ---------------------------------------- | ---------------- | ----------- |
| Loop e First Loop Contract               | deployment       | sim         |
| Pessoas do cliente e o papel de cada uma | Nobel ou cliente | sim         |

## Pré-condições

- `kb/campo/implantacao/concepts/cobertura-institucional.md`,
  `kb/campo/implantacao/concepts/nivel-de-uso.md`,
  `kb/campo/funcoes/concepts/cliente-humano-sistema.md` e o cartão
  `artefatos/templates/implantacao/actor-coverage.md` lidos nesta sessão.

## Execução

Os dois gates rodam juntos por decisão do Nobel em 21-10-2026 (mesmo momento,
mesmas entradas) e entregam resultados separados.

### Actor Coverage (PG-GA-04-02)

Responda às quatro perguntas do gate, com a evidência de cada resposta:

1. Sponsorship coberto?
2. Operational ownership coberto?
3. Data/semantic authority coberta?
4. Operator identificado?

A cobertura pode ser uma pessoa do cliente em vários papéis; função órfã é
blocker explícito. As quatro funções pertencem ao cliente ou à instituição-alvo:
a Orison facilita discovery, formaliza meaning, constrói artifacts e aconselha,
mas **não substitui Sponsor, Operational Owner, Data/Semantic Authority nem
Operator** (regra do gate, F-GA-04-27). Authority to buy não implica access,
semantic authority nem workflow authority sobre o Operational Workflow
(F-GA-04-06). Sponsor e operador ouvidos na pré-venda da DR-07 (DC-GC-07-004,
DC-GC-07-026, `testar-pre-venda`) não substituem esta cobertura, que vem antes
do build.

Para cada ator que usará a tela, preencha a seção Nível de uso do cartão com
pessoa e função, nível 1, 2 ou 3, aparelho principal, tarefas do loop e suas
exceções, e evidência da classificação. Observe tarefa real no aparelho de
trabalho; registre resultado, dificuldades e conhecimento demonstrado. Se faltar
evidência, registre nível PENDENTE e obtenha observação; não infira pelo cargo
ou por autodeclaração. A authority identifica decisões e ações permitidas, não
determina familiaridade nem nível. Para nível 1, confira que a entrega cobre
também as exceções pertinentes, como devolver, corrigir e pedir ajuda. Siga o
guia de nível de uso e mantenha a classificação interna.

### Field Function Coverage (PG-GA-05-01)

Responda às sete perguntas do gate, cada uma com resposta própria e evidência:

1. Quem no cliente concede access?
2. Quem legitima meaning?
3. Quem possui operational authority?
4. Quem será operator/adopter?
5. Que ambiguidade exige humano Orison?
6. Que trabalho é codificável/assistível pela Umbrella?
7. Quem responde por engineering outcome?

Função institucional órfã **não pode ser preenchida pela Orison** (regra do
gate). Access é customer-owned: a instituição concede consent, credentials,
network/data rights e disponibilidade de pessoas (F-GA-05-04). O builder propõe
meaning; o semantic owner do cliente legitima (F-GA-05-05).

### PG-GC-10-04 · item 1 (DR-10)

O Ownership and Outcome Gate da DR-10 roda repartido nas tasks do deployment e
da promoção
(`kb/conselho/competencia-decisoria/concepts/ownership-e-outcome.md`). Aqui roda
o item 1, com resultado próprio:

1. O cliente escolheu owner operacional e semântico e operator reais?

O principal do cliente legitima acesso, semântica, operação, adoção e validação
de outcome (F-GC-10-05); dono de função não é necessariamente dono de decisão
(DC-GC-10-002 · CONVERTER · REFINAR). Falha do gate: declarar sucesso ou
promoção por preferência do Builder. Regra local: a resposta usa as linhas do
Actor Coverage como evidência, mas pergunta se foi o cliente quem escolheu;
owner apontado pela Orison responde NÃO.

### Regras locais, não da fonte

- As perguntas 2 a 4 do PG-GA-05-01 podem citar como evidência a linha do Actor
  Coverage, mas cada uma tem resposta própria: o gate da DR-05 não declara
  "operational authority" igual a Operational Owner, nem operator/adopter igual
  a Operator.
- Access sem pessoa do cliente é função órfã e blocker, como as quatro do Actor
  Coverage.
- As perguntas 5 a 7 são da Orison: a 5 nomeia a ambiguidade e quem a trata, a 6
  classifica o trabalho pela Codifiability Frontier (A–E, DC-GA-095) e a 7
  nomeia quem responde pelo engineering outcome. Resposta vazia nelas é
  pendência da Orison, não função institucional órfã, mas o resultado do Field
  Function Coverage é BLOCKER (pendência da Orison: ...) até ela ser resolvida.
  A pergunta 5 aceita "nenhuma ambiguidade identificada", com a justificativa;
  não invente ambiguidade para preencher.
- Função atribuída à Elpis conta como órfã. Função atribuída a alguém da Orison
  conta como órfã num cliente externo.
- Loop interno: a Orison é a instituição-alvo, e o Nobel pode cobrir funções,
  cada uma declarada. Quem prepara a proposta não a legitima na mesma função.
  Esta regra vale para todas as tasks e cartões da implantação.
- Registre, para cada decisão ou evidência já dada, quem a deu e em que função.
- Candidato a script, depois da primeira execução manual conferida: as cinco
  linhas do cliente preenchidas (as quatro funções e access) e nenhuma pessoa da
  Orison fora do loop interno.

## Critérios de aceite

- [ ] As quatro funções do Actor Coverage têm pessoa do cliente com evidência,
      ou estão ÓRFÃS.
- [ ] As sete perguntas do Field Function Coverage têm resposta própria, com
      evidência ou marcadas sem resposta.
- [ ] Nenhuma função do cliente ocupada pela Orison passou como coberta.
- [ ] Os dois resultados são COBERTO ou BLOCKER, e o cartão está preenchido.
- [ ] O item 1 do PG-GC-10-04 tem resposta própria, SIM ou NÃO, com evidência.
- [ ] Cada ator que usará a tela tem nível ou PENDENTE, aparelho, tarefas,
      exceções e evidência registrados no cartão.

## Saída

Na resposta, neste formato:

```text
Loop: ...
Sponsor: ... | ÓRFÃ · Operational Owner: ... | ÓRFÃ
Data/Semantic Authority: ... | ÓRFÃ · Operator: ... | ÓRFÃ
Decisões já dadas: decisão → pessoa (função)
Actor Coverage: COBERTO | BLOCKER (funções órfãs: ...)
Field Function Coverage:
  1 Access: ... | ÓRFÃ · 2 Meaning: ... | ÓRFÃ
  3 Operational authority: ... | ÓRFÃ · 4 Operator/adopter: ... | ÓRFÃ
  5 Ambiguidade para humano Orison: ... (quem trata)
  6 Codificável/assistível pela Umbrella: ... (classe A–E)
  7 Engineering outcome: ... | PENDENTE DA ORISON
Field Function Coverage: COBERTO | BLOCKER (órfãs: ... | pendência da Orison: ...)
PG-GC-10-04 · item 1 · owners e operator escolhidos pelo cliente: SIM | NÃO (quem escolheu)
```

Depois, o cartão `actor-coverage.md` preenchido.

## Falhas conhecidas

| Falha                                    | Resposta                               |
| ---------------------------------------- | -------------------------------------- |
| "O dono da empresa assinou, então cobre" | Assinar não cobre meaning nem operação |
| A Orison valida o meaning "por enquanto" | Órfã; a Orison formaliza, não legitima |
| Exigir quatro pessoas distintas          | Uma pessoa pode cobrir várias funções  |
| Operator definido como "a equipe"        | Nomeie quem usa                        |
| "A Orison consegue o acesso"             | Access é do cliente; órfã              |
| Tudo marcado como codificável            | Classe por trabalho; D/E só delegados  |
