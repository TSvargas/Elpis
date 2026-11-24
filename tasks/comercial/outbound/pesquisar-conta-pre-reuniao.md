---
id: pesquisar-conta-pre-reuniao
version: v1
executor: chief
perfil: padrao
mecanismo: scripts/comercial/cnpj.py
agents: [operador-outbound]
requires_tasks: []
kb_domains: [outbound, doutrina, crm]
effect: write
integrations:
  - receita-cnpj-publico
  - overture-lugares-publico
  - sites-empresas-publicos
  - notion-crm
  - apify-locais
  - google-maps-places
  - apollo-outbound
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Pesquisar conta antes da reunião

Cruza cadastro, fontes públicas e dados do setor para propor o status dos vetos
de seleção. Entrega dossiê privado, veredito do revisor-comercial e nota na
página da conta no CRM.

Origem nas decisões 1A, 2A e 3B de 24-11-2026 e na separação entre
pré-qualificação e discovery em F-GA-01-06. Os vetos seguem o MAP-GA-01-B em
`kb/conselho/doutrina/concepts/selection-function.md`.

## Entradas

| Entrada                        | Origem              | Obrigatória |
| ------------------------------ | ------------------- | ----------- |
| CNPJ                           | Nobel, CRM, Receita | Sim         |
| Data da reunião                | Nobel               | Sim         |
| Problema operacional candidato | Nobel, CRM          | Não         |
| Orçamento para fonte paga      | Nobel, na execução  | Não         |

## Pré-condições

Leia Selection Function nesta sessão. Registre o CNPJ, a finalidade da pesquisa
e a fonte do quadro antes da consulta. Antes da primeira mutação, registre
intenção, alvo e delegação 2A aplicável. Para a nota, confirme o binding
`notion-crm` ativo com ceiling DENTRO, o guarda ativo e testado e a cobertura
contratual de dados de cliente, quando aplicável. Apify, Places e Apollo exigem
orçamento explícito nesta execução e binding ativo com ceiling DENTRO. Quando
uma fonte estiver indisponível, registre a lacuna.

## Action Contract

- **Natureza:** escrita externa de operação comercial, com dossiê e auditoria
  locais.
- **Alvo e mudança:** dossiê privado de um CNPJ e anexo de uma nota
  institucional na página existente em Contas. Chave CNPJ × título.
- **Execution principal:** operador autorizado da Orison nos arquivos locais e
  bot Elpis CRM, delegado pelo Nobel, para a nota.
- **Right exigido:** READ das fontes autorizadas e EXECUTE local e no CRM dentro
  da 2A e da ficha aprovada. Fonte paga exige concessão aplicável.
- **Risk tier:** MEDIUM. Uma página no CRM próprio, com reversão manual.
- **Writeback externo:** sim. Anexa os blocos da nota no Notion por
  `registrar-crm`.
- **Execução pelo tier:** Nobel aprova o binding, a delegação e eventual
  orçamento. A nota segue a 2A no guarda ativo e testado.
- **Side effects:** auditoria do quadro, consumo de quota do CRM e eventual
  consumo autorizado dos adaptadores pagos. O CRM serializa processos locais.
- **Postcondition:** dossiê privado conferido. O adaptador confirma parent e
  CNPJ da conta e relê o título e os blocos da nota nova, ou localiza título já
  existente.
- **Audit:** registre intenção, hora, alvo, delegação, fontes, gasto e recibo
  sanitizado. Antes de ler o quadro, registre CNPJ, finalidade literal "pesquisa
  pré-reunião", fonte e data em
  `~/.local/share/orison/prospeccao/auditoria-quadro.jsonl`, sem dado de sócio.
- **Reconciliação:** o adaptador relê pela chave após resultado incerto e antes
  de qualquer repetição. Preserve o título. Leve chave duplicada ou resultado
  indeterminado ao responsável, pela task `registrar-crm`. A reversão é manual
  pelo Nobel, com o estado anterior conferido.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Registre a finalidade e consulte
   `python3 scripts/comercial/cnpj.py consultar --cnpj CNPJ` na base local. Siga
   `tasks/comercial/outbound/consultar-quadro-proprietario.md` para a auditoria.
   Retenha cadastro, porte, CNAE, capital social, contagem de estabelecimentos
   ativos, situação do Simples e quadro dessa conta. Opção nula, tabela
   indisponível ou faixa etária ausente é SEM EVIDÊNCIA para o sinal
   correspondente. Agregue o setor por CNAE principal, UF e porte na mesma
   competência. Consulte o SQLite local em modo somente leitura, juntando
   `estabelecimento` e `empresa` por `cnpj_basico`. Conte CNPJs básicos
   distintos das matrizes ativas (`matriz_filial = '1'` e situação `2` ou `02`)
   agrupados por CNAE, UF e porte. Registre competência, recorte e cobertura da
   base.
