---
id: testar-revalidacao
version: v1
agents: [ontologista]
requires_tasks: []
kb_domains: [ontologia, implantacao]
effect: read
integrations: []
argument-hint: "[loop em deployment e o que mudou na instituição ou no uso]"
---

# Testar revalidação semântica

Aplica o Semantic Revalidation Gate (PG-GA-04-08) a um loop em deployment: diz
se algum gatilho reabre o meaning, quem é o semantic owner que valida e se a
mudança é material para a Ontology.

Origem: PG-GA-04-08, DC-GA-088, MC-04-003 e F-GA-04-20, em
`~/Palantir/conversao/dr-04.md`; gatilhos do State Contract em DC-GA-058
(`~/Palantir/conversao/dr-03.md`).

Linguagem: State e SME são CANDIDATO no Léxico; workflow vai qualificado.

## Entradas

| Entrada                                                         | Origem                     | Obrigatória |
| --------------------------------------------------------------- | -------------------------- | ----------- |
| Loop, State Contracts e semantic owner nomeado                  | deployment                 | sim         |
| O que mudou: processo, regra, owner, fonte, exceção ou feedback | Nobel, operator ou sistema | sim         |

## Pré-condições

- `kb/campo/implantacao/concepts/representacao-e-logica.md` e
  `kb/engenharia/ontologia/concepts/estado-e-fonte.md` lidos nesta sessão.

## Execução

Reabra o meaning quando houver, com a evidência de cada um:

1. process change;
2. policy, rule ou threshold change;
3. troca de semantic owner;
4. mudança material de source ou data contract;
5. exceção recorrente que contradiz o model;
6. feedback do operator indicando mismatch entre model e realidade.

O semantic owner valida; a Orison e a Umbrella formalizam a atualização (regra
do gate). No deployment, o semantic owner e os gatilhos precisam estar nomeados
(DC-GA-088).

Regras locais, não da fonte:

- Os gatilhos são os do State Contract de cada Property ou state afetado
  (`testar-state-contract`); esta task confere se algum ocorreu e não mantém
  uma lista paralela.
- Cobre mudança institucional sem Action técnica. Quando há Action externa, a
  parte técnica é do `testar-reconciliacao`.
- Mudança material de schema, significado ou Action vai para o
  `testar-mudanca-ontology`; esta task não a decide.
- Com REVALIDAR, liste os State Contracts, os pareceres e os registros do loop
  que dependem do significado afetado. Eles ficam PARECER DESATUALIZADO para a
  `testar-prontidao-live` e não sustentam claim até o semantic owner validar e o
  gate de origem reconferir. O bloqueio alcança só o trecho afetado.
- Threshold, no gatilho 2, é o threshold operacional das regras do domínio
  (F-GA-04-10), não o success threshold do loop, que não muda depois do
  resultado (leitura local).
- Semantic owner não nomeado, ocupado pela Elpis ou por alguém da Orison num
  cliente externo, é blocker: veredito SEM OWNER. No loop interno, a Orison é a
  instituição-alvo e a função vem declarada.

## Critérios de aceite

- [ ] Os seis gatilhos foram conferidos, com evidência.
- [ ] O semantic owner está nomeado, do lado do cliente, ou o veredito é SEM
      OWNER.
- [ ] O veredito é REVALIDAR, SEM GATILHO ou SEM OWNER, com o encaminhamento.

## Saída

Na resposta, neste formato:

```text
Loop: ... · Semantic owner: pessoa (função) | NÃO NOMEADO
Gatilhos: 1 ... 6 → ocorreu | não (evidência)
State Contracts afetados: ...
Pendentes até revalidar: pareceres e registros que dependem do significado
Veredito: REVALIDAR (com quem, o quê) | SEM GATILHO | SEM OWNER
Encaminhar: testar-mudanca-ontology (se material) | testar-reconciliacao (se técnica) | nenhum
```

## Falhas conhecidas

| Falha                                     | Resposta                                   |
| ----------------------------------------- | ------------------------------------------ |
| Dados sincronizados, então meaning ok     | Consistência técnica não prova significado |
| A Orison redefine o termo sozinha         | Formaliza; quem valida é o semantic owner  |
| Exceção tratada caso a caso, sem registro | Recorrente: gatilho 5                      |
| Lista própria de gatilhos nesta task      | Use os do State Contract                   |
