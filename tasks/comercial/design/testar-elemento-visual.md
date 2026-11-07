---
id: testar-elemento-visual
version: v2
agents: [revisor-design]
requires_tasks: []
kb_domains: [design, venda]
effect: read
integrations: []
argument-hint: "[elemento visual proposto: componente, efeito, motion, ícone, template ou ativo, com o problema que resolve e as horas previstas]"
---

# Testar elemento visual

Aplica o gate de simplicidade e reuso antes de criar um componente, efeito,
movimento, ícone, template ou ativo visual que o Orison Design System v4.7 não
tem: diz que incerteza ele elimina, se o DS ou algo mais simples já resolve,
quanto custa em horas Founder, se serve com a mesma semântica a várias
superfícies e se há gatilho que justifique a complexidade. Passou, o elemento
vai como rodada de aprovação no DS; nunca direto aos tokens.

Origem: `kb/comercial/design/concepts/custo-de-design.md`, com as seções
Components, Motion e Icons de `kb/comercial/design/references/design-system.md`
(`DESIGN.md` v4.7.0).

## Entradas

| Entrada                                        | Origem          | Obrigatória |
| ---------------------------------------------- | --------------- | ----------- |
| O elemento proposto e a referência de onde vem | Nobel ou agente | sim         |
| A incerteza do comprador ou do operador        | Nobel           | sim         |
| Horas previstas para fazer e para manter       | Nobel           | sim         |
| Superfícies em que seria usado                 | Nobel           | sim         |
| Direitos de uso, se vier de terceiro           | Nobel           | se houver   |

## Pré-condições

- Quem conduz rodou `python3 scripts/comercial/sincronizar-design-system.py` e a
  cópia está igual à origem; divergente, o veredito avisa e cita a versão da
  origem.
- `kb/comercial/design/concepts/custo-de-design.md` lido nesta sessão e o
  catálogo do DS conferido na seção correspondente do `design-system.md`.
- Este gate não cria nem altera o DS; a mudança segue
  `kb/comercial/design/patterns/mudar-o-design-system.md` e é decisão do Nobel.
- A hora do Founder segue a tarifa interna provisória da venda até a DR-12.

## Execução

Responda às seis perguntas do gate, com a evidência de cada uma:

1. Que incerteza do comprador ou do operador o elemento realmente elimina?
2. Existe alternativa mais simples no DS (componente, padrão, ícone) ou em
   texto, ícone ou diagrama já existente?
3. O custo inicial e o de manutenção em horas Founder estão registrados?
4. O elemento serve com a mesma semântica à proposta, ao mock, ao produto e ao
   suporte?
5. A evidência a favor é observação, inferência, hipótese ou outcome?
6. Há gatilho que justifique a complexidade adicional?

Falha: ADIAR o elemento ou usar a alternativa simples.

Confira também:

- Elemento de outro design system só entra como componente isolado, com
  requisito, teste e direitos; o sistema inteiro, nunca.
- Movimento comunica transição de estado, continuidade, progresso ou conclusão;
  menu, dica e popover não se movem; entrada de página, cascata e hero
  cinematográfico ficam fora; movimento reduzido torna tudo instantâneo.
- Cor, tamanho e raio só por token existente; valor novo é rodada no DS.

Regras:

- NÃO na 1, ou SIM na 2, encaminha para ADIAR ou para a alternativa simples.
- Sem as horas da 3, o veredito não é PROSSEGUIR.
- PROSSEGUIR quer dizer levar à rodada de aprovação, não implementar.

## Critérios de aceite

- [ ] As seis perguntas respondidas, com evidência.
- [ ] O catálogo do DS conferido na pergunta 2.
- [ ] Origem e direitos do elemento declarados.
- [ ] O veredito tem gatilho objetivo quando é ADIAR.

## Saída

Na resposta, neste formato:

```text
Elemento: ... · Referência: ... · Direitos: ... · DS: v{versão da cópia}
1 Incerteza eliminada: ...
2 Alternativa mais simples: NENHUMA | {qual, com a seção do DS}
3 Horas: ... h para fazer · ... h/mês para manter
4 Reuso com a mesma semântica: {superfícies} | SÓ UMA
5 Evidência: OBSERVAÇÃO | INFERÊNCIA | HIPÓTESE | OUTCOME
6 Gatilho: {qual} | NENHUM
Veredito: PROSSEGUIR PARA RODADA (mínimo) | USAR {alternativa} | ADIAR ({gatilho})
```

## Falhas conhecidas

| Falha                                     | Resposta                          |
| ----------------------------------------- | --------------------------------- |
| "Fica mais premium" como razão            | Pergunta 1; que incerteza resolve |
| Animação de entrada em toda seção         | Movimento só para estado          |
| Importar a tabela inteira de outro DS     | Componente isolado, com direitos  |
| Ícone novo para o que um rótulo diz       | Pergunta 2; usar o texto          |
| Componente que o DS já tem com outro nome | Pergunta 2; usar o do DS          |
| Cor nova "só nesta tela"                  | Token existente ou rodada no DS   |
