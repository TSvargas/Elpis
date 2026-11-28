---
name: Orison Design System
description: >
  Sistema visual v4 da Orison: marca neutra, produto operacional legível e
  semântica explícita de estado, risco e evidência.
version: 4.9.0
colors:
  # Neutra fria (F01 · N2) — tema claro, produto
  canvas: "#f6f7f9"
  surface: "#ffffff"
  raised: "#ffffff"
  border: "#d3d8de"
  control: "#738091"
  text-primary: "#1c2127"
  text-muted: "#5f6b7c"
  # Neutra fria — tema escuro, marca e comunicação
  canvas-dark: "#1c2127"
  surface-dark: "#252a31"
  raised-dark: "#2f343c"
  border-dark: "#404854"
  text-primary-dark: "#f6f7f9"
  text-muted-dark: "#abb3bf"
  nav: "#1c2127"
  nav-dark: "#111418"
  nav-text: "#abb3bf"
  nav-active: "#2f343c"
  # Ação (F01 · A1) — a única cor de ação
  action: "#2d72d2"
  action-hover: "#215db0"
  action-active: "#184a90"
  action-fg: "#ffffff"
  link: "#215db0"
  link-dark: "#8abbff"
  focus: "#215db0"
  focus-dark: "#8abbff"
  selected: "#e8f0fc"
  selected-dark: "#1f3a5f"
  # Status = feedback e resultado (F01 · S1)
  success: "#238551"
  success-text: "#1c6e42"
  success-text-dark: "#72ca9b"
  success-bg: "#e0eee7"
  success-bg-dark: "#253735"
  warning: "#c87619"
  warning-text: "#935610"
  warning-text-dark: "#fbb360"
  warning-bg: "#f7ecdf"
  warning-bg-dark: "#3c352e"
  danger: "#cd4246"
  danger-hover: "#ac2f33"
  danger-text: "#ac2f33"
  danger-text-dark: "#fa999c"
  danger-bg: "#f8e5e5"
  danger-bg-dark: "#3d2d34"
  # Estado em andamento e neutros de controle (F06, F07)
  neutral-fill: "#edeff2"
  neutral-fill-dark: "#2f343c"
  neutral-hover: "#e5e8eb"
  neutral-active: "#d3d8de"
  disabled-text: "#738091"
  disabled-text-dark: "#8f99a8"
  info-bg: "#e8f0fc"
  # Evidência (F06 · L3)
  evidence-env-bg: "#fbd065"
  evidence-env-text: "#5c4405"
  evidence-env-bg-dark: "#5c4405"
  evidence-env-text-dark: "#fbd065"
  # Dados (F09 · C3) — ordem fixa, máximo de quatro séries
  data-1: "#7961db"
  data-2: "#00a396"
  data-3: "#db2c6f"
  data-4: "#eda100"
  data-4-dark: "#c98500"
  data-context: "#c5cbd3"
  data-context-dark: "#5f6b7c"
  data-grid: "#e5e8eb"
  data-grid-dark: "#2f343c"
  # Marca
  crimson: "#8b1a1a"
typography:
  display:
    fontFamily: "Hanken Grotesk, system-ui, sans-serif"
    fontWeight: 500
    letterSpacing: "-0.01em"
    lineHeight: 1.12
  title:
    fontFamily: "Montserrat, system-ui, sans-serif"
    fontSize: "24px"
    fontWeight: 600
    lineHeight: 1.25
  section:
    fontFamily: "Montserrat, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: "Montserrat, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
  ui:
    fontFamily: "Montserrat, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.4
  ui-dense:
    fontFamily: "Montserrat, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.4
  meta:
    fontFamily: "Montserrat, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "Montserrat, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.4
  label-header:
    fontFamily: "Montserrat, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0.06em"
  kpi:
    fontFamily: "Montserrat, system-ui, sans-serif"
    fontSize: "28px"
    fontWeight: 500
    lineHeight: 1.15
    fontFeature: "\"tnum\" 1, \"lnum\" 1"
rounded:
  surface: "0"
  tag: "3px"
  control: "4px"
  full: "9999px"
spacing:
  "1": "4px"
  "2": "8px"
  "3": "12px"
  "4": "16px"
  "5": "24px"
  "6": "32px"
  "7": "48px"
  "8": "64px"
  hairline: "2px"
