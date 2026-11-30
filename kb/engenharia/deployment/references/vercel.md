# Adaptador Vercel para deployment

> **Propósito**: orientar seleção de comandos para a capacidade de deployment.
>
> **Confiança**: 0.85 — ajuda e fonte primária; sem operação autenticada.
>
> **Fonte**: Vercel CLI 65.12.1 instalada; [CLI oficial][docs], consultada em
> 08-11-2026. A versão local governa a sintaxe observada.
>
> **Validado em**: 08-11-2026.

## Caminho mínimo

Binding: `vercel-deployment`, DENTRO desde 21-11-2026, pela sessão local da CLI
(conta orisoncorp, equipe orison-s-projects). Sem token no cofre.

Antes de operar, conferir versão e ajuda do comando concreto. Validar identidade
por `vercel whoami` e projeto por
`vercel project inspect <projeto> --scope <equipe> --json`, apenas após gate de
credencial. O principal observado precisa corresponder à evidência autorizada;
não listar outras contas por conveniência.

Preview usa
`vercel deploy <pasta> --project <id> --scope <equipe> --environment preview --json`.
O template é ilustrativo: conferir a ajuda e montar uma única invocação real com
argumentos separados. Exigir projeto existente, conteúdo aprovado e ambiente
preview. Não acrescentar `--create-if-missing`, `--temporary`, `--prod` ou
credencial como argumento. `--yes` suprime prompts; não concede consentimento.

Ler de volta com `vercel inspect <deployment> --scope <equipe> --json`;
`--wait --timeout 90s` espera estado terminal. Conferir equipe, projeto,
ambiente, revisão e resultado funcional, não apenas URL ou READY. A forma exata
dos campos JSON deve ser conferida no primeiro uso real.

`vercel inspect <deployment> --logs` lê logs de build. Logs de runtime têm
comando próprio, `vercel logs`; sua saída exige tratamento de confidencialidade
antes de chegar ao agente. Sem essa garantia, usar evidência sanitizada.

## Efeitos que mudam a decisão

`--verify` pode criar o segredo Protection Bypass for Automation. Fica fora da
verificação padrão. `pull` e `env pull` materializam variáveis; não usá-los para
descobrir configuração quando puderem revelar segredos. `build` executa código
local e `deploy` envia conteúdo; ambos precisam do escopo da aplicação.

Promote, rollback, redeploy e rolling-release têm efeito próprio. Esta v1 não
implementa produção, recuperação ou mudança de tráfego. Timeout requer
reconciliação antes de nova tentativa. Falha de autenticação não autoriza
publicação temporária sem conta.

Observado em 30-11-2026, no Marketplace de Design: sem `.vercelignore` na pasta
enviada, a CLI aplica o `.gitignore` do repositório, e a regra `dist/` tirou
arquivos do upload; grave um `.vercelignore` explícito. Em sessão de agente,
`vercel project rm <projeto>` recusa sem `--confirm-name <projeto>`, e a recusa
consome a autorização de uso único do `escrita-externa`. Monte o comando
completo antes de pedir a autorização.

## Superfície descoberta e destino funcional

Foram descobertas 82 famílias raiz e 585 entradas, incluindo grupos. A ajuda é
consultável novamente; não se conserva uma cópia integral por versão.

- Entrega: deploy, build, ci, inspect, list, promote, redeploy, remove,
  rollback, rolling-release. Desenvolvimento: dev, init, bisect.
- Alvos: project, link, git, environments, microfrontends.
- Configuração: env, pull, cache, flags, global-config.
- Tráfego: alias, certs, dns, domains, redirects, routes.
- Dados/compute: ai-gateway, blob, crons, daemons, sandbox, schedules, storage,
  vcr. Recursos de dados ganham capacidade própria quando o uso a justificar.
- Observação/interação: activity, agent-runs, alerts, comments, curl, httpstat,
  health, logs, metrics, traces.
- Segurança: firewall, kms, security.
- Integrações: deploy-hooks, drains, monitors, webhooks, connect, install,
  integration, api. API genérica exige método e endpoint classificados.
- Identidade/finanças: billing, buy, login, logout, organizations, pricing,
  signup, switch, teams, tokens, whoami, token-pass.
- Ferramentas: agent, open, changelog, doctor, feedback, help, mcp, setup,
  skills, telemetry, upgrade, version.

A lista orienta fronteiras, não habilita toda a superfície. Não instalar MCP
para duplicar operação já coberta. A [skill oficial][skill] é candidata
posterior: não foi instalada; referências internas ainda requerem revisão.

[docs]: https://vercel.com/docs/cli
[skill]: https://github.com/vercel/vercel/blob/main/skills/vercel-cli/SKILL.md

## Planos e elegibilidade

Revisão retroativa em 09-11-2026. [Hobby][hobby] é gratuito e restrito a uso
pessoal não comercial; preview de trabalho comercial não ganha exceção por ser
preview. Para operação comercial Orison, avaliar plano elegível ou outro
provedor antes de enviar. Não executar upgrade automaticamente.

[Pro][pro] inclui uma licença de deploy e USD 20 de uso na mensalidade de USD
20; excedentes, licenças adicionais e add-ons podem cobrar à parte. Enterprise
depende de contrato. O catálogo datado com quotas e lacunas está em
`artefatos/contracts/PLANOS_SERVICOS.yaml`; o plano gratuito foi declarado pelo
Nobel, sem consulta de saldo/equipe. Não tratar limite anunciado como uso real.

[hobby]: https://vercel.com/docs/plans/hobby
[pro]: https://vercel.com/docs/plans/pro-plan
