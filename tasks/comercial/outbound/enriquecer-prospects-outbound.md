---
id: enriquecer-prospects-outbound
version: v2
agents:
- operador-outbound
requires_tasks:
- tasks/comercial/outbound/validar-conexao-outbound.md
- tasks/comercial/outbound/pesquisar-prospects-outbound.md
kb_domains:
- outbound
effect: write
integrations:
- apollo-outbound
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
argument-hint: '[binding, critérios, orçamento e workspace comercial]'
---

# Enriquecer prospects de outbound

Completa apenas lacunas necessárias dos candidatos priorizados, com teto de
créditos.

## Entradas

Shortlist deduplicado; campos estritamente necessários; saldo/reset conferidos;
custo máximo verificável por unidade; reserva; teto explicitamente aprovado;
workspace e critério de dado útil. Lote exige estimativa apresentada e aval.

## Pré-condições

Binding `apollo-outbound` com ownership, steward, delegação e ceiling DENTRO
comprovados antes de qualquer consulta. Com PENDENTE, trabalhar apenas com
evidência fornecida e devolver os campos faltantes. Não autenticar para
descobrir o próprio alcance. Registrar pedido e escrita incidental OAuth
autorizada. Autorização existente e delimitada não se pede novamente. CLI pode
renovar token; no Codex respeitar escalada do runtime, sem ler credential store.

## Action Contract

- **Natureza:** escrita de engenharia local incidental da CLI e consulta
  externa; consumo de créditos somente na task de enriquecimento e dentro do
  orçamento aprovado.
- **Alvo e mudança:** workspace comercial autorizado recebe o próprio resultado;
  sessão OAuth pode renovar cache. Nenhuma mutação de CRM, conta ou campanha.
- **Execution principal:** principal do binding, Nobel pela sessão.
- **Right exigido:** READ remoto e EXECUTE local, no escopo previamente
  delegado.
- **Risk tier:** MEDIUM: LOW para consulta delimitada, elevado por consumo
  externo de créditos; cobrança adicional ou envio ficam fora do contrato.
- **Writeback externo:** sim, +1 tier pelo consumo de créditos. Não altera
  registros comerciais, não envia mensagens nem contrata plano.
- **Execução pelo tier:** humano aprova escopo e eventual teto de consumo;
  agente executa a unidade delimitada, com audit.
- **Side effects:** OAuth local, contadores de API e, no enriquecimento,
  créditos.
- **Postcondition:** resultado corresponde a principal, alvo e orçamento ou
  retorna PENDENTE/FALHOU/INDETERMINADO com razão explícita.
- **Audit:** versão, horário, consulta sem segredo, contadores, ids necessários
  e resultado sanitizado no workspace comercial, nunca em KB.
- **Reconciliação:** comparar plano com resultado e métricas antes/depois;
  timeout não autoriza retry que possa cobrar novamente.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Eliminar registros já enriquecidos e ainda válidos; registrar motivo para
   cada nova consulta. Priorizar email profissional; não pedir celular, email
   pessoal, AI research ou waterfall por default. Conferir configuração do
   serviço por evidência: ausência de flag na CLI não prova desativação.
2. Calcular orçamento disponível como mínimo de saldo menos reserva e teto
   autorizado. Usar `scripts/engenharia/calcular-valor-plano.py` com
   `orcamento-creditos` para limitar unidades; preencher o schema da task
   avaliar-plano-servico, com zero monetário somente se realmente aplicável. Se
   custo máximo ou saldo não estiver conhecido, não executar lote.
3. Antes do primeiro consumo, apresentar estimativa, dados, quantidade e teto;
   obter aval específico se ainda não existir. Primeiro uso é uma unidade,
   dentro do mesmo aval. `apollo people enrich --linkedin <url>` usa identidade
   confiável. Não adicionar `--reveal-personal-emails`. CLI 2.1.0 não oferece
   flags de telefone/waterfall nessa ajuda: sem configuração verificável,
   devolver impedimento em vez de inventar argumentos.
4. Ler saldo e resultado sanitizado; comparar custo real ao orçamento. Contador
   com atraso ou consumo concorrente torna delta inconclusivo: pausar antes de
   ampliar. Não repetir dado ausente às cegas. Timeout reconcilia consumo e
   resposta antes de qualquer nova tentativa.
5. Processar somente candidatos restantes aprovados enquanto cada próxima
   consulta couber no orçamento. Bulk não barateia pessoa; reservar lote para
   primeiro uso individual validado e reconciliação disponível. Parar em 403,
   discrepância, reset, mudança de plano, teto ou resultado suficiente.
6. Entregar dados úteis, falhas, gasto, saldo remanescente e contribuição ao
   shortlist. Não gravar CRM, enviar emails ou adicionar a sequences. Upgrade
   eventual segue avaliar-plano-servico e decisão separada do Nobel.

## Critérios de aceite

- [ ] Principal, escopo, plano, acesso e ceiling sustentados por evidência.
- [ ] Consulta e resultado correspondem ao pedido; teto respeitado.
- [ ] Nenhum segredo exposto, envio ou mutação comercial não autorizada.
- [ ] Resultado ou impedimento concreto registrado no workspace autorizado.

## Saída

Resultado sanitizado, origem, horário, consumo quando aplicável, lacunas e
próxima ação. Sem informação suficiente, devolver PENDENTE ou INDETERMINADO;
quota anunciada não é saldo e um exit code 0 não prova sucesso semântico.
