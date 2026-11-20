---
id: validar-conexao-crm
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

# Validar conexão do CRM

Confere a identidade do bot, o alcance observável da busca e a leitura do
esquema e de uma linha por data source.

## Pré-condições

O Chief registra contexto de leitura e DENTRO demonstrado na entrada de trabalho
de `ativar-binding` ou na entrada canônica já ativa. Confere o projeto da conta
de máquina, os grants do Notion e a rota de execução. O resultado da busca
precisa ser reconciliado com o compartilhamento no painel.

## Execução

Da raiz da Elpis, rode o mecanismo:

```sh
secret-run NOTION_CRM_API_TOKEN -- python3 scripts/comercial/crm.py validar
```

O recibo confirma o bot esperado, a presença do CRM na busca, as fontes
observadas e a leitura direta das três fontes. Fonte vazia é leitura
bem-sucedida com zero linhas. Preserve 401, 403, busca inconclusiva ou erro de
esquema como impedimento para a ativação.

## Critérios de aceite

- [ ] Bot Elpis CRM e página CRM reconhecidos por IDs.
- [ ] Três fontes com parent e esquema conferidos e consulta de uma linha por
      fonte.
- [ ] Recibo só com identidade mínima, contagens e estado.

## Saída

JSON sanitizado e exit code do mecanismo. O Chief registra a validação e
ratifica o ceiling conforme `ativar-binding`.
