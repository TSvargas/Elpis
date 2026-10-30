# First Loop Contract · {loop}

Cartão da DR-04 (DC-GA-072, PG-GA-04-01, GP-GA-025). Conferido por
`tasks/campo/implantacao/testar-first-loop.md` e lido pelos gates seguintes. É
o registro do loop do começo ao fechamento. Operator, outcome, Object Type e
Property são CANDIDATO no Léxico; capability é NÃO TRADUZIDO.

## O loop (DC-GA-072)

| Campo                   | Valor                                                 |
| ----------------------- | ----------------------------------------------------- |
| Problem / decision      | {decisão concreta que o loop muda}                    |
| Operator                | {pessoa do cliente que usa}                           |
| Before state            | {estado observável hoje}                              |
| Desired state           | {mudança de estado desejada}                          |
| Necessary data          | {dados mínimos acessíveis no horizonte}               |
| Representação mínima    | {Object Types e Properties que o loop exige}          |
| Logic path              | {rules, Functions ou models que propõem}              |
| Operational action path | {quem ou que mecanismo muda o estado real}            |
| Authority               | {quem autoriza a mudança}                             |
| Adoption evidence       | {o que vai contar como uso real repetido}             |
| Outcome metric, horizon | {métrica e quando será observada}                     |
| Success threshold       | {mínimo que conta como sucesso}                       |
| Threshold acordado por  | {pessoa · função · DD-MM-AAAA HH:MM}                  |
| Início do build         | {DD-MM-AAAA HH:MM · evidência}; referência, não marco |

## Caminho até o estado real (DC-GA-078, MAP-GA-04-E)

| Campo           | Valor                                                                                      |
| --------------- | ------------------------------------------------------------------------------------------ |
| Forma           | {Action técnica · humano aprova → sistema executa · humano age por processo institucional} |
| Quem muda       | {ator ou mecanismo com authority}                                                          |
| Action Contract | {cartão da DR-03, se houver Action técnica · NÃO SE APLICA}                                |

## Mudança operacional mínima (DC-GA-079, PG-GA-04-04)

| Campo                               | Valor                  |
| ----------------------------------- | ---------------------- |
| O Operational Workflow atual basta? | {sim, preservar · não} |
| Passo causal que bloqueia           | {qual}                 |
| Menor mudança necessária            | {qual}                 |
| Quem aprova                         | {pessoa · função}      |

## Mapping Operational × Execution Workflow (DC-GA-080)

Só quando um Execution Workflow da Elpis ou da Umbrella toca o loop.

| Parte do Operational Workflow | Observa · recomenda · executa · fica humana | Authority envelope       |
| ----------------------------- | ------------------------------------------- | ------------------------ |
| {passo}                       | {qual}                                      | {quem, sob que contract} |

## Marcos (DC-GA-085)

| Marco            | Data         | Evidência |
| ---------------- | ------------ | --------- |
| Start            | {DD-MM-AAAA} | {qual}    |
| Foundation Ready | {DD-MM-AAAA} | {qual}    |
| First Loop Live  | {DD-MM-AAAA} | {qual}    |
| Adopted          | {DD-MM-AAAA} | {qual}    |
| Outcome Observed | {DD-MM-AAAA} | {qual}    |

## Blockers (DC-GA-087)

| Data         | Blocker | Technical · Institutional · Human | Tratamento |
| ------------ | ------- | --------------------------------- | ---------- |
| {DD-MM-AAAA} | {qual}  | {um ou mais}                      | {qual}     |

## Feedback e rework (F-GA-04-19)

Registrado quando acontece, não no fim. Quando o evento gera aprendizado, a
entrada do Field Learning Record (DR-05) aponta para esta linha.

| Data         | Tipo                                                                             | Origem | Tratamento | Gate reaberto   |
| ------------ | -------------------------------------------------------------------------------- | ------ | ---------- | --------------- |
| {DD-MM-AAAA} | {rejection · semantic correction · Action failure · adoption friction · outcome} | {quem} | {qual}     | {qual · nenhum} |

## Mudanças de escopo (DC-GA-076)

Change control simples; o threshold não muda depois de observado o resultado.

| Data         | Mudança | Motivo | Aprovada por      |
| ------------ | ------- | ------ | ----------------- |
| {DD-MM-AAAA} | {qual}  | {qual} | {pessoa · função} |

## Exceção de baseline (PG-GA-04-05)

{NÃO HÁ · decisão explícita de que o outcome não requer before/after: quem
decidiu, em que função, por quê, DD-MM-AAAA}

A exceção abre o live, não o outcome: sem baseline, o Outcome Gate fica em
EVIDÊNCIA INSUFICIENTE no elo 1. Como julgar o outcome nesse caso é tensão da
fonte (PG-GA-04-05 × PG-GA-04-07), levada ao Nobel; observação da conversão.

Em loop do percurso comercial privado da DR-07, o contrato traz antes do caixa a
fórmula de sucesso e o método da baseline; o valor do threshold se fixa no
checkpoint de viabilidade, relativo à baseline medida e ratificado pela
autoridade do cliente, antes do build (PG-GC-07-03, DC-GC-07-011, DC-GC-07-023).
Esse checkpoint vem do cartão `artefatos/templates/venda/paid-handoff.md`, e a
exceção acima não o dispensa (leitura da conversão).

## Operação depois do live (SUSTAIN, DC-GA-147)

Seção local, sem molde na fonte: amarra o ramo SUSTAIN aos registros que já
existem. Preenchida antes do First Loop Live e revista no encerramento do
Project.

| Campo                              | Valor                                       |
| ---------------------------------- | ------------------------------------------- |
| Quem acompanha a operação          | {pessoa · função · organização}             |
| Onde se observa a saúde operacional | {painel, relatório, rotina · SEM GATE NA FONTE} |
| Runbook                            | {path ou local}                             |
| Escalation                         | {caminho e quem responde}                   |
| Gatilho de reconciliação           | {Action externa · evento · rotina}          |
| Gatilhos de revalidação semântica  | {os que o `testar-revalidacao` listou}      |
| Steward técnico dos artifacts      | {cartão de classificação do loop}           |

## Fechamento (DC-GA-084)

| Campo              | Valor                                                             |
| ------------------ | ----------------------------------------------------------------- |
| Resultado          | {Outcome Validated · Hypothesis Falsified · Explicitly Abandoned} |
| Contra o threshold | {resultado observado × threshold acordado}                        |
| Learning           | {o que muda no próximo loop ou na capability}                     |
| Data               | {DD-MM-AAAA}                                                      |

## Proveniência do cartão

- Fontes consultadas: {paths, sistemas, entrevistas}
- Preenchido por / em: {quem} · {DD-MM-AAAA}
- Dados fictícios: {NÃO · SIM, quais}
