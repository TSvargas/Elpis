---
id: testar-mudanca-ontology
version: v1
subtopico: ontologia
agents: [revisor-de-arquitetura]
requires_tasks: []
kb_domains: [ontologia]
effect: read
integrations: []
argument-hint: "[mudança de schema, significado ou Action, e o que ela afeta]"
---

# Testar mudança na Ontology

Aplica o Ontology Change Gate (PG-GA-03-07) a uma mudança de schema,
significado ou Action, preenche o cartão de Mudança e diz se ela pode seguir
como mudança controlada simples.

Origem: PG-GA-03-07, DC-GA-061, DC-GA-062, MC-03-006 e F-GA-03-17, em
`~/Palantir/conversao/dr-03.md`.

Linguagem: Object e Action seguem os estados do Léxico (CANDIDATO e TRADUZIDO);
Ontology é TRADUZIDO, protocolo operacional.

## Entradas

| Entrada                                   | Origem          | Obrigatória |
| ----------------------------------------- | --------------- | ----------- |
| A mudança e o cartão que ela altera       | Nobel ou agente | sim         |
| Objects, Functions e Actions que dependem | deployment      | não         |

## Pré-condições

- `kb/engenharia/ontologia/concepts/historico-e-ciclo-de-vida.md` lido nesta
  sessão.
- Cartão `artefatos/templates/ontologia/mudanca.md` aberto.

## Execução

Responda às sete perguntas do gate, com a evidência de cada resposta:

1. Que loop exige a mudança?
2. Quem é o semantic owner?
3. Ela quebra Objects, Functions ou Actions existentes?
4. Como testar?
5. Quem aprova, conforme o risco?
6. Como observar regressão?
7. Que deprecation ou migração é realmente necessária?

Tooling de branch ou proposal só nasce se este gate não puder ser cumprido com
mudança controlada simples (regra do gate); a maquinaria completa de governança
de mudança é ADIAR (DC-GA-062, gatilho: primeiro caso em que mudança direta
controlada não é segura ou reversível o suficiente). Localize a mudança no
lifecycle v0 (DC-GA-061).

Regras locais, não da fonte:

- Sem loop ou sem semantic owner (perguntas 1 e 2): NÃO SEGUIR.
- Com loop e owner, mas sem evidência em alguma das perguntas 3 a 7: LEVANTAR
  ANTES, com a lista. Falta de levantamento não demonstra o gatilho da
  DC-GA-062.
- MUDANÇA SIMPLES exige evidência nas sete perguntas.
- GATILHO DA DC-GA-062 só quando, com as sete respondidas, a mudança direta
  controlada não é segura ou reversível o suficiente; vai ao Nobel e não cria
  tooling.

## Critérios de aceite

- [ ] As sete perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] A etapa do lifecycle v0 está indicada.
- [ ] O veredito é exatamente um: MUDANÇA SIMPLES, LEVANTAR ANTES, NÃO SEGUIR
      ou GATILHO DA DC-GA-062, e o cartão está preenchido.

## Saída

Na resposta, neste formato, seguido do cartão preenchido:

```text
Mudança: ...
1 Loop: ...
2 Semantic owner: ...
3 Quebra: ...
4 Teste: ...
5 Aprovação pelo risco: ...
6 Regressão: ...
7 Migração necessária: ...
Etapa do lifecycle: ...
Veredito: MUDANÇA SIMPLES | LEVANTAR ANTES | NÃO SEGUIR | GATILHO DA DC-GA-062
```

## Falhas conhecidas

| Falha                               | Resposta                            |
| ----------------------------------- | ----------------------------------- |
| Renomear "porque ficou mais bonito" | Sem loop: NÃO SEGUIR                |
| Mudança sem lista de dependentes    | LEVANTAR ANTES                      |
| Propor branch logo de saída         | Só se mudança simples não der conta |
| Migração de tudo "por garantia"     | Só a migração realmente necessária  |
