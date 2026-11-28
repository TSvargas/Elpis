---
name: DS cursor (Orison)
id: cursor
description: >
  Abstração da linguagem visual do Cursor para superfícies de terminal, linha
  de comando, agentes, editor e engenharia de IA, com a identidade Orison e
  paridade de padrões com o orison v4.7. Papel quente e obsidiana, sintaxe e
  ANSI derivadas da origem, Geist e JetBrains Mono em peso 400.
version: 1.1.0
status: aprovado
decisions: docs/rodadas.md
colors:
  canvas: "#f7f7f4"
  surface: "#f2f1ed"
  surface-02: "#ebeae5"
  surface-03: "#e6e5e0"
  raised: "#ffffff"
  border: "#dfded9"
  border-strong: "#c8c6be"
  control: "#76746d"
  text-primary: "#26251e"
  text-secondary: "#525048"
  text-muted: "#66645c"
  canvas-dark: "#14120b"
  surface-dark: "#1b1913"
  surface-02-dark: "#201e18"
  surface-03-dark: "#26241e"
  border-dark: "#2b2923"
  border-strong-dark: "#3d3a32"
  control-dark: "#8d8b84"
  text-primary-dark: "#edecec"
  text-secondary-dark: "#c2c0ba"
  text-muted-dark: "#9e9c95"
  cta-bg: "#26251e"
  cta-bg-dark: "#edecec"
  accent: "#c43c00"
  accent-dark: "#ff9159"
  accent-vivid: "#f54e00"
  success: "#16734f"
  warning: "#9a6a1e"
  danger: "#c4284e"
  info: "#2268ff"
  syntax-keyword: "#206595"
  syntax-function: "#a33900"
  syntax-string: "#a04999"
  syntax-type: "#14738d"
  syntax-number: "#1750eb"
  syntax-keyword-dark: "#6299c3"
  syntax-function-dark: "#db9d7c"
  syntax-string-dark: "#c8a0c4"
  syntax-type-dark: "#4ec9b0"
  syntax-number-dark: "#b5cea8"
  data-focal: "#f54e00"
  data-context: "#8f8d86"
  data-context-dark: "#6f6c64"
typography:
  display:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "52px"
    fontWeight: 400
    letterSpacing: "-0.025em"
    lineHeight: 1.15
  title:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "26px"
    fontWeight: 400
    letterSpacing: "-0.0125em"
    lineHeight: 1.25
  section:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 400
    lineHeight: 1.4
  body:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    letterSpacing: "0.005em"
    lineHeight: 1.5
  ui:
    fontFamily: "Geist, ui-sans-serif, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    letterSpacing: "0.01em"
    lineHeight: 1.43
  code:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "12px"
    fontWeight: 400
    letterSpacing: "0.06em"
    lineHeight: 1.33
rounded:
  none: "0px"
  micro: "2px"
  control: "4px"
  panel: "8px"
  window: "12px"
  pill: "9999px"
spacing:
  "1": "4px"
  "2": "8px"
  "3": "12px"
  "4": "16px"
  "5": "24px"
  "6": "32px"
  "7": "48px"
  "8": "64px"
  "9": "96px"
motion:
  easing-spring: "cubic-bezier(0.25, 1, 0.5, 1)"
  easing-expo: "cubic-bezier(0.22, 1, 0.36, 1)"
  easing-out: "cubic-bezier(0, 0, 0.2, 1)"
  easing-inout: "cubic-bezier(0.4, 0, 0.2, 1)"
  duration-fast: "140ms"
  duration-sheet: "250ms"
---

<!--
Estado: v1.1.0. v1.0.0 aprovada pelo Nobel em 27-11-2026, depois da rodada R01;
a v1.1.0 traz os acentos laranja, azul e verde (R02, 28-11-2026; docs/rodadas.md). Verdade executável: src/tokens/tokens.css e
src/tokens/motion-tokens.css; se divergirem deste texto, o código vence.
-->

# DS cursor (Orison)

## Visão geral

