---
id: pesquisar-prospects-outbound
version: v3
executor: worker
perfil: padrao
agents:
- operador-outbound
requires_tasks:
- tasks/comercial/outbound/validar-conexao-outbound.md
kb_domains:
- outbound
effect: write
integrations:
- apollo-outbound
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Pesquisar prospects de outbound

Produz shortlist deduplicado para qualificação, sem gastar créditos de
enriquecimento.

## Entradas

Validação atual do mesmo binding; ICP e sinais explícitos; exclusões; filtros,
teto de páginas e candidatos; workspace e prazo de validade dos dados.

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

Para descoberta de contas, consulte primeiro a base local pela task
`buscar-empresas-cnpj`. Se a identificação de uma conta da shortlist exigir
localização, avalie `localizar-empresa-places` quando o binding estiver ativo.
Use Apollo para lacunas de pesquisa de pessoas. Os gates de cada adaptador
se aplicam à sua própria operação.

1. Confirmar validação, acesso à busca e limite de requisições. Preparar filtros
   que expressem ICP; não derivar score institucional novo. Usar critérios já
   aprovados e devolver ambiguidade ao Nobel.
2. Consultar
   `apollo people search --title <cargo> --employees <min,max> --per-page <n> --page <n>`
   com valores concretos autorizados. `--industry` exige IDs; texto livre usa
   `--keyword-tags`. Preferir filtros de empresa nessa busca quando evitarem uma
   consulta paga sem perder o critério. `people employees` só se apropriado e
   habilitado. Não chamar companies/news/enrich/get como fallback gratuito.
3. Paginar apenas até o teto ou critério de suficiência. 403 para; 429 segue
   janela/Retry-After do servidor; respeitar minuto, hora e dia por endpoint e
   equipe, incluindo outros consumidores. Não abrir múltiplas chaves/contas para
   contornar limites. Não assumir que versão da CLI prova entitlement.
4. Projetar só campos necessários; deduplicar por id e identificadores
   confiáveis no workspace autorizado, usando mecanismo local existente ou
   código pontual conferido. Não fundir homônimos automaticamente.
5. Entregar shortlist com evidência de encaixe, lacunas de dados e exclusões,
   separado do conjunto bruto de trabalho. Não enriquecer automaticamente.
   Registrar páginas, tempo e candidatos únicos úteis para medir eficiência.

## Critérios de aceite

- [ ] Principal, escopo, plano, acesso e ceiling sustentados por evidência.
- [ ] Consulta e resultado correspondem ao pedido; teto respeitado.
- [ ] Nenhum segredo exposto, envio ou mutação comercial não autorizada.
- [ ] Resultado ou impedimento concreto registrado no workspace autorizado.

## Saída

Resultado sanitizado, origem, horário, consumo quando aplicável, lacunas e
próxima ação. Sem informação suficiente, devolver PENDENTE ou INDETERMINADO;
quota anunciada não é saldo e um exit code 0 não prova sucesso semântico.
