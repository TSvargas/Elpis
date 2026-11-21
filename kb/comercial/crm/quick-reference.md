# CRM comercial — referência rápida

> **Atualizado**: 20-11-2026.
>
> **Fonte**: Nobel, decisão de 20-11-2026, e a estrutura do CRM no Notion.

- O CRM acompanha contas, contatos, pipeline e próximas ações da Orison. A
  decisão da unidade Problem × Account e os gates seguem no Git, no
  [recorte de venda](../venda/quick-reference.md). Contato, Descoberta,
  Proposta, Caixa recebido e Encerrada são estados operacionais.
- Conta usa CNPJ com 12 posições alfanuméricas e dois DVs. Contato usa email sem
  espaços nas pontas e em minúsculas, e relaciona a conta pelo CNPJ.
  Oportunidade relaciona a conta e usa conta × problema para reconciliar a
  criação. Alterações da oportunidade usam seu ID.
- Contato guarda a base legal determinada para o tratamento. Da API Places
  persiste só o `place_id`; telefone do Google Maps via Apify entra em Contas
  (decisão do Nobel em 21-11-2026). Evidências pessoais ficam no workspace
  autorizado.
- Confira `notion-crm` no contrato de integrações antes de operar. Use o
  adaptador tipado com a conexão interna e siga a task do resultado desejado.
- Antes de repetir uma escrita, confira a chave e a leitura de volta. Resultado
  indeterminado vai ao Nobel. A reversão, quando aplicável, é manual.
