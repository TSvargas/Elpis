---
id: testar-doutrina
version: v1
subtopico: doutrina
agents: [revisor-de-doutrina]
requires_tasks: []
kb_domains: [doutrina]
effect: read
integrations: []
argument-hint: "[princípio declarado e onde ele aparece]"
---

# Testar doutrina

Aplica o Doctrine Reality Test (PG-GA-01-02) a um princípio declarado e diz se
ele é doutrina operacional ou narrativa e posicionamento.

Origem: PG-GA-01-02, DC-GA-010 e F-GA-01-01, em `~/Palantir/conversao/dr-01.md`.

## Entradas

| Entrada                                  | Origem          | Obrigatória |
| ---------------------------------------- | --------------- | ----------- |
| Princípio, na forma em que foi declarado | Nobel ou agente | sim         |
| Onde aparece e que decisões já tocou     | documentos      | não         |

## Pré-condições

- `kb/conselho/doutrina/concepts/doutrina-como-decisao.md` lido nesta sessão.

## Execução

Responda às cinco perguntas, com a evidência de cada resposta:

1. Qual decisão o princípio altera?
2. Que alternativa ele proíbe ou torna menos provável?
3. Que recurso ou custo a Orison aceita por ele?
4. **Qual evidência o falsifica ou exige reabri-lo?**
5. Como se saberá, depois, que ele deixou de governar comportamento?

Sem respostas suficientemente concretas, o princípio é narrativa ou
posicionamento, não doutrina operacional. Regra local: as respostas precisam
constar do princípio ou ser assumidas pelo responsável; condição sugerida pelo
executor vai como sugestão separada e não conta para o veredito. Princípio que é
instrução vigente do Nobel continua valendo: NARRATIVA diz o que falta para ele
virar doutrina operacional, não o revoga. Toda doutrina admitida carrega sua
própria condição de falsificação ou revisão. Um princípio é constitucional se
puder alterar seleção, alocação, arquitetura, recusa, prioridade ou horizonte
(F-GA-01-01).

## Critérios de aceite

- [ ] As cinco perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] O veredito é DOUTRINA ou NARRATIVA.
- [ ] DOUTRINA traz a condição de falsificação ou revisão.

## Saída

Na resposta, neste formato:

```text
Princípio: ...
1 Decisão que altera: ...
2 Alternativa que proíbe: ...
3 Custo aceito: ...
4 Evidência que falsifica ou reabre: ...
5 Sinal de que deixou de governar: ...
Veredito: DOUTRINA | NARRATIVA — o que falta, se NARRATIVA
```

## Falhas conhecidas

| Falha                                    | Resposta                                  |
| ---------------------------------------- | ----------------------------------------- |
| Princípio elegante, sem decisão ligada   | NARRATIVA; não entra na constituição      |
| Ninguém consegue dizer o que o falsifica | NARRATIVA até haver condição de revisão   |
| Princípio decidido pelo Nobel            | Entregue o veredito; a decisão é do Nobel |
