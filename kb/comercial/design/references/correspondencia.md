# Correspondência Palantir × Orison

> **Propósito**: pôr lado a lado, camada por camada, o que a Palantir faz e o
> que a Orison tem hoje, com as perguntas que a fonte já formula para a revisão
> de marca. Registra diferenças e perguntas; nenhuma recomendação foi adotada.
>
> **Confiança**: 0.8 para as diferenças descritas na fonte; as linhas da
> baseline v3.0 são leitura da conversão.
>
> **Fonte**: DR-09 bruta, `~/Palantir/fontes/drs/dr-09.md`, seções
> "Correspondência de camadas Palantir × Orison DS", "Preliminary Orison
> Crosswalk" e "→ Gate B · Orison Brand v2" (insumo preservado pela adjudicação
> final, não adjudicado); KIT-09, `~/Palantir/fontes/kits/dr-09.md`, "Auditoria
> do DS Orison"; `~/Palantir/conversao/dr-09.md` (Gate fechado em 29-10-2026);
> baseline em `references/baseline-orison.md`.
>
> **Validado em**: 30-10-2026

---

## Como ler

A correspondência da bruta descreve a estrutura observada e diz não recomendar
adoção nem rejeição. Ela comparou com o DS que a pesquisa leu, que em tipografia
e raio coincide com a v2.0; onde a v3.0 do repositório difere, a linha traz as
duas. A baseline revisável é a v3.0 (decisão do Nobel em 30-10-2026). Classes:
`[bruta]` é a correspondência da pesquisa, `[KIT]` a auditoria do KIT-09,
`[v3.0]` leitura da conversão sobre o repositório.

---

## Camada por camada

### Princípios

- Palantir: princípios não publicados na marca (monocromia, escala, coerência de
  touchpoints); no produto, desktop denso, composição, acessibilidade, "cinza é
  frame". `[bruta]`
- Orison: um conjunto único de personalidade (Calculada, Precisa, Sóbria,
  Inevitável) e "menos elementos, mais peso". `[bruta]` `[v3.0]`
- Diferença: a Palantir separa princípios de toolkit e de aplicação. `[bruta]`

### Superfícies e polaridade

- Palantir: corpo claro na web, hero escuro em vídeo; no produto, claro e escuro
  como pares mantidos. `[bruta]`
- Orison: escuro por padrão, claro por inversão de escopo. `[v3.0]`
- Diferença: polaridade padrão oposta na web; a Palantir não usa inversão
  simples, e o dark do Blueprint tem sombras e bordas próprias. No Foundry, o
  dark foi despriorizado pelo custo de paletas acessíveis por tema (depoimento
  de comunidade). `[bruta]`

### Texto, bordas e acento

- Palantir: neutros frios ou azulados; bordas por transparência no produto; web
  sem acento em uso (verde `#2b5945` declarado e não usado); no produto, o azul
  primary separado do danger. `[bruta]`
- Orison: neutros quentes; bordas em hex sólido; acento único crimson, com
  `crimson-text` para tipografia. `[bruta]` `[v3.0]`
- Diferença central: no Blueprint, primary e danger são intents distintos; na
  Orison, o acento e o negativo partem do mesmo `#8B1A1A` (F-GC-09-02).
  `[bruta]`

### Semântica e data-viz

- Palantir: 10 cores qualitativas na web, parte vinda do Blueprint; no produto,
  4 intents em 5 tons e 10 cores estendidas, reservadas a data-viz e menos
  estritas em WCAG. `[bruta]`
- Orison: negativo, alerta e positivo em pares hi/md de preenchimento, com
  variantes de texto; dataviz categórica de até 6 cores, crimson primeiro.
  `[v3.0]`

### Tipografia

- Palantir: Alliance No.2 sem serifa no display (50 a 100 px, peso 400, tracking
  negativo); Alliance No.1 de 16 a 18 px no texto; produto em pilha de sistema a
  14 px; Workshop em Source Sans Pro. `[bruta]`
