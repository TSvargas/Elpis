---
id: aplicar-operacao-inbound
version: v1
agents:
- operador-inbound
requires_tasks:
- tasks/comercial/inbound/validar-conexao-inbound.md
- tasks/comercial/inbound/planejar-operacao-inbound.md
kb_domains:
- inbound
effect: write
integrations:
- meta-inbound-orison
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
argument-hint: '[binding Orison, alvo, objetivo, orçamento e workspace]'
---

# Aplicar operação de inbound

Executa somente a unidade delimitada e aprovada, com reconciliação.

## Entradas

Ids e valores concretos aprovados, teto, efeito, delegação HIGH e registro
prévio.

## Pré-condições

Binding meta-inbound-orison com principal, ownership, steward, conta Orison,
moeda/fuso, permissões e ceiling DENTRO comprovados antes da primeira chamada.
PENDENTE permite apenas evidência fornecida e proposta offline. BM ainda não
criada nesta rodada; conta Bluesmart não é alternativa. Credencial segregada por
secret-run e alvo explícito; nunca auth status, debug, leitura de segredos ou
wrapper genérico sem validação. Não configurar MCP nem autenticar por esta task.

Registrar intenção e aprovação antes da primeira mutação, com delegação HIGH
explícita se o agente executar. Aprovação da capacidade não autoriza a conta.

## Action Contract

- **Natureza:** escrita externa por CLI; não é Ontology Action.
- **Alvo e mudança:** entidades e campos da conta Orison explicitamente
  aprovados, do estado lido ao estado planejado.
- **Execution principal:** Nobel pela sessão ou principal delegado comprovado.
- **Right exigido:** READ e EXECUTE dentro do binding e do aval concreto.
- **Risk tier:** HIGH: alteração externa afeta entrega, dinheiro e terceiros;
  preparação pausada ainda muda estado remoto.
- **Writeback externo:** sim, +1 tier incorporado ao HIGH.
- **Execução pelo tier:** humano decide e executa, salvo delegação explícita da
  unidade; aprovação já suficiente não se pede novamente.
- **Side effects:** quota, biblioteca, aprendizado e exposição conforme ação;
  ativação pode gastar; nenhuma assinatura ou billing implícitos.
- **Postcondition:** cada id/campo/estado lido de volta e comparado ao plano, ou
  resultado INDETERMINADO sem repetir escrita.
- **Audit:** intenção e aval antes da mutação; ids, hora, evidência e resultado
  depois, no workspace autorizado; sem payload com segredos em KB.
- **Reconciliação:** get e comparação determinística de conta/campos; sem
  mecanismo disponível, devolver à execução humana antes de delegar escrita.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Conferir aval específico de ativação, pausa ou alteração imediata, com ids,
   valores, moeda e efeito. Revalidar conta e estado contra o plano. Mudança
   posterior ao aval ou estudo incompatível devolve proposta para revisão.
2. Exigir mecanismo de comparação/readback disponível antes da execução
   delegada; sem ele, execução humana e resultado PENDENTE. Não instalar
   transporte novo para contornar esse gate nem o ceiling.
3. Executar update da família necessária com somente campos aprovados. Exemplo
   de pausa:
   `meta --output json ads --ad-account-id CONTA campaign update ID --status PAUSED`.
   ACTIVE só com aval de ativação; nunca default ou aprovação herdada da
   preparação. Não usar delete/ARCHIVED, billing ou públicos.
4. Ler get de volta e comparar conta, estado, valores e dependências por
   mecanismo determinístico. Status ACTIVE não prova entrega, aprovação de
   anúncio ou resultado comercial. Nunca repetir após erro sem reconciliação.
5. Registrar resultado, discrepâncias, custo observado se disponível e próxima
   revisão. Encerrar como aplicado, parcial ou indeterminado conforme evidência;
   não afirmar performance antes da janela definida.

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
