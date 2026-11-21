---
id: validar-conexao-infraestrutura
version: v2
executor: worker
perfil: padrao
agents: [operador-deploy]
requires_tasks: []
kb_domains: [infraestrutura]
effect: read
integrations: [hostinger-conta, cloudflare-conta]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Validar conexão de infraestrutura

Confere conexão e estado da conta própria sem expor credenciais nem alterar
recursos. Validação documental não ativa o binding.

## Entradas

Binding, titular e delegação, evidência de ceiling DENTRO e guarda testado, alvo
orison.com.br e destino autorizado do relatório sanitizado.

## Pré-condições

Conferir o binding selecionado (`hostinger-conta` ou `cloudflare-conta`) e a
referência de infraestrutura. Se ceiling estiver PENDENTE ou VIOLADO, parar
antes de chamar a conta. A sessão OAuth não comprova ceiling. Não ler
environment, arquivos de sessão ou credenciais. Chamar a CLI pelo shim validado,
com saída projetada antes de chegar ao operador.

## Execução

1. Na Hostinger, confirmar a versão e a identidade por evidência autorizada.
   Usar sempre `--format json --no-input`, com projeção a status, datas e
   contagens; nenhuma saída bruta ou identificador sensível entra no relatório.
2. Na Hostinger, consultar `auth status`, `domains portfolio list`,
   `domains portfolio get` e `domains portfolio renewal-information` para
   orison.com.br, `dns records list orison.com.br`, `billing subscriptions list`
   e `vps virtual-machines list`. Conferir a sintaxe na ajuda local antes de
   usar.
3. Na Cloudflare, consultar `cf user get`, `cf auth whoami`, `cf zones list` e
   `cf tunnels list` pelo shim ativado. Projetar previamente a saída a conta,
   contagens e estados; sem projeção segura, parar.
4. Em 401 ou 403, interromper e registrar status e operação; não tentar login.
   Em 429, esperar o `Retry-After` antes de prosseguir. Sem projeção segura,
   parar e devolver pendência. Comparar estado com o alvo e registrar
   diferenças.

## Critérios de aceite

- [ ] Ceiling DENTRO comprovado antes da consulta e alvo delimitado.
- [ ] Consultas previstas realizadas ou interrupção e causa registradas.
- [ ] Resultado sanitizado distingue VALIDADA, PENDENTE e RECUSADA.

## Saída

Relatório no workspace autorizado com versão, data, status, datas de vencimento,
contagens, divergências e limites. Falta de evidência não vira validação.
