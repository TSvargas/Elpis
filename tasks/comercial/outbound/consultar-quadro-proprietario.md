---
id: consultar-quadro-proprietario
version: v4
executor: mecanismo
mecanismo: scripts/comercial/cnpj.py
agents: [operador-outbound]
requires_tasks: []
kb_domains: [outbound]
effect: write
integrations: [receita-cnpj-publico]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Consultar quadro proprietário

Confere o cadastro e os sócios declarados para um CNPJ da shortlist em consulta
avulsa. O fluxo [`montar-shortlist-outbound`](montar-shortlist-outbound.md) já
consulta e audita o quadro local de cada conta selecionada.

## Entradas

Um CNPJ e a finalidade de inteligência comercial B2B no workspace autorizado.
Justifique a opção fresca por lacuna, recorte ou data da cópia mensal.

## Pré-condições

Consulta unitária dentro da finalidade aprovada pelo Nobel em 20-11-2026.
Registre a conta, a finalidade e a fonte pretendida antes da consulta. A via
fresca exige que a consulta pública do CNPJ esteja no recorte autorizado.

## Action Contract

- **Natureza:** escrita de engenharia local incidental da trava de frequência na
  via fresca, com leitura de cadastro público.
- **Alvo e mudança:** trava local da BrasilAPI e registro da finalidade no
  workspace autorizado, para um CNPJ.
- **Execution principal:** operador autorizado da Orison, sem credencial remota.
- **Right exigido:** READ cadastral e EXECUTE local no diretório autorizado.
- **Risk tier:** LOW. Efeito local mínimo, com dados de sócio minimizados.
- **Writeback externo:** não. A via fresca envia unicamente o CNPJ da empresa.
- **Execução pelo tier:** mecanismo com recorte e finalidade já autorizados.
- **Side effects:** uma requisição e intervalo local quando `--fresco` está
  ativo.
- **Postcondition:** CNPJ confere e CPF retorna apenas mascarado pela fonte.
- **Audit:** registre finalidade, CNPJ, fonte e data, sem nomes ou documentos de
  sócios.
- **Reconciliação:** preserve a proveniência das divergências. Um erro ou
  ausência local pede avaliação explícita da via fresca.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

Use `python3 scripts/comercial/cnpj.py consultar --cnpj CNPJ`. Com
justificativa, use `--fresco`. A consulta retorna o cadastro enriquecido
(`capital_social` numérico, `opcao_pelo_simples`, datas de opção/exclusão do
Simples, `natureza_juridica_descricao`, `motivo_situacao_descricao`,
`pais_descricao`, `cnaes_secundarios_detalhados` e `estabelecimentos_ativos`) e
o quadro da fonte para a conta (incluindo `faixa_etaria` e `pais_descricao`),
sem exportar listas de pessoas. A gravação no CRM é das tasks de shortlist e de
pesquisa pré-reunião, com nome e qualificação, nunca documento ou faixa.
Preserve a ligação com o CNPJ da conta.

Na base local, `opcao_pelo_simples` é nula quando a opção não está confirmada.
`estabelecimentos_ativos` exclui baixados e demais situações não ativas.
`faixa_etaria` pode ser nula na base v2. Na shortlist, use a faixa apenas para
decidir se cabe indicação nominal e guarde só os campos usados na lista.

## Critérios de aceite

- [ ] Um CNPJ validado, finalidade documentada e fonte explícita.
- [ ] Quadro restrito à conta e documento de pessoa física mascarado ou nulo.

## Saída

JSON de cadastro e sócios de uma conta, ou falha com motivo.
