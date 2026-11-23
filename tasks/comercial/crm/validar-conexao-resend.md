---
id: validar-conexao-resend
version: v1
executor: worker
perfil: padrao
mecanismo: scripts/comercial/resend.py
agents: [operador-crm]
requires_tasks: []
kb_domains: [crm]
effect: read
integrations: [resend-orison]
---

# Validar conexão Resend

Confere quatro leituras na ativação conduzida pelo Chief e fornece evidência
sanitizada do time próprio e de `envio.orison.com.br`.

## Entradas

Ficha de leituras da rodada, atestado sanitizado do Nobel sobre titular, time,
domínio, chave dedicada e alcance, e evidências de guarda e isolamento.

## Pré-condições

Seguir `tasks/engenharia/criacao/ativar-binding.md`. O Chief demonstra
delegação, escopo `full_access` e isolamento da credencial no principal
protegido do `claude`. Confere tarball, caminho e versão fixados e registra o
digest do executável. O guarda tem a seção `resend-orison` testada. A
configuração protegida `/etc/orison/comercial/resend-orison.toml` recebe
`runtime = "claude"`, `estado = "VALIDACAO"`, `dominio-id`, `chave-id` e
`cli-sha256`, em strings. IDs são não secretos, do atestado. O mapeamento
credenciado resolve só `RESEND_API_KEY` no principal protegido. O estado local
DENTRO é reservado à ativação aceita.

## Execução

Executar, pela entrada protegida de `scripts/comercial/resend.py`, as quatro
operações em sequência. Conferir o mesmo principal nas quatro.

| Operação          | Alvo esperado                                                  |
| ----------------- | -------------------------------------------------------------- |
| `listar-dominios` | `envio.orison.com.br`, verificado em `sa-east-1` e ID atestado |
| `listar-chaves`   | `chave-resend:resend-orison-leitura`, pelo ID atestado         |
| `listar-envios`   | `envio.orison.com.br`, só projeção filtrada                    |
| `listar-webhooks` | `time-resend:orison`, só metadados                             |

Cada operação cruza domínios e chaves. Listagem de chave sozinha não atesta
permissão nem conta. Resolver divergência, paginação insuficiente ou acesso
negado antes de emitir aliases. Lista vazia pode comprovar leitura após
identidade e alvo conferidos. A consulta por ID de mensagem existente requer
fixture própria autorizada e ficha de leituras revisada.

## Critérios de aceite

- [ ] As quatro leituras autorizadas confirmam identidade, alvo e acesso.
- [ ] O Chief pode conferir o recibo com a ficha integral e os três resultados
      Hostinger, via `validar-ativos.py --conferir-ativacao`.

## Saída

Quatro linhas de leitura no recibo sanitizado de `ativar-binding`, cada uma com
`binding`, `runtime`, `principal`, `alvo`, `operacao`, `data` e `resultado`.
Usar os aliases fixos da ficha. Em divergência, deixar pendente.
