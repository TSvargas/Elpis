---
id: preparar-campanha-inbound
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

# Preparar campanha de inbound

Executa somente a unidade delimitada e aprovada, com reconciliação.

## Entradas

Plano aprovado, conta, peças aprovadas, limites, delegação HIGH e workspace.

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

1. Conferir aprovação da preparação, registro prévio e mecanismo de readback. Se
   não houver verificação determinística disponível, devolver à execução humana;
   não declarar comparação feita por narrativa. Revalidar antes/conta.
2. Conferir ajuda da versão aprovada para campanha, conjunto, criativo e
   anúncio. Usar create apenas para entidades listadas no plano e em ordem de
   dependência.
   `meta --output json ads --ad-account-id CONTA campaign create --name NOME --objective OBJETIVO --status PAUSED`
   é forma mínima, não plano completo. Definir PAUSED explicitamente em cada
   entidade que suporta status; biblioteca de criativos exige aval próprio, sem
   fingir que possui estado PAUSED.
3. Após cada escrita, consultar get pelo id retornado e comparar campos e conta.
   Anotar ids e estados antes de continuar. Divergência, atividade inesperada ou
   erro interrompe; não ativar nem pausar compensatoriamente sem autorização.
4. Timeout/5xx exige reconciliar existência antes de repetir; identificador
   ausente exige pesquisa delimitada. Sem prova inequívoca, INDETERMINADO.
5. Entregar estrutura, previews quando disponíveis, diferenças e ids para
   revisão humana. Aprovação da preparação não é aprovação da ativação.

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
