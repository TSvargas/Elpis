---
id: consultar-financeiro
version: v1
executor: mecanismo
mecanismo: scripts/controladoria/asaas.py
agents: [operador-controladoria]
requires_tasks: []
kb_domains: [financeiro]
effect: read
integrations: [asaas-controladoria]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Consultar financeiro

Consulta cobrança, recorrência, NFS-e, extrato ou saldo da conta própria.

## Pré-condições

Binding `asaas-controladoria` ativo, ceiling DENTRO e leitura autorizada no
escopo da conta própria.

## Execução

Use `python3 scripts/controladoria/asaas.py SUBCOMANDO --help` e escolha a rota
da referência rápida de financeiro. Confira `mais` e paginação antes de concluir
ausência ou total. Use o `estado` da consulta individual para preparar uma
alteração já autorizada em termos de negócio.

## Critérios de aceite

- [ ] Conta e filtro correspondem ao pedido.
- [ ] Página, saldo ou item observado constam no recibo.
- [ ] A ausência, HTTP 403 e HTTP 429 são tratados como resultados distintos.

## Saída

JSON com projeção financeira mínima, mantido no workspace autorizado.
