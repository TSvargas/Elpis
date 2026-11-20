---
id: validar-injecao-de-binding
version: v1
executor: worker
perfil: padrao
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: [seguranca]
effect: read
integrations: [bitwarden-cofre-maquina]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Validar injeção de binding

Confere que o serviço consumidor autenticou a leitura autorizada com a variável
fornecida pelo cofre de máquina. Fonte: desenho aprovado pelo Nobel em
20-11-2026, contrato de integrações e `~/dotfiles/docs/services.md`.

## Entradas

Binding consumidor, alvo e leitura autorizados, nome da variável, área,
principal correspondente, evidência do grant e comando de consulta do consumidor
com resposta sanitizada.

## Pré-condições

- O Nobel confirmou a titularidade, o credenciamento e o acesso Can read da
  conta de máquina apenas ao projeto da área. O teto DENTRO está demonstrado na
  cópia de trabalho fornecida por `ativar-binding`. O binding consumidor também
  tem autorização de leitura e evidência de escopo compatível.
- O Nobel desbloqueou a sessão do Password Manager e confirmou que a chave foi
  provisionada no projeto. Prossiga só com as referências por nome.
- A rota do guarda em uso passou no teste offline. O comando do consumidor
  recebeu autorização para consultar o alvo e usa a variável explícita como
  única via de autenticação dessa consulta. O comando já suprime valores,
  cabeçalhos, rastros, diagnósticos brutos e respostas sensíveis.

## Execução

1. Compare o mapeamento por nome em `~/.config/orison/segredos.toml` com o
   projeto, a conta de máquina e a evidência de escopo do registro candidato.
   Para o primeiro binding, confira `NOTION_CRM_API_TOKEN` no projeto
   `comercial-campo`. Pare se faltarem autorização ou alvo do consumidor.
2. Execute `secret-run VAR -- comando-de-leitura args` com a variável e o
   comando aprovados. Confirme que a leitura autenticada terminou com o status e
   o identificador de alvo esperados.
3. Registre o resultado sanitizado. Item ausente, chave ausente ou duplicada,
   401/403, alvo divergente ou autenticação inconclusiva mantêm a ativação
   pendente. Passe a divergência ao Chief e preserve apenas os metadados da
   falha.

## Critérios de aceite

- [ ] Área, projeto, principal, grant e variável conferidos por referência.
- [ ] Leitura autenticada confirma o alvo usando a variável injetada.
- [ ] Recibo contém somente metadados aprovados da consulta.

## Saída

Recibo ao responsável pela ativação com data, binding, área, principal, nome da
variável, alvo e resultado sanitizado. A task fornece evidência para
`ativar-binding`, que decide a atualização do registro canônico.
