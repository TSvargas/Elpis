---
id: validar-conexao-deploy
version: v2
executor: worker
perfil: padrao
agents: [operador-deploy]
requires_tasks: []
kb_domains: [deployment]
effect: write
integrations: [vercel-deployment, netlify-deployment]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Validar conexão de deploy

Confere identidade, alvo e alcance da credencial antes da operação técnica. Não
cria vínculo nem corrige permissões. O efeito write reconhece a escrita
incidental de configuração local observada na Netlify.

## Entradas

Provedor e binding; principal e evidência de delegação; conta/equipe e projeto
existente; diretório autorizado; referência da credencial e evidência do seu
alcance, sem valor; destino do relatório no workspace da aplicação.

## Pré-condições

Registrar pedido, alvo e escrita local incidental autorizada antes da chamada.
Consultar o registro e `kb/engenharia/deployment/quick-reference.md`. Com
ceiling PENDENTE, avaliar apenas evidência fornecida e devolver pendência; não
autenticar para descobrir o próprio alcance. A aprovação para construir esta
task não autoriza consultar uma conta.

Conferir plano efetivo, modelo legado/atual, restrição de uso comercial, saldo e
orçamento no catálogo `artefatos/contracts/PLANOS_SERVICOS.yaml` e no workspace
da conta. Vercel Hobby não atende uso comercial da Orison, inclusive preview
comercial. Netlify preview não cobra o deploy, mas tráfego e compute podem
consumir créditos. Dados ausentes bloqueiam operação com custo incerto. Mudança
de plano exige reavaliar os limites pela camada de criação.

## Action Contract

- **Natureza:** escrita de engenharia local e consulta externa autorizada.
- **Alvo e mudança:** configuração incidental da CLI no diretório explicitado;
  relatório de validação no workspace operacional; nenhum recurso remoto muda.
- **Execution principal:** principal do binding e Nobel pela sessão.
- **Right exigido:** READ remoto e EXECUTE local sob pedido delimitado.
- **Risk tier:** MEDIUM: configuração reversível, mas principal e alvo
  condicionam operações futuras; sem evidência de alcance, não executar.
- **Writeback externo:** não; consulta não pode acionar setup ou relink.
- **Execução pelo tier:** humano aprova o escopo, agente executa; autorização já
  presente no pedido é suficiente.
- **Side effects:** metadados/cache da CLI; não inspecionar conteúdo de arquivos
  de credenciais para conferir esse efeito.
- **Postcondition:** identidade e alvo coincidem com a delegação, ou há
  pendência/recusa explícita; escrita local fica limitada ao escopo aceito.
- **Audit:** relatório com versão, horário, alvo, nomes de variáveis e evidência
  de alcance; sem valores ou saída bruta sensível.
- **Reconciliação:** comparar seletores esperados com campos permitidos da
  resposta; divergência bloqueia operação e não dispara correção automática.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Conferir executável instalado e ajuda da versão. Selecionar somente um
   binding. Confirmar ownership, steward, delegação e ceiling DENTRO por
   evidência antes de qualquer chamada externa. PENDENTE não vira DENTRO apenas
   porque login funciona; atualizar contratos é da camada de criação.
2. A identidade é a sessão local da CLI aberta pelo Nobel (decisão de
   21-11-2026), sem token no cofre nem `secret-run`. Limitar o canal de saída a
   identidade, projeto e equipe. Não usar debug nem imprimir environment.
3. Vercel: `vercel whoami --json` e
   `vercel project inspect <projeto> --scope <equipe> --json`. Netlify:
   `netlify status --json`, em diretório autorizado; fora de pasta vinculada a
   site, o código de saída é 1, mas a conta e a equipe saem na resposta. Não
   executar login, link, init, status:hooks ou listagem ampla como fallback.
4. Comparar principal, conta/equipe, projeto e diretório com a entrada. Se o
   comando não expuser evidência suficiente, devolver PENDENTE e indicar
   exatamente o campo faltante, sem inventar equivalência.

## Critérios de aceite

- [ ] Binding e versão identificados; ceiling comprovado antes da consulta.
- [ ] Alvo inequívoco e nenhuma mudança remota ou exposição de segredo.
- [ ] Relatório separa VALIDADA, PENDENTE e RECUSADA, com evidência e limites.

## Saída

Relatório no workspace autorizado com principal, provedor, binding, projeto,
diretório, horário, evidência de scope e resultado. Vale para o alvo e a
credencial examinados; mudança nesses elementos invalida o aceite.