components:
  button-primary:
    backgroundColor: "{colors.action}"
    textColor: "{colors.action-fg}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "36px"
  button-primary-hover:
    backgroundColor: "{colors.action-hover}"
  button-primary-active:
    backgroundColor: "{colors.action-active}"
  button-secondary:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.text-primary}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "36px"
  button-secondary-hover:
    backgroundColor: "{colors.neutral-fill}"
  button-minimal:
    textColor: "{colors.text-primary}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "36px"
  button-minimal-hover:
    backgroundColor: "{colors.neutral-fill}"
  button-danger:
    backgroundColor: "{colors.danger}"
    textColor: "{colors.action-fg}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "36px"
  button-danger-hover:
    backgroundColor: "{colors.danger-hover}"
  input:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.text-primary}"
    typography: "{typography.ui}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "36px"
  tag-state-pending:
    backgroundColor: "{colors.neutral-fill}"
    textColor: "{colors.text-muted}"
    typography: "{typography.label}"
    rounded: "{rounded.tag}"
    padding: "1px 8px"
  tag-state-reconciled:
    backgroundColor: "{colors.success-bg}"
    textColor: "{colors.success-text}"
    rounded: "{rounded.tag}"
    padding: "1px 8px"
  tag-state-divergent:
    backgroundColor: "{colors.warning-bg}"
    textColor: "{colors.warning-text}"
    rounded: "{rounded.tag}"
    padding: "1px 8px"
  tag-state-failed:
    backgroundColor: "{colors.danger-bg}"
    textColor: "{colors.danger-text}"
    rounded: "{rounded.tag}"
    padding: "1px 8px"
  risk-high:
    backgroundColor: "{colors.text-primary}"
    textColor: "{colors.surface}"
    typography: "{typography.label}"
    rounded: "{rounded.tag}"
    padding: "2px 8px"
  evidence-banner:
    backgroundColor: "{colors.evidence-env-bg}"
    textColor: "{colors.evidence-env-text}"
    typography: "{typography.label}"
    padding: "6px 16px"
  nav-item:
    backgroundColor: "{colors.nav}"
    textColor: "{colors.nav-text}"
    typography: "{typography.label}"
    padding: "0 16px"
    height: "36px"
  nav-item-active:
    backgroundColor: "{colors.nav-active}"
    textColor: "{colors.action-fg}"
  table-row:
    typography: "{typography.ui-dense}"
    height: "36px"
    padding: "0 12px"
  table-row-selected:
    backgroundColor: "{colors.selected}"
  tooltip:
    backgroundColor: "{colors.text-primary}"
    textColor: "{colors.canvas}"
    typography: "{typography.meta}"
    rounded: "{rounded.control}"
    padding: "6px 10px"
  tag-value:
    backgroundColor: "{colors.neutral-fill}"
    textColor: "{colors.text-primary}"
    typography: "{typography.label}"
    rounded: "{rounded.tag}"
    padding: "1px 0 1px 8px"
  segmented:
    backgroundColor: "{colors.neutral-fill}"
    textColor: "{colors.text-muted}"
    rounded: "{rounded.control}"
    padding: "2px"
    height: "36px"
  segmented-active:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.text-primary}"
  bulk-bar:
    backgroundColor: "{colors.selected}"
    padding: "4px 12px"
    height: "44px"
  object-header:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-primary}"
    typography: "{typography.title}"
    padding: "16px"
  assistant-panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text-primary}"
    typography: "{typography.meta}"
    padding: "16px"
    width: "320px"
---

<!--
Estado: v4.9.0. A base v4.7.0 foi aprovada pelo Nobel em 06-11-2026 nas rodadas
F01 a F16 (registro em docs/, páginas em exploracao/fusao/); a v4.8.0 troca o
nome do logo (logo v3, rodada 06 de 27-11-2026); a v4.9.0 traz a F17, os
padrões de código, terminal, agentes, editor e documentação do DS cursor no
design do Orison (pedido do Nobel em 27-11-2026).
Implantado no código em src/tokens/tokens.css e src/assets/symbol.svg.
Se os dois divergirem, o código vence e este documento é corrigido.
-->

# Design System: Orison

## Overview

**Creative North Star: "A Bancada de Decisão"**

A Orison existe para que decisões reais da operação de um cliente sejam
propostas, autorizadas, executadas e provadas. O sistema visual é a bancada onde
isso acontece: cada objeto chega com estado, risco, autoridade e evidência à
vista, e nada na tela finge mais certeza do que os dados têm. A marca é neutra e
recua; quem fala é a operação.

Densidade com legibilidade. A interface é feita para sessões longas de operador:
neutros frios, texto de 16 px que não encolhe no celular, controles de 36 px,
tabela em 14 px no desktop. A cor é um canal semântico escasso: azul quer dizer
"clique aqui"; verde, laranja e vermelho querem dizer "isto aconteceu". Todo o
resto é neutro.

Três sistemas separados (marca, componentes, aplicação) e três camadas com
autoridades distintas: a marca identifica, a semântica operacional diz estado e
risco, a evidência diz o quanto o número sustenta. Cada valor foi decidido item
a item, em rodadas de aprovação.

**Key Characteristics:**

- Um único site e um único conjunto de tokens para dois temas: escuro para marca
  e comunicação, claro para produto.
- Azul só para ação; verde, laranja e vermelho só para resultado; crimson só na
  identidade.
- Estado, risco e evidência são três eixos visuais que nunca se fundem.
- Montserrat para texto, interface e todos os números (tabulares); Hanken
  Grotesk só em títulos de marca.
- Superfícies retas; raio de 4 px só em controles; sombra só no que flutua.
- Ícones Lucide adaptados (traço 2, terminações retas), sempre com rótulo em
  estado e risco.

## Colors

Neutros frios sustentam a tela; uma cor de ação, três de resultado, quatro de
dados e uma de marca, cada uma com um único papel.

### Primary

- **Azul de Ação** (`action`): botão primário, link, foco, aba ativa, seleção de
  linha. Hover e pressionado escurecem nos dois temas (`action-hover`,
  `action-active`), mantendo o texto branco acima de 6,4:1.

### Secondary

- **Verde de Resultado** (`success`, texto `success-text`): reconciliado, meta
  atingida, outcome medido.
- **Laranja de Atenção** (`warning`, texto `warning-text`): divergência, alerta
  que pede revisão.
- **Vermelho de Falha** (`danger`, texto `danger-text`): falha, ação destrutiva
  ou irreversível. O botão de perigo escurece no hover (`danger-hover`).

### Tertiary

- **Crimson Orison** (`crimson`): só identidade, em peças de marca, como um
  filete de 3 px por peça (F12). Nunca em ação, estado, risco, série de dados,
  texto, fundo ou campo.
