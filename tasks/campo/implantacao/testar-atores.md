---
id: testar-atores
version: v1
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [implantacao]
effect: read
integrations: []
argument-hint: "[loop e as pessoas do cliente envolvidas]"
---

# Testar cobertura de atores

Aplica o Actor Coverage Gate (PG-GA-04-02) antes do build: confere se as quatro
funções institucionais estão cobertas por pessoas do cliente e preenche o
cartão de Actor Coverage.

Origem: PG-GA-04-02, DC-GA-074, MAP-GA-04-C, F-GA-04-05, F-GA-04-06 e
F-GA-04-27, em `~/Palantir/conversao/dr-04.md`.

Linguagem: operator e adoption são CANDIDATO no Léxico.

## Entradas

| Entrada                                  | Origem           | Obrigatória |
| ---------------------------------------- | ---------------- | ----------- |
| Loop e First Loop Contract               | deployment       | sim         |
| Pessoas do cliente e o papel de cada uma | Nobel ou cliente | sim         |

## Pré-condições

- `kb/campo/implantacao/concepts/cobertura-institucional.md` e o cartão
  `artefatos/templates/implantacao/actor-coverage.md` lidos nesta sessão.

## Execução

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
(F-GA-04-06).

Regras locais, não da fonte:

- Função atribuída à Elpis conta como órfã. Função atribuída a alguém da Orison
  conta como órfã num cliente externo.
- Loop interno: a Orison é a instituição-alvo, e o Nobel pode cobrir funções,
  cada uma declarada. Quem prepara a proposta não a legitima na mesma função.
  Esta regra vale para todas as tasks e cartões da implantação.
- Registre, para cada decisão ou evidência já dada, quem a deu e em que função.
- Candidato a script, depois da primeira execução manual conferida: as quatro
  linhas preenchidas e nenhuma pessoa da Orison fora do loop interno.

## Critérios de aceite

- [ ] As quatro funções têm pessoa do cliente com evidência, ou estão ÓRFÃS.
- [ ] Nenhuma função ocupada pela Orison passou como coberta.
- [ ] O veredito é COBERTO ou BLOCKER, e o cartão está preenchido.

## Saída

Na resposta, neste formato:

```text
Loop: ...
Sponsor: ... | ÓRFÃ · Operational Owner: ... | ÓRFÃ
Data/Semantic Authority: ... | ÓRFÃ · Operator: ... | ÓRFÃ
Decisões já dadas: decisão → pessoa (função)
Veredito: COBERTO | BLOCKER (funções órfãs: ...)
```

Depois, o cartão `actor-coverage.md` preenchido.

## Falhas conhecidas

| Falha                                    | Resposta                               |
| ---------------------------------------- | -------------------------------------- |
| "O dono da empresa assinou, então cobre" | Assinar não cobre meaning nem operação |
| A Orison valida o meaning "por enquanto" | Órfã; a Orison formaliza, não legitima |
| Exigir quatro pessoas distintas          | Uma pessoa pode cobrir várias funções  |
| Operator definido como "a equipe"        | Nomeie quem usa                        |
