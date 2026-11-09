---
id: testar-vertical
version: v3
agents: [revisor-arquitetura]
requires_tasks: []
kb_domains: [arquitetura, ciclo-de-vida]
effect: read
integrations: []
argument-hint: "[vertical ou offering proposta e o que ela precisa fazer]"
---

# Testar composição vertical

Aplica o Vertical Composition Gate (PG-GA-02-03) a uma vertical ou offering
nova e decompõe o que ela reutiliza, o que é de domínio, o que é binding e o que
é do cliente, dizendo se algum componente exige arquitetura nova.

Origem: PG-GA-02-03, MC-02-005, DC-GA-032, DC-GA-042 e MAP-GA-02-C, em
`~/Palantir/conversao/dr-02.md`; DC-GA-126, MAP-GA-06-C, MC-06-005 e
F-GA-06-13, em `~/Palantir/conversao/dr-06.md`.

Linguagem: offering, customer-specific artifact e configuration são CANDIDATO;
"core" é termo aposentado e "platform" é REJEITADO, ambos só citados;
application é NÃO TRADUZIDO. Workflow na decomposição vai qualificado
(Operational ou Execution).

## Entradas

| Entrada                                       | Origem          | Obrigatória |
| --------------------------------------------- | --------------- | ----------- |
| A vertical ou offering e o problema que serve | Nobel ou agente | sim         |
| Componentes previstos                         | Nobel ou agente | não         |
| Mecanismos que já existem na Orison           | Elpis           | não         |

## Pré-condições

- `kb/engenharia/arquitetura/concepts/composicao-vertical.md` e
  `kb/engenharia/ciclo-de-vida/concepts/escopos.md` lidos nesta sessão.

## Execução

Responda às cinco perguntas do gate, com a evidência de cada resposta:

1. Que mecanismos compartilhados existentes ela reutiliza?
2. O que é específico de domínio e reutilizável?
3. O que é integration binding?
4. O que é legitimamente específico do cliente?
5. Há componente que realmente exige arquitetura nova? Se sim, aplique
   `tasks/engenharia/arquitetura/testar-camada.md` a esse componente.

Distribua cada componente nas peças finais do MAP-GA-06-C: shared Orison
mechanisms, domain patterns, customer instantiation (semantics, rules, Actions,
authority config), external bindings e applications/Operational Workflows.
Componente sem lugar é o candidato da pergunta 5.

Regras da fonte que entram na leitura:

- Vertical não cria novo "core" por padrão; pode continuar unidade comercial
  ou de domain packaging, não mini-plataforma independente (DC-GA-032).
- O catálogo de verticais não define os limites internos do sistema; é
  hipótese comercial até as DR-07/09 (DC-GA-042, HP-GA-012). A DR-07 não vende
  vertical genérica como unidade soberana: a unidade vendida é o First Loop
  dentro de Problem × Account (DC-GC-07-001).
- Vertical = composição, versão final: `Shared Mechanisms + Domain Pattern +
  Customer Instantiation + External Bindings + Applications/Workflows`
  substitui de vez a vertical como "Foundry temático" ou mini-"platform"
  (DC-GA-126, MAP-GA-06-C); a vertical organiza uma composição e não cria novo
  "core". Applications e workflows customer-specific (a fonte não qualifica)
  podem compor shared mechanisms sem fork (MC-06-005).
- Elevar um artifact do cliente a Domain Pattern pede o Domain Pattern Gate
  antes (PG-GA-06-05).

Regras locais, não da fonte: as peças provisórias do MAP-GA-02-C (domain
pattern/semantics, domain logic/action patterns) cedem às finais do
MAP-GA-06-C, que a DR-02 anunciava. A peça diz o escopo, não o lifecycle:
quem mantém cada componente sai da `classificar-artifact`, e um componente
proposto como Domain Pattern é possível pattern até passar a fase 2 da
`testar-promocao`. O gate começa pelos mecanismos **existentes**. Se a
pergunta 1 cita mecanismos que já existem, com path ou registro, a composição é
DEMONSTRADA; se a decomposição é plausível mas o inventário do que existe não
foi mostrado, ela é PROPOSTA, e a resposta diz o que levantar. Falta de
inventário nunca demonstra necessidade de camada nova: EXIGE NOVA CAMADA só com
um componente que, com evidência, não cabe em nenhuma peça. DEMONSTRADA
demonstra a composição e o inventário; não valida o lifecycle de cada
componente nem a prontidão de um loop.

## Critérios de aceite

- [ ] As cinco perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] Todo componente previsto está numa peça do MAP-GA-06-C ou marcado sem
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
Decomposição (MAP-GA-06-C): peça → componentes
Veredito: COMPOSIÇÃO DEMONSTRADA | COMPOSIÇÃO PROPOSTA | EXIGE NOVA CAMADA → testar-camada
A levantar (se PROPOSTA): ...
```

## Falhas conhecidas

| Falha                                    | Resposta                                     |
| ---------------------------------------- | -------------------------------------------- |
| Vertical tratada como produto próprio    | Decompor; o nome comercial não é arquitetura |
| Tudo vira "específico do cliente"        | Separar o reutilizável de domínio            |
| Componente sem lugar vira camada direto  | Passa antes pelo `testar-camada`             |
| Domain Pattern declarado na decomposição | Possível pattern até a fase 2 da promoção    |
| Sem inventário do que já existe          | COMPOSIÇÃO PROPOSTA, nunca camada nova       |
