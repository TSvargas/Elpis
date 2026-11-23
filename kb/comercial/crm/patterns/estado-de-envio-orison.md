# Estado de envio na Orison

> **Propósito**: associar estado de envio transacional à Conta ou Oportunidade
> pertinente por ID.
>
> **Confiança**: 0.90 para o procedimento aprovado e a validação documental.
>
> **Fonte**: ficha e recorte Resend da rodada `abstrair-cli-resend-261123`,
> decisão 2A de 19-11-2026 e decisões de 23-11-2026.
>
> **Validado em**: 23-11-2026, documental e offline.

## Quando usar

Consultar o estado de mensagem transacional ou solicitada já emitida por um
sistema da Orison. A primeira ativação de `resend-orison` é de leitura no
`claude`. A decisão 4A define a consulta por ID. A aprovação 5A vale para a
ficha da rodada, com a revisão de transporte da caixa aprovada em 1A.

## Implementação

1. Recuperar o ID em um registro de envio próprio já associado à Conta ou
   Oportunidade. Resolver correspondência ambígua antes de consultar ou
   registrar resultado.
2. Usar `consultar-estado-de-envio` quando o binding estiver DENTRO. O adaptador
   confere o domínio `envio.orison.com.br`, o time atestado e o remetente, na
   região `sa-east-1`.
3. Projetar ID, `last_event`, horário de criação e horário da observação. O
   horário de criação não é o horário da transição. Ausência de estado não
   comprova entrega. Registrar no CRM só pelas operações e chaves disponíveis em
   `registrar-crm`, sob a autoridade da task.

Domain Connect registrou DKIM e dois CNAME no subdomínio, observados em
23-11-2026. A caixa profissional na Hostinger recebe respostas via `Reply-To`.
Inbox, Receiving e webhook receptor do Resend ficam fora da ativação. A
implantação de um emissor exige autoridade própria. Aplicar cobertura contratual
a dados de clientes e conferir rastreamento antes do uso.

## Ver também

- [Referência Resend](../references/resend.md)
- [Caixa comercial](caixa-comercial-orison.md)
