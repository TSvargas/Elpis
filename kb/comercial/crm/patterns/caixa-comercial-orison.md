# Caixa comercial da Orison

> **Propósito**: ler e organizar a caixa profissional e preparar mensagens sob a
> autoridade do titular.
>
> **Confiança**: 0.90 para a política aprovada e a validação documental.
>
> **Fonte**: recorte Hostinger, ficha da rodada `abstrair-cli-resend-261123`,
> decisão 2A de 19-11-2026 e decisões de 23-11-2026.
>
> **Validado em**: 23-11-2026, documental e offline.

## Quando usar

A caixa do domínio próprio recebe respostas aos envios transacionais e abriga a
correspondência comercial individual. A primeira ativação de
`hostinger-mail-orison` é no `claude`, com leitura e organização aprovadas, pelo
cliente HTTPS direto da decisão 1A. O titular atesta a ordem, a caixa única e os
caminhos reais das pastas.

## Implementação

- Ler `INBOX` e as pastas atestadas. Em Enviados e Rascunhos, usar os caminhos
  IMAP conferidos no inventário daquela caixa. Conferir pelo UID da pasta e,
  para correlacionar entre pastas, pelo Message-ID. Assunto sozinho não
  identifica mensagem. Em dúvida, parar antes de registrar qualquer estado no
  CRM.
- Alterar só `\Seen` e `\Flagged`. Mover entre pastas ordinárias aprovadas
  dentro da mesma caixa. Arquivamento usa pasta existente. Lixeira, spam e flags
  de exclusão ou resposta ficam fora da delegação.
- Preparar rascunho local em workspace autorizado. Pela decisão 3A, o Nobel
  salva em Rascunhos no Webmail quando precisar de persistência remota.
- Para envio, resposta ou encaminhamento, exigir consentimento prévio por
  destinatário em nota persistida na página da Conta ou Oportunidade, conforme
  1B. Registrar origem, momento e alcance com os dados mínimos. A rota da nota
  será construída em escopo próprio. Até validação, a task de envio fica
  bloqueada. A aprovação do Nobel incide sobre a mensagem final, incluindo
  anexos e referência à mensagem original.
- Após execução humana, reconciliar o aceite em Enviados. Entrega é uma
  confirmação distinta. Em falha ou timeout, consultar Enviados e a mensagem
  original antes de decidir como retomar.

## Ver também

- [Referência Hostinger Mail](../references/hostinger-mail.md)
- [Estado de envio](estado-de-envio-orison.md)