**North Star: "O Terminal de Fronteira".** O sistema veste as superfícies onde a
Orison trabalha com código, linha de comando e agentes: terminais, harnesses
agênticos, portais de desenvolvedor, documentação técnica, revisão de código e o
produto operacional quando ele roda nesse contexto. A linguagem vem do Cursor,
medida nos bundles públicos do cursor.com; a identidade é da Orison.

O `orison` (v4.7, base Palantir) continua o padrão institucional. O `cursor` tem
paridade de padrões com ele e acrescenta as peças nativas de agente, editor e
terminal. Nenhum dos dois substitui a identidade Orison.

Origem dos valores, em três classes:

- **cursor.com**: medido na origem. Rampa neutra, tinta, CTA em tinta, laranja
  `#f54e00`, sintaxe do editor de demonstração, cores da timeline do agente,
  diff, curvas e durações de movimento, escala tipográfica, pílula.
- **calibrado**: matiz da origem com luminância ajustada para WCAG AA (texto
  secundário e terciário, string e tipo no claro, ANSI clara).
- **R01**: decisão da rodada sem equivalente na origem (ANSI escura derivada,
  séries de dados, tokens de editor, marca).

## Cor

### Superfícies e tinta

Papel quente no claro e obsidiana quente no escuro; nunca branco clínico nem
preto puro como fundo. A hierarquia vem de degraus tonais e borda de 1 px:
`canvas` → `surface` → `surface-02` → `surface-03`, com `raised` para campos e
janelas destacadas. A origem monta tinta e borda por transparência; aqui elas
são hex opacos calibrados (R01 · 2A), para garantir AA e para valer no Kitty, no
Neovim e no Obsidian sem conversão.

- Tinta: `--text-primary`, `--text-secondary` e `--text-muted`, todas com 4,5:1
  ou mais nas superfícies do tema.
- Controle: `--color-control` tem 3:1 contra canvas e surface.

### Ação e sinal

- **The Inverted Primary Rule.** O botão principal é tinta sólida invertida
  (`--color-cta-bg`), como no cursor.com. Nunca laranja chapado.
- **The Signal Orange Rule.** O laranja marca sinal: foco, link de ação com
  seta, seleção técnica, cursor de terminal e presença de agente ativo.
  `--color-accent` é a versão de texto (4,5:1); `--color-accent-vivid`
  (`#f54e00`) é o ponto gráfico e a série em foco.

### Acentos: laranja, azul e verde (R02)

O acento é a única cor que muda entre as três variantes do sistema: laranja
(padrão, característico da origem), azul (tech) e verde (matrix). Ele cobre
sinal, foco, link, cursor do terminal e do editor, seleção e série em foco;
superfícies, tinta, status, sintaxe, ANSI e séries categóricas não mudam. No
escuro, o laranja ficou mais claro (`#ff9159`) para leitura longa no terminal. A
variante vem de `data-accent="blue"` ou `"green"` no `<html>` (laranja é o
padrão) e também vale num trecho da página.

| Acento  | Sinal claro | Sinal escuro | Texto claro | Texto escuro |
| ------- | ----------- | ------------ | ----------- | ------------ |
| Laranja | `#f54e00`   | `#ff9159`    | `#c43c00`   | `#ff9159`    |
| Azul    | `#0086cc`   | `#4ebdf7`    | `#006da6`   | `#4ebdf7`    |
| Verde   | `#1d9330`   | `#6be774`    | `#207029`   | `#6be774`    |

O azul fica no ciano-celeste (h 235), longe do azul de info e da palavra-chave;
o verde fica no verde de fósforo (h 145), separado do verde-menta de sucesso e
de diff. Todos os pares rodam no gate nos dois temas e nas três variantes.

### Status

Sucesso, aviso, perigo e info sempre com ícone e rótulo. A semântica operacional
do Orison vale inteira: oito estados (só Reconciliada, Divergente e Falhou têm
cor), risco sem cor (baixo em texto, médio com contorno, alto preenchido em
tinta com escudo, irreversível preenchido com cadeado) e estágio de evidência
(`CAPABILITY`, `MOCK`, `LIVE`, `ADOPTED`, `OUTCOME`), com `--risk-fill` e
`--evidence-env-*`.

