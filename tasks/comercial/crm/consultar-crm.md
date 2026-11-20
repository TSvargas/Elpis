---
id: consultar-crm
version: v1
executor: mecanismo
mecanismo: scripts/comercial/crm.py
agents: [operador-crm]
requires_tasks: []
kb_domains: [crm]
effect: read
integrations: [notion-crm]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Consultar CRM

Lê o pipeline por estágio, as próximas ações com prazo e a localização do
registro pela chave da conta ou do contato.

## Pré-condições

Binding `notion-crm` ativo, com ceiling DENTRO, escopo de leitura no pedido e
contexto autorizado para a chave pessoal quando usada.

## Execução

Digite apenas a chave ou o filtro necessário. Escolha o subcomando
`pipeline --estagio ESTAGIO`, `proximas-acoes [--ate AAAA-MM-DD]`,
`conta --cnpj CNPJ` ou `contato --email EMAIL` após o prefixo
`secret-run NOTION_CRM_API_TOKEN -- python3 scripts/comercial/crm.py`. A
referência do adaptador lista os estágios e a projeção.

## Critérios de aceite

- [ ] Filtro e alvo estão no recorte aprovado.
- [ ] Resultado vazio aparece como ausência observada ou lista vazia.
- [ ] Erro, duplicidade ou consulta truncada interrompe a leitura.

## Saída

JSON sanitizado com chaves ou IDs necessários e o resultado. Guarde recibos com
dados pessoais apenas no workspace autorizado.
