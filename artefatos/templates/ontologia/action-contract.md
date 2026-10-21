# Action Contract · {nome da Action}

Cartão do Template v0 (DC-GA-053, PG-GA-03-04). Preenchido por
`tasks/engenharia/ontologia/testar-action-contract.md`. Action é a mutação técnica
governada; Function só propõe (DC-GA-052). Write-back e Audit são CANDIDATO no
Léxico.

## Alvo e efeito

| Campo                      | Valor                                       |
| -------------------------- | ------------------------------------------- |
| Target e state             | {Object Type, Property, sistema externo}    |
| Mudança de estado esperada | {de → para}                                 |
| Inputs                     | {parâmetros}                                |
| Preconditions              | {o que precisa ser verdade antes}           |
| Mutação proposta           | {o que muda na representação}               |
| Side effects               | {efeitos fora da representação · writeback} |
| Postcondition esperada     | {o que se observa depois}                   |

## Quem e com que direito

| Campo                      | Valor                                        |
| -------------------------- | -------------------------------------------- |
| Execution principal        | {humano, service identity, automação}        |
| Right ou authority exigida | {READ · PROPOSE · EXECUTE · APPROVE · ADMIN} |
| Authority Contract         | {cartão}                                     |

## Risco

| Campo                        | Valor                                                                       |
| ---------------------------- | --------------------------------------------------------------------------- |
| Reversibilidade              | {reversível · parcial · irreversível}                                       |
| Alcance                      | {estreito · amplo}                                                          |
| Tier pelo desenho            | {LOW · MEDIUM · HIGH · NÃO DEFINIDO}                                        |
| Writeback externo            | {sim: +1 tier · não}                                                        |
| Justificativa para não subir | {se houver writeback e o tier não subiu}                                    |
| Tier final                   | {LOW · MEDIUM · HIGH · NÃO DEFINIDO; +1 sobre HIGH mantém HIGH}             |
| Execução pelo tier           | {delegada + audit · agent propõe e humano aprova · humano decide e executa} |
| Delegação explícita em HIGH  | {quem delegou · evidência · ou NÃO HÁ}                                      |

## Audit e falha

| Campo                        | Valor                                                                              |
| ---------------------------- | ---------------------------------------------------------------------------------- |
| Audit, proporcional ao risco | {principal, proposal, authorization, versão, antes/depois, side effect, resultado} |
| Como observar as duas pontas | {leitura do sistema externo e da representação}                                    |
| Se divergir                  | {pending · compensar · escalar para quem}                                          |

## Proveniência do cartão

- Fontes consultadas: {paths, sistemas, entrevistas}
- Preenchido por / em: {quem} · {DD-MM-AAAA}
- Aprovado por: {quem} · {DD-MM-AAAA} · ou PENDENTE
