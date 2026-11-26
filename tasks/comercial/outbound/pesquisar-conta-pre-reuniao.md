---
id: pesquisar-conta-pre-reuniao
version: v4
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

Cruza cadastro, site, redes sociais, fontes públicas e dados do setor para
propor o status dos vetos de seleção. Entrega dossiê privado, veredito do
revisor-comercial e nota na página da conta no CRM.

Origem nas decisões 1A, 2A e 3B de 24-11-2026 e na separação entre
pré-qualificação e discovery em F-GA-01-06. Os vetos seguem o MAP-GA-01-B em
`kb/conselho/doutrina/concepts/selection-function.md`. As hipóteses de valor por
cadeia causal vêm do pedido do Nobel de 25-11-2026
(`kb/comercial/valor-do-problema/`).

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
- **Alvo e mudança:** dossiê privado de um CNPJ e anexo de uma nota de pesquisa
  na página existente em Contas. Chave CNPJ × título.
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
   base. Com o CNAE principal primeiro e os secundários depois, repetindo
   `--cnae`, rode duas vezes:

   ```sh
   python3 scripts/comercial/calcular-valor-problema.py hipoteses --cnae CNAE --todas
   python3 scripts/comercial/calcular-valor-problema.py hipoteses --cnae CNAE
   ```

   A primeira saída vai ao dossiê; a segunda é o roteiro por área, com a triagem
   de cada cadeia, as perguntas de valor da primeira cadeia de cada área e o que
   fica para a reunião. São HIPÓTESE, não declaradas pela conta, sem valor em
   reais.

2. Levante a presença digital, sempre (decisão do Nobel em 24-11-2026: site e
   redes compõem toda pesquisa). O buscador do agente indexa mal site pequeno
   brasileiro e perfil social: ausência na busca não prova ausência do site.
   Siga a ordem e registre cada tentativa.
   - **Site oficial:** `site` da conta no CRM; casamento na Overture
     (`python3 scripts/comercial/lugares.py casar CNPJ`); domínios candidatos do
     nome fantasia e da razão social (núcleo do nome com e sem o termo do setor,
     em `.com.br` e `.com`), conferidos por DNS e HTTPS; busca por nome
     fantasia, razão social, núcleo do nome com setor e cidade, e CNPJ.
   - **Identidade:** CNPJ exibido no site; ou titular do domínio no RDAP do
     Registro.br (`https://rdap.registro.br/domain/DOMINIO`) com o mesmo CNPJ ou
     com CPF mascarado igual ao de um sócio, comparado só localmente; ou
     telefone e endereço iguais ao cadastro. Domínio sem identidade confirmada
     não entra como site da conta.
   - **Leitura do site:**
     `python3 scripts/comercial/sites.py enriquecer --url URL --cnpj CNPJ` para
     contatos e links de redes, e WebFetch da home e das páginas de serviços,
     sobre e casos: serviços, segmentos, regiões, diferenciais, financiamento e
     clientes declarados.
   - **Redes:** Instagram, Facebook e Biblioteca de Anúncios da Meta, LinkedIn,
     perfil no Google, YouTube, TikTok e WhatsApp institucional, pelos links do
     site e por URLs diretas. Para cada canal, registre URL e status: ENCONTRADO
     (com identidade), NÃO ENCONTRADO (depois do procedimento) ou NÃO
     VERIFICÁVEL (login ou bloqueio), com o sinal público visível sem login.
     LinkedIn fica com o Nobel no PWA, conforme a [referência do
     outbound][linkedin]: registre a URL e deixe a leitura com ele. Perfil no
     Google só por Places com ceiling DENTRO ou Apify com orçamento.
   - **Notícias e setor:** WebSearch e WebFetch, com URL, data e atribuição;
     para as bases locais, competência ou release. Apify, Places e Apollo só
     entram para lacuna definida, sob o orçamento e o ceiling da execução e os
     limites das referências em `kb/comercial/outbound/references/`.
