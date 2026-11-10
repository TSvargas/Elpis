---
id: validar-conexao-outbound
version: v2
agents:
- operador-outbound
requires_tasks: []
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

# Validar conexão de outbound

Confere identidade, plano, elegibilidade e orçamento do adaptador de prospecção.

## Entradas

Principal e escopo delegados; evidências de ownership e alcance OAuth; plano
declarado; permissão para consultas sem custo; destino comercial autorizado.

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
- **Risk tier:** MEDIUM: dados comerciais e consumo limitado requerem alvo e
  orçamento; efeito de billing adicional ou envio não cabe nesta task.
- **Writeback externo:** não altera registros comerciais; enriquecimento afeta
  saldo. Não há entrega a terceiro nem assinatura neste contrato.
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

1. Ler binding, catálogo de planos e referência Apollo. Comparar alcance OAuth
   documentado com delegação; ausência de evidência mantém PENDENTE. Aprovar a
   ficha não prova credential ceiling nem conexão.
2. Com gate satisfeito, executar `apollo auth whoami`; conferir conteúdo, não
   somente exit code. `Not logged in.` devolve login ao Nobel; não abrir login.
3. Após canal de saída seguro, consultar `apollo users profile --credits`,
   `apollo usage credits` e `apollo usage api`. Projetar apenas campos
   necessários a identidade, plano, quota, uso, saldo e reset, sem imprimir
   payload bruto. Schema ainda não validado: se projeção segura não for
   possível, usar evidência sanitizada do responsável em vez de expor resposta
   inteira.
4. Distinguir saldo de consumo histórico. Confirmar conta Free e elegibilidade
   por email corporativo; não ler valor de credencial. Um 403 deve preservar a
   divergência documental e interromper, não sugerir compra obrigatória.
5. O teste mínimo de people search, de custo documentado zero, pertence à task
   pesquisar-prospects-outbound e requer critérios e teto; não pesquisar
   terceiros aqui. Emitir VALIDADA somente para campos comprovados. Atualizar
   contratos e plano canônico é trabalho da camada de criação, não desta
   consulta.

## Critérios de aceite

- [ ] Principal, escopo, plano, acesso e ceiling sustentados por evidência.
- [ ] Consulta e resultado correspondem ao pedido; teto respeitado.
- [ ] Nenhum segredo exposto, envio ou mutação comercial não autorizada.
- [ ] Resultado ou impedimento concreto registrado no workspace autorizado.

## Saída

Resultado sanitizado, origem, horário, consumo quando aplicável, lacunas e
próxima ação. Sem informação suficiente, devolver PENDENTE ou INDETERMINADO;
quota anunciada não é saldo e um exit code 0 não prova sucesso semântico.
