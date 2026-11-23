---
id: validar-conexao-caixa-comercial
version: v1
executor: worker
perfil: padrao
mecanismo: scripts/comercial/caixa-comercial.py
agents: [operador-crm]
requires_tasks: []
kb_domains: [crm]
effect: read
integrations: [hostinger-mail-orison]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Validar conexão da caixa comercial

Confere acesso à ordem e à caixa profissional delegada no runtime `claude`.

## Entradas

Ficha de leituras, atestado do Nobel com ordem, caixa, endereço, delegação e
alcance, e evidências de guarda, isolamento e mapeamento do token dedicado.

## Pré-condições

Seguir `tasks/engenharia/criacao/ativar-binding.md`. O Chief demonstra o teto no
caminho real, confirma o entitlement efetivo no Starter e instala o guarda
hostinger-mail-orison e o consumidor protegido. A configuração
`/etc/orison/comercial/hostinger-mail-orison.toml` recebe `runtime = "claude"`,
`estado = "VALIDACAO"`, `ordem-id`, `caixa-id` e `endereco` em strings e
`pastas-leitura = ["INBOX"]`, `pastas-organizacao = []` e
`leituras-conferidas = []`. Resolver os valores a partir do atestado. O estado
DENTRO e as demais pastas são registrados após seus gates.

## Execução

Pela entrada protegida de `scripts/comercial/caixa-comercial.py`, executar em
ordem:

1. `identificar-caixa` consulta `GET /api/v1/me`. A resposta deve confirmar
   `orderResourceId` e somente uma caixa, com `resourceId` e endereço atestados.
2. `listar-pastas` confirma `INBOX` na mesma caixa.
3. `listar-mensagens INBOX` confirma pasta e caixa no pedido tipado e acesso na
   resposta. Uma `INBOX` vazia, após as duas conferências, é válida.

Só emitir os aliases `ordem-hostinger:orison-email`,
`caixa-hostinger:profissional-orison` e
`caixa-hostinger:profissional-orison/INBOX` nas operações correspondentes quando
o resultado estiver comprovado. A task não confere mídia real nem efeitos
incidentais de detalhe. Antes de liberar essas leituras, o Chief atesta flags
antes e depois em fixture própria autorizada e registra no atestado apenas os
nomes das operações comprovadas.

## Critérios de aceite

- [ ] Três leituras autorizadas confirmam ordem, caixa única e acesso à INBOX.
- [ ] O recibo sanitizado reproduz as tuplas da ficha, sem IDs brutos,
      endereços, conteúdo ou credenciais.

## Saída

Três leituras para o recibo de `ativar-binding`, com `binding`, `runtime`,
`principal`, `alvo`, `operacao`, `data` e `resultado`. O Chief reúne as quatro
leituras Resend e confere a ficha integral com `--conferir-ativacao`. Falta de
prova mantém o binding pendente.