3. Grave o dossiê em `~/.local/share/orison/prospeccao/pre-reuniao/`, com
   permissão 0600 desde a criação. Inclua CNPJ, reunião, cadastro, quadro,
   recorte do setor e mapa de vetos. Para cada veto aplicável, declare critério
   de suficiência, evidência, fonte, data e status proposto PASSA, NÃO PASSA ou
   SEM EVIDÊNCIA. Explicite contradições entre fontes. Prepare perguntas de
   reunião só para vetos SEM EVIDÊNCIA; as perguntas de valor das cadeias ficam
   em lista própria. Use as seguintes evidências para investigar cada veto:

   - **Market Prior:** economia do mercado suporta ticket viável. Cruze os
     agregados da Receita com sinais econômicos públicos do setor. Registre SEM
     EVIDÊNCIA se densidade de empresas for o único sinal.
   - **Problem Fit:** consequência operacional suficiente, possibilidade de
     ação, outcome observável, acesso e viabilidade de dados e importância por
     frequência ou consequência. Procure sinais públicos do processo, escala,
     sistemas, registros e métricas. Confirme na reunião o que depende de acesso
     ou da operação interna. Sem problema candidato, marque Problem Fit sem
     avaliação e proponha apenas Market Prior e Account Viability; as cadeias do
     passo 1 são hipóteses não declaradas pela conta e não mudam isso.
   - **Account Viability:** sponsor ou operational ownership, capacidade de
     mudar e adotar e capacidade econômica da conta. Cruze sinais institucionais
     de governança, mudanças anteriores, cadastro, porte e capital. Apure na
     reunião mandato, disponibilidade, adoção e recursos ainda sem evidência.
     Porte, faturamento e capital só ordenam; a capacidade econômica se julga
     pelo valor do problema e pelas condições da conta (importada da DR-14,
     Parâmetros vigentes, item 3, por decisão do Nobel de 25-11-2026).

4. Obtenha o veredito do revisor-comercial pela task
   `tasks/comercial/venda/avaliar-problema-conta.md`. Passe o mapa, as
   evidências e as lacunas. Registre no dossiê a resposta do revisor,
   preservando o status proposto. Admissibility mantém o slot vazio e os
   graduais de Account Leverage só ordenam contas viáveis.
5. Prepare o resumo em arquivo separado do dossiê, com setor e porte, site e
   redes com status, sinais públicos com fonte e data, quadro proprietário com
   nome, qualificação e ano de entrada de cada sócio (decisão do Nobel em
   24-11-2026), mapa com status proposto, veredito do revisor, perguntas da
   reunião e o roteiro de `hipoteses` no modo padrão, por área, com o rótulo
   HIPÓTESE e as suas perguntas, sem valor em reais. Revise título, texto e URLs
   para excluir documento (CPF, inclusive mascarado), faixa etária e qualquer
   pessoa física além dos sócios. Use somente títulos `#`, `##`, `###`, itens
   `- ` e parágrafos em texto simples, com URLs diretas.
6. Siga `tasks/comercial/crm/registrar-crm.md` e use `crm.py anotar-conta` com o
   título `Pesquisa pré-reunião · AAAA-MM-DD` na data da execução. Preserve o
   título em repetições e reconciliações; nova versão no mesmo dia, com
   evidência nova, acrescenta ` · revisão N`. Registre no dossiê o recibo
   sanitizado. Se retornar `conta_ausente`, marque a nota pendente. Cadastro de
   conta segue `tasks/comercial/outbound/montar-shortlist-outbound.md` ou
   `registrar-crm`, com a autorização dessas tasks. A pesquisa não envia
   mensagens nem contata a conta.

Outcome é CANDIDATO no Léxico. Admissibility é NÃO TRADUZIDO.

## Critérios de aceite

- [ ] Dossiê 0600 com cadastro, setor, competência, proveniência e auditoria do
      quadro com finalidade "pesquisa pré-reunião".
- [ ] Vetos aplicáveis com status proposto e critério de suficiência, evidência
      datada ou SEM EVIDÊNCIA. Perguntas só para as lacunas.
- [ ] Gasto zero sem orçamento e veredito emitido pelo revisor-comercial.
- [ ] Site oficial com identidade confirmada, ou NÃO ENCONTRADO depois de todas
      as tentativas; cada rede com URL e status.
- [ ] Nota sem documento nem faixa etária, com sócios por nome e qualificação,
      recibo `ANOTADA` ou `JA_ANOTADA` e referência ao bloco de título. Conta
      ausente consta como pendência.
- [ ] Repetição com o mesmo título na conta devolve `JA_ANOTADA`.
- [ ] Cadeias de `hipoteses --todas` no dossiê, com sintomas e perguntas; na
      nota, o roteiro de `hipoteses` no modo padrão, por área, com o rótulo
      HIPÓTESE, sem valor em reais nem como declaradas pela conta.

## Saída

Caminho do dossiê privado, veredito do revisor-comercial, recibo da nota ou
pendência e gasto observado. Documento e faixa etária dos sócios ficam só no
dossiê local.

[linkedin]:
  ../../../kb/comercial/outbound/references/linkedin-superficie-e-limites.md
