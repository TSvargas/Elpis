# Segredos — convenção da Elpis

Agentes manipulam somente o nome de uma variável, como `ASAAS_API_KEY`, ou o
placeholder `${ASAAS_API_KEY}`. Nunca leem, imprimem, registram, pedem ou
validam o valor correspondente. A existência da referência não prova
autenticação nem operação.

Os segredos ficam no Bitwarden e entram somente no processo que precisa deles,
via `secret-run`. O operador é o único responsável por criar, alterar ou
inspecionar valores; agentes não executam leitura de environment, credential
store ou comando equivalente para descobrir valores.

Configs MCP e arquivos versionados usam somente referências `${VAR}`. Valor
literal em `~/.claude.json`, config do Codex, catálogo Docker ou arquivo
versionado é proibido, inclusive como workaround temporário.

Um MCP local novo exige executável direto já instalado, com versão exata e
origem conhecidas. Runners dinâmicos (`npx`, `npm exec`, `pnpm dlx`,
`yarn dlx`, `bunx`) são proibidos.
