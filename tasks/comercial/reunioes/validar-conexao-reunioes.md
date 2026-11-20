---
id: validar-conexao-reunioes
version: v1
executor: chief
perfil: padrao
mecanismo: scripts/comercial/reunioes.py
agents: [operador-crm]
requires_tasks: []
kb_domains: []
effect: read
integrations: [fathom-reunioes]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Validar conexão de reuniões

Confere leitura sanitizada do Fathom no processo de `ativar-binding`.

## Pré-condições

O Nobel confirma a titularidade da conta própria, o plano e o alcance da chave
no painel, incluindo compartilhamentos. O Chief reconcilia o alcance com a
delegação no nível da conta e confere o guarda. A chave deve estar no projeto
bws `comercial-campo` e o titular, no arquivo local de conta.
[Configuração do adaptador](../../../kb/comercial/reunioes/references/fathom.md).

## Execução

Na raiz da Elpis:

```sh
python3 scripts/comercial/reunioes.py validar
```

O adaptador chama o guarda antes de injetar a chave via `secret-run`. O comando
confere uma página de metadados e devolve contagens e estado do cadastro. Uma
lista vazia confirma acesso à rota. Para comprovar a identidade observável,
compare com uma gravação de teste do titular no período e com o painel. O recibo
permite manter o gate pendente quando a evidência for insuficiente.

## Critérios de aceite

- [ ] Titular, plano, compartilhamentos e delegação conferidos no painel.
- [ ] Guarda de leitura conferido e GET sanitizado com resultado esperado.
- [ ] Estado do cadastro local reconciliado com a existência de clientes.

## Saída

Recibo JSON sanitizado e exit code. O Chief registra a evidência e atualiza o
ceiling conforme `ativar-binding`.
