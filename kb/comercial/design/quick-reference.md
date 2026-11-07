# Design · referência rápida

> **Fonte**: `references/design-system.md` (`DESIGN.md` v4.7.0 do repositório do
> DS, aprovado pelo Nobel em 06-11-2026) e as regras próprias da Orison mantidas
> em 07-11-2026. Valor exato: o `design-system.md`.
>
> **Validado em**: 07-11-2026

## A norma numa página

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

Só para estado, continuidade, progresso ou conclusão. Menu, dica e popover não
se movem. Feedback 120 ms, diálogo 200, gaveta 240, dados 300. Nada de entrada
de página nem cascata. Movimento reduzido torna tudo instantâneo, inclusive no
JavaScript.

## Gates e onde rodam

| Gate                        | Task                     |
| --------------------------- | ------------------------ |
| Norma do DS numa tela       | `testar-interface`       |
| Semântica operacional       | `testar-interface`       |
| Operador no celular         | `testar-interface`       |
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
5. Mudança visual passa por rodada no DS; a KB só acompanha.
