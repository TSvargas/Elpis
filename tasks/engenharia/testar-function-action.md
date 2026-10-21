---
id: testar-function-action
version: v1
subtopico: ontologia
agents: [revisor-de-arquitetura]
requires_tasks: []
kb_domains: [ontologia]
effect: read
integrations: []
argument-hint: "[operação, task, tool ou etapa a classificar]"
---

# Testar Function ou Action

Aplica o Function/Action Boundary Gate (PG-GA-03-03) a uma operação e diz se
ela é Function, que só lê, calcula e propõe, ou Action, que muta estado e
precisa de Action Contract.

Origem: PG-GA-03-03, DC-GA-052, MC-03-003, MAP-GA-03-C e F-GA-03-08, em
`~/Palantir/conversao/dr-03.md`.

Linguagem: Function e Action são TRADUZIDO no Léxico (Function propõe e nunca
muta; Action é a mutação técnica governada, não toda ação operacional); agent é
NÃO TRADUZIDO e não é o agente da Elpis.

## Entradas

| Entrada                                   | Origem          | Obrigatória |
| ----------------------------------------- | --------------- | ----------- |
| A operação e onde ela roda                | Nobel ou agente | sim         |
| O que ela lê e o que ela escreve, se algo | código ou task  | não         |

## Pré-condições

- `kb/engenharia/ontologia/concepts/function-e-action.md` lido nesta sessão.

## Execução

Responda às quatro perguntas do gate, com a evidência de cada resposta:

1. A operação apenas lê, calcula ou infere? Então é **Function**.
2. Ela muda estado operacional ou o mundo externo? Então é **Action**.
3. Se uma Function produz edits, eles continuam proposta até uma Action
   autorizada.
4. Nenhum agent ou tool ganha write implícito por conveniência.

Uma Action exige Action Contract: encaminhe para
`tasks/engenharia/testar-action-contract.md`.

Regras locais, não da fonte:

- Operação que mistura as duas coisas é dividida: a parte que calcula é
  Function e a que grava é Action. O veredito lista as partes. Classifique o
  trecho que de fato será executado; o arquivo inteiro pode ser DIVIDIR e um
  modo restrito dele, FUNCTION.
- Na Elpis, `effect: read` e `effect: write` aproximam a fronteira, mas não a
  provam: confira o que a operação faz de fato. As tasks de criação da Elpis são
  direct writes de engenharia (Git, diff, validador), não Ontology Actions;
  este gate mostra o que faltaria para tratá-las como Action.

## Critérios de aceite

- [ ] As quatro perguntas têm resposta com evidência.
- [ ] O veredito é FUNCTION, ACTION ou DIVIDIR, com as partes listadas.
- [ ] Todo write identificado aponta para o Action Contract que o governaria.

## Saída

Na resposta, neste formato:

```text
Operação: ...
1 Só lê, calcula ou infere: ...
2 Muda estado ou mundo externo: ... (o quê, onde)
3 Edits produzidos ficam como proposta até: ...
4 Write implícito encontrado: ...
Veredito: FUNCTION | ACTION → testar-action-contract | DIVIDIR (partes)
```

## Falhas conhecidas

| Falha                               | Resposta                                 |
| ----------------------------------- | ---------------------------------------- |
| Calcula e grava no mesmo passo      | DIVIDIR: Function + Action               |
| A tool tem permissão de escrita     | Permission não faz a operação ser Action |
| Function que grava "para facilitar" | Write implícito: separar em Action       |
| `effect: read` declarado, mas grava | Vale o que a operação faz                |
