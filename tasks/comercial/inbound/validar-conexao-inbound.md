---
id: validar-conexao-inbound
version: v1
agents:
- operador-inbound
requires_tasks: []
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

# Validar conexão de inbound

Produz evidência ou proposta delimitada, sem mudar a conta.

## Entradas

Binding e evidências da BM/conta, delegação, ceiling e workspace autorizado.

## Pré-condições

Binding meta-inbound-orison com principal, ownership, steward, conta Orison,
moeda/fuso, permissões e ceiling DENTRO comprovados antes da primeira chamada.
PENDENTE permite apenas evidência fornecida e proposta offline. BM ainda não
criada nesta rodada; conta Bluesmart não é alternativa. Credencial segregada por
secret-run e alvo explícito; nunca auth status, debug, leitura de segredos ou
wrapper genérico sem validação. Não configurar MCP nem autenticar por esta task.

## Execução

1. Comparar evidências de conta, principal e escopo delegado antes de consultar.
   Ficha aprovada não ativa binding. Ausência devolve PENDENTE, sem descobrir
   alcance usando a própria credencial.
2. Com gates satisfeitos,
   `meta --output json ads --ad-account-id CONTA adaccount get CONTA`; projetar
   apenas id, moeda, fuso e estado necessários. Comparar com alvo autorizado;
   qualquer divergência interrompe.
3. Conferir páginas, acesso e configuração pretendida somente quando necessários
   e autorizados. Não listar contas alheias. Quota/plano não comprovados ficam
   PENDENTES; login não prova elegibilidade ou pagamento.
4. Entregar campos comprovados e lacunas; registrar evidência no workspace.
   Delta do binding canônico passa pela camada de criação; nunca marcar DENTRO
   por mera resposta HTTP 200.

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
