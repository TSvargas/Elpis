# Actor Coverage · {loop}

Cartão da DR-04 (DC-GA-074, MAP-GA-04-C, PG-GA-04-02, F-GA-04-27) e da DR-05
(PG-GA-05-01, DC-GA-094, DC-GA-097, MAP-GA-05-C), versão 3; a seção Nível de uso
segue a decisão provisória do Nobel de 06-12-2026. Conferido por
`tasks/campo/implantacao/testar-atores.md`. As funções do cliente pertencem ao
cliente ou à instituição-alvo; a Orison não ocupa nenhuma. Operator, adoption e
SME são CANDIDATO no Léxico.

## Funções do cliente

| Função                  | Pessoa do cliente | Papel na instituição | Evidência da cobertura | Estado           |
| ----------------------- | ----------------- | -------------------- | ---------------------- | ---------------- |
| Sponsor                 | {nome}            | {cargo ou papel}     | {como se sabe}         | {COBERTA · ÓRFÃ} |
| Operational Owner       | {nome}            | {cargo ou papel}     | {como se sabe}         | {COBERTA · ÓRFÃ} |
| Data/Semantic Authority | {nome}            | {cargo ou papel}     | {como se sabe}         | {COBERTA · ÓRFÃ} |
| Operator                | {nome}            | {cargo ou papel}     | {como se sabe}         | {COBERTA · ÓRFÃ} |

Uma pessoa pode cobrir várias funções. Função órfã é blocker explícito antes do
build.

## Quem deu cada decisão ou evidência

Regra local: o que o cliente decidiu ou forneceu, e em que função.

| Decisão ou evidência          | Pessoa | Função em que deu |
| ----------------------------- | ------ | ----------------- |
| {threshold, acesso, meaning…} | {nome} | {qual das quatro} |

## Funções de campo (PG-GA-05-01)

Cada pergunta tem resposta própria; as linhas 2 a 4 podem citar a tabela de cima
como evidência, sem declarar equivalência.

| Pergunta                            | Resposta                                                                       | Evidência      | Estado                 |
| ----------------------------------- | ------------------------------------------------------------------------------ | -------------- | ---------------------- |
| 1 Quem concede access               | {pessoa do cliente · o que concede: consent, credentials, rede/dados, pessoas} | {como se sabe} | {COBERTA · ÓRFÃ}       |
| 2 Quem legitima meaning             | {pessoa do cliente}                                                            | {como se sabe} | {COBERTA · ÓRFÃ}       |
| 3 Quem possui operational authority | {pessoa do cliente}                                                            | {como se sabe} | {COBERTA · ÓRFÃ}       |
| 4 Quem será operator/adopter        | {pessoa do cliente}                                                            | {como se sabe} | {COBERTA · ÓRFÃ}       |
| 5 Ambiguidade para humano Orison    | {qual · quem da Orison trata}                                                  | {como se sabe} | {DECLARADA · PENDENTE} |
| 6 Trabalho para a Umbrella          | {qual · classe A–E (DC-GA-095)}                                                | {como se sabe} | {DECLARADO · PENDENTE} |
| 7 Engineering outcome               | {quem da Orison responde}                                                      | {como se sabe} | {DECLARADO · PENDENTE} |

Função institucional órfã não pode ser preenchida pela Orison. As linhas 5 a 7
são da Orison; PENDENTE nelas é pendência da Orison, não função órfã.

## Nível de uso

Guia: `kb/campo/implantacao/concepts/nivel-de-uso.md`. Uma linha por ator que
usará a tela, classificado pela observação de uma tarefa real. O nível é interno
e não aparece para a pessoa; authority não determina o nível.

| Pessoa | Função ou papel   | Nível                  | Aparelho principal     | Tarefas do loop e exceções | Evidência da classificação      |
| ------ | ----------------- | ---------------------- | ---------------------- | -------------------------- | ------------------------------- |
| {nome} | {função ou papel} | {1 · 2 · 3 · PENDENTE} | {celular · computador} | {tarefas · exceções}       | {tarefa observada · DD-MM-AAAA} |

## O que a Orison faz neste loop

{elicitar, formalizar meaning, construir artifacts, aconselhar; nunca decidir
pelo cliente nem validar a própria representação, authority ou adoption}

## Proveniência do cartão

- Fontes consultadas: {entrevistas, documentos, organograma}
- Preenchido por / em: {quem} · {DD-MM-AAAA}
- Validado com o cliente por: {pessoa · função} · {DD-MM-AAAA} · ou PENDENTE