- Orison, como a pesquisa leu: Cormorant Light com tracking positivo em px,
  corpo de 11 px, label de 9 px, micro de 8 px. `[bruta]`
- Orison v3.0: Cormorant de 64 a 20 px com tracking em em; Montserrat com prosa
  a 16 px e piso de 12 px. `[v3.0]`
- Diferença: classe tipográfica e sentido do tracking divergem; os dois limitam
  pesos e usam rótulo pequeno em caixa alta. A diferença de tamanho de corpo que
  a pesquisa mediu (45 a 65%) vale contra a v2.0, não contra a v3.0. `[bruta]`
  `[v3.0]`

### Espaçamento, grid e breakpoints

- Palantir: web sem base fixa (escala derivada do gutter: 3, 10, 20, 30, 60,
  100, 120 px), 12 colunas, max-width 1440 px, cinco breakpoints com 960 px
  dominante; produto em base 4 px desde 2025 (antes 10 px). `[bruta]`
- Orison: base 8 px, container de 1080 px, sidebar de 240 px, três breakpoints
  (1120, 900, 600 px). `[bruta]` `[v3.0]`

### Raios e elevação

- Palantir: na web, dois regimes (4, 6, 48, 60 px na home e na AIP; 0 px nos
  templates explore); no produto, 4 px único e sombras em todos os níveis.
  `[bruta]`
- Orison, como a pesquisa leu: 0 padrão, 2 px em badges, 4 px exceção. `[bruta]`
- Orison v3.0: só 0 e full; profundidade tonal, sombra só em overlay e hover.
  `[v3.0]`
- Coincidência registrada pela fonte: o raio zero da Orison coincide com o
  template explore da Palantir. `[bruta]`

### Iconografia, motion e z-index

- Palantir: web quase sem ícones, com setas tipográficas; produto com 706 ícones
  e 719 "next icons" numa única linguagem; motion web lento (0,25 a 0,5 s) e
  produto rápido (100 ms de base); z-index em três camadas. `[bruta]`
- Orison: iconografia não detalhada na fonte; Motion System próprio (80 a 1400
  ms, reduced motion de primeira classe). `[bruta]` `[v3.0]`

### Componentes e organismos

- Palantir: botão-contorno, tiles e pílulas na web; no produto, Button ortogonal
  em variante × intent × tamanho, Tag, Input, Callout, Toast, Navbar, Card,
  Dialog, Drawer, Tree e duas tabelas (estática e planilha). `[bruta]`
- Orison: dois botões nomeados (Primary e Ghost), quatro badges, input, data
  table, card e layout com sidebar. `[bruta]` `[v3.0]`

### Templates e aplicações

- Palantir: home, explore, produto, evento, carreiras; carta, deck, cartaz,
  outdoor; no produto, módulo Workshop, Object View e HITL com propostas.
  `[bruta]`
- Orison: cartão, assinatura de e-mail, capa de slide, capa de proposta, banner
  do LinkedIn. `[bruta]` `[v3.0]`
- Diferença: os templates da Palantir cobrem evento, investidor e aplicação; os
  da Orison, papelaria e documentos comerciais. `[bruta]`

### Acessibilidade, tema, densidade e naming

- Palantir: sem política pública na web; no produto, foco calibrado para WCAG
  2.2 e cores WCAG 2.0, conformidade condicional; densidade por componente e por
  regra de app (até 10 componentes por view); naming por propriedade e estado
  (`--bp-{categoria}-{propriedade}-{variante}-{estado}`), namespace por major.
  `[bruta]`
- Orison: razão-alvo numérica (4,5:1, alvo maior), "menos elementos, mais peso",
  naming por nível atômico. `[bruta]` `[v3.0]`

### Voz, logo e proteção

- Palantir: declarativa, fórmula de decisão, vocabulário de plataforma e sistema
  operacional; microcopy funcional no produto; símbolo registrado sem cor, sem
  guia público de uso. `[bruta]`
