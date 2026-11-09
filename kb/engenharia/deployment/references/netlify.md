# Adaptador Netlify para deployment

> **Propósito**: orientar seleção de comandos para a capacidade de deployment.
>
> **Confiança**: 0.85 — ajuda e fonte primária; sem operação autenticada.
>
> **Fonte**: Netlify CLI 27.16.2 instalada; [CLI oficial][docs], consultada em
> 08-11-2026. A versão local governa a sintaxe observada.
>
> **Validado em**: 08-11-2026.

## Caminho mínimo

Binding: `netlify-deployment`, pendente até confirmar conta, escopo e ceiling.
Credencial candidata: `NETLIFY_AUTH_TOKEN`, via `secret-run`; existência não
testada. A inicialização tentou escrever configuração local até em `--version`;
o runtime precisou autorizar esse efeito fora do workspace.

Após o gate de credencial, `netlify status --json` informa estado da sessão e
vínculo local. Não prova sozinho que a conta tem scope suficiente. Comparar
principal, equipe e site com o contrato. Não executar link/init para corrigir
alvo ambíguo durante validação.

Preview usa `netlify deploy --site <id> --json`, em diretório aprovado. É draft
por padrão e executa build local. `--no-build` serve apenas quando o artefato já
foi preparado e conferido. Não usar `--prod`, `--prod-if-unlocked`,
`--allow-anonymous`, criação de site ou autenticação em argumento.

`--context` seleciona variáveis do build; não equivale ao ambiente de
publicação. Definir o contexto segundo o contrato da aplicação, sem presumir que
deploy-preview é adequado a qualquer envio manual.

## Leitura de volta

A ajuda oferece `netlify watch` para acompanhar deploy e `netlify logs` para
diagnóstico. Não basta acompanhar o último build sem identificar a execução.
Para leitura por id, consultar a especificação oficial e classificar apenas
`getDeploy`, via `netlify api getDeploy --data <json-com-deploy_id>`, antes do
primeiro uso. A [especificação API 2.63.1][api] confirma GET
`/deploys/{deploy_id}` e os campos id, site_id, state e draft. Esta rodada
validou o contrato documental, mas não executou o endpoint. Se o método não
estiver disponível ou o schema divergir, interromper e revisar o adaptador; não
substituir por método escolhido por semelhança.

A resposta também inclui campo de token de skew protection. Projetar apenas os
campos autorizados antes de expor a saída ao agente; não ler o JSON bruto.
Conferir id, site, contexto, estado e publicação draft, comparando também o
deployment de produção antes/depois sem modificar o site. Acrescentar o teste
funcional acordado. Não declarar sucesso só pela URL devolvida.

`netlify logs --deploy-id <id> --source deploy --since <janela> --json` limita a
busca. O canal deve filtrar dados sensíveis antes de expor saída ao agente; sem
garantia, usar evidência sanitizada pelo responsável. `status:hooks` pode
revelar URLs sensíveis; não faz parte da validação padrão.

## Superfície descoberta e destino funcional

Foram descobertas 67 entradas, incluindo grupos, com 26 famílias públicas raiz e
duas adicionais verificadas pela ajuda: logout e git-credential.

- Deployment: deploy, watch. Desenvolvimento: build, dev, serve, functions,
  recipes. Alvos: claim, clone, init, link, sites, status, unlink.
- Configuração: env. Dados: blobs, database. Observabilidade: logs.
- Integração genérica: api. Identidade: login, logout, switch, teams,
  git-credential. Ferramentas: completion, open.
- Execução de agentes externos: agents, create; fora do handoff local da Orison
  e não habilitada por esta capacidade.

Database usa subcomandos com espaços; outras famílias usam `:`. Aliases e flags
devem ser consultados na ajuda da versão usada. Env get/list pode expor valores;
git-credential recebe get/store/erase e não deve ser usado para descoberta de
credenciais. Dados e gestão de identidade têm autoridade e contexto próprios;
não são extensão automática de deployment.

## Divergência de skill

A [skill Netlify deploy][skill], consultada em 08-11-2026, afirma que deploy
manual não faz build. A ajuda 27.16.2 afirma build por padrão e oferece
`--no-build`. Sua regra de fix forward também é convenção do mantenedor, não
decisão da Orison. Não instalada. Nenhuma dessas fontes substitui o primeiro
teste de runtime autorizado.

[docs]: https://cli.netlify.com/
[api]: https://open-api.netlify.com/
[skill]:
  https://github.com/netlify/context-and-tools/blob/main/skills/netlify-deploy/SKILL.md

## Planos e orçamento

Revisão retroativa em 09-11-2026. Nobel declarou Free; ainda falta identificar
legado versus crédito. Os [planos atuais][plans] incluem Free 300, Personal
1.000 e Pro a partir de 3.000 créditos/mês; Enterprise é contratual. Preços
públicos divergem na renderização: confirmar no painel antes de compra.

No [modelo de créditos][credits], deploy de produção custa 15; preview/branch
não cobra o deploy. Compute, tráfego e requisições também consomem saldo,
inclusive em previews. Agrupar releases e reduzir tráfego/compute preserva o
Free. Esgotar saldo pausa todos os projetos da equipe. Não ativar auto recharge.

O catálogo `artefatos/contracts/PLANOS_SERVICOS.yaml` registra taxas, fontes,
limites e lacunas. Modelo legado mantém regras próprias; não migrar para aplicar
a tabela, pois a migração é irreversível. Validar plano e consumo no workspace.

[plans]:
  https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/
[credits]:
  https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/how-credits-work/
