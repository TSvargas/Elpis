---
id: consultar-contratos
version: v1
executor: mecanismo
mecanismo: scripts/controladoria/autentique.py
agents: [operador-controladoria]
requires_tasks: []
kb_domains: [contratos]
effect: read
integrations: [autentique-contratos]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Consultar contratos

Consulta documentos da pasta, prazo, status e IDs dos signatários.

## Pré-condições

Binding `autentique-contratos` ativo, ceiling DENTRO e leitura autorizada. O
contador local pode ser consultado antes do credenciamento.

## Execução

Use `python3 scripts/controladoria/autentique.py` com
`listar-documentos --pagina 1`, `consultar-status ID` ou `uso`. Acompanhe `mais`
para navegar na pasta. Preserve o `estado` da consulta individual para preparar
reenvio ou cancelamento.

## Critérios de aceite

- [ ] Somente documento da pasta e organização aprovadas.
- [ ] Estado do documento distingue assinatura e eventos de e-mail.
- [ ] Contagem local identificada pela competência.

## Saída

JSON com IDs, estados observados ou tentativas locais por mês.