- **Dourado de Ambiente** (`evidence-env-bg`, `evidence-env-text`): a faixa que
  avisa que a tela inteira é sintética, demonstração ou mock.
- **Séries de Dados** (`data-1` a `data-4`): índigo, turquesa, rosa e ouro, em
  ordem fixa. Validadas para daltonismo e visão normal em todos os pares nos
  dois temas. Rosa e turquesa ficam na faixa de atenção para deuteranopia e o
  ouro abaixo de 3:1 no claro: rótulo direto e vista em tabela são obrigatórios.

### Neutral

- **Canvas Frio** (`canvas`, `canvas-dark`): fundo da página.
- **Superfície** (`surface`, `raised` e variantes escuras): blocos, tabelas,
  campos e camadas flutuantes.
- **Borda** (`border`): divisores e contorno de bloco. **Borda de Controle**
  (`control`): contorno de campo e botão secundário, sempre a 3:1 ou mais.
- **Tinta** (`text-primary`) e **Tinta Secundária** (`text-muted`): todo texto.
  Nenhum texto usa a cor de uma série ou de marca.
- **Trilho de Navegação** (`nav`, `nav-dark`, `nav-text`, `nav-active`): a
  navegação lateral escura, nos dois temas.

### Named Rules

**The One Action Color Rule.** Azul é a única cor de ação. Se algo é azul e não
é clicável, está errado.

**The Result Colors Rule.** Verde, laranja e vermelho só descrevem algo que
aconteceu. Nunca enfeite, nunca série de dados, nunca estado em andamento.

**The Crimson Is Identity Rule.** O crimson marca a Orison e nada mais. Não
classifica ação, erro nem risco.

**The Cold Neutral Rule.** A rampa fria foi escolhida pela usabilidade em
sessões longas, não pela estética. Não reintroduza o preto e o off-white quentes
da v3.0 em superfícies de produto.

## Typography

**Display Font:** Hanken Grotesk (com system-ui) **Body Font:** Montserrat (com
system-ui) **Label/Mono Font:** Montserrat para rótulos; `ui-monospace` só para
código e identificadores técnicos.

**Character:** Montserrat carrega toda a leitura e todo número, com algarismos
tabulares e alinhados; Hanken Grotesk aparece só quando a marca fala, nos
títulos. O nome no logo é outra peça: Geist 500 em contorno (logo v3), nunca
texto vivo.

**Entrega (F17):** as duas famílias são auto-hospedadas, variáveis e com licença
OFL, em `src/assets/fonts/`, declaradas em `src/styles/fonts.css` (exportado
como `@orison/design-system/fonts`). Nenhuma página do sistema depende de rede
para a tipografia; a vitrine autocontida `dist/showcase.html` leva as fontes
embutidas.

### Hierarchy

- **Display** (Hanken 500, tracking −0,01 em): aberturas, capas e decks. Nunca
  na interface, nunca em números.
- **Title** (600, 24 px): título de página.
- **Section** (600, 18 px): título de bloco e de seção.
- **Body** (400, 16 px, entrelinha 1,5, medida máxima de 68ch): prosa e
  descrições.
- **UI** (400, 16 px): botões, campos, navegação, menus. **UI densa** (14 px):
  só tabela densa no desktop; no celular volta a 16.
- **Meta** (400, 14 px): datas, contagens, ajuda.
- **Label** (600, 13 px): rótulo de campo, tag, botão secundário. Frase normal.
- **Label Header** (600, 13 px, caixa alta, tracking 0,06 em): só cabeçalho de
  tabela e nome de KPI.
- **KPI** (500, 28 px, tabular): número de destaque.

### Named Rules

**The No Shrink Rule.** A escala não encolhe no celular. 16 px no desktop é 16
px a 360 px (F02).

**The Numbers In Montserrat Rule.** Todo número, em qualquer contexto, usa
Montserrat com `tnum` e `lnum`. A fonte de títulos nunca escreve números.

**The 12 px Floor Rule.** Nenhum texto abaixo de 12 px. Peso 300 saiu do
sistema.

## Layout

Grade de 4 px dentro dos componentes (padding 12, intervalo 8) e de 8 px entre
regiões e painéis (16, 24, 32). Controles têm 36 px no desktop e 44 px no toque;
a linha de tabela tem 36 px.

A tela de operação é uma bancada de três regiões fixas: navegação lateral escura
de 200 px, fila no centro e inspetor de 360 px à direita. Selecionar uma linha
atualiza o inspetor sem sair da fila. Filtros ficam como chips acima da tabela,
sempre visíveis quando ativos. Barra superior de 48 px. O assistente, quando
existe, é uma coluna fixa de 320 px à direita do inspetor ou da página do
objeto; abaixo de 1280 px desce para baixo dela, como o inspetor.

No produto, blocos têm borda de 1 px e 12 px de intervalo. A calha de 2 px da
v3.0 sobrevive só como assinatura em páginas de marca do tema escuro.

Breakpoints: 1280 px, onde o inspetor vira gaveta; 900 px, onde a navegação vira
gaveta sob uma barra fixa e todo controle sobe para 44 px; 600 px, coluna única
e padding menor. No celular a fila vira lista e o objeto abre em tela cheia.
Conteúdo mais largo que a coluna rola dentro do próprio bloco; a página nunca
rola na horizontal.

**The Inspector Stays Rule.** Decidir não pode custar a visão da fila. O
inspetor convive com ela; só vira gaveta por falta de largura.

## Elevation & Depth

