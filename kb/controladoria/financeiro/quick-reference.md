# Referência rápida de financeiro

**Fonte**: decisão do Nobel em 20-11-2026 e documentação oficial do Asaas v3.

Conta própria Orison. Use a chave dedicada do binding `asaas-controladoria` para
cobranças, recorrência, NFS-e, extrato e saldo. O Asaas pede cliente existente
na cobrança e na assinatura. Valide o pagador no painel e use seu `cus_…`; o
cadastro continua no painel nesta versão.

## Leitura

Após `python3 scripts/controladoria/asaas.py`, use `listar-cobrancas`,
`consultar-cobranca ID`, `listar-assinaturas`, `consultar-assinatura ID`,
`listar-notas`, `consultar-nota ID`, `consultar-saldo` ou `consultar-extrato`.
Listas aceitam `--offset` e `--limite`. As três listas de recursos aceitam
`--referencia`. O extrato aceita `--inicio` e `--fim` em AAAA-MM-DD.

## Manifesto de operação

`operacao`, `alvo` e `dados` são obrigatórios. Em criação, `alvo` é a referência
externa estável. Alteração, emissão de nota existente e cancelamento usam ID
remoto e `estado` da consulta detalhada.

| Operação                                                                   | Dados                                                                                                                                                                                                    |
| -------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `emitir-cobranca`                                                          | `customer`, `billingType`, `value`, `dueDate`, `description` opcional                                                                                                                                    |
| `alterar-cobranca`                                                         | `billingType`, `value`, `dueDate`, `description` opcional                                                                                                                                                |
| `criar-assinatura`                                                         | `customer`, `billingType`, `value`, `nextDueDate`, `cycle`, `description` opcional                                                                                                                       |
| `alterar-assinatura`                                                       | Ao menos um entre `billingType`, `value`, `nextDueDate`, `cycle` e `description`                                                                                                                         |
| `agendar-nota`                                                             | Um entre `customer` e `payment`, `serviceDescription`, `observations`, `value`, `deductions`, `effectiveDate`, `municipalServiceName`, um entre `municipalServiceId` e `municipalServiceCode`, e `taxes` |
| `emitir-nota`, `cancelar-nota`, `cancelar-cobranca`, `cancelar-assinatura` | Objeto vazio `{}`                                                                                                                                                                                        |

Valores monetários em BRL com até dois decimais. Datas em AAAA-MM-DD.
`billingType` aceita BOLETO, PIX e UNDEFINED, e CREDIT_CARD na cobrança avulsa.
Use checkout hospedado no Asaas. `taxes` exige `retainIss` booleano e `iss`,
`pis`, `cofins`, `csll`, `inss`, `ir` em números, conforme configuração
conferida pelo responsável fiscal. A rota cobre o caso fiscal simples com
serviço municipal previamente configurado. Alteração de assinatura vale para
cobranças futuras. A emissão antecipada de nota já agendada e o cancelamento
fiscal podem processar de forma assíncrona.

Estornos e transferências são feitos no painel. Trate recusa, rate limit,
timeout ou pós-condição ausente como motivo para reconciliar antes de nova
intenção.
