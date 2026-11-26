# Outcome Evidence · {loop}

Cartão da DR-04 (DC-GA-083, MAP-GA-04-G, PG-GA-04-07, F-GA-04-26). Conferido por
`tasks/campo/implantacao/testar-outcome.md`. A parte "Antes do live" é
preenchida antes do First Loop Live e é item do `testar-prontidao-live`. Outcome
e adoption são CANDIDATO no Léxico.

## Antes do live

| Campo             | Valor                                                |
| ----------------- | ---------------------------------------------------- |
| Métrica           | {o que se mede}                                      |
| Baseline          | {valor}                                              |
| Medida em         | {DD-MM-AAAA}, antes do First Loop Live               |
| Método e fonte    | {como e de onde}                                     |
| Success threshold | {valor}, copiado do First Loop Contract              |
| Horizonte         | {quando será julgado}                                |
| Acordado por      | {pessoa · função · DD-MM-AAAA HH:MM, antes do build} |

## Depois do live

| Elo                                 | Valor e evidência                        |
| ----------------------------------- | ---------------------------------------- |
| Intervention                        | {o que entrou em operação, desde quando} |
| Adoption / use                      | {veredito do `adoption-evidence`}        |
| Changed behavior / action           | {o que mudou na decisão ou na ação}      |
| After metric                        | {valor · DD-MM-AAAA}                     |
| Time window                         | {período observado}                      |
| Confounders, counterfactual quality | {o que mais pode explicar a mudança}     |
| Attribution confidence              | {nível declarado e por quê}              |

## Comparação

| Campo                 | Valor                                                                                                                                                         |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Resultado × threshold | {after metric × threshold acordado}                                                                                                                           |
| Claim econômico       | {NÃO HÁ · efeito da métrica de `calcular-valor-problema.py reconciliar`, em reais e, quando houver, em horas, separados, com rótulo e evidência proporcional} |
| Veredito técnico      | {VALIDADO · FALSIFICADO · EVIDÊNCIA INSUFICIENTE}                                                                                                             |
| Validação do cliente  | {pessoa · função · DD-MM-AAAA · PENDENTE}                                                                                                                     |

O threshold não se redefine depois de observado o resultado; testimonial não
entra como evidência (DC-GA-089). O veredito técnico é parecer da Orison; o
outcome só está validado com a validação do cliente (DC-GC-10-007, DR-10).

## Proveniência do cartão

- Fontes consultadas: {sistemas, relatórios, medições}
- Preenchido por / em: {quem} · {DD-MM-AAAA}
- Dados fictícios: {NÃO · SIM, quais}