### Código, sintaxe e diff

A sintaxe é a do editor de demonstração do cursor.com (R01 · 3A):

| Papel         | Claro     | Escuro    |
| ------------- | --------- | --------- |
| Palavra-chave | `#206595` | `#6299c3` |
| Função        | `#a33900` | `#db9d7c` |
| String        | `#a04999` | `#c8a0c4` |
| Tipo          | `#14738d` | `#4ec9b0` |
| Número        | `#1750eb` | `#b5cea8` |
| Comentário    | `#66645c` | `#9e9c95` |
| Pontuação     | `#525048` | `#c2c0ba` |

- **The Prefix + Color Diff Rule.** Nenhuma linha de diff depende só de cor: a
  calha mostra `+`, `−` ou o número da linha.
- A timeline do agente usa `thinking` (terracota), `grep` (sálvia), `read` (azul
  aço) e `edit` (lavanda), da origem, com fundo tingido.

### Terminal, editor e ANSI 16

Terminal e editor embutidos seguem o tema da página (R01 · 6A): papel no claro,
obsidiana no escuro, sempre com borda de 1 px. A ANSI escura deriva da sintaxe
real do Cursor (R01 · 4A); a clara é a mesma família, calibrada para 4,5:1. O
preto ANSI é superfície, nunca texto. O laranja de sinal fica fora da ANSI: só
cursor, prompt ativo e presença de agente.

| ANSI     | Escuro normal | Escuro brilhante | Claro normal |
| -------- | ------------- | ---------------- | ------------ |
| Preto    | `#3d3a32`     | `#8d8b84`        | `#26251e`    |
| Vermelho | `#e05c7d`     | `#f2a0b0`        | `#c82450`    |
| Verde    | `#55a583`     | `#8fd9a8`        | `#007854`    |
| Amarelo  | `#e9b872`     | `#f3d3a0`        | `#8b6223`    |
| Azul     | `#6299c3`     | `#9fbbe0`        | `#206595`    |
| Magenta  | `#c8a0c4`     | `#dcc0e0`        | `#9c4696`    |
| Ciano    | `#4ec9b0`     | `#8fe0cc`        | `#14738d`    |
| Branco   | `#c2c0ba`     | `#edecec`        | `#66645c`    |

Papel de cada cor em CLI e TUI: vermelho = erro e remoção; verde = sucesso e
adição; amarelo = aviso e hash; azul = link, foco e palavra-chave; magenta =
string e destaque secundário; ciano = caminho e tipo; branco = texto secundário;
preto brilhante = metadado. Cada brilhante (9 a 15) tem o mesmo papel da normal,
com ênfase (título, item ativo, valor destacado); branco brilhante é o texto
principal. Todo estado em texto leva glifo e palavra (`✓ concluído`,
`✗ falhou`), nunca só cor.

Os tokens de editor (`--editor-*`, `--git-*`, `--diag-*`, `--scrollbar-*`)
cobrem seleção, linha atual, busca, guias de indentação, sinais git e
diagnósticos. São a base dos temas de terminal, Yazi, lazygit e Neovim do
dotfiles.

### Dados

- **The Focal Series Rule.** Benchmark e comparação com um protagonista usam
  `--data-focal` para a série em foco e `--data-context` para o resto, como nos
  gráficos do cursor.com.
- Entidades de mesmo peso usam até quatro categóricas, sempre nesta ordem:
  `--data-1` verde-água, `--data-2` lavanda, `--data-3` oliva, `--data-4` rosa.
  Validadas em daltonismo (ΔE ≥ 12), visão normal (≥ 15) e 3:1 nos dois temas;
  nenhuma é cor de status. Da quinta série em diante, "Outros" ou gráficos
  pequenos lado a lado.
- Legenda, rótulo direto seletivo, tabela alternativa e tooltip em todo gráfico;
  um eixo só; texto sempre em tokens de texto.

## Tipografia

