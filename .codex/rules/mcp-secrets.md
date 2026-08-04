# MCP Secrets - Convencao de Seguranca da Elpis

## Contrato Ratificado

```yaml
secret_handling:
  owner: operator
  literal_value_in_config: forbidden
  environment_reference_allowed: true
  agent_reads_secret_value: false
  plaintext_env_file:
    status: accepted_current_convention
    protection: chmod_600
    limitation: not_an_encrypted_vault
```

Agentes podem manipular somente o nome de uma referencia, como `ASAAS_API_KEY`,
ou o placeholder `${ASAAS_API_KEY}`. Nunca leem, pedem, registram, validam ou
repetem o valor correspondente. A existencia da referencia nao prova
autenticacao nem operacao.

## Armazenamento Operacional

No Ubuntu, a convencao atual aceita `~/.config/elpis/mcp-secrets.env`, protegido
com mode `0600` e carregado no ambiente do processo pelo operador. O arquivo e
plaintext e nao equivale a vault criptografado.

O operador e o unico responsavel por criar, alterar, carregar ou inspecionar
esse arquivo. Agentes nao executam `cat`, `source`, leitura de environment,
credential store ou qualquer comando equivalente para descobrir valores.

Configs MCP locais usam somente referencias `${VAR}`. Valor literal em
`~/.claude.json`, config Codex, catalogo Docker ou arquivo versionado e
proibido, inclusive como workaround temporario.

## MCP Local Novo

Um MCP local novo exige executavel direto previamente instalado e evidencia
sanitizada de versao exata, manager ou origem, identidade/fingerprint e
receipt/evidence ref. `npx`, `npm exec`, `pnpm dlx`, `yarn dlx` e `bunx` sao
proibidos.

Dependencia ausente segue para `adicionar-cli`. Instalacao existente sem prova
exata segue para `decisao-humana`. Uma instalacao exata pode ser aceita por
evidencia valida mesmo quando nao tiver sido produzida por `adicionar-cli`.

## Candidatos Legados Conhecidos

As entradas abaixo sao apenas formas historicamente documentadas. Esta regra
nao afirma que continuam presentes, autenticadas ou operacionais.

```yaml
documented_legacy_candidates:
  asaas:
    legacy_shape: "npx @codespar/mcp-asaas"
    auth_reference_name: ASAAS_API_KEY

  calcom:
    legacy_shape: "npx @calcom/cal-mcp@latest"
    auth_reference_name: CAL_API_KEY

  observed_real_state: unverified

  classification_when_observed:
    configuration_state: configured
    compliance_state: legacy_dynamic_runner
    authentication: unverified
    operation: unverified
    update_candidate: true
```

Uma futura migracao volta primeiro para `avaliar-connection`. Nao inferir
package direto substituto, nome de binario ou versao desejada a partir da forma
legada.

## Bridges e Plugins

Managed bridges sao gerenciados externamente: instalacao e configuracao locais
sao `not_applicable`, com handoff `operator-ui`. Plugin e uma superficie
distinta de MCP e bridge, ainda que exponha ferramentas MCP.
