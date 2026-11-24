---
id: registrar-crm
version: v3
executor: mecanismo
mecanismo: scripts/comercial/crm.py
agents: [operador-crm]
requires_tasks: []
kb_domains: [crm]
effect: write
integrations: [notion-crm]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Registrar CRM

Grava uma conta, um contato ou uma oportunidade no CRM da Orison, ou anexa uma
nota à página de uma conta. Comprova a pós-condição por leitura de volta.

## Entradas

- Conta com nome e CNPJ. Contato com nome, email, CNPJ da conta e base legal.
- Oportunidade nova com nome, problema e CNPJ da conta. Atualização com ID da
  oportunidade e ao menos um campo da lista permitida.
- Nota com CNPJ de conta existente, título e arquivo Markdown em UTF-8. O
  conteúdo não leva documento (CPF) nem faixa etária. Nome e qualificação de
  sócio só entram nas notas de quadro proprietário e de pesquisa pré-reunião
  (decisão do Nobel em 24-11-2026).
- Origem do dado e, quando o estágio registra uma decisão comercial, a
  referência canônica correspondente no Git.

## Pré-condições

Binding ativo com ceiling DENTRO. Antes da primeira mutação, registre intenção,
alvo e delegação 2A aplicável ao pedido. Confirme cobertura contratual para dado
de cliente. Para contato, informe a base legal já determinada. Se o estágio
refletir gate ou compromisso, confira a decisão ratificada em `comercial/venda`
e informe o registro no Git.

## Action Contract

- **Natureza:** escrita externa de operação comercial.
- **Alvo e mudança:** uma linha em Contas, Contatos ou Oportunidades do CRM da
  Orison. Chaves CNPJ, email, conta × problema na criação da oportunidade e ID
  na atualização. Relação do contato e da oportunidade usa o CNPJ da conta. Nota
  acrescenta blocos à página de Contas, com chave CNPJ × título.
- **Execution principal:** bot Elpis CRM, delegado pelo Nobel em conta própria.
- **Right exigido:** EXECUTE dentro da 2A e da ficha aprovada, após ativação.
- **Risk tier:** MEDIUM. Efeito externo de escopo estreito e reversão manual.
- **Writeback externo:** sim. Grava propriedades permitidas ou anexa os blocos
  da nota no Notion.
- **Execução pelo tier:** Nobel aprova o binding e a delegação. A operação
  delimitada segue a 2A no guarda ativo e testado.
- **Side effects:** relações bidirecionais autorizadas e consumo de quota da
  integração. O adaptador serializa seus processos locais.
- **Postcondition:** leitura de volta confere ID, parent, chave e propriedades
  enviadas. No anexo, confere o título e os blocos enviados. Nenhum sucesso
  inferido de HTTP 2xx isolado.
- **Audit:** registre intenção, hora, alvo, delegação e recibo sanitizado no
  workspace autorizado. Preserve a referência do Git para decisões de venda.
- **Reconciliação:** o adaptador relê pela chave antes de repetir e após
  resultado incerto. Chave duplicada ou resultado indeterminado retorna ao
  Nobel. A reversão é manual pelo Nobel, com o estado anterior conferido.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

Use `registrar-conta`, `registrar-contato`, `registrar-oportunidade` ou
`atualizar-oportunidade` com
`secret-run NOTION_CRM_API_TOKEN -- python3 scripts/comercial/crm.py`. Use
`python3 scripts/comercial/crm.py SUBCOMANDO --help` para os parâmetros. Quando
a task `localizar-empresa-places` confirmar o estabelecimento, passe somente o
dado do Google `place_id` via `registrar-conta --google-place-id PLACE_ID`, com
nome e CNPJ de fonte cadastral. Se a conta já existe, preserve o nome
registrado. Site, telefone e demais atributos de Places ficam transitórios. Em
Contas (`--site`, `--telefone`), site vem de fonte independente do Google e
telefone pode vir também do Google Maps via Apify (decisão do Nobel em
21-11-2026). Preserve o recibo anterior quando corrigir uma linha existente.

Para anexar uma nota, use
`anotar-conta --cnpj CNPJ --titulo TITULO --arquivo ARQUIVO.md` com o mesmo
prefixo. Use títulos `#`, `##`, `###`, itens `- ` e parágrafos em texto simples.
Revise título e arquivo para retirar documentos e faixas etárias; pessoa física
só aparece como sócio, por nome e qualificação, na nota de pesquisa pré-reunião.
O título conta no limite de 100 blocos. Cada bloco admite até 2.000 caracteres.
A conta deve existir em Contas. `ANOTADA` informa os IDs da conta e do bloco de
título e a contagem de blocos conferidos. `JA_ANOTADA` informa os IDs da conta e
do título existente. Em resultado incerto, preserve a mesma chave para
reconciliação.

## Critérios de aceite

- [ ] Chave normalizada, conta relacionada conferida e alvo dentro do recorte.
- [ ] O recibo prova a leitura de volta, o estado já existente ou a pendência.
- [ ] Nota livre de dados pessoais. Anexo único por título na conta, com
      contagem conferida no anexo novo ou referência ao título existente.
- [ ] Mudança de estágio tem interpretação compatível com a evidência no Git.

## Saída

JSON com o resultado e os IDs e chaves necessários. Em caso de dúvida sobre a
mutação, encaminhe o recibo ao Nobel para reconciliação e eventual reversão.
