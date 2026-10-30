# Account Economics · {conta}

Cartão da DR-07 (DC-GC-07-016, DC-GC-07-017, DC-GC-07-024, MC-GC-07-09,
MAP-GC-07-D). Um por conta, conservado ao longo da relação: cada revisão
(`tasks/comercial/venda/revisar-conta.md`, PG-GC-07-05) acrescenta linhas do
período, sem apagar as anteriores. Account é TRADUZIDO no Léxico (unidade
comercial); outcome e adoption são CANDIDATO.

## Tarifa interna

| Campo                  | Valor                                                                 |
| ---------------------- | --------------------------------------------------------------------- |
| Tarifa interna da hora | {R$/h} · provisória até a DR-12, declarada pelo Nobel em {DD-MM-AAAA} |
| Origem da demanda      | {canal ou fonte da conta}                                             |

Toda linha calculável tem a mesma chave: loop, horizonte (realizado ou
projetado) e período (mês ou intervalo). Receita de um período nunca se divide
por horas de outro.

## Horas Founder por etapa

| Loop   | Horizonte · período | Etapa (chave do script)                | Horas |
| ------ | ------------------- | -------------------------------------- | ----- |
| {loop} | {qual} · {período}  | Originação e prospecção (originacao)   | {h}   |
| {loop} | {qual} · {período}  | Descoberta (descoberta)                | {h}   |
| {loop} | {qual} · {período}  | Closing (closing)                      | {h}   |
| {loop} | {qual} · {período}  | Checkpoint de viabilidade (checkpoint) | {h}   |
| {loop} | {qual} · {período}  | Build ou campo (build)                 | {h}   |
| {loop} | {qual} · {período}  | SUSTAIN (sustain)                      | {h}   |
| {loop} | {qual} · {período}  | DEEPEN (deepen)                        | {h}   |

## Dinheiro do período

| Loop   | Horizonte · período                 | Caixa recebido | Receita alocável | Custos não-Founder | Burden recorrente |
| ------ | ----------------------------------- | -------------- | ---------------- | ------------------ | ----------------- |
| {loop} | {realizado · projetado} · {período} | {R$}           | {R$}             | {R$}               | {R$/mês}          |

Caixa não é receita nem lucro: as duas colunas ficam separadas.

## Contribuição (MAP-GC-07-D)

| Loop   | Horizonte · período | Margem pré-Founder | Custo-sombra Founder | Contribuição econômica | Por hora Founder                 |
| ------ | ------------------- | ------------------ | -------------------- | ---------------------- | -------------------------------- |
| {loop} | {qual} · {período}  | {receita − custos} | {horas × tarifa}     | {margem − sombra}      | {margem ÷ horas · NÃO SE APLICA} |

Realizado e projetado em linhas separadas, sempre do mesmo período que as horas.
O custo Founder entra uma vez só. Comparar a contribuição por hora com a tarifa
interna. A conta roda em `scripts/comercial/calcular-contribuicao.py`: o
condutor executa e registra aqui o comando e a saída de cada chave; a
`revisar-conta` confere.

## Carteira

| Campo                                | Valor                             |
| ------------------------------------ | --------------------------------- |
| Horas mensais de SUSTAIN desta conta | {h}                               |
| Capacidade remanescente da carteira  | {h} · teto DR-12                  |
| Lente (Acquire · Expand · Scale)     | {diagnóstico, não estágio de CRM} |

## Revisões

| Data         | SUSTAIN verdadeiro | DEEPEN         | LEARN             | Responsável por renewal e semântica |
| ------------ | ------------------ | -------------- | ----------------- | ----------------------------------- |
| {DD-MM-AAAA} | {sim · não: qual}  | {par · nenhum} | {padrão · nenhum} | {pessoa}                            |