A página é plana. Profundidade só aparece no que flutua sobre ela: menu no nível
1; diálogo e toast no nível 3, com véu atrás do diálogo. O véu é
`rgba(17,20,24,.45)` no claro e `rgba(0,0,0,.6)` no escuro. No escuro, as
camadas ganham um contorno interno claro.

### Shadow Vocabulary

- **Nível 1**
  (`box-shadow: 0 0 0 1px rgba(17,20,24,.1), 0 1px 3px 0 rgba(0,0,0,.1), 0 1px 2px -1px rgba(0,0,0,.1)`):
  menus e popovers.
- **Nível 3**
  (`box-shadow: 0 0 0 1px rgba(17,20,24,.1), 0 20px 25px -5px rgba(0,0,0,.1), 0 10px 15px -3px rgba(0,0,0,.1)`):
  diálogos e toasts.
- **Nível 1 escuro**
  (`inset 0 0 0 1px rgba(255,255,255,.2), 0 1px 1px 0 rgba(0,0,0,.4), 0 1px 3px 0 rgba(0,0,0,.4)`).
- **Nível 3 escuro**
  (`inset 0 0 0 1px rgba(255,255,255,.2), 0 4px 8px rgba(0,0,0,.4), 0 18px 46px 6px rgba(0,0,0,.4)`).

**The Float Only Rule.** Sombra marca o que está acima da página, nunca um
painel da página.

## Shapes

Superfícies, blocos e regiões são retos (0). Controles (botão, campo, menu,
diálogo, toast, chip de filtro) têm 4 px; tags têm 3 px. Pílula (9999 px) só em
marca circular: dot de legenda, botão de rádio, switch. Barras de gráfico
arredondam 4 px só na ponta livre, com a base reta no zero.

Foco é um contorno de 2 px afastado 2 px, na cor de foco, sempre visível no
teclado (`:focus-visible`).

O símbolo é o D2 "Lâmina": dois anéis cortados no eixo, com a linha central
passando pelo corte sem tocá-los, sempre em uma cor. Construção, tamanhos
ópticos e arquivos em `~/Orison/Tatico/logos/README.md`. A variante crimson foi
retirada em 06-11-2026 e pode voltar como decisão futura.

O nome (logo v3, rodada 06, 27-11-2026) é "Orison" em caixa baixa com O
maiúsculo, Geist 500, tracking de −0,01 em e kerning da fonte, em contorno
(`#wordmark`). No lockup horizontal, a altura do O é 0,38 × o símbolo e o vão é
0,40 × o símbolo; no vertical, o nome mede 1,25 × o símbolo e o vão é 0,28 × o
símbolo. O descritor, só em papel de parede e foto de perfil, é "AI Engineering"
em Geist 400 no tom de apoio; "AI Infrastructure" saiu de todas as versões.

**The Straight Surface Rule.** Raio é propriedade de controle, não de
superfície. Card arredondado não existe neste sistema.

## Components

Precisos e contidos: cada componente diz o que é e em que estado está, sem
depender só de cor.

### Buttons

- **Shape:** cantos de controle (4 px), altura 36 px (44 px no toque), padding
  lateral 12 px, ícone de 20 px.
- **Primary:** azul de ação com texto branco. Uma ação primária por região.
- **Secondary:** superfície com contorno de controle; hover em neutro.
- **Minimal:** só texto e ícone, para ações de baixa ênfase em barras e tabelas.
- **Danger:** vermelho de falha com texto branco; para ação irreversível, exige
  confirmação digitada no diálogo.
- **Icon-only:** quadrado de 36 px, sempre com dica (ver Overlays).
- **Hover / Active:** escurecem nos dois temas; nunca clareiam sob texto branco.
  **Disabled:** fundo neutro e texto desabilitado. **Loading:** spinner e verbo
  no gerúndio ("Aprovando…").

### Chips

- **Style:** filtros acima da tabela, contorno de controle, raio 4 px.
- **State:** ativo com contorno e texto em azul sobre o fundo de seleção, com
  botão de remover; "Limpar filtros" ao lado.

### Cards / Containers

- **Corner Style:** reto.
- **Background:** superfície sobre o canvas.
- **Shadow Strategy:** nenhuma (ver Elevation & Depth).
- **Border:** 1 px na cor de borda; 12 px entre blocos irmãos.
- **Internal Padding:** 16 px.

### Inputs / Fields

- **Style:** superfície elevada, contorno de controle, raio 4 px, 36 px de
  altura, rótulo acima (13 px, 600) e ajuda abaixo (14 px).
- **Focus:** contorno de foco de 2 px afastado 2 px.
- **Error / Disabled:** erro com borda dupla em vermelho e mensagem com ícone;
  desabilitado em neutro; somente leitura com borda tracejada.
- **Multi-select:** valores escolhidos viram tags neutras removíveis (fundo
  neutro, borda de 1 px, texto em tinta). O X tem área própria de 24 px,
  separada por um traço. Tag de valor nunca usa cor de estado.
- **Segmented control:** troca de vista ou janela do mesmo conteúdo, de 2 a 4
  opções. Trilho neutro; a opção ativa sobe como superfície elevada com sombra
  de nível 1. Não usa azul: escolher vista não é agir. Setas do teclado mudam a
  opção.
- **Date range:** segmentado com 7, 30 e 90 dias e "Personalizado", que abre De
  e Até digitáveis com máscara dd/mm/aaaa.
- **Person select:** busca por nome em campo combobox; cada opção com iniciais
  em círculo, nome e área.
