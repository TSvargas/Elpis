---
id: validar-conexao-contratos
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

# Validar conexão do Autentique

Confere principal, organização, pasta e um documento conhecido da Orison.

## Pré-condições

O Chief confirma titularidade e grants, o menor principal dedicado e a cota Free
efetiva. Use a entrada candidata de `ativar-binding` com autorização de leitura
e documento conhecido da pasta aprovada.

## Execução

```sh
python3 scripts/controladoria/autentique.py validar ID_CONHECIDO
```

A configuração local fixa organização, pasta e principal. A consulta lista
documentos da pasta antes de abrir o ID. O recibo apresenta IDs e quantidade de
signatários. Confirme o alcance do token no painel.

## Critérios de aceite

- [ ] Principal, organização, pasta e documento correspondem à evidência.
- [ ] Leitura retorna `LEITURA_VALIDADA` com projeção mínima.
- [ ] Alcance e cotas efetivas comprovados pelo Chief antes da ativação.

## Saída

JSON sanitizado e exit code para o Chief registrar no binding.
