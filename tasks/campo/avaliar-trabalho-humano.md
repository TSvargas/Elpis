---
id: avaliar-trabalho-humano
version: v1
agents: [revisor-de-doutrina]
requires_tasks: []
kb_domains: [doutrina]
effect: read
integrations: []
argument-hint: "[atividade humana repetida num deployment ou na operação]"
---

# Avaliar trabalho humano

Aplica o Human Work Accumulation Test (PG-GA-01-04) a uma atividade humana e diz
se ela é trabalho humano legítimo que permanece, ou se tem parte repetível que
vira candidate signal para codificação.

Origem: PG-GA-01-04, DC-GA-017, F-GA-01-09 e MAP-GA-01-D, em
`~/Palantir/conversao/dr-01.md`.

## Entradas

| Entrada                                     | Origem          | Obrigatória |
| ------------------------------------------- | --------------- | ----------- |
| Atividade humana e onde ela acontece        | Nobel ou agente | sim         |
| Quantas vezes se repetiu e com que variação | registros       | não         |

## Pré-condições

- `kb/conselho/doutrina/concepts/software-e-trabalho-humano.md` lido nesta
  sessão.

## Execução

1. Esta atividade humana resolve access, meaning, authority, trust, judgment ou
   adoption?
2. Há parte repetível ou invariante?
3. Essa parte pode ser formalizada sem perder legitimidade ou contexto?
4. Se sim, vira candidate signal para as DR-05/06; se não, permanece trabalho
   humano local legítimo.

Avalie por parte: decomponha a atividade e dê um veredito para cada parte
nomeada. A mesma atividade pode ter uma parte que permanece humana (a aprovação,
por exemplo) e outra candidata (a preparação). Sem evidência para decidir uma
parte, marque SEM EVIDÊNCIA.

O objetivo não é zero humanos, e repetição sozinha não promove nada: o sinal é
candidato, e a decisão de promoção é governada pelas DR-05/06.

Linguagem: adoption é CANDIDATO no Léxico, termo do Gate sem tradução Orison
aprovada.

## Critérios de aceite

- [ ] As três perguntas têm resposta com evidência.
- [ ] Cada parte nomeada tem veredito: CANDIDATE SIGNAL, PERMANECE HUMANO ou SEM
      EVIDÊNCIA, com o motivo.
- [ ] Nenhuma atividade de authority ou meaning do cliente foi marcada para
      codificação sem dizer como a legitimidade se preserva.

## Saída

Na resposta, neste formato:

```text
Atividade: ...
Parte: {nome da parte}   (uma por parte)
  1 Resolve: access | meaning | authority | trust | judgment | adoption | nenhum
  2 Parte repetível: ...
  3 Formalizável sem perder legitimidade: sim | não — por quê
  Veredito: CANDIDATE SIGNAL (DR-05/06) | PERMANECE HUMANO | SEM EVIDÊNCIA
```

## Falhas conhecidas

| Falha                                  | Resposta                                   |
| -------------------------------------- | ------------------------------------------ |
| "Repetiu dez vezes, vamos automatizar" | Repetição não basta; avalie invariante     |
| Atividade é a aprovação do cliente     | Authority do cliente permanece humana      |
| Parte invariante clara e sem contexto  | CANDIDATE SIGNAL; promoção é outra decisão |
