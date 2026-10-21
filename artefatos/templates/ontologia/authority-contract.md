# Authority Contract · {Action ou escopo}

Cartão do Template v0 (DC-GA-054, DC-GA-055, DC-GA-056, MAP-GA-03-D,
PG-GA-03-05). Preenchido por `tasks/engenharia/ontologia/testar-authority.md`. Authority
é contract composto; Permission é só uma parte. Permission, Object e Property
são CANDIDATO no Léxico.

## Legitimidade

| Campo                             | Valor                            |
| --------------------------------- | -------------------------------- |
| Quem legitima significado e regra | {pessoa ou papel da instituição} |
| Fonte dessa legitimidade          | {cargo, decisão, documento}      |

## Rights por principal

| Principal            | READ  | PROPOSE | EXECUTE | APPROVE | ADMIN |
| -------------------- | ----- | ------- | ------- | ------- | ----- |
| {humano}             | {s/n} | {s/n}   | {s/n}   | {s/n}   | {s/n} |
| {agent ou automação} | {s/n} | {s/n}   | {s/n}   | {s/n}   | {s/n} |

Agent é termo da fonte (NÃO TRADUZIDO): identidade de agente não é principal
por ter acesso a tools (DC-GA-057). "Onde vale" ocupa o lugar do environment
do MAP-GA-03-D, termo NÃO TRADUZIDO no Léxico, sem traduzi-lo.

## Scope e condições

| Campo                      | Valor                                                                                                                            |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Objects e Properties       | {quais}                                                                                                                          |
| Action types               | {quais}                                                                                                                          |
| Onde vale                  | {sistema, conta ou instância}                                                                                                    |
| Preconditions e thresholds | {condições do estado atual}                                                                                                      |
| Delegação por tier         | {LOW delegado · MEDIUM agent propõe e humano aprova · HIGH humano decide e executa, salvo delegação explícita: quem e evidência} |

## Credencial

| Campo                    | Valor                             |
| ------------------------ | --------------------------------- |
| Credencial técnica usada | {nome da variável, nunca o valor} |
| Scope da credencial      | {o que ela permite no sistema}    |
| Ceiling                  | {DENTRO · VIOLADO · PENDENTE}     |

O credential ceiling é constraint preservada da DR-03 e decisão da DR-05
(DC-GA-098): scope da credencial técnica ≤ scope delegado neste contract, para
todo uso, inclusive leitura. O engine não pode ser a única barreira contra
overreach; enforcement além do contract lógico é da DR-13.

## Proveniência do cartão

- Fontes consultadas: {paths, contratos, entrevistas}
- Preenchido por / em: {quem} · {DD-MM-AAAA}
- Validado por quem legitima: {quem} · {DD-MM-AAAA} · ou PENDENTE
