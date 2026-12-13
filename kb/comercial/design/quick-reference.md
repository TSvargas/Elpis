# Design · referência rápida

> **Fonte**: `references/design-system.md` (`DESIGN.md` v4.9.0, padrão
> `orison`), `references/systems/cursor.md` (`v1.1.0`), `AGENTS.md` do hub e
> regras da Orison.
>
> **Validado em**: 13-12-2026 (ponte Digital Twin, `a873351`)

## Catálogo de sistemas (`~/Orison/Tatico/marketplace-design/`)

- **`orison` (v4.9.0, padrão):** produto, propostas, decks, mocks e marca.
- **`cursor` (v1.1.0, aprovado após R01 em 27-11-2026):** terminal, CLI,
  agentes, diffs e docs; Warm Paper `#f7f7f4`, Obsidian Ink `#14120b`, ANSI 16,
  spring/shimmer, Quadtree/ASCII/DAG; Geist e JetBrains Mono OFL, sem logo da
  origem.
- Conferir: `python3 scripts/comercial/sincronizar-design-system.py --todos`.

Logo v3: "Orison" em Geist 500, O maiúsculo; descritor "AI Engineering";
`~/Orison/Tatico/logos/v3/`. Cursor R02 (28-11): laranja padrão `#ff9159` no
escuro; azul/verde por `data-accent`. F17 no Orison: código, terminal, agentes,
editor e docs no design original; Movimento, fontes OFL auto-hospedadas e
`dist/showcase.html` sem rede. Ambiente: `theme --palantir`, `--cursor`,
`--cursor-orange|blue|green`; catálogo e `~/dotfiles/theme/temas.toml` geram
paletas.

## Marketplace: reusar antes de desenhar

`marketplace` e `systems` estão no catálogo; `marketplace abrir` serve a tela.
`marketplace buscar <termos>`; `marketplace mostrar <id>` ou
`"Nome do produto"`. Ler `produto.md` (campos, limites, DS/versão);
`exemplo.json` é MOCK. Instância fora do marketplace, no destino de quem conduz
(DC-GA-145); sem dado: `SEM EVIDÊNCIA`, nunca analogia. Departamento só no
conteúdo/etiqueta, nunca path ou campo departamental. Contrato: `AGENTS.md` do
hub. `montar-peca` e `abstrair-ativo-de-design`: arquiteto; `testar-peca`:
revisor. Produto novo fica `rascunho`; gates:
`marketplace verificar --produtos`, `construir`, `verificar`.

## Norma institucional Orison numa página

- **North Star:** "A Bancada de Decisão". Marca neutra; a operação fala.
- **Temas:** tokens únicos; escuro para marca/comunicação, claro para produto.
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

## Gates, responsáveis e regras de bolso

`revisor-design`: `testar-interface` (norma, semântica e operador),
`testar-peca` (evidência/claim) e `testar-elemento-visual` (custo/reuso).
`revisor-comercial`: `testar-mock`, `testar-fechamento`, `testar-viabilidade`.
Digital Twin e 3D usam `operador-design-3d`, `kb/engenharia/digitaltwin/` e
`patterns/usar-3d-em-pecas-e-demos.md`.

Cor de marca não classifica Action; estado e risco são eixos diferentes. Toda
peça diz o estágio e o que não comprova, no mesmo lugar. Outcome só com
baseline, período, critério, validação e limite. Operador e aparelho reais
decidem se a tela serve. Mudança nasce em rodada no DS; sistema novo entra no
catálogo, script e tema.
