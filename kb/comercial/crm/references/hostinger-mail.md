# Hostinger Mail API — referência da caixa

> **Propósito**: delimitar leitura e organização da caixa pela Mail API.
>
> **Confiança**: 0.90 para inventário e OpenAPI. Entitlement efetivo pendente.
>
> **Fonte**: Hostinger Mail CLI v1.6.0, OpenAPI
> `4f0ab15c3c07b1250c414157a4ccc32d3d4b50b9`, inventário e classificação da
> rodada `abstrair-cli-resend-261123` de 23-11-2026.
> [Mail API](https://docs.hostinger.com/emails/mail-api.md) ·
> [Termos, seção 12](https://www.hostinger.com/legal/universal-terms-of-service-agreement).

## Transporte e identidade

O cliente HTTPS direto do adaptador usa `https://api.mail.hostinger.com`,
rejeita 3xx, ignora proxy e usa a cadeia TLS do sistema. A revisão de 23-11-2026
aprovou este transporte após ensaio offline. Na CLI v1.6.0, `http.Client{}` do
Go encaminhou `Authorization` em redirecionamento para subdomínio, outra porta
ou outro esquema. O token Bearer da Mail API tem ordem e caixas selecionadas.
`GET /api/v1/me` devolve `orderResourceId` e a lista de caixas alcançadas, com
`resourceId` e endereço. O cliente exige a ordem atestada e exatamente uma
caixa. Credencial de hospedagem e senha IMAP/SMTP têm outras finalidades.

## Operações e respostas

Sob `/api/v1/mailboxes/{mailboxResourceId}`, `GET /folders` lista caminhos e
`specialUse`. Na pasta, `GET /messages` e `POST /messages/search` paginam
metadados. `GET /messages/{uid}` devolve detalhe. Sufixos `/text`, `/source` e
`/attachments/{attachmentId}` entregam, respectivamente, JSON, RFC822 e bytes.
Detalhe, texto, fonte e anexo só entram como leitura com efeito incidental
conferido nas flags. Ensaio de 23-11-2026, numa mensagem de teste não lida e com
anexo: as quatro operações devolveram OK e não gravaram `\Seen` nem outra flag.
Repetir o ensaio quando a revisão da OpenAPI mudar. Preservar mídia bruta byte a
byte e verificar tamanho e hash no arquivo local.

- Marcação unitária usa PATCH por UID. Lote usa POST em `/messages/flags` e 207
  significa resultado misto. Conferir resultado de cada UID.
- Movimento usa POST em `/messages/{uid}/move` ou `/messages/move`. 204 confirma
  aceite sem corpo. Conferir as duas pastas, pois o UID pode mudar.
- Mutações de pastas, exclusão, spam, envio, webhooks, quota e administração de
  token ficam reservados. A revisão capturada não oferece endpoint público para
  gravar rascunho remoto.
- Limites da caixa são por janela móvel de 24 h e por sentido. A oferta Mail API
  contempla Starter, Standard e Premium. Entitlement, teto horário, uso e rate
  limit HTTP efetivos seguem pendentes. Em 429 observar `Retry-After` e
  reconciliar eventual escrita antes de tentar novamente. Os 90 req/min
  publicados pertencem à API de hospedagem.

A seção 12 dos termos exige consentimento prévio em comunicação comercial. A
autorização de enviar, responder ou encaminhar tem efeito em terceiros e exige
tratamento próprio. Consulte
[limites publicados](https://www.hostinger.com/support/4625828-parameters-and-limits-of-hostinger-email/)
e `PLANOS_SERVICOS.yaml#hostinger`, seção `mailbox`.
