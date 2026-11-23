# CRM comercial

> **Propósito**: acompanhar contas, contatos e oportunidades do CRM próprio.
>
> **Fonte**: decisão do Nobel e estrutura do CRM no Notion, 20-11-2026.
>
> **Validado em**: 20-11-2026, documental e offline.

- [Referência rápida](quick-reference.md) para chaves, fluxo e gates.
- [Adaptador Notion CRM](references/notion-crm.md) para esquema, interfaces e
  fronteira.
- [Resend](references/resend.md) e
  [estado de envio](patterns/estado-de-envio-orison.md) para consulta por ID.
- [Hostinger Mail API](references/hostinger-mail.md) e
  [caixa comercial](patterns/caixa-comercial-orison.md) para leitura,
  organização e preparação de mensagens.

## Uso por agente

O operador-crm lê esta KB sob demanda. O arquiteto-ativos mantém a conexão, o
esquema esperado e a barreira do adaptador. A task de ativação comprova o
alcance efetivo e registra a evidência no contrato do binding.

As referências de e-mail foram conferidas documentalmente em 23-11-2026. Cada
conexão segue pendente até o gate próprio no runtime `claude`.
