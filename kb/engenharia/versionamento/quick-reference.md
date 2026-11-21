# Versionamento — referência rápida

> **Fonte**: ficha aprovada em 21-11-2026 e GitHub CLI 2.105.0.

## Gates e limites

- `github-conta` exige ceiling DENTRO antes de qualquer chamada. A task
  `validar-conexao-versionamento` valida a conexão após ativação do guarda.
- Repositório de cliente exige delegação registrada do cliente. Push é do Nobel.
- Leitura inclui status de autenticação, repositórios, PRs, issues, projetos,
  Actions, releases e listas de segredos e chaves, sem seus valores.
- As 52 escritas classificadas não exigem concessão por uso nos limites do
  [adaptador](references/github.md). Issues, PRs, labels e discussões apenas no
  repositório da pasta atual, sem `--repo` ou `-R`. `pr create` exige `--head`;
  gist só secreto; projetos apenas com `--owner @me`, e cópia também com
  `--target-owner @me`.
- Merge, revert, releases, exclusão, transferência, criação, edição, renomeação,
  arquivamento, fork e sync de repositório são reservados. Também são reservados
  alterações de chaves de deploy, segredos, variáveis e chaves SSH e GPG;
  disparar, reexecutar, ligar ou desligar workflow; apagar run ou cache; `auth`
  exceto status, `auth token`, `config get`, `config list`, `config set`, API
  genérica e famílias fora do recorte. `--web` e `-w` são reservados.
- Nunca ler a sessão. O shim remove `GH_TOKEN`, `GITHUB_TOKEN`,
  `GH_ENTERPRISE_TOKEN`, `GITHUB_ENTERPRISE_TOKEN`, `GH_HOST`, `GH_REPO`,
  `GH_DEBUG` e `DEBUG`. Telemetria desligada por
  `gh config set telemetry disabled` e `GH_TELEMETRY=false` no `.zshenv`;
  configuração é reservada.
- Limites: 5.000 requisições por hora, cerca de 80 criações por minuto e 500 por
  hora. Em 403 ou 429, respeitar `retry-after` ou `x-ratelimit-reset`; 403 na
  validação interrompe e registra.