2. Cruze a conta com a Overture por
   `python3 scripts/comercial/lugares.py casar CNPJ`. Use
   `python3 scripts/comercial/sites.py enriquecer --url URL --cnpj CNPJ` para os
   canais institucionais. Leia páginas públicas, site e notícias com WebSearch e
   WebFetch. Confirme a identidade da empresa e registre URL, data, atribuição
   e, para as bases locais, competência ou release. Apify, Places e Apollo só
   entram para lacuna definida, sob o orçamento e o ceiling da execução e os
   limites das respectivas referências em `kb/comercial/outbound/references/`.
   LinkedIn fica com o Nobel no PWA, conforme a [referência do
   outbound][linkedin].
3. Grave o dossiê em `~/.local/share/orison/prospeccao/pre-reuniao/`, com
   permissão 0600 desde a criação. Inclua CNPJ, reunião, cadastro, quadro,
   recorte do setor e mapa de vetos. Para cada veto aplicável, declare critério
   de suficiência, evidência, fonte, data e status proposto PASSA, NÃO PASSA ou
   SEM EVIDÊNCIA. Explicite contradições entre fontes. Prepare perguntas de
   reunião só para vetos SEM EVIDÊNCIA. Use as seguintes evidências para
   investigar cada veto:

   - **Market Prior:** economia do mercado suporta ticket viável. Cruze os
     agregados da Receita com sinais econômicos públicos do setor. Registre SEM
     EVIDÊNCIA se densidade de empresas for o único sinal.
   - **Problem Fit:** consequência operacional suficiente, possibilidade de
     ação, outcome observável, acesso e viabilidade de dados e importância por
     frequência ou consequência. Procure sinais públicos do processo, escala,
     sistemas, registros e métricas. Confirme na reunião o que depende de acesso
     ou da operação interna. Sem problema candidato, marque Problem Fit sem
     avaliação e proponha apenas Market Prior e Account Viability.
   - **Account Viability:** sponsor ou operational ownership, capacidade de
     mudar e adotar e capacidade econômica da conta. Cruze sinais institucionais
     de governança, mudanças anteriores, cadastro, porte e capital. Apure na
     reunião mandato, disponibilidade, adoção e recursos ainda sem evidência.

4. Obtenha o veredito do revisor-comercial pela task
   `tasks/comercial/venda/avaliar-problema-conta.md`. Passe o mapa, as
   evidências e as lacunas. Registre no dossiê a resposta do revisor,
   preservando o status proposto. Admissibility mantém o slot vazio e os
   graduais de Account Leverage só ordenam contas viáveis.
5. Prepare o resumo em arquivo separado do dossiê, com setor e porte, sinais
   públicos com fonte e data, mapa com status proposto, veredito do revisor e
   perguntas da reunião. Revise título, texto e URLs para excluir dado pessoal,
   inclusive nome de pessoa física, documento, faixa etária ou dado de sócio.
   Use somente títulos `#`, `##`, `###`, itens `- ` e parágrafos em texto
   simples, com URLs diretas.
6. Siga `tasks/comercial/crm/registrar-crm.md` e use `crm.py anotar-conta` com o
   título `Pesquisa pré-reunião · AAAA-MM-DD` na data da execução. Preserve o
   título em repetições do mesmo dia e em reconciliações. Registre no dossiê o
   recibo sanitizado. Se retornar `conta_ausente`, marque a nota pendente.
   Cadastro de conta segue
   `tasks/comercial/outbound/montar-shortlist-outbound.md` ou `registrar-crm`,
   com a autorização dessas tasks. A pesquisa não envia mensagens nem contata a
   conta.

Outcome é CANDIDATO no Léxico. Admissibility é NÃO TRADUZIDO.

## Critérios de aceite

- [ ] Dossiê 0600 com cadastro, setor, competência, proveniência e auditoria do
      quadro com finalidade "pesquisa pré-reunião".
- [ ] Vetos aplicáveis com status proposto e critério de suficiência, evidência
      datada ou SEM EVIDÊNCIA. Perguntas só para as lacunas.
- [ ] Gasto zero sem orçamento e veredito emitido pelo revisor-comercial.
- [ ] Nota livre de dado pessoal, com recibo `ANOTADA` ou `JA_ANOTADA` e
      referência ao bloco de título. Conta ausente consta como pendência.
- [ ] Repetição com o mesmo título na conta devolve `JA_ANOTADA`.

## Saída

Caminho do dossiê privado, veredito do revisor-comercial, recibo da nota ou
pendência e gasto observado. O quadro permanece no dossiê local.

[linkedin]:
  ../../../kb/comercial/outbound/references/linkedin-superficie-e-limites.md
