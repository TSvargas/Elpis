---
id: montar-shortlist-outbound
version: v5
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

Nome ou CNAE fiscal principal (com `--incluir-cnae-secundario` opcional),
filtros opcionais de município, UF, porte, Simples Nacional (`--simples s` ou
`n`), capital social mínimo (`--capital-min`), matriz (`--somente-matriz`) e
natureza jurídica (`--natureza-juridica`), limite da shortlist de 1 a 100 e
orçamento Apify em USD. Porte e capital social mínimo não filtram por padrão: a
shortlist só ordena por porte. Entram como filtro quando o Nobel pedir na
rodada, com o recorte registrado, e nunca valem como juízo de capacidade de
pagar (DR-14, Parâmetros vigentes, item 3, importada por decisão do Nobel;
decisão 1A de 25-11-2026). Para Apify, delimite uma cidade e UF no resultado do
CNPJ. Quando o nome ou a descrição do CNAE não representar o recorte comercial,
informe `--categoria-apify`. O valor padrão de `--orcamento-usd` é zero.
`--repetir` aceita contas já listadas em shortlist anterior. `registrar` e
`ligacoes` recebem o ID de uma shortlist local. `opor` recebe um `--cnpj`,
`--telefone` ou `--dominio` de quem pediu para não ser contatado.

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
- **Alvo e mudança:** shortlist, lista de ligação e log locais, lista local de
  oposição em `opor`, execução e cache Apify delimitados, e upsert por CNPJ no
  data source Contas do CRM Orison.
- **Execution principal:** operador local da Orison, conta própria no Apify e
  bot Elpis CRM no Notion, conforme cada binding.
- **Right exigido:** READ nas fontes públicas e EXECUTE no orçamento Apify e nas
  escritas de Contas já delegadas pelo Nobel.
- **Risk tier:** MEDIUM. Gasto limitado e inscrição de contas no CRM. Documento
  e faixa etária de sócio ficam só na shortlist local.
- **Writeback externo:** Apify reserva consumo no livro-razão e limita cobrança.
  `registrar` envia nome, CNPJ, site confirmado pela leitura, o primeiro
  telefone de contato que não seja compartilhado, inclusive o do Google via
  Apify, e `place_id` associado, quando disponíveis. Depois, anexa na página da
  Conta a nota "Quadro proprietário · Receita AAAA-MM" (`crm.py anotar-conta`)
  com nome, qualificação e ano de entrada dos sócios indicados, a contagem dos
  demais e as sócias pessoas jurídicas, sem documento nem faixa etária (decisão
  do Nobel em 24-11-2026). Nota que falha vira lacuna da conta, sem desfazer o
  cadastro; a mesma competência devolve `JA_ANOTADA`.
- **Execução pelo tier:** o Nobel delimita recorte, gasto e delegação. O
  operador chama o mecanismo no recorte autorizado.
- **Side effects:** leitura pública de sites, cache dos adaptadores, consumo
  opcional de Apify, criação ou atualização de Contas e nota do quadro em
  `registrar` e gravação na lista local de oposição em `opor`.
- **Postcondition:** shortlist e auditoria privadas, oposição reaplicada e
  recibos do CRM conferidos pelo adaptador com leitura de volta por CNPJ.
- **Audit:** registre ID, competência, contagens, gasto e truncamentos. Cada
  consulta de quadro registra CNPJ, finalidade, fonte e data antes de ler a
  Receita. A shortlist guarda somente as indicações usadas na lista de ligação e
  a contagem de outras pessoas elegíveis.
- **Reconciliação:** Apify acompanha o mesmo `run_id`; POST incerto é resolvido
  no livro-razão. Confirme resultado incerto do CRM pela chave CNPJ antes de
  repetir. Apresente lacunas dos recibos ao Chief.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

```sh
python3 scripts/comercial/prospeccao.py montar --cnae CNAE --municipio MUNICIPIO --uf UF --limite 50
python3 scripts/comercial/prospeccao.py registrar ID
python3 scripts/comercial/prospeccao.py opor --telefone NUMERO
python3 scripts/comercial/prospeccao.py ligacoes ID
```

A busca na Receita descarta contas já listadas em shortlist local anterior e
avança no recorte por CNPJ até reunir 100 candidatos novos. Ao final, `montar`
grava `ID-ligacoes.md` ao lado da shortlist. Para cada conta, a lista traz os
números ligáveis com tipo e origem, sem o compartilhado, e até três pessoas
físicas do quadro. Vêm primeiro as qualificações com gestão, como
sócio-administrador, administrador, titular, presidente e diretor. A indicação
nominal exige qualificação elegível: menor pode ser sócio sem administrar
(Código Civil, art. 974, § 3º) e aparece com qualificação própria, que fica
fora, assim como a faixa 1 (0 a 12 anos). Faixa ausente, como na base v2, não
bloqueia (decisão do Nobel em 24-11-2026). Se faltar indicação, pergunte pelo
responsável. A ficha exibe capital social, contagem de estabelecimentos ativos
quando superior a um e a opção conhecida pelo Simples Nacional. Conta sem número
ligável vai para uma seção própria, onde pode constar a contagem de empresas por
compartilhamento, sem o número. A cada pedido de não contato, `opor` grava o
valor normalizado na lista de oposição, e `ligacoes` regera a lista com a
oposição corrente.

`montar` busca até 100 estabelecimentos na Receita, aplica oposição, cruza os
CNPJs com a Overture e usa Apify somente com orçamento positivo. O cruzamento
Apify usa a régua de pontos da Overture sobre o endereço cadastral, que não
entra na shortlist; sem prova de endereço, aceita nome exato com município e UF.
Exige associação única no recorte e contatos compatíveis quando comparáveis.
Telefone da Receita que não é de contador também prova o casamento, com a
Overture e com o Apify. A seguir o mecanismo lê os sites disponíveis, monta
`telefones_contato[]` por origem e exclui de todas as fontes os números marcados
pela Receita como compartilhados. Reaplica oposição e ordena por presença de
site, e-mail institucional e telefone ligável, depois por porte, nota Google e
capital social decrescentes, com CNPJ crescente como desempate. Consulta e
audita o quadro somente dos selecionados. Se o filtro `--simples` exigir
recarga, interrompe com `esquema_simples_ausente_recarregue_a_base`. `registrar`
reaplica a oposição corrente, confere compartilhamento e chama o adaptador
tipado do CRM via `secret-run` para cada CNPJ. Tratamento de contatos de pessoas
segue as tasks de Apollo.

## Critérios de aceite

- [ ] Recorte, competência, atribuição Overture e truncamentos estão
      registrados.
- [ ] Gasto zero sem orçamento; custo desconhecido consta como nulo.
- [ ] Sócios restritos à shortlist local e só e-mails institucionais retidos.
- [ ] Falhas de candidato constam do resultado e falhas de ambiente interrompem.
- [ ] `registrar` entrega recibo por CNPJ e explicita lacunas.
- [ ] Lista de ligação com permissão 0600, sem conta ou número em oposição.

## Saída

Resumo JSON com ID, contagens e o caminho da lista de ligação. A shortlist, a
lista e `auditoria-quadro.jsonl` ficam em `~/.local/share/orison/prospeccao/`,
sob `XDG_DATA_HOME` quando definido. `registrar` devolve JSON com recibos de
Contas; `opor` devolve REGISTRADO ou JA_CONSTAVA.
