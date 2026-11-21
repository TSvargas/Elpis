---
id: validar-conexao-versionamento
version: v1
executor: worker
perfil: padrao
agents: [operador-deploy]
requires_tasks: []
kb_domains: [versionamento]
effect: read
integrations: [github-conta]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Validar conexão de versionamento

Confere identidade, escopos e alvo da conta própria sem alterar recursos nem
expor credenciais. Validação documental não ativa o binding.

## Entradas

Binding, evidência de ceiling DENTRO, guarda ativado e testado, repositório da
pasta atual e destino autorizado do relatório sanitizado.

## Pré-condições

Conferir `github-conta` e a referência GitHub. Se ceiling estiver PENDENTE ou
VIOLADO, parar antes de chamar a conta. Repositório de cliente exige delegação
registrada do cliente. Não ler environment, sessão ou credenciais. Usar o shim
validado e projetar a saída antes de chegar ao operador.

## Execução

1. Confirmar versão e identidade por evidência autorizada. Consultar
   `gh auth status`, projetando apenas conta e escopos, sem token.
2. Consultar
   `gh repo list orisoncorp --json name,visibility,isPrivate --limit 100` e
   registrar contagens; consultar `gh repo view` da pasta atual e comparar o
   alvo. Não usar API genérica para consultar a cota: é reservada.
3. Em 401 ou 403, interromper e registrar operação e status. Em 429, esperar
   `retry-after` ou `x-ratelimit-reset`. Sem projeção segura, parar e devolver
   pendência. Não tentar login nem registrar saída bruta.

## Critérios de aceite

- [ ] Ceiling DENTRO comprovado antes da consulta e alvo delimitado.
- [ ] Consultas realizadas ou interrupção e causa registradas.
- [ ] Resultado sanitizado distingue VALIDADA, PENDENTE e RECUSADA.

## Saída

Relatório no workspace autorizado com versão, data, conta, escopos, contagens,
alvo, divergências e limites. Falta de evidência não vira validação.
