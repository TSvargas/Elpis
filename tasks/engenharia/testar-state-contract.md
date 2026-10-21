---
id: testar-state-contract
version: v1
subtopico: ontologia
agents: [revisor-de-arquitetura]
requires_tasks: []
kb_domains: [ontologia]
effect: read
integrations: []
argument-hint: "[Property ou state material e o Object Type a que pertence]"
---

# Testar State Contract

Aplica o State Contract Gate (PG-GA-03-02) a uma Property ou state material,
preenche o cartão de State Contract e diz o que falta para ele estar completo.

Origem: PG-GA-03-02, DC-GA-051, DC-GA-058, F-GA-03-06, F-GA-03-07, F-GA-03-20
e F-GA-03-24, em `~/Palantir/conversao/dr-03.md`.

Linguagem: State, Property e Provenance são CANDIDATO no Léxico; "State
Contract" é contract técnico, não o Contract jurídico.

## Entradas

| Entrada                                    | Origem           | Obrigatória |
| ------------------------------------------ | ---------------- | ----------- |
| Property ou state e o Object Type          | Nobel ou agente  | sim         |
| Sistemas de onde o dado vem                | documentos       | não         |
| Quem responde pelo dado e pelo significado | Nobel ou cliente | não         |

## Pré-condições

- `kb/engenharia/ontologia/concepts/estado-e-fonte.md` lido nesta sessão.
- Cartão `artefatos/templates/ontologia/state-contract.md` aberto.
- Credencial só por nome de variável; não consulte sistema externo para
  descobrir valores.

## Execução

Responda às nove perguntas do gate, com a evidência de cada resposta:

1. O que significa?
2. Quem é o **semantic owner** que legitima esse significado?
3. De onde vem o dado?
4. Quem ou qual sistema é **data/source authority** quando há conflito factual?
5. Qual freshness é necessária?
6. Quem pode escrever?
7. Onde a mudança deve pousar?
8. Como a divergência técnica será detectada e reconciliada?
9. Que eventos exigem **revalidação semântica**, mesmo sem divergência técnica?

Contexto da fonte: o estado não é fonte de verdade universal, e canon
documental não é estado operacional (DC-GA-051); data owner e semantic owner
são direitos distintos, e consistência técnica não detecta semantic drift
(F-GA-03-24). Os campos do cartão são os da DC-GA-058.

Além das nove perguntas, a DC-GA-058 pede três campos que o gate não pergunta:
identity/key do Object, provenance e read path. A authoritative source entra
"quando aplicável".

Regras locais, não da fonte: COMPLETO exige evidência em todos os campos da
DC-GA-058, ou seja, nas nove perguntas mais identity/key, provenance e read
path; authoritative source pode ser NÃO APLICÁVEL, com justificativa. Faltando
qualquer um, o veredito é INCOMPLETO, com a lista do que levantar. Semantic owner
e data/source owner iguais é possível, mas é declarado, não presumido.

## Critérios de aceite

- [ ] As nove perguntas e os campos identity/key, provenance, read path e
      authoritative source têm resposta com evidência ou estão marcados sem
      resposta (ou NÃO APLICÁVEL justificado, só para authoritative source).
- [ ] Semantic owner e data/source owner aparecem em campos separados.
- [ ] Há ao menos um gatilho de revalidação semântica ou a marca SEM
      EVIDÊNCIA.
- [ ] O veredito é COMPLETO ou INCOMPLETO, e o cartão está preenchido.

## Saída

Na resposta, neste formato, seguido do cartão preenchido:

```text
State: Object Type.Property
1 Significado: ...
2 Semantic owner: ...
3 Fonte: ...
4 Data/source authority: ...
5 Freshness: ...
6 Quem escreve: ...
7 Onde pousa: ...
8 Reconciliação técnica: ...
9 Gatilhos de revalidação semântica: ...
Identity/key: ... · Provenance: ... · Read path: ... · Authoritative source: ...
Veredito: COMPLETO | INCOMPLETO — o que levantar
```

## Falhas conhecidas

| Falha                                      | Resposta                                   |
| ------------------------------------------ | ------------------------------------------ |
| "O sistema X é a fonte de verdade" de tudo | Fonte granular, por Property (F-GA-03-07)  |
| Semantic owner = dono do sistema           | Direitos distintos; declare os dois        |
| Sem gatilho de revalidação                 | Consistência técnica não prova significado |
| Freshness "tempo real" sem motivo          | Peça a decisão que exige essa freshness    |