- **Action form:** os campos de uma action abrem no próprio diálogo de
  confirmação, acima do bloco de impacto, que se atualiza enquanto o operador
  digita. O botão leva o verbo (Propor, Executar).
- **Attachments:** botão secundário "Anexar evidência" e a lista de arquivos
  (ícone, nome, tamanho), em linhas de 36 px.

### Navigation

- **Style:** trilho lateral escuro de 200 px, itens de 36 px com ícone de 20 px,
  rótulo 14 px em 600 e contagem tabular à direita.
- **Active:** fundo do item ativo e barra de 3 px em azul à esquerda.
- **Mobile:** no site do DS, abaixo de 900 px o índice vira gaveta sob a barra
  superior fixa. No produto, abaixo de 900 px a navegação vira barra inferior
  com quatro destinos (Fila, Decisões, Alertas, Mais), 56 px de altura, ícone de
  20 px e rótulo; o destino ativo em azul com barra de 3 px no topo.

### Tabs

Sublinhadas: barra de 3 px na cor de ação sob a aba ativa; contagem tabular ao
lado do rótulo.

### Overlays

- **Tooltip:** invertida (fundo em tinta, texto no canvas), 14 px, raio 4 e
  seta. Abre com hover após 300 ms e com foco; Esc fecha. Complementa o controle
  e nunca é o único lugar de uma informação.
- **Action menu:** nível 1. Seções com título em caixa alta, atalho à direita e
  divisores. A ação destrutiva fica sozinha no fim, em texto vermelho, sem
  fundo; reticências indicam que o item abre uma confirmação, e nada destrutivo
  executa direto do menu.
- **Confirmation dialog:** nível 3 com véu. Título em pergunta com o verbo, uma
  frase de consequência e um bloco de impacto (o que muda, risco,
  reversibilidade e owner) antes dos botões Cancelar e verbo. Ação irreversível
  acrescenta a confirmação digitada: o botão só habilita quando o texto confere.
- **Facet filter:** o chip de filtro abre um popover de nível 1 com os valores
  do campo, contagem e barra proporcional no fundo do item; a estatística da
  seleção (n, soma, média) atualiza ao marcar; "Filtrar para" e "Excluir".
- **Drawer:** desliza da direita, com a largura do inspetor (360 px) e véu;
  nível 3. Esc ou clique no véu fecham; o foco fica preso na gaveta e volta ao
  botão que a abriu. Abaixo de 1280 px é a forma do inspetor.

### Feedback

- **Callout:** barra lateral de 3 px na cor do tipo, fundo tingido, ícone e
  título coloridos, texto em tinta.
- **Toast:** canto inferior direito, nível 3; sucesso some em 5 s (pausa com
  hover ou foco); falha fica até ser fechada. O toast nunca substitui o estado
  no objeto.
- **Undo:** só antes do writeback. O toast de sucesso traz "Desfazer" e fica 10
  s; essa janela é o atraso do envio. Depois que o destino aplicou, voltar atrás
  é "Reverter": uma nova proposta, com o próprio risco.
- **Progress:** barra de 4 px em tinta neutra, porque andamento não é resultado,
  com etapa e contagem em texto ("34 de 120 · etapa 3 de 4").
- **Empty state:** alinhado ao texto, com título, explicação (por que está vazio
  e quantos objetos existem fora do filtro) e ação de saída.
- **No access:** mesmo formato do estado vazio, com cadeado: diz o limite real
  (de quem é o objeto, qual perfil falta) e o caminho legítimo para pedir
  acesso. Nunca finge que o objeto não existe.
- **Freshness:** todo bloco de dados mostra "Lido às 14:32" (13 px, relógio,
  texto secundário). Passado o limite do bloco, o carimbo vira aviso em
  `warning-text` com "Recarregar".
- **Loading:** na primeira carga, esqueleto em `neutral-fill` na forma do
  conteúdo; na recarga, o conteúdo anterior fica e uma barra de 2 px em azul
  corre no topo do bloco até o novo chegar.

### Collapsible Sections

No inspetor e no painel de seleção, as seções (Propriedades, Propostas,
Histórico) têm cabeçalho de 36 px com chevron, título e contagem. Começam
abertas; cada uma recolhe sozinha.

### Comments

Aba "Comentários" na página do objeto, separada do histórico. Cada comentário
com iniciais, autor, hora e texto; "@nome" vira menção em azul e notifica.
Decisões continuam no histórico e no trace.

### Personal Data

Dado pessoal leva a etiqueta acromática "Dado pessoal" (cadeado, contorno em
tinta, raio 3) no objeto e o valor aparece mascarado até "Revelar". Revelar fica
no histórico do objeto, com quem e quando (LGPD).

### Bulk Selection

Checkbox no cabeçalho com estado parcial. Ao marcar, a barra de filtros vira
barra de ações sobre o fundo de seleção: contagem, ações e "Limpar seleção". O
lote só reúne itens do mesmo nível de risco; ação irreversível nunca vai em
lote.

### Object View

Quando o inspetor não basta, o objeto abre numa página. Cabeçalho fixo com tipo
e fonte, código em 24 px, estado, risco, owner e ações (Mais ações e o verbo
primário). Abaixo, abas sublinhadas, uma por pergunta: Resumo, Trace, Linhagem,
Rede, Histórico. O Resumo mostra as propriedades à esquerda e a proposta aberta
à direita.

### Proposal Diff

