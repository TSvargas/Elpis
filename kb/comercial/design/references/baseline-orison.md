# Baseline Orison

> **Propósito**: descrever o sistema visual e verbal que a Orison tem hoje, a
> baseline revisável da DR-09, para o Nobel e o `revisor-design` compararem com
> as referências da Palantir. Descreve; não decide nem recomenda.
>
> **Confiança**: 0.85 para os valores (lidos dos arquivos citados em
> 30-10-2026); as marcas da DR-09 são leitura da conversão.
>
> **Fonte**: `~/Orison/Tatico/designSystem/` (`@orison/design-system` 3.0.0,
> commit `330e75e` de 10-08-2026): `orisonDesign.md` v3.0, `orisonMotion.md`
> v3.0, `src/tokens/tokens.css` e `DESIGN.md` 3.0-grafite.1 (não rastreado,
> 20-10-2026); `~/Orison/Tatico/logos/`; `~/dotfiles/docs/visualization.md` e
> `~/dotfiles/kitty/.config/kitty/palette-viva.conf`;
> `~/Umbrella/OrisonOS/_system/canvas/CANVAS_DESIGN_SYSTEM_AUDIT.md` (só
> leitura). Decisão do Nobel em 30-10-2026: a baseline é a v3.0 do repositório,
> com a variante grafite como alternativa registrada.
>
> **Validado em**: 30-10-2026

---

## Como ler

São três coisas diferentes, que não se fundem numa configuração única:

1. **DS v3.0**, o sistema vigente. No repositório, `src/tokens/tokens.css` é a
   implementação e o `orisonDesign.md` o acompanha: se divergirem, o código
   vence e o documento é corrigido.
2. **Variante grafite**, alternativa aprovada no terminal em 20-10-2026. Os
   dotfiles a implementam no terminal; os componentes web descritos nela não
   foram implementados.
3. **Aplicações e consumidores**: templates, logos, o terminal, o tema do
   Obsidian e as skills que leem um DESIGN.md.

Valores e vetos daqui são o estado atual, não decisões da DR-09. A DR-09 trata
tudo isto como ponto de comparação (DC-GC-09-001) e manda não mexer até a
decisão (DC-GC-09-020).

---

## DS v3.0

### Identidade

- Personalidade visual: Calculada, Precisa, Sóbria, Inevitável. Público:
  executivos, heads de operações e decisores técnicos de B2B médio a grande.
- Princípio: "menos elementos, mais peso"; corolário da v3.0, "subtração não é
  compressão" (densidade é marca, ilegibilidade é defeito).
- Escuridão intencional: fundos quase pretos, tipografia editorial e um único
  acento, o crimson.
- A v3.0 (10-08-2026) reconstruiu tipo, contraste e semântica: duas rampas
  separadas por família, tracking em em, crimson fora do texto, cor consciente
  de fundo e acessibilidade implementada. Antes, 83,4% das declarações de
  tamanho estavam abaixo de 12 px.

### Cor

- Superfícies: `black` `#0a0a0a`, `midnight` `#111113` (primária), `surface`
  `#0d0d0f` (elevação), `border` `#2e2e2e`, `slate` `#3a3a3a`, `off-white`
  `#e8e6e1` (quente, nunca branco puro).
- Acento em três papéis: `crimson` `#8B1A1A` só preenchimento (botão, barra,
  símbolo, série de gráfico); `red` `#A52020` hover; `crimson-text` `#F06070`
  toda tipografia crimson e também `focus`. Crimson uma vez por tela, na ação
  mais importante.
- Texto: `#f7f5f0`, `#edeae4`, `#d4d2cd`, `#bcbab5`, sem opacidade para variar.
- Semântica: `negative-hi` `#8B1A1A`, `negative-md` `#C0392B`, `alert-hi`
  `#8B4A1A`, `alert-md` `#C0622B`, `positive-hi` `#1A5C2E`, `positive-md`
  `#27834A` (preenchimentos); texto `positive-tx` `#7ddfa7`; delta negativo em
  `crimson-text`.
- Escopo `[data-ground="light"]` inverte a rampa inteira; sobre claro, o crimson
  `#8B1A1A` vira a tinta legível.
- Dataviz: sequencial crimson e neutro em 8 degraus, divergente em 5, categórica
  com 6 cores no máximo e crimson como série primária; cor nunca é a única
  codificação.

### Tipografia

- Display Cormorant Garamond Light 300: 64, 44, 34, 26 e 20 px, tracking em em.
- Texto Montserrat: 20, 18, 16 (prosa), 14, 13 e 12 px (label, piso absoluto).
  Medida de 68ch. No máximo dois pesos (300 e 400). Mono só para medida.
- Caixa alta é marcador de estrutura; prosa nunca.

### Layout, forma e profundidade

- Container de 1080 px e sidebar de 240 px; calha de 2 px entre blocos irmãos;
  escala de 4 a 160 px em base 8; breakpoints 1120, 900 e 600 px; abaixo de 900
  px todo controle tem 44 px de altura e a rampa de texto não encolhe.
- Raio: só 0 (toda superfície) e full (marcas como dot e knob).
- Profundidade por contraste tonal; duas sombras funcionais (hover de card e
  modal); borda de 1 px delimita.

### Acessibilidade e componentes

- Texto ≥ 4,5:1 contra o fundo real, indicadores ≥ 3:1, foco global visível,
  alvo de toque de 44 px, `prefers-reduced-motion` em CSS e JS.
