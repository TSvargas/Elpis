---
id: diagnosticar-deployment
version: v1
agents: [operador-deploy]
requires_tasks: [tasks/engenharia/deployment/validar-conexao-deploy.md]
kb_domains: [deployment]
effect: write
integrations: [vercel-deployment, netlify-deployment]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
argument-hint: "[deployment id, sintoma, alvo e janela de observação]"
---

# Diagnosticar deployment

Entrega evidência, hipótese e teste seguinte para uma entrega identificada. Não
executa correção, rerun ou rollback. Write reconhece configuração local
incidental da CLI, mesmo quando o diagnóstico remoto é somente leitura.

## Entradas

Deployment id e projeto/site; sintoma e janela; validação de conexão vigente ou
export sanitizado com origem; autorização de consulta e escrita local; destino
do relatório no workspace operacional.

## Pré-condições

Registrar escopo antes da consulta. Chamada externa somente com ceiling DENTRO;
export sanitizado permite análise offline sem afirmar conexão live. Logs só
entram por canal que garanta exclusão de segredos antes da leitura pelo agente.
Sem essa garantia, devolver necessidade de evidência sanitizada.

## Action Contract

- **Natureza:** escrita de engenharia local e consulta externa autorizada.
- **Alvo e mudança:** metadados locais incidentais da CLI e relatório;
  deployment remoto não muda.
- **Execution principal:** principal autorizado do binding; Nobel pela sessão.
- **Right exigido:** READ remoto e EXECUTE local no escopo autorizado.
- **Risk tier:** MEDIUM: escrita local reversível, consulta potencialmente
  sensível, limitada ao deployment e à janela definidos.
- **Writeback externo:** não; comandos que mudam estado ficam excluídos.
- **Execução pelo tier:** humano aprova o escopo; agente executa sem repetir
  confirmação já coberta pelo pedido.
- **Side effects:** cache/configuração local; nenhuma correção ou comunicação
  com terceiros é autorizada pelo diagnóstico.
- **Postcondition:** relatório distingue observação, hipótese e desconhecido;
  evidencia a entrega correta e não atribui sucesso de correção não executada.
- **Audit:** ids, horário, janela, versão e evidência sanitizada no workspace
  operacional; nunca logs completos indiscriminados.
- **Reconciliação:** cruzar id/projeto/horário da evidência com a entrada;
  divergência invalida conclusão e não autoriza consulta ampliada.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

Usar o adaptador para observar estado por id. Vercel:
`vercel inspect <deployment> --scope <equipe> --json`; logs de build por
`vercel inspect <deployment> --logs` somente através do canal seguro. Netlify:
consulta restrita `netlify api getDeploy --data <json-com-deploy_id>` com
projeção dos campos necessários; logs por
`netlify logs --deploy-id <id> --source deploy --since <janela> --json`, também
sob tratamento anterior à leitura pelo agente.

Separar build, execução, configuração de alvo e disponibilidade do fornecedor.
Correlacionar mudanças pela revisão e pelo horário; proximidade temporal não
prova causalidade. Cada hipótese deve indicar evidência favorável, limite e
próximo teste. Se o teste modificar estado, entregá-lo como proposta, sem
executar dentro desta task. Se nenhum sinal sustentar uma causa, declarar
diagnóstico inconclusivo.

## Critérios de aceite

- [ ] Evidência pertence ao deployment e à janela autorizados.
- [ ] Valores sensíveis não foram lidos nem persistidos pelo agente.
- [ ] Observações e hipóteses separadas; nenhum efeito corretivo implícito.

## Saída

Relatório no workspace da aplicação: alvo, sintoma, evidência, hipótese,
contraevidência, teste seguinte e condição de devolução. Export offline traz
data e limitações; não comprova estado atual nem conexão operacional.