Tabela de três colunas: campo, atual e proposto. Só as propriedades que mudam. O
atual em texto secundário, o proposto em peso 600 com a variação ao lado (+3,3%,
+20). A base da proposta (revisão) fica no título do bloco. É a mesma tabela no
inspetor, na página do objeto e no diálogo de confirmação.

### Execution Trace

A cadeia vertical do estado operacional, aplicada à execução: etapa, quem agiu,
hora e duração; "Ver dados" abre o registro bruto da etapa em fonte mono. Só
etapas observadas; nenhum raciocínio interno do modelo é inferido.

### Lineage

Grafo em colunas: fontes, transformações, objetos e actions, cada nó com nome e
versão ou transação. O caminho do objeto em foco fica em azul; os demais
vínculos em cinza de controle. Clicar num nó mostra o detalhe abaixo. Em coluna
única (abaixo de 600 px), o grafo vira lista por coluna e as ligações saem.

### Network View

Começa em lista: relações agrupadas por tipo, em tabelas curtas com estado.
"Abrir na rede" leva ao grafo, com um controle segmentado de profundidade:

- **Simples:** vínculos diretos; nós circulares com ícone por tipo, arestas
  retas; a seleção acende em azul o nó e as arestas dele.
- **Aprofundada:** primeiro e segundo grau, em colunas; cada nó é um cartão com
  código e tag de estado.

Os dois têm painel de seleção (nome, tipo, vínculos, "Abrir no inspetor") e
"Voltar à lista". Sobre o grafo, a barra de ferramentas flutuante (nível 1,
botões de 32 px com dica): selecionar, mover, layout (radial ou em colunas),
expandir vizinhos por tipo, aproximar, afastar e encaixar.

### Timeline

Histograma de eventos por dia, numa série só (`data-1`), com a lista de eventos
abaixo. Clicar escolhe um dia; arrastar ou Shift estende a janela. Fora da
janela as barras passam a `data-context` e a lista mostra só os eventos da
janela. "Limpar janela" volta a todos os dias. Falha aparece na lista em
vermelho, com ícone.

### Assistant

Coluna fixa à direita. Mostra o contexto capturado (objeto e revisão) como tags
de valor; diz se a resposta vem de IA real ou de fixture (selo de evidência);
cita a fonte; lista as ferramentas usadas. O que o assistente propõe vira
Proposta na fila, com tag de estado; ele nunca executa.

A resposta chega aos poucos, com cursor, depois das etapas (ferramentas
chamadas, com marca de concluída). "Parar" interrompe e marca a resposta como
interrompida; "Gerar de novo" refaz. Gráfico gerado entra na conversa com selo
de estágio e "Ver tabela". Com movimento reduzido, o texto aparece inteiro.

### Application Shell

Trilho escuro de 48 px com as áreas (Operação, Dados, Agentes, Ajustes), ícone
de 20 px com dica e barra de 3 px na área ativa; ao lado, a navegação da área
(200 px) em superfície clara, com o item ativo no fundo de seleção. Abaixo de
900 px a navegação da área sai e o celular usa a barra inferior.

### Set Views

O mesmo conjunto de objetos em três vistas, trocadas por segmentado: tabela;
quadro com uma coluna por estado, em que mudar de coluna só acontece pela action
no menu do cartão, com confirmação, nunca arrastando; e mapa com marcadores do
ícone de tipo e agrupamento, sem camadas nem ferramentas.

### Paired Views and Send To

Duas vistas lado a lado compartilham a seleção: selecionar numa acende o mesmo
objeto na outra. "Enviar para" (Rede, Mapa, Quadro) fica no menu de ações e leva
a seleção como contexto.

### Inbox

Lista de alertas com filtros (não lidos, falhas, menções) e painel de leitura.
Não lido com barra de 3 px em azul e título em 600; abrir marca como lido. Ações
na leitura: Abrir, Atribuir, Enviar para, Arquivar.

### Quick Search

Ctrl K em qualquer tela abre a busca no centro, nível 3 com véu: campo de 48 px,
resultados agrupados por tipo com o ícone do objeto, setas navegam, Enter abre,
Esc fecha. A página completa de resultados filtra por tipo.

### Object Icon

Todo objeto aparece com um bloco de 24 px em `neutral-fill`, raio 3, com o ícone
do tipo em 14 px, antes do código: tabela, quadro, mapa, busca, inbox e grafo.
Sem cor por tipo; a cor fica para resultado e dados.

### System Screens

- **Sign in:** painel dividido. Metade escura de marca (lockup, símbolo D2 em
  escala em `raised`, filete crimson e título Hanken 32 px); metade clara com o
  formulário: e-mail de trabalho, senha, "Manter conectado", "Esqueci a senha",
  Entrar e, abaixo de um divisor, "Entrar com Google" e "Entrar com Microsoft".
  Verificação em duas etapas com seis campos de 44 × 48 px que avançam sozinhos
  e aceitam colar. Abaixo de 900 px, as metades empilham.
- **People:** tabela (pessoa com iniciais e e-mail, papel, áreas, último acesso,
  estado) e inspetor da pessoa ao lado, com papel, áreas e o teto de risco que
  ela aprova. Mudar papel e remover acesso abrem confirmação; nada muda direto
  na linha.
- **Permissions:** quatro papéis fixos (Admin, Aprovador, Operador, Leitor) numa
  matriz capacidade × papel. A linha "Aprovar até" mostra o teto de risco com a
  tag de risco; irreversível sempre exige confirmação digitada.
- **Invite:** diálogo com e-mail, papel e áreas e um bloco de impacto "Vai
  poder" / "Não vai" / licença, que acompanha a escolha.