Geist na interface e JetBrains Mono no código e no terminal, auto-hospedadas
(OFL). Sem serifa (R01 · 10B). Peso 400 em todo papel tipográfico, inclusive
botões, rótulos e cabeçalhos de tabela (R01 · 11B): a ênfase vem de tamanho, cor
e espaço. A única exceção é `<strong>` em prosa (`--weight-strong`).

| Papel     | Token             | Tamanho | Entrelinha | Tracking   |
| --------- | ----------------- | ------- | ---------- | ---------- |
| Display   | `--display-xl`    | 52 px   | 1,15       | −0,025 em  |
| Destaque  | `--display-lg`    | 36 px   | 1,2        | −0,02 em   |
| Título    | `--text-title`    | 26 px   | 1,25       | −0,0125 em |
| Subtítulo | `--text-subtitle` | 22 px   | 1,3        | −0,005 em  |
| Seção     | `--text-section`  | 18 px   | 1,4        | 0          |
| Corpo     | `--text-body`     | 16 px   | 1,5        | 0,005 em   |
| Interface | `--text-ui`       | 14 px   | 1,43       | 0,01 em    |
| Código    | `--text-code`     | 13 px   | 1,6        | 0          |
| Rótulo    | `--text-label`    | 12 px   | 1,33       | 0,06 em    |

`--display-2xl` (72 px) fica para capa e hero. Nada abaixo de 12 px.

**The Monospace Purpose Rule.** Mono identifica o que é máquina: comando,
caminho, `@contexto`, hash, token, duração (`14m 22s`), delta (`+135 −21`) e
tecla. Nunca em parágrafo.

## Layout, forma e profundidade

- Espaço em base 4 nos controles e 8 no layout. Controle de 34 px, linha de
  tabela de 34 px, toque de 44 px abaixo de 900 px.
- **The Hairline Over Shadow Rule.** Painéis se separam por degrau tonal e borda
  de 1 px; malha hairline (`gap: 1px` sobre `--color-border`) para blocos que
  dividem fronteira. Sombra só no que flutua: `--elevation-flyout` em menu e
  popover, `--elevation-modal` em diálogo e paleta. No escuro, toda camada
  flutuante ganha contorno interno claro.
- Raios: 4 px em controle, campo, cartão e tag; 8 px em compositor, paleta e
  bloco de código composto; 12 px em janela de terminal e editor; pílula nas
  chamadas de página (CTA, convite, ação principal). Barras de ferramenta e
  controles densos ficam em 4 px (R01 · 12A).
- Navegação lateral em papel no claro e em obsidiana no escuro (R01 · 13A).
- Breakpoints `1280px`, `900px` e `600px`. A escala de texto não encolhe.

## Ícones

Desenho Lucide (ISC), grade 24, traço 1,5, pontas e junções redondas, em
`currentColor` (R01 · 14A). Três tamanhos: 14 px em abas, pílulas e passos de
ferramenta; 16 px em árvore, menu e barra de status; 18 px em botão e trilho.
Licença em `src/assets/icons/LICENSE-lucide.txt`.

## Marca

O símbolo Orison D2 monocromático, em tinta no papel e em papel na obsidiana
(R01 · 15A), com a geometria do gerador do orison (`#orison-symbol` e
`#orison-symbol-small` abaixo de 48 px). Sem crimson neste tema, sem laranja no
símbolo, sem logo do Cursor e sem redesenho à mão. A marca-d'água usa o símbolo
grande, cortado à direita, um tom acima do fundo.

O nome é o logo v3 da Orison (rodada 06, 27-11-2026): "Orison" em Geist 500,
caixa baixa com O maiúsculo, convertido em contorno (`#orison-wordmark`, viewBox
`0 0 284.318 77.155`). É desenho, não texto, e por isso fica fora da regra de
peso 400. Lockup horizontal com o O a 0,38 × o símbolo e vão de 0,40 × o
símbolo; vertical com o nome a 1,25 × o símbolo e vão de 0,28. Descritor, quando
houver, "AI Engineering" em Geist 400 no tom de apoio. Arquivos em
`~/Orison/Tatico/logos/v3/`.

## Movimento

