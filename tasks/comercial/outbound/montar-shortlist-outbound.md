---
id: montar-shortlist-outbound
version: v1
executor: worker
perfil: padrao
mecanismo: scripts/comercial/prospeccao.py
agents: [operador-outbound]
requires_tasks: []
kb_domains: [outbound]
effect: write
integrations:
- receita-cnpj-publico
- overture-lugares-publico
- apify-locais
- sites-empresas-publicos
- notion-crm
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Montar shortlist de contas para outbound

Encadeia descoberta, cruzamento, enriquecimento e quadro proprietário por CNPJ.
Grava as contas no CRM quando a operação `registrar` estiver autorizada.

## Entradas

Nome ou CNAE fiscal principal, filtros opcionais de município, UF e porte,
limite da shortlist de 1 a 100 e orçamento Apify em USD. Para Apify, delimite
uma cidade e UF no resultado do CNPJ. Quando o nome ou a descrição do CNAE não
representar o recorte comercial, informe `--categoria-apify`. O valor padrão de
`--orcamento-usd` é zero. `registrar` recebe o ID de uma shortlist local.

## Pré-condições

Bases locais publicadas e adequadas ao recorte. Use os critérios de seleção, a
finalidade B2B e o recorte já aprovados pelo Nobel. Um orçamento positivo exige
que a lacuna de cobertura, nota ou avaliações justifique o gasto autorizado, e
que `apify-locais` esteja ativo com ceiling DENTRO.

Antes de chamar `registrar`, tenha delegação aplicável ao lote de Contas e
binding `notion-crm` com ceiling DENTRO. Registre intenção, alvo e delegação
conforme [registrar CRM](../crm/registrar-crm.md).

## Action Contract

- **Natureza:** escrita de engenharia local em `montar`, execução externa
  onerosa quando Apify for solicitado e escrita externa de Contas em
  `registrar`.
- **Alvo e mudança:** shortlist e log locais, execução e cache Apify
  delimitados, e upsert por CNPJ no data source Contas do CRM Orison.
- **Execution principal:** operador local da Orison, conta própria no Apify e
  bot Elpis CRM no Notion, conforme cada binding.
- **Right exigido:** READ nas fontes públicas e EXECUTE no orçamento Apify e nas
  escritas de Contas já delegadas pelo Nobel.
- **Risk tier:** MEDIUM. Gasto limitado e inscrição de contas no CRM. Quadro
  proprietário armazenado somente na shortlist local.
- **Writeback externo:** Apify reserva consumo no livro-razão e limita cobrança.
  `registrar` envia nome, CNPJ, site e telefone comercial confirmados por fonte
  independente do Google e `place_id` associado, quando disponíveis.
- **Execução pelo tier:** o Nobel delimita recorte, gasto e delegação. O
  operador chama o mecanismo no recorte autorizado.
- **Side effects:** leitura pública de sites, cache dos adaptadores, consumo
  opcional de Apify e criação ou atualização de Contas em `registrar`.
- **Postcondition:** shortlist e auditoria privadas, oposição reaplicada e
  recibos do CRM conferidos pelo adaptador com leitura de volta por CNPJ.
- **Audit:** registre ID, competência, contagens, gasto e truncamentos. Cada
  consulta de quadro registra CNPJ, finalidade, fonte e data antes de ler a
  Receita. Os nomes e documentos de sócios ficam no arquivo da shortlist.
- **Reconciliação:** Apify acompanha o mesmo `run_id`; POST incerto é resolvido
  no livro-razão. Confirme resultado incerto do CRM pela chave CNPJ antes de
  repetir. Apresente lacunas dos recibos ao Chief.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

```sh
python3 scripts/comercial/prospeccao.py montar --cnae CNAE --municipio MUNICIPIO --uf UF --limite 30
python3 scripts/comercial/prospeccao.py registrar ID
```

`montar` busca até 100 estabelecimentos na Receita, aplica oposição, cruza os
CNPJs com a Overture e usa Apify somente com orçamento positivo. O cruzamento
Apify usa a régua de pontos da Overture sobre o endereço cadastral, que não
entra na shortlist; sem prova de endereço, aceita nome exato com município e
UF. Exige associação única no recorte e contatos compatíveis quando
comparáveis. Telefone da Receita que não é de contador também prova o
casamento, com a Overture e com o Apify. A seguir o mecanismo lê os sites
disponíveis, monta `telefones_contato[]` por origem, reaplica oposição e ordena
por presença de site, e-mail institucional e telefone ligável, depois por porte
e nota Google decrescentes, com CNPJ crescente como desempate. Consulta e audita o quadro somente dos selecionados. `registrar`
reaplica a oposição corrente e chama o adaptador tipado do CRM via `secret-run`
para cada CNPJ. Tratamento de contatos de pessoas segue as tasks de Apollo.

## Critérios de aceite

- [ ] Recorte, competência, atribuição Overture e truncamentos estão
      registrados.
- [ ] Gasto zero sem orçamento; custo desconhecido consta como nulo.
- [ ] Sócios restritos à shortlist local e só e-mails institucionais retidos.
- [ ] Falhas de candidato constam do resultado e falhas de ambiente interrompem.
- [ ] `registrar` entrega recibo por CNPJ e explicita lacunas.

## Saída

Resumo JSON com ID e contagens. A shortlist e `auditoria-quadro.jsonl` ficam em
`~/.local/share/orison/prospeccao/`, sob `XDG_DATA_HOME` quando definido.
`registrar` devolve JSON com recibos de Contas.