- **Settings:** seções à esquerda (Organização, Integrações, Notificações,
  Segurança) e a seção ativa à direita. Ao mudar qualquer campo, a barra do
  rodapé conta as alterações não salvas, com Descartar e Salvar; sair da página
  com alteração pede confirmação. Integrações aparecem com o ícone de objeto e
  tag de estado (Conectado, Falhou, Pendente). Segurança traz o registro de
  acesso, com falhas em vermelho.

### Operational State (signature)

Oito estados: Proposta, Aguardando aprovação, Aprovada, Writeback enviado,
Reconciliando, Reconciliada, Divergente, Falhou. Na tabela, tag com ícone e
rótulo; os em andamento são neutros, só o resultado ganha cor. No inspetor,
cadeia vertical: cada etapa com hora e quem agiu, e a falha com motivo, owner e
remediação na própria etapa. Reconciliada não é outcome.

### Risk Tier (signature)

Acromático, por forma: baixo em texto; médio com contorno; alto preenchido em
tinta com escudo; irreversível preenchido em tinta com cadeado. Sem contrato de
risco aparece "Não classificado", nunca um nível inferido.

### Evidence Stage (signature)

Faixa dourada de ambiente quando a tela inteira é sintética ou demonstração;
selo tracejado em cada número quando estágios se misturam: capability,
ilustrativo, em operação, adotado, outcome medido. KPI de outcome sempre com
baseline, janela, critério e selo.

### Data Visualization

Séries em `data-1` a `data-4`, nessa ordem; a cor segue a entidade, nunca a
posição. Até quatro séries por gráfico; da quinta em diante, "Outros" ou
gráficos pequenos. Linhas de 2 px, grade recessiva, um eixo só, legenda a partir
de duas séries, rótulo direto até quatro, dica ao passar o mouse e vista em
tabela.

### Icons

Desenho Lucide adaptado: traço 2 na grade de 24, terminações e junções retas. 16
px em texto e tag, 20 px em botão e navegação. O catálogo cresce ícone por
ícone; são 49 em `exploracao/fusao/icones/` (22 da F05, 6 da F10, 4 da F11, 3 da
F13 e 14 da F14).

### Brand Pieces

Peças de comunicação montadas no tamanho de entrega. Toda peça abre pela decisão
do cliente, diz o estágio da evidência onde o número aparece e o que ele não
comprova. Sem hero cinematográfico nem persona do fundador. Marca no escuro;
leitura no claro. Um filete crimson de 3 px por peça, abrindo o título ou
fechando a assinatura.

- **Hero do site (1440 × 760):** escuro; título Hanken 500 de 64 px, subtítulo,
  ação primária e link; o símbolo D2 de 820 px cortado à direita, em `raised`,
  como gráfico.
- **Banner (1200 × 627):** escuro com a calha; rótulo, título Hanken 64 px,
  fonte e lockup de 40 px no rodapé. Troca-se só rótulo e título.
- **Apresentação (1280 × 720):** capa escura com lockup, rótulo, filete e
  título; slides de conteúdo claros, com rótulo numerado, título Hanken 40 px,
  até três pontos, número com selo de estágio e rodapé dizendo o que o slide não
  comprova.
- **Capa de proposta (A4):** escura; lockup, rótulo, filete, título e o quadro
  da decisão (cliente, decisão pedida, estágio da evidência, validade).
- **Assinatura de email (600 × 170):** clara; símbolo de 64 px, divisor, nome,
  cargo, contato e filete; exportada como imagem com texto alternativo.
- **LinkedIn:** avatar 400 × 400 com o símbolo claro no escuro; capa 1584 × 396
  escura com a calha, texto a partir de 560 px, fora da área do avatar.
- **Cartão (85 × 55 mm):** frente escura só com o símbolo; verso claro com nome,
  cargo, filete, contato e wordmark.

### Code, Terminal and Editor (F17)

Terminal e editor embutidos seguem o tema da página. Os tokens `--code-*`,
`--diff-*`, `--syntax-*`, `--terminal-*`, `--editor-*`, `--git-*`, `--diag-*` e
`--ansi-*` têm, no escuro, os valores aprovados no dotfiles (A01 base, A02 ANSI,
A04 sintaxe X1: palavra-chave índigo, função azul, string turquesa, número
índigo claro, tipo azul claro) e, no claro, valores derivados dos textos da F01
com 4,5:1 sobre superfície, canvas e cromo. Papel de cada cor ANSI: vermelho
erro e remoção; verde sucesso e adição; amarelo aviso e hash; azul link e foco;
magenta string; ciano caminho e tipo; preto brilhante metadado; preto é
superfície, nunca texto. Sessão de terminal, barra de comando copiável com
realce e padrões de TUI (caixas, spinner que para sob movimento reduzido, barras
em blocos, tabela, árvore e statusline que perde segmentos por prioridade) ficam
em `23` a `25`.

### Agents (F17)

Os modos do compositor (Agent, Plan, Debug, Ask) são neutros, com ícone e texto.
Passos de ferramenta (pensar, buscar, ler, editar) são neutros: o tipo vem do
ícone e do rótulo, nunca da cor. O rótulo "Pensando…" usa shimmer só enquanto há
trabalho; a resposta chega palavra a palavra, com Parar e Repetir. Pedido de
execução mostra comando, escopo, impacto, reversão, owner e risco antes das
opções: baixo e médio aceitam permissão permanente no escopo; alto pergunta a
cada execução; irreversível exige confirmação digitada e nunca executa sozinho;
"Não classificado" sempre pergunta. Toda permissão permanente fica no histórico
e pode ser revogada. O medidor de contexto mostra tokens, percentual e custo e
avisa em 80 %. A frota mostra agentes por estado, o contrato de handoff e a fila
em background; no celular, aprovar e recusar ficam ao alcance do polegar.