- `--motion-easing-spring` (`cubic-bezier(0.25, 1, 0.5, 1)`) abre janela, aba,
  gaveta e paleta; 140 ms em botão, chip e cópia; 250 ms em gaveta e diálogo.
- **Shimmer cognitivo** (2400 ms) só enquanto um agente trabalha de fato;
  terminou, para.
- **Streaming** entra palavra a palavra de `opacity: 0.32` para 1, com caret.
- **Varredura de diff** (650 ms) confirma o patch aceito.
- Artefatos geométricos (quadtree, campo ASCII, DAG) ficam estáticos por padrão
  e só animam sob interação.
- `prefers-reduced-motion: reduce` colapsa durações e para todo loop.

## Padrões

A vitrine tem uma seção viva para cada padrão (`src/sections/`), com o
comportamento em `src/units/`. As regras abaixo valem para qualquer superfície
que vista este tema.

### Formulários e sobreposições

Todo campo tem rótulo acima e ajuda abaixo; erro diz o motivo e a correção.
Select nativo serve a poucas opções fixas; lista com busca, às demais. A dica
complementa o controle, não leva atalho e nunca é o único lugar de uma
informação. No menu, a ação destrutiva fica sozinha no fim, com reticências, e
nada destrutivo executa sem confirmação. A confirmação mostra o que muda, o
risco, a reversibilidade e o owner; ação irreversível exige digitar o código.
Desfazer só existe antes do writeback, por 10 s; falha fica até ser fechada, e o
toast não substitui o estado no objeto. Tag de valor é neutra. Pessoa é círculo,
agente é quadrado. Decisão fica no histórico, não no fio de comentários.

### Dados e navegação

Abas sublinhadas trocam vistas do mesmo objeto; segmentado troca a vista do
mesmo conjunto, com duas a quatro opções. Caminho longo é truncado no meio e
copiado inteiro. Na tabela densa, estado e risco levam ícone e texto, e números
ficam à direita em mono tabular. Marcar linhas troca a barra de filtros pela
barra de ações; lote exige o mesmo risco, e ação irreversível nunca entra em
lote. Progresso com total conhecido usa barra neutra com etapa e contagem; sem
total, spinner com verbo. Vazio diz por quê e oferece saída; erro diz causa,
efeito e owner e permite nova tentativa. Todo número diz de quando é, e o
anterior permanece durante a recarga. KPI de resultado exige baseline, janela,
critério e selo de evidência.

### Ontologia e operação

Estado, risco e evidência são eixos separados e nunca dividem um canal visual.
Estado em andamento é neutro; só Reconciliada, Divergente e Falhou têm cor, e
reconciliação não é outcome. Falha e divergência mostram motivo, owner e
remediação na própria etapa da cadeia. Tela inteira sintética leva faixa de
ambiente; estágios misturados levam selo em cada número. Na bancada, selecionar
não tira o operador da fila e, até 1280 px, o inspetor é gaveta modal. A janela
de tempo e o grafo operam por ponteiro e teclado; todo grafo tem lista ou
detalhe em texto. Arestas são tracejadas `3 5`, e o laranja marca o caminho ou a
seleção.

### Aplicação, acesso e lote

Formulário de action abre no diálogo, pede só os campos do contrato e mostra o
impacto antes do envio; o risco vem de regra declarada, e propor não executa.
Lote em andamento usa barra neutra com contagem, lista as falhas e repete só
elas. O shell troca de área pelo trilho recolhível; o mesmo conjunto aparece
como tabela, quadro por estado ou mapa, com uma só seleção, e no quadro o estado
só muda pela action, nunca por arraste. Todo objeto leva o ícone de tipo em
bloco neutro de 24 px. Revelar dado pessoal exige motivo, registra quem e quando
e volta a mascarar sozinho. Falta de acesso não esconde o objeto: diz o que
falta, quem concede e como pedir. Seções do inspetor lembram o estado. Aprovação
em lote reúne um só risco, mostra o resumo antes de confirmar e nunca inclui
irreversível.

### Agentes

