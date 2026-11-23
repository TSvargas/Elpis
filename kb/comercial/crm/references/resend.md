# Resend — referência de envio e estado

> **Propósito**: orientar o recorte de envio transacional e suas leituras.
>
> **Confiança**: 0.90 para documentação e ensaio offline da CLI. Conexão
> operacional pendente.
>
> **Fonte**: Resend CLI v2.29.0, commit
> `af316ae1e1a426a4d14379a2b872caa5224f0f55`, OpenAPI 1.5.1, inventário e
> classificação da rodada `abstrair-cli-resend-261123`, de 23-11-2026.
> [CLI oficial](https://github.com/resend/resend-cli/tree/v2.29.0) ·
> [API oficial](https://resend.com/docs/api-reference/introduction).

## Leituras e efeitos

O adaptador tipado fixa a CLI em `/opt/orison/cli/resend/2.29.0/bin/resend`. Na
ativação, conferir o SHA-256 do tarball Linux x64
`9db20ae279a8ed9200b7a24c39e0491b9c6d878abbf64212546af26fc7423f00`, e registrar
o hash do executável e a versão observada. A execução credenciada usa argv fixo,
ambiente mínimo e HOME e XDG privados. O `fetch` do Node 24 descartou
`Authorization` entre origens no ensaio de 23-11-2026. A CLI ainda segue
redirecionamentos internamente. Permanecem o risco na mesma origem e a
necessidade de comprovar a fronteira do principal antes da ativação.

| Intenção         | CLI             | Projeção                                                       |
| ---------------- | --------------- | -------------------------------------------------------------- |
| Conferir domínio | `domains list`  | Domínio e região verificados.                                  |
| Conferir chave   | `api-keys list` | Alias do metadado atestado.                                    |
| Listar envios    | `emails list`   | ID, último estado e horário, filtrados pelo domínio remetente. |
| Consultar envio  | `emails get ID` | Os mesmos campos, após conferir ID e remetente.                |
| Listar webhooks  | `webhooks list` | ID e data, sem URL nem segredo.                                |

Listas aceitam `--limit` de 1 a 100 e um cursor por vez. A CLI não filtra envios
por remetente no servidor. `last_event` é o último estado observado, sem
histórico completo. Aceite para processamento devolve um ID. Entrega é um estado
posterior. O padrão anunciado é 10 req/s por equipe, compartilhadas entre
chaves. HTTP 429 pode indicar limite de requisição ou de quota. Confira plano,
quota, retenção e termos no catálogo `PLANOS_SERVICOS.yaml`.

## Credencial e reservas

A leitura de domínios, chaves e webhooks exige `full_access`. A listagem de
chaves não comprova o escopo da credencial usada. Envio futuro por sistema pode
usar `sending_access` restrita a um domínio, em credencial separada. Criação de
chave pode devolver token. Detalhe, criação e rotação de webhook podem devolver
`signing_secret`. Compartilhamento e anexos podem divulgar URLs de acesso.
Envio, lote, agendamento, cancelamento, administração, Receiving, Inbox, login e
operações de webhook além da listagem ficam fora da rota inicial. Listener cria
um webhook e pode deixá-lo ativo após falha.

Envio e lote futuros devem deduplicar com chave idempotente por 24 horas.
Reconciliar timeout, aceite parcial e entrega antes de repetir. Lote aceita até
100 mensagens, sem anexos. Agendamento vai até 30 dias. Webhook futuro exige
consumidor autorizado, validação Svix sobre bytes brutos, deduplicação por ID de
entrega e reconciliação pelo ID de envio. Termos exigem opt-in para mensagens
comerciais. Região de envio e local de armazenamento são distintos.
[Política de uso](https://resend.com/legal/acceptable-use) ·
[Regiões](https://resend.com/docs/dashboard/domains/regions).
