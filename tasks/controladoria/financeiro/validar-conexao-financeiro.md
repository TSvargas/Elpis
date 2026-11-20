---
id: validar-conexao-financeiro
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

# Validar conexão do Asaas

Confere os quatro recursos de leitura e o saldo usando só a chave dedicada.

## Pré-condições

O Chief confere titularidade, grants no painel e a revogação da chave ampla legada `ASAAS_API_KEY`.
Use a entrada candidata de `ativar-binding` com contexto de leitura autorizado e
caixa própria comprovada.

## Execução

Da raiz da Elpis:

```sh
python3 scripts/controladoria/asaas.py validar
```

O adaptador rejeita fallback para a chave ampla do Password Manager. Configure
`controladoria.toml` e o mapa bws conforme `dotfiles/docs/services.md`.

## Critérios de aceite

- [ ] Cobranças, assinaturas, notas, extrato e saldo acessíveis.
- [ ] Recibo `LEITURA_VALIDADA` com cinco rotas e sem valores da conta.
- [ ] Chief conferiu grants e titularidade fora do recibo.

## Saída

JSON sanitizado e exit code. O Chief registra o resultado em `ativar-binding`.