### Editor and Review (F17)

O diff mantém numeração dupla e sinais escritos para adição e remoção. Cada
trecho admite aceite, rejeição e reabertura; aceitar confirma com uma varredura
única, omitida sob movimento reduzido. Tab incorpora só a sugestão em foco.
Comentário bloqueante aberto impede o aceite individual e em lote. A árvore
segue o teclado de árvore e mostra o estado git por letra e cor. As faixas do
grafo git usam as categóricas da F09, com identificação em texto. Nos logs,
rolar para cima ou buscar desliga o seguimento. Atalho sem implementação fica
marcado como proposto.

### Documentation and Surfaces (F17)

Documentação em três colunas (páginas, conteúdo e "Nesta página", que segue a
rolagem e leva o foco ao título); abaixo de 900 px empilha nessa ordem. Trilha
com caminho truncado no meio e cópia do caminho inteiro; paginação com o
intervalo escrito. Benchmark destaca a série em foco em `--data-focal`
(`--data-1`) contra `--data-context`; linha com crosshair e sparkline têm tabela
alternativa. A camada editorial completa as peças de marca (grade de recursos,
depoimento, preços com destaque por borda, rodapé). Artefatos técnicos (quadtree
e campo ASCII) ficam estáticos por padrão e só animam sob interação.

### Motion

Movimento comunica transição de estado, continuidade, progresso ou conclusão;
nunca é teatro. Entrada desacelerada (`cubic-bezier(0.4, 1, 0.75, 0.9)`); saída
acelerada (`cubic-bezier(0.55, 0.06, 0.68, 0.19)`). Tokens em
`motion-tokens.css`:

- **Feedback (120 ms):** hover, pressão, chevron de seção.
- **Menu, dica e popover:** sem movimento. A dica mantém só o atraso de 300 ms
  no hover.
- **Diálogo (200 ms):** véu esmaece e o diálogo cresce de 98% a 100%; a busca
  rápida também. **Gaveta (240 ms):** desliza da direita.
- **Aviso (200 ms):** sobe 8 px enquanto aparece; sai esmaecendo em 160 ms com a
  curva de saída.
- **Seleção pareada:** vinda da outra vista, a vista desliza até o objeto (300
  ms) e ele pulsa uma vez (600 ms). Nunca em loop.
- **Dados que mudam (300 ms):** barras e números passam do valor antigo ao novo,
  só com transform ou interpolação do número.
- **Carregamento:** a barra de recarga corre (1200 ms, linear, enquanto
  carrega), porque é progresso; o esqueleto fica parado.
- **Resposta do assistente:** chega aos poucos com cursor que pisca (1 s) até o
  fim; o cursor some quando a resposta termina.
- **Rede (300 ms):** troca de layout e zoom contínuos; as linhas acompanham os
  nós.
- **Histórico:** "Reproduzir" percorre os dias, um a cada 450 ms, com Pausar.
- **Etapa nova na cadeia (200 ms):** aparece esmaecendo e desliza 4 px, no lugar
  onde fica.
- **Agentes e código (F17):** cada palavra do stream entra em 140 ms; o patch
  aceito recebe uma varredura única de 650 ms; o rótulo "Pensando…" faz shimmer
  de 2400 ms só enquanto a etapa está ativa; o spinner gira a cada 900 ms só em
  etapa sem total conhecido, sempre com texto.

A seção Movimento (11a) mostra cada duração lida do próprio token, as duas
curvas e uma demonstração por papel. Toda demonstração começa por ação
explícita; efeito contínuo tem controle para concluir; simulação leva MOCK.

Nada de entrada de página nem de lista em cascata. `prefers-reduced-motion`
colapsa todas as durações para `0.01s`, para animações infinitas e alcança o
JavaScript: streaming, reprodução e interpolações saem na hora.

## Do's and Don'ts

### Do:

- **Do** usar azul só em ação, link, foco, aba ativa e seleção.
- **Do** acompanhar toda cor de estado e de risco com texto e ícone.
- **Do** mostrar motivo, owner e remediação em toda falha.
- **Do** dizer, no mesmo lugar do claim, o que o número comprova e o que não
  comprova.
- **Do** escrever todo número em Montserrat tabular.
- **Do** manter todo texto acima de 4,5:1 e toda borda de controle e foco acima
  de 3:1 no tema em que aparecem.
- **Do** dar 44 px de alvo de toque abaixo de 900 px.
- **Do** pedir confirmação digitada para ação irreversível.

### Don't:

- **Don't** usar crimson em ação, erro, risco, dado ou texto.
- **Don't** usar verde, laranja ou vermelho para estado em andamento ou série de
  dados.
- **Don't** inferir um nível de risco que o contrato não deu.
- **Don't** apresentar reconciliação, mock ou capability como outcome.
- **Don't** arredondar superfície nem usar pílula fora de marca circular.
- **Don't** pôr sombra em painel da página.
- **Don't** encolher a escala de texto no celular nem usar peso 300.
- **Don't** usar dois eixos y num mesmo gráfico.
- **Don't** importar um design system de terceiro inteiro, com ícones e
  componentes.
- **Don't** escrever texto abaixo de 12 px.
