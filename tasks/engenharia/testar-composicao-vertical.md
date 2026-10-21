---
id: testar-composicao-vertical
version: v1
subtopico: arquitetura
agents: [revisor-de-arquitetura]
requires_tasks: []
kb_domains: [arquitetura]
effect: read
integrations: []
argument-hint: "[vertical ou offering proposta e o que ela precisa fazer]"
---

# Testar composição vertical

Aplica o Vertical Composition Gate (PG-GA-02-03) a uma vertical ou offering
nova e decompõe o que ela reutiliza, o que é de domínio, o que é binding e o que
é do cliente, dizendo se algum componente exige arquitetura nova.

Origem: PG-GA-02-03, MC-02-005, DC-GA-032, DC-GA-042 e MAP-GA-02-C, em
`~/Palantir/conversao/dr-02.md`.

Linguagem: offering, customer-specific artifact e configuration são CANDIDATO;
"core" é termo aposentado e "platform" é REJEITADO, ambos só citados;
application é NÃO TRADUZIDO. Workflow na decomposição vai qualificado
(Operational ou Execution).

## Entradas

| Entrada                                       | Origem          | Obrigatória |
| --------------------------------------------- | --------------- | ----------- |
| A vertical ou offering e o problema que serve | Nobel ou agente | sim         |
| Componentes previstos                         | Nobel ou agente | não         |
| Mecanismos que já existem na Orison           | Elpis, OrisonOS | não         |

## Pré-condições

- `kb/engenharia/arquitetura/concepts/composicao-vertical.md` lido nesta
  sessão.

## Execução

Responda às cinco perguntas do gate, com a evidência de cada resposta:

1. Que mecanismos compartilhados existentes ela reutiliza?
2. O que é específico de domínio e reutilizável?
3. O que é integration binding?
4. O que é legitimamente específico do cliente?
5. Há componente que realmente exige arquitetura nova? Se sim, aplique
   `tasks/engenharia/testar-nova-camada.md` a esse componente.

Distribua cada componente nas peças do MAP-GA-02-C: shared Orison mechanisms,
domain pattern/semantics, integration bindings, domain logic/action patterns,
applications/workflows (cada workflow como Operational ou Execution Workflow)
e customer instantiation. Componente sem lugar é o candidato da pergunta 5.

Regras da fonte que entram na leitura:

- Vertical não cria novo "core" por padrão; pode continuar unidade comercial
  ou de domain packaging, não mini-plataforma independente (DC-GA-032).
- O catálogo de verticais não define os limites internos do sistema; é
  hipótese comercial até as DR-07/09 (DC-GA-042, HP-GA-012).
- Os nomes e a divisão final `shared × domain × customer` são da DR-06: a
  decomposição aqui é provisória.

Regra local, não da fonte: o gate começa pelos mecanismos **existentes**. Se a
pergunta 1 cita mecanismos que já existem, com path ou registro, a composição é
DEMONSTRADA; se a decomposição é plausível mas o inventário do que existe não
foi mostrado, ela é PROPOSTA, e a resposta diz o que levantar. Falta de
inventário nunca demonstra necessidade de camada nova: EXIGE NOVA CAMADA só com
um componente que, com evidência, não cabe em nenhuma peça.

## Critérios de aceite

- [ ] As cinco perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] Todo componente previsto está numa peça do MAP-GA-02-C ou marcado sem
      lugar.
- [ ] O veredito é exatamente um: COMPOSIÇÃO DEMONSTRADA, COMPOSIÇÃO PROPOSTA
      ou EXIGE NOVA CAMADA.
- [ ] COMPOSIÇÃO PROPOSTA lista o inventário a levantar; EXIGE NOVA CAMADA
      aponta o componente e a evidência.

## Saída

Na resposta, neste formato:

```text
Vertical / offering: ...
1 Mecanismos compartilhados reutilizados: ...
2 Domínio reutilizável: ...
3 Integration bindings: ...
4 Específico do cliente, legítimo: ...
5 Exige arquitetura nova: não | sim — componente: ...
Decomposição (MAP-GA-02-C): peça → componentes
Veredito: COMPOSIÇÃO DEMONSTRADA | COMPOSIÇÃO PROPOSTA | EXIGE NOVA CAMADA → testar-nova-camada
A levantar (se PROPOSTA): ...
```

## Falhas conhecidas

| Falha                                     | Resposta                                       |
| ----------------------------------------- | ---------------------------------------------- |
| Vertical tratada como produto próprio     | Decompor; o nome comercial não é arquitetura   |
| Tudo vira "específico do cliente"         | Separar o reutilizável de domínio              |
| Componente sem lugar vira camada direto   | Passa antes pelo `testar-nova-camada`          |
| Nome final das peças cobrado agora        | Provisório até a DR-06                         |
| Sem inventário do que já existe           | COMPOSIÇÃO PROPOSTA, nunca camada nova         |
