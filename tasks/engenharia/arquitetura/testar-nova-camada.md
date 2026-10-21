---
id: testar-nova-camada
version: v1
agents: [revisor-de-arquitetura]
requires_tasks: []
kb_domains: [arquitetura]
effect: read
integrations: []
argument-hint: "[camada, módulo de topo ou sistema novo proposto e a constraint que o motiva]"
---

# Testar nova camada

Aplica o New Architecture Layer Gate (PG-GA-02-01) a uma proposta de camada,
módulo de topo ou sistema novo e diz se ela pode seguir para decisão ou se o
problema deve ser resolvido por composição do que já existe.

Origem: PG-GA-02-01, DC-GA-026, DC-GA-033, DC-GA-040, F-GA-02-02 e F-GA-02-10,
em `~/Palantir/conversao/dr-02.md`.

Linguagem: o gate da fonte fala em "platform/layer/top-level module";
"platform" é REJEITADO no Léxico e aparece só citado. Capability é NÃO
TRADUZIDO; use case e configuration são CANDIDATO.

## Entradas

| Entrada                                       | Origem          | Obrigatória |
| --------------------------------------------- | --------------- | ----------- |
| Proposta: a camada, o módulo ou o sistema     | Nobel ou agente | sim         |
| Constraint que motiva a proposta              | Nobel ou agente | sim         |
| Casos de uso ou domínios onde ela aparece     | documentos      | não         |
| Contracts e mecanismos que já existem         | Elpis, OrisonOS | não         |

## Pré-condições

- `kb/engenharia/arquitetura/concepts/sistema-convergente.md` lido nesta
  sessão.
- Sem constraint declarada, o veredito já é NÃO CRIAR: peça a constraint antes
  de seguir.

## Execução

Primeiro, o escopo: o gate vale para "platform", camada ou módulo de topo
(PG-GA-02-01). Regra local, não da fonte: proposta que não é nenhum dos três
(organização de pastas, nome, campo de registro) recebe NÃO APLICÁVEL antes das
perguntas e vai para `tasks/conselho/constituicao/testar-simplicidade.md` ou
`tasks/engenharia/arquitetura/testar-nome-fronteira.md`. NÃO APLICÁVEL não é recusa da
proposta.

Dentro do escopo, responda às cinco perguntas do gate, com a evidência de cada
resposta:

1. Qual constraint recorrente não cabe nos contracts existentes?
2. O problema aparece em mais de um use case ou domínio?
3. É impossível resolver por composição ou configuração sem distorcer as
   boundaries atuais?
4. A nova camada tem contract, owner e lifecycle próprios?
5. O benefício supera o custo de uma nova abstraction boundary?

Sem respostas fortes, **não criar a nova camada** (regra do gate). Regras
locais, não da fonte: resposta forte é a que cita evidência (caso, contract,
falha registrada); resposta sem evidência conta como fraca. NÃO CRIAR declara o
motivo: COMPOSIÇÃO, quando o problema cabe no que existe, ou EVIDÊNCIA
INSUFICIENTE, quando a proposta ainda não foi instruída. EVIDÊNCIA INSUFICIENTE
não revoga uma decisão já registrada de construir; diz o que apresentar para a
proposta passar.

Contexto da fonte que entra na leitura:

- Problema novo se resolve primeiro por composição; camada só depois de falha
  repetida dos contracts atuais (DC-GA-033). Uma falha única não basta.
- A Orison parte de um único sistema convergente; múltiplas "platforms" só com
  boundary operacional realmente independente (DC-GA-026).
- Proposta de taxonomia de vários sistemas de topo cai na DC-GA-040
  (DESCARTAR). Ela só reabre se surgir capability com runtime, lifecycle, users
  e operating boundary realmente independentes; diga se a proposta demonstra
  essa premissa.

PASSA não aprova nada: diz que o gate não barra a proposta, e a decisão é do
Nobel. O Simplicity Gate (`tasks/conselho/constituicao/testar-simplicidade.md`) continua
valendo para toda complexidade nova; este gate é o específico de camada.

## Critérios de aceite

- [ ] As cinco perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] O escopo foi conferido antes das perguntas; fora dele, NÃO APLICÁVEL com
      o encaminhamento.
- [ ] Dentro do escopo, o veredito é exatamente um: NÃO CRIAR ou PASSA.
- [ ] NÃO CRIAR traz o motivo (COMPOSIÇÃO ou EVIDÊNCIA INSUFICIENTE) e o
      caminho por composição ou o que falta apresentar.
- [ ] Proposta de vários sistemas de topo cita a DC-GA-040 e a premissa de
      reabertura.

## Saída

Na resposta, neste formato:

```text
Proposta: ...
Escopo: "platform", camada ou módulo de topo? sim | NÃO APLICÁVEL → task de destino
1 Constraint recorrente fora dos contracts: ...
2 Mais de um use case ou domínio: ...
3 Composição ou configuração impossível: ...
4 Contract, owner e lifecycle próprios: ...
5 Benefício × custo da nova boundary: ...
Veredito: NÃO CRIAR (COMPOSIÇÃO | EVIDÊNCIA INSUFICIENTE) | PASSA
Caminho por composição ou o que apresentar (se NÃO CRIAR): ...
DC-GA-040 (se taxonomia de sistemas de topo): premissa demonstrada? ...
```

## Falhas conhecidas

| Falha                                       | Resposta                                     |
| ------------------------------------------- | -------------------------------------------- |
| "A Palantir tem" como constraint            | Não é constraint da Orison; NÃO CRIAR        |
| Um caso só, sem recorrência                 | Pergunta 2 fraca; resolver por composição    |
| Owner é "a equipe" ou "o sistema"           | Pergunta 4 sem resposta                      |
| Proposta é organização de pasta ou de nomes | NÃO APLICÁVEL; encaminhe                     |
| Construção já decidida, ainda sem instrução | NÃO CRIAR por EVIDÊNCIA INSUFICIENTE         |
| O veredito depende de decisão do Nobel      | Entregue o veredito e encaminhe ao Nobel     |
