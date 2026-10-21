---
id: testar-admissao-object
version: v3
agents: [ontologista]
requires_tasks: []
kb_domains: [ontologia]
effect: read
integrations: []
argument-hint: "[Object Type proposto e o loop que o motiva]"
---

# Testar admissão de Object Type

Aplica o Object Admission Gate (PG-GA-03-01) a um Object Type proposto e diz se
ele entra na Ontology agora ou se ainda não deve ser modelado, preenchendo o
cartão de Object Type.

Origem: PG-GA-03-01, DC-GA-049, DC-GA-050, DC-GA-066, F-GA-03-04, F-GA-03-05,
F-GA-03-21 e F-GA-03-22, em `~/Palantir/conversao/dr-03.md`; F-GA-04-04 e
DC-GA-073, em `~/Palantir/conversao/dr-04.md`.

Linguagem: Object, Object Type, Property e Link são CANDIDATO no Léxico; não
usar "objeto" para qualquer registro interno da Orison.

## Entradas

| Entrada                                    | Origem           | Obrigatória |
| ------------------------------------------ | ---------------- | ----------- |
| Object Type proposto                       | Nobel ou agente  | sim         |
| Loop de decisão ou Action que o motiva     | Nobel ou agente  | sim         |
| Fontes onde a entidade já aparece          | documentos       | não         |
| Quem legitima o significado na instituição | Nobel ou cliente | não         |

## Pré-condições

- `kb/engenharia/ontologia/concepts/linguagem-primitiva.md` lido nesta sessão.
- Cartão `artefatos/templates/ontologia/object-type.md` aberto.
- Material de cliente fica onde está: cite o path, não copie dado de cliente
  para fora da resposta.

## Execução

Responda às seis perguntas do gate, com a evidência de cada resposta:

1. Qual loop de decisão ou Action precisa dessa representação?
2. Que entidade ou evento real ele representa?
3. Que identity/key permanece estável no lifecycle?
4. Que Properties são necessárias ao loop, e quais são só curiosidade?
5. Que Links alteram decisão ou Action?
6. Quem tem legitimidade semântica para validar o significado?

Sem loop ou sem semantic owner: **NÃO MODELAR AINDA** (regra do gate). Contexto
da fonte: a Ontology cresce por loop (F-GA-03-21); digital twin completo não é
requisito (F-GA-03-22); modelar a empresa inteira é DESCARTAR (DC-GA-066);
Object Type ≠ Object (F-GA-03-04); filename, título e path são labels, não chave.
No deployment, a DR-04 faz disso regra operacional: só o que o first loop exige,
expandindo por failure ou pelo próximo loop (F-GA-04-04, DC-GA-073); a pergunta
1 aponta para o First Loop Contract quando ele existe.

Regras locais, não da fonte: preencha o cartão de Object Type com as respostas;
campo sem evidência fica `SEM EVIDÊNCIA`. ADMITIR exige evidência nas perguntas
1 (loop), 2 (entidade ou evento), 3 (chave estável, DC-GA-050) e 6 (semantic
owner); as perguntas 4 e 5 podem ficar parciais, marcadas no cartão. Faltando
1, 2, 3 ou 6, o veredito é NÃO MODELAR AINDA, com o que demonstrar. ADMITIR diz
que o gate não barra; a validação do significado é do semantic owner, e o
cartão registra se ela está PENDENTE.

## Critérios de aceite

- [ ] As seis perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] O veredito é exatamente um: ADMITIR ou NÃO MODELAR AINDA; ADMITIR tem
      evidência nas perguntas 1, 2, 3 e 6.
- [ ] O cartão de Object Type está preenchido, com Properties que o loop usa
      separadas das que são curiosidade.
- [ ] A chave proposta não é nome, título nem path.

## Saída

Na resposta, neste formato, seguido do cartão preenchido:

```text
Object Type: ...
1 Loop: ...
2 Entidade ou evento real: ...
3 Chave estável: ...
4 Properties do loop / curiosidade: ...
5 Links que mudam decisão ou Action: ...
6 Semantic owner: ... (validação PENDENTE | feita em DD-MM-AAAA)
Veredito: ADMITIR | NÃO MODELAR AINDA — o que falta
```

## Falhas conhecidas

| Falha                                     | Resposta                                  |
| ----------------------------------------- | ----------------------------------------- |
| "Vamos precisar disso um dia"             | Sem loop: NÃO MODELAR AINDA               |
| Modelar todas as entidades da empresa     | DC-GA-066: só o que o loop usa            |
| Chave é o nome ou o título                | Label mutável; procure identidade estável |
| Semantic owner é "a Orison"               | Legitimidade é da instituição dona        |
| Property só porque o sistema tem a coluna | Curiosidade fica de fora                  |