Os modos do compositor (Agent, Plan, Debug, Ask) são neutros, com ícone de 14
px; cor nunca distingue modo. Raciocínio aparece recolhido, só quando o motor o
expõe, e o shimmer existe apenas enquanto há atividade. Toda resposta em
andamento oferece Parar; interrompida, fica marcada como incompleta e pode ser
repetida.

**The Authority Before Capability Rule.** Pedido de execução mostra comando,
escopo, impacto, reversão, owner e risco antes das opções. Risco baixo e médio
aceitam permissão permanente no escopo; risco alto pergunta a cada execução;
irreversível nunca executa sozinho e exige confirmação digitada; sem contrato é
"Não classificado", nunca inferido, e sempre pergunta. Toda permissão permanente
aparece no histórico e pode ser revogada. O medidor de contexto mostra tokens,
percentual e custo e avisa em 80 % com a ação de resumir. Parar um agente
preserva o trabalho parcial, que segue para revisão.

### Editor e código

A árvore de arquivos segue o padrão de árvore do teclado (setas, Enter, Home,
End) e mostra o estado git por letra e cor (`M`, `A`, `U`, `D`), nunca só pela
cor. O gutter combina sinal git (barra cheia adicionada, tracejada modificada,
triângulo removido) e diagnóstico com ícone; a mensagem do diagnóstico aparece
no fim da linha e na barra de status. Revisão multiarquivo decide por arquivo ou
em lote; comentário bloqueante impede o aceite do arquivo até ser resolvido, e
autor pessoa ou agente fica explícito. No grafo git, cada branch ocupa uma
faixa, merge é nó vazado e HEAD ganha anel. Log tem nível sempre escrito, com
ícone e cor ANSI; o stream só começa quando alguém pede, e seguir a saída é
opcional. Atalho proposto aparece marcado como proposto até existir.

### Superfícies: docs, TUI e editorial

Documentação usa três colunas (páginas, conteúdo e "Nesta página") que empilham
nessa ordem abaixo de 900 px; o índice marca o título em leitura e leva o foco a
ele. Em TUI, a cor segue os papéis da ANSI acima, o spinner para sob movimento
reduzido e pode ser pausado, e a statusline tem uma linha que remove segmentos
por prioridade (primeiro o relógio, depois hash, contexto e branch). A camada
editorial usa a fonte de interface; o plano recomendado se destaca por borda e
rótulo, nunca por fundo. Preço, depoimento e saída simulada levam selo `MOCK`.

### Sistema, conteúdo e celular

Entrada com código de uso único aceita colar nas seis caixas, avisa a validade e
oferece reenvio com contagem. Pessoas e agentes aparecem na mesma lista,
distinguidos por forma e rótulo; a matriz de permissões tem teto de risco por
papel, e agente nunca aprova no lugar de pessoa. Configurações só mostram a
barra de salvar quando há alteração pendente, com a contagem de mudanças. A voz
é direta e técnica: botão no imperativo, erro com motivo e correção, vazio com a
próxima ação, números e datas em pt-BR (`1.284`, `27-11-2026`, `14m 22s`) e mono
só para valor de máquina. Abaixo de 600 px a navegação desce para uma barra
inferior, o diálogo vira folha, a tabela vira lista e todo alvo tem 44 px; ação
irreversível no celular abre a tarefa em tela cheia com confirmação digitada.

## Faça e não faça

Faça:

- Use papel e obsidiana com degraus tonais e bordas de 1 px.
- Mantenha o botão principal em tinta e o laranja só como sinal.
- Mostre prefixo `+`/`−`, contagem tabular e ícone junto de toda cor de diff,
  estado ou risco.
- Marque dado simulado com `MOCK` e respeite os estágios de evidência da Orison.

Não faça:

- Gradiente neon, brilho difuso ("AI glow") ou sombra colorida.
- Logo, nome de marca ou fonte proprietária da origem (CursorGothic, Berkeley
  Mono).
- Peso 500 ou 600 em título, botão ou rótulo; serifa em qualquer lugar.
- Prosa em mono, ou código e diff em fonte proporcional.
- Par de texto abaixo de 4,5:1 ou controle abaixo de 3:1 em qualquer tema.
