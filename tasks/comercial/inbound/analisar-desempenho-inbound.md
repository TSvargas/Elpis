---
id: analisar-desempenho-inbound
version: v1
agents:
- operador-inbound
requires_tasks:
- tasks/comercial/inbound/validar-conexao-inbound.md
kb_domains:
- inbound
effect: read
integrations:
- meta-inbound-orison
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
argument-hint: '[binding Orison, alvo, objetivo, orçamento e workspace]'
---

# Analisar desempenho de inbound

Produz evidência ou proposta delimitada, sem mudar a conta.

## Entradas

Binding validado, conta, período, nível, métricas, limite e workspace.

## Pré-condições

Binding meta-inbound-orison com principal, ownership, steward, conta Orison,
moeda/fuso, permissões e ceiling DENTRO comprovados antes da primeira chamada.
PENDENTE permite apenas evidência fornecida e proposta offline. BM ainda não
criada nesta rodada; conta Bluesmart não é alternativa. Credencial segregada por
secret-run e alvo explícito; nunca auth status, debug, leitura de segredos ou
wrapper genérico sem validação. Não configurar MCP nem autenticar por esta task.

## Execução

1. Fixar período, fuso, moeda, nível e janela de atribuição, sem default
   silencioso. Fonte pode ser export fornecido, com proveniência e sem chamada
   externa.
2. Se conexão autorizada, usar
   `meta --output json ads --ad-account-id CONTA insights get --since INICIO --until FIM --limit LIMITE`
   e campos necessários. Exigir status e schema coerentes; saída bruta não vai
   para o contexto do agente. Guardar export restrito com envelope no workspace
   autorizado.
3. Registrar número de linhas, limite e evidência de cobertura. Default 50 não
   prova total; sem paginação validada, resultado é PARCIAL. Comparar com fonte
   de controle fornecida pelo Nobel antes do primeiro relatório conclusivo.
4. Usar mecanismo determinístico para totais/razões; não somar alcance único ou
   médias de recortes. Separar clique/conversa, lead qualificado, venda e
   margem. Falta de rastreamento não vira receita inferida.
5. Entregar hipótese e limites, sem mutação. Guidance é insumo; estudo em curso
   exige preservação do desenho. Não reusar thresholds da Bluesmart.

## Critérios de aceite

- [ ] Conta, autorização e ceiling comprovados ou execução bloqueada.
- [ ] Resultado com origem, cobertura e limites; nenhum dado do cliente copiado.
- [ ] Nenhuma operação fora do plano; escrita incerta não foi repetida.
- [ ] Artefato sanitizado no workspace autorizado, sem segredos na saída.

## Saída

Evidência e resultado com estado explícito: CONCLUÍDO, PARCIAL, PENDENTE ou
INDETERMINADO. Nenhuma conclusão de performance ou sucesso por exit code
isolado.

## Falhas conhecidas

BM/conta inexistente impede uso remoto. 401/403 ou alvo divergente interrompem.
429 respeita servidor e orçamento; não virar retry de escrita. Schema, quota ou
paginação desconhecidos permanecem lacuna. Acesso ao MCP de cliente não é
fallback.
