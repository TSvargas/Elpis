---
id: publicar-preview
version: v2
agents: [operador-deploy]
requires_tasks: [tasks/engenharia/deployment/validar-conexao-deploy.md]
kb_domains: [deployment]
effect: write
integrations: [vercel-deployment, netlify-deployment]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
argument-hint: "[aplicação, revisão, provedor, projeto e critério do preview]"
---

# Publicar preview

Publica uma revisão autorizada em projeto existente e verifica o deployment
remoto e o critério funcional. Não promove para produção nem provisiona conta.

## Entradas

Aplicação e diretório; revisão ou hash do artefato; provedor e alvo validado;
contexto do build; autorização de envio, custo e visibilidade; critério
funcional seguro; destino do registro operacional.

## Pré-condições

Validação da conexão atual para o mesmo alvo/principal/credencial, ceiling
DENTRO e autorização explícita da publicação. Revisar scripts de build, arquivos
enviados e exclusões; segredos não podem entrar no pacote. Se visibilidade ou
custo estiverem indefinidos, devolver antes de enviar. Registrar plano, conteúdo
e seletores antes da primeira mutação.

Conferir plano efetivo, modelo legado/atual, restrição de uso comercial, saldo e
orçamento no catálogo `artefatos/contracts/PLANOS_SERVICOS.yaml` e no workspace
da conta. Vercel Hobby não atende uso comercial da Orison, inclusive preview
comercial. Netlify preview não cobra o deploy, mas tráfego e compute podem
consumir créditos. Dados ausentes bloqueiam operação com custo incerto. Mudança
de plano exige reavaliar os limites pela camada de criação.

## Action Contract

- **Natureza:** escrita externa (deployment) e escrita local de build/CLI.
- **Alvo e mudança:** projeto/site existente recebe um novo preview/draft da
  revisão indicada; produção e configuração de proteção permanecem iguais.
- **Execution principal:** principal autorizado do binding; Nobel pela sessão.
- **Right exigido:** EXECUTE para build e publicação no alvo aprovado.
- **Risk tier:** HIGH: upload pode expor código/dados e gerar custo; remover
  preview não desfaz exposição já ocorrida.
- **Writeback externo:** sim, +1 tier sobre MEDIUM pela exposição externa.
- **Execução pelo tier:** humano decide e executa, salvo delegação explícita
  para o agente executar este preview delimitado.
- **Side effects:** build executa scripts, escreve artefatos, pode consumir
  recursos; CLI atualiza metadados locais e serviço armazena a entrega.
- **Postcondition:** deployment corresponde a projeto, revisão e preview; estado
  terminal verificado, teste funcional satisfeito e produção inalterada.
- **Audit:** plano prévio, autorização, versão, invocação sem segredo, ids,
  horário, estado e evidência funcional no workspace da aplicação.
- **Reconciliação:** ler estado remoto por id e comparar com o plano; timeout ou
  divergência exige leitura antes de retry, sem apagar a entrega por padrão.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Carregar somente o adaptador escolhido. Conferir ajuda e seletores; preparar
   credencial via `secret-run` e saída com projeção apenas de campos permitidos.
   Capturar referência da produção atual por canal seguro para comparação.
2. Vercel:
   `vercel deploy <pasta> --project <id> --scope <equipe> --environment preview --json`.
   Netlify: `netlify deploy --site <id> --json` no diretório aprovado, com
   contexto explicitamente escolhido. Netlify faz build por padrão; `--no-build`
   somente para artefato conferido. Não usar flags de produção, criação,
   publicação anônima ou bypass de proteção.
3. Obter o id da operação sem registrar payload bruto. Vercel lê de volta por
   `vercel inspect <deployment> --scope <equipe> --json`. Netlify usa somente a
   consulta `netlify api getDeploy --data <json-com-deploy_id>` após conferir
   método/schema oficial; nunca liberar a API inteira. A resposta pode conter
   token de skew protection: projetar campos permitidos antes de expô-la.
4. Conferir alvo, revisão, preview/draft e estado terminal; comparar produção
   antes/depois. Executar o teste funcional acordado sem efeitos não
   autorizados. Se não houver canal seguro ou leitura conclusiva, não declarar
   sucesso: devolver INDETERMINADO ou FALHOU, com limite explícito.
5. Erro ou timeout não dispara novo deploy. Primeiro reconciliar por id; sem id,
   usar alvo, revisão e janela da operação. Só repetir se ausência do efeito
   estiver demonstrada e a autorização cobrir nova tentativa.

## Critérios de aceite

- [ ] Conteúdo, principal e projeto correspondem ao plano aprovado.
- [ ] Estado remoto e critério funcional conferidos; produção inalterada.
- [ ] Nenhum segredo no pacote, argumento, resposta ou registro do agente.
- [ ] Em falha, estado conhecido ou INDETERMINADO; nenhum retry cego.

## Saída

Registro operacional e URL do preview com id, revisão, estado e resultado do
teste. Sucesso de build/deploy não prova adoption nem outcome do cliente.