- Orison: Calculada, Precisa, Sóbria, Inevitável, Direta, com vetos a
  plataforma, solução e ecossistema; proteção do símbolo na governança.
  `[bruta]` `[v3.0]`
- Diferença: a Palantir usa termos que a Orison veta (platform, operating
  system). `[bruta]`

---

## Auditoria do DS Orison no KIT-09

O KIT lista oito questões funcionais, todas com a decisão pendente `[KIT]`:

1. **Identidade** (dark-first, Cormorant, Montserrat, crimson): baseline
   inteiramente revisável; as referências da Palantir servem para manter,
   refinar ou substituir com a Elpis.
2. **Cor** (crimson é CTA e negativo): refinar a fronteira entre estados e risk
   tiers.
3. **Estado** (positivo, alerta, negativo): adicionar proposta, aprovação,
   execução, reconciliação e falha.
4. **Tipografia** (11, 9 e 8 px no texto do KIT; piso de 12 px na v3.0): testar
   contexto móvel, leitura e acionabilidade.
5. **Elevação** (`surface` mais escura que `midnight`): refinar nomenclatura e
   contraste depois de inspeção.
6. **Motion** (tokens muito detalhados, motion de sistema separado): testar
   informação, desempenho e reduced motion.
7. **Voz** ("inevitável" e confiança performativa): separar tom interno de claim
   baseado em evidência.
8. **Plataforma** (documento normativo, não software inspecionado): não afirmar
   correspondência com apps já implementados.

---

## Perguntas do Gate B · Orison Brand v2

A bruta formula, como perguntas e sem recomendar valor, paleta, fonte ou logo
(QG09), cinco questões estruturais para o Founder `[bruta]`:

1. A Orison terá uma camada de produto separada da camada de marca, como a
   Palantir separa web e Blueprint?
2. O acento único da marca deve ou não coincidir com a cor semântica de
   negativo?
3. A polaridade escura será mantida com dois temas em par ou por inversão?
4. Que vocabulário de categoria cabe dentro dos vetos atuais da voz Orison?
5. Quais mecanismos MC-09 entram no primeiro teste, e a que custo em horas
   Founder?

O Gate fechado acrescenta as oito perguntas adversariais
(`abertos-na-origem.md`) e manda não criar agora tokens de cor nem tipografia
nova.

---

## Crosswalk preliminar

Tudo é hipótese para a futura Brand v2, sem paleta, fonte, logo, slogan ou
decisão canônica; as horas Founder são estimativas não validadas `[bruta]`.

| Pergunta                        | Função hipotética             | Classe na fonte  |
| ------------------------------- | ----------------------------- | ---------------- |
| Vender decisões, não IA         | âncora na decisão             | adaptação        |
| First Loop sem dado privado     | UI anotada, dados rotulados   | transferível?    |
| PME sem vocabulário enterprise  | gramática coisa/ação          | adaptação        |
| Prova mínima sem centenas       | sessão curta paga             | adaptação        |
| Autoridade com humildade        | ressalva junto da promessa    | transferível?    |
| Credibilidade proporcional      | etiqueta de estágio           | transferível?    |
| Elementos comuns às superfícies | gramática antes de identidade | transferível?    |
| Referência de cliente           | par nomeado com número        | insuficiente     |
| Palco e evento serial           | fábrica de prova              | prematuro        |
| Docs públicas e tier gratuito   | prova por artefato            | prematuro        |
| Manifesto, merch, tom           | filtro por convicção          | não transferível |

"Adaptação" é "requer adaptação material"; "transferível?" é "possivelmente
transferível"; "insuficiente" é "evidência insuficiente". Estado depois do Gate
e do KIT, leitura da conversão: o teste da segunda linha só admite duas versões
igualmente rotuladas (CT-K09-03, DC-GC-09-006); a sessão paga só existe no
checkpoint da DR-07 (DC-GC-09-007); a ressalva fica sempre no artefato
(PG-GC-09-02); palco e fábrica de referências esperam o gatilho da DC-GC-09-015;
manifesto e persona estão descartados (DC-GC-09-018).