- Botões Primary (crimson) e Ghost; ação destrutiva usa Ghost com texto
  `crimson-text`. Quatro badges semânticos, input de 16 px, data table.
- "Piso de craft": checagens de contraste, espaço, tipo, motion, estados e
  cópia, e uma lista de defaults recusados (cards iguais, hero-métrica, eyebrow
  em toda seção, texto em gradiente, vidro, mono como fantasia).

### Voz

A Orison "é" Calculada, Precisa, Sóbria, Inevitável e Direta; nunca jovial,
humilde em excesso, técnica demais, genérica ou reativa. Vocabulário aprovado
(precisão, resultado, transformação, organismo, estrutura, inteligência,
operação, velocidade, clareza, decisão, processo, escala) e proibido (inovação,
disruptivo, ecossistema, solução, plataforma, sinérgico, holístico, alavancar,
empoderar, jornada, user-centric, best-in-class). Regra: "se não conseguimos
quantificar, não dizemos".

### Aplicações e brand book

- Templates: cartão de visita, assinatura de e-mail, capa de slide 16:9, capa de
  proposta A4 e banner do LinkedIn.
- Brand book em 38 seções HTML (`src/sections/`, 00 a 37): símbolo, lockups,
  paleta, tipografia, voz, aplicações, componentes, motion, dataviz, KPI cards,
  `34-command-layout`, `35-hero-3d`, `36-realtime-motion` e colofão.
- Como abrir: `npm --prefix ~/Orison/Tatico/designSystem run dev` (Vite);
  `run verify` confere as invariantes.

---

## Motion v3.0

- Princípio: cada frame serve a uma função (comunicar estado, guiar atenção,
  confirmar ação); "menos movimento, mais intenção"; nunca bouncy, playful ou
  lento sem propósito.
- Durações: `instant` 80 ms, `fast` 150, `base` 250, `moderate` 400, `slow` 600,
  `dramatic` 900 e `cinematic` 1400 ms.
- Reduced motion: durações a 0,01 s, sem deslocamento nem stagger, opacidade
  mantida porque informa; o agendamento em JS também colapsa.
- Templates para Elpis (CLI), apresentação a cliente, landing page e dashboard;
  governança de desempenho, acessibilidade, composição e naming.

---

## Variante grafite (20-10-2026)

- Nasceu da leitura diária no terminal; conserva identidade, rampas,
  espaçamento, geometria e voz do vigente.
- Superfícies: `black` `#1f1f21`, `midnight` e `surface` `#27272a`, `border`
  `#454548`, `slate` `#4c4c50`, `gray` `#9a9994`.
- Crimson institucional mantido (`#8B1A1A`, hover `#A52020`); `crimson-text` e
  `focus` passam a `#f06574`.
- Semântica de texto: negativo `#eb6b61`, alerta `#f26915`, positivo `#1ba174`,
  link `#1da3a7`; paleta ANSI com 16 índices.
- Personalidade visual: Calculada, Precisa, Sóbria, **Direta** (o vigente diz
  Inevitável).
- Implementação no terminal: `palette-viva.conf` do Kitty (fundo `#1f1f21`).

---

## Outros consumidores

- **Terminal e diagramas:** `~/dotfiles/docs/visualization.md` ainda aponta o
  `orisonDesign.md` v3.0 e o fundo `#0a0a0a`, enquanto o Kitty já usa a paleta
  grafite. Divergência registrada, não resolvida aqui.
- **OrisonOS:** o tema Obsidian Orison usa crimson `#8b1a1a` como negative/high
  e cinco outros presets semânticos (auditoria de 08-08-2026). Só leitura.
- **Logos:** 15 PNG em `~/Orison/Tatico/logos/` (símbolo, lockups horizontal e
  vertical em preto, midnight e branco, wallpapers); o SVG original está em
  `src/assets/symbol.svg` do DS.
- **Skills:** `criativo-estatico-orison` produz anúncios estáticos a partir de
  um DESIGN.md (método validado num cliente); `impeccable` é ferramenta de
  design, não fonte.
- **Notion:** as páginas "Design System Orison", "Motion Design System" e "Brand
  Prompts" não são fonte da verdade.

---

## Marcas da DR-09 sobre a baseline

Leitura da conversão, para orientar a revisão, sem decidir:

- **Crimson = negative-hi** (F-GC-09-02): vale na v3.0 e na grafite; o
  `crimson-text` também é o foco e o texto de ação destrutiva no Ghost, perto do
  negativo da grafite. Tema da DC-GC-09-002 e da DC-GC-09-004.
- **Tamanhos pequenos** (F-GC-09-07): os 11, 9 e 8 px citados pela DR são da
  v2.0; a v3.0 tem piso de 12 px. O teste com operador (PG-GC-09-03) continua
  pendente.
- **Elevação:** o KIT nota `surface` mais escura que `midnight`; vale na v3.0; a
  grafite iguala as duas.
- **Motion:** princípio já orientado a estado; a DC-GC-09-011 pede teste de
  reduced motion, desempenho e distração, e o `35-hero-3d` cai no hero
  cinematográfico que ela deixa em ADIAR sem retorno demonstrado.
- **Command layout:** a seção 34 é a superfície em que o MAP-GC-09-C e o
  PG-GC-09-01 se aplicariam.
- **Voz:** "Inevitável" é tema da DC-GC-09-012 (tom interno, nunca garantia); o
  veto a "plataforma" coincide com o REJEITADO do Léxico.
