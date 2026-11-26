# Paid Handoff · {conta} · {First Loop}

Cartão da DR-07 (PG-GC-07-03, PG-GC-07-04, DC-GC-07-011, DC-GC-07-012,
DC-GC-07-023). Um por oportunidade, da proposta ao checkpoint de viabilidade.
Conferido por `tasks/comercial/venda/testar-fechamento.md` (seções 1 a 4) e
`tasks/comercial/venda/testar-viabilidade.md` (seção 5). Paid-first é TRADUZIDO
no Léxico; outcome e operator são CANDIDATO.

## 1. Objeto econômico (F-GC-07-05)

Preencha o valor do problema quando houver estimativa. A apresentação de só o
máximo ou de uma promessa de resultado bloqueia o fechamento.

| Campo                       | Valor                                                                                           |
| --------------------------- | ----------------------------------------------------------------------------------------------- |
| Problema e primeira decisão | {o que o First Loop muda}                                                                       |
| Valor do problema           | {base e faixa · período · rótulo · data, da `estimar-valor-problema`}                           |
| Horas da equipe             | {base e faixa em horas · período · rótulo · data; valoração não é caixa; nunca somada ao valor} |
| Economic buyer              | {pessoa · função}                                                                               |
| Sponsor                     | {pessoa · função}                                                                               |
| Operador ouvido             | {pessoa · DD-MM-AAAA} · ou motivo, risco e plano                                                |
| Boundary de implantação     | {o que entra e o que fica fora}                                                                 |
| Deliverables                | {quais}                                                                                         |
| Preço                       | {implantação · recorrência · infraestrutura}                                                    |
| Horas Founder estimadas     | {por etapa}                                                                                     |

## 2. Antes de assinar ou cobrar (PG-GC-07-03)

Quando houver estimativa, use o bloco "Para proposta e contrato" para preencher
a métrica, o método da baseline e os confundidores. O condutor pactua a janela
comparável e a registra neste quadro.

| Item                              | Cláusula ou evidência                                           |
| --------------------------------- | --------------------------------------------------------------- |
| First Loop e escopo preliminar    | {onde no instrumento}                                           |
| Condições de acesso e colaboração | {quais}                                                         |
| Fórmula ou critério de sucesso    | {métrica relativa à baseline; o valor se fixa no checkpoint}    |
| Método de medir a baseline        | {qual, por quem}                                                |
| Janela e confundidores            | {janela comparável da baseline · confundidores}                 |
| Fallback de inviabilidade         | {redirecionar · crédito} · elegibilidade, valor, prazo, limites |
| Pagamento inicial                 | {substancial ou majoritário · prazo}                            |
| Owner do checkpoint               | {pessoa}                                                        |
| Boundary de technical stewardship | {o que a Orison mantém}                                         |
| Responsabilidades institucionais  | {o que o cliente concede: access, meaning, authority, adoption} |

## 3. Relógios comerciais (DC-GC-07-012)

| Marco          | Data         | Evidência                            |
| -------------- | ------------ | ------------------------------------ |
| CONTATO        | {DD-MM-AAAA} | {sponsor e operador ouvidos}         |
| PROPOSTA       | {DD-MM-AAAA} | {versão enviada}                     |
| CAIXA RECEBIDO | {DD-MM-AAAA} | {recebimento confirmado, não fatura} |

Fatos auxiliares, sem virar relógio: Signed {DD-MM-AAAA} · Invoiced
{DD-MM-AAAA}. Os cinco marcos de delivery ficam no First Loop Contract.

## 4. Exceções

| Exceção ao paid-first (DC-GC-07-006) ou ao data-before-contract (DC-GC-07-005) | Aprovação (`tratar-excecao`) |
| ------------------------------------------------------------------------------ | ---------------------------- |
| {qual · NENHUMA}                                                               | {Nobel · DD-MM-AAAA}         |

## 5. Checkpoint de viabilidade (depois do caixa, antes do build)

| Campo                              | Valor                                                   |
| ---------------------------------- | ------------------------------------------------------- |
| Access e credentials legitimados   | {quais, concedidos por quem}                            |
| Data/Semantic Authority            | {pessoa · função}                                       |
| Operational Owner                  | {pessoa · função}                                       |
| Baseline medida                    | {valor · período · fonte}                               |
| Dados: disponibilidade e qualidade | {confirmados · lacunas}                                 |
| Elicitação fresca, sem o mock      | {quando, com quem}                                      |
| Threshold relativo à baseline      | {valor} · ratificado por {pessoa · função · DD-MM-AAAA} |
| Veredito                           | {VIÁVEL · INVIÁVEL · PENDENTE}                          |
| Fallback aplicado                  | {NÃO SE APLICA · redirecionar · crédito}                |
| Horas Founder no checkpoint        | {h}                                                     |

Nenhum VIÁVEL sem threshold relativo ratificado: o threshold do First Loop é
fixado aqui, não espera a DR-12. VIÁVEL: o threshold e quem o ratificou vão ao
First Loop Contract (`artefatos/templates/implantacao/first-loop-contract.md`),
e a baseline ao Outcome Evidence.
