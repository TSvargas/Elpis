# Design · referência rápida

> **Fonte**: `references/design-system.md` (`DESIGN.md` v4.9.0, padrão
> `orison`), `references/systems/cursor.md` (`v1.1.0`) e regras da Orison.
>
> **Validado em**: 28-11-2026

## Catálogo de sistemas (`~/Orison/Tatico/design-systems/`)

- **`orison` (padrão institucional, v4.9.0):** produto operacional, propostas,
  decks, mocks e marca.
- **`cursor` (aprovado após R01 em 27-11-2026, v1.1.0):** terminais, CLIs,
  harnesses agênticos, diffs e docs técnicas (Warm Paper `#f7f7f4`, Obsidian Ink
  `#14120b`, ANSI 16, spring/shimmer, Quadtree/ASCII/DAG; fontes OFL, sem logo
  da origem).
- Sincronização:
  `python3 scripts/comercial/sincronizar-design-system.py --todos`. As regras de
  evidência abaixo valem para todos os sistemas.

Logo v3 nos dois: "Orison" em Geist 500, O maiúsculo; descritor "AI Engineering"
nos usos previstos; arquivos em `~/Orison/Tatico/logos/v3/`. Cursor R02 (28-11):
laranja padrão (sinal escuro `#ff9159`), azul e verde por `data-accent`; Geist e
JetBrains Mono OFL. Orison F17: padrões de código, terminal, agentes, editor e
documentação com seu design original; seção Movimento, fontes OFL
auto-hospedadas e `dist/showcase.html` sem rede. Ambiente: `theme --palantir`,
`--cursor`, `--cursor-orange|blue|green`; catálogo e
`~/dotfiles/theme/temas.toml` geram paletas dos tokens.

## Norma institucional Orison numa página

- **North Star:** "A Bancada de Decisão". A marca é neutra e recua; quem fala é
  a operação.
- **Temas:** um conjunto de tokens, dois temas. Escuro para marca e comunicação,
  claro para produto.
- **Cor:** neutra fria na tela. Azul só para ação, link, foco, aba ativa e
  seleção. Verde, laranja e vermelho só para resultado. Crimson só identidade:
  um filete de 3 px por peça, nunca ação, erro, risco, dado ou texto.
- **Dourado de ambiente:** faixa que avisa que a tela é sintética.
- **Dados:** quatro séries fixas (índigo, turquesa, rosa, ouro), até quatro por
  gráfico, cor segue a entidade, um eixo y só.
- **Tipo:** Montserrat 400, 500 e 600 em texto, interface e todo número
  (tabular); Hanken Grotesk 500 só em título de marca. Piso de 12 px; corpo de
  16 px que não encolhe no celular; tabela em 14 px só no desktop. Sem peso 300
  nem Cormorant.
- **Espaço e forma:** base 4 px; controle de 36 px, 44 px no toque abaixo de 900
  px. Superfície reta, controle com 4 px, tag com 3 px. Sombra só no que flutua.
- **Ícones:** desenho Lucide, traço 2, pontas retas, 16 e 20 px, sempre com
  rótulo em estado e risco.
- **Contraste:** texto ≥ 4,5:1; borda de controle e foco ≥ 3:1, nos dois temas.

## Os três eixos que nunca se fundem

| Eixo      | Como aparece                                               |
| --------- | ---------------------------------------------------------- |
| Estado    | Oito estados, tag com ícone e texto; em andamento é neutro |
| Risco     | Acromático, por forma; sem contrato, "Não classificado"    |
| Evidência | Faixa dourada na tela sintética; selo tracejado no número  |

Estados: Proposta, Aguardando aprovação, Aprovada, Writeback enviado,
Reconciliando, Reconciliada, Divergente, Falhou. Reconciliada não é outcome.
Risco: baixo em texto, médio com contorno, alto com escudo, irreversível com
cadeado; irreversível pede confirmação digitada.

## Estágios de evidência

| Selo no DS     | Rótulo no cartão | O que exige                           |
| -------------- | ---------------- | ------------------------------------- |
| capability     | CAPABILITY       | Função demonstrada, não efeito        |
| ilustrativo    | MOCK             | Dado sintético explícito, rotulado    |
| em operação    | LIVE             | Loop em produção, direitos dados      |
| adotado        | ADOPTED          | Operador incorporou o fluxo           |
| outcome medido | OUTCOME          | Baseline, janela, critério, validação |

## Movimento

No Orison, só para estado, continuidade, progresso ou conclusão. Menu, dica e
popover não se movem. Feedback 120 ms, diálogo 200, gaveta 240, dados 300; F17
inclui stream e caret. Nada de entrada de página nem cascata. Movimento reduzido
torna tudo instantâneo, inclusive no JavaScript.

## Gates e onde rodam

| Gate                        | Task                     |
| --------------------------- | ------------------------ |
| Norma, semântica e operador | `testar-interface`       |
| Evidência e claim de peça   | `testar-peca`            |
| Simplicidade, custo e reuso | `testar-elemento-visual` |
| Demo e passagem ao pago     | `testar-mock` (venda)    |

As três de design são do `revisor-design`; a `testar-mock`, do
`revisor-comercial`, que leva a parte de caixa à `testar-fechamento` e o
checkpoint à `testar-viabilidade`.

## Regras de bolso

1. Cor de marca não classifica Action; estado e risco são eixos diferentes.
2. Toda peça diz o estágio da prova e o que não comprova, no mesmo lugar.
3. Outcome só com baseline, período, critério, validação e limite.
4. Operador e aparelho reais decidem se a tela serve.
5. Mudança nasce em rodada no DS; sistema novo entra no catálogo, script e tema.
