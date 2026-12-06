---
id: planejar-operacao-inbound
version: v1
executor: chief
perfil: padrao
mecanismo: scripts/engenharia/calcular-valor-plano.py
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
---

# Planejar operação de inbound

Produz evidência ou proposta delimitada, sem mudar a conta.

## Entradas

Diagnóstico, objetivo, hipótese, peças aprovadas, verba, critério de parada e
workspace.

## Pré-condições

Binding meta-inbound-orison com principal, ownership, steward, conta Orison,
moeda/fuso, permissões e ceiling DENTRO comprovados antes da primeira chamada.
PENDENTE permite apenas evidência fornecida e proposta offline. BM ainda não
criada nesta rodada; conta de cliente externo não é alternativa. Credencial segregada por
secret-run e alvo explícito; nunca auth status, debug, leitura de segredos ou
wrapper genérico sem validação. Não configurar MCP nem autenticar por esta task.

## Execução

1. Conferir gates comerciais de venda e peça de design quando aplicáveis; não
   produzir mídia ou aprovar oferta implicitamente. Nomear conta, ids,
   dependências e efeito de cada operação. Sem conta, preparar somente proposta
   sem execução.
2. Ler estado autorizado por get/list da família; com export, preservar idade e
   exigir revalidação antes da escrita. Registrar antes/depois, campo, unidade,
   moeda, fuso, orçamento por nível e autorização necessária.
3. Classificar preparação PAUSED, biblioteca, ativação, pausa ou alteração
   imediata. Decidir defaults de público, posicionamento, objetivo e orçamento;
   nada herdado do cliente ou da recomendação da ferramenta.
4. Dimensionar custo com calcular-valor-plano, premissas da mesma moeda/período,
   margem incremental sem dupla contagem. Não inferir limite de gasto real da
   simples soma de orçamento diário; definir teto e monitoramento autorizados.
5. Entregar plano fechado, hipótese, métrica, data de revisão, limites e
   operações fora do recorte. Nenhuma preparação ou publicação nesta task.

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
