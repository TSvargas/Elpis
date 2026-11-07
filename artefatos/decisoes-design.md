# Decisões de design

Caderno da revisão de marca, apresentação e narrativa da Orison: o terreno que a
DR-09 deixa para o Founder decidir com a Elpis o que manter, refinar ou
substituir (DC-GC-09-001). Aberto em 30-10-2026, por direção do Nobel, sem
nenhuma decisão tomada e sem regra rígida de uso.

Estado de partida: o DS v3.0, o Motion v3.0 e os Brand Prompts atuais seguem
intactos (DC-GC-09-020). A baseline revisável é o `orisonDesign.md` v3.0 do
repositório do DS, com a variante grafite registrada como alternativa (decisão
do Nobel em 30-10-2026).

Nota de 06-11-2026: o Nobel decidiu a revisão. O DS passou à v4.7 (blocos
abaixo) e a baseline em `kb/comercial/design/references/baseline-orison.md`
descreve agora o v4.7. O canon no OrisonOS segue pendente.

## Como usar

- O Nobel escolhe uma pergunta, quando quiser e na ordem que quiser. O roteiro
  sugerido está em `kb/comercial/design/patterns/conduzir-revisao-de-marca.md`;
  as fontes, em `kb/comercial/design/references/`.
- Cada pergunta ganha um bloco no fim de "Entradas", no formato abaixo. O
  `revisor-design` prepara o conteúdo; o Nobel grava.
- Bloco existente não se reescreve: mudança de estado, teste feito ou revisão
  entram como nota datada no próprio bloco.
- Este caderno não é canon. Decisão ratificada que valha para a Orison inteira
  vai ao OrisonOS quando o vault receber notas novas; mudança normativa de cor,
  tipografia ou token é do Gate B, pela fonte (handoff Gate B / Brand v2).
- Executar uma decisão (mudar o DS, o Motion, um template) acontece no
  repositório do DS, onde o código é a verdade.

Estados de um bloco: **exploração** (reunindo fontes e opções), **preferência**
(inclinação do Nobel, sem teste), **hipótese a testar** (com o teste definido),
**decisão ratificada** (o Nobel decidiu, com data). Opções: MANTER, REFINAR,
SUBSTITUIR, ADICIONAR, REMOVER (o Eixo B do Bloco II) ou ADIAR, com gatilho.

Linguagem: outcome, adoption, operator e mock demo são CANDIDATO no Léxico.

## Formato

```text
### DD-MM-AAAA · {pergunta curta}
- Superfície: {marca externa · proposta e deck · mock · produto e operador
  móvel · material com resultado · todas}
- Hoje: {o que a baseline faz, com path em references/baseline-orison.md}
- Referência Palantir: {o que e com que rationale, com a classe de origem,
  em references/atlas-palantir.md}
- O que a DR-09 diz: {IDs e o limite que eles impõem}
- Opções: {MANTER · REFINAR · SUBSTITUIR · ADICIONAR · REMOVER · ADIAR}, cada
  uma com incerteza resolvida, horas Founder, direitos e teste
- Gate aplicado: {testar-elemento-visual · testar-interface · testar-peca ·
  testar-simplicidade} · {veredito} | nenhum ainda
- Estado: exploração | preferência | hipótese a testar | decisão ratificada
- Dono da decisão: Nobel
- Notas: {DD-MM-AAAA · o que mudou}
```

## Pontos de partida

Perguntas que as fontes já formulam. São ponteiros, não blocos abertos:

- As cinco perguntas do Gate B (camada de produto separada da marca; acento
  igual ou não ao negativo; polaridade em par ou por inversão; vocabulário de
  categoria dentro dos vetos; mecanismos e custo do primeiro teste):
  `references/correspondencia.md`.
- As oito questões da auditoria do KIT-09 (identidade, cor, estado, tipografia,
  elevação, motion, voz, plataforma): mesmo arquivo.
- Crimson igual a negative-hi (F-GC-09-02), que vale na v3.0 e na grafite.
- A grafite como tema escuro da web ou só do terminal: o documento dela a
  descreve como "opção de tema escuro dentro da mesma identidade", sem os
  componentes web implementados.
- "Inevitável" na personalidade do vigente e "Direta" na grafite, diante da
  DC-GC-09-012.
- O guia do terminal (`~/dotfiles/docs/visualization.md`) ainda descreve o fundo
  `#0a0a0a`, e o Kitty já usa a grafite.
- A semântica de estado e de risk tier (DC-GC-09-003 e 004), que a baseline
  ainda não tem.

## Entradas

Blocos de 06-11-2026: a revisão de marca feita no repositório do DS, em rodadas
de aprovação item a item (logo e F01 a F16). Cada rodada tem uma página com as
opções lado a lado em `~/Orison/Tatico/designSystem/exploracao/`, e o registro
completo está em `designSystem/docs/fusao-palantir.md`. Os gates da Elpis
(`testar-*`) não foram rodados nessas rodadas; o teste com operador no celular
(PG-GC-09-03) e a Prova Real seguem pendentes.

### 06-11-2026 · Logo: fonte, forma e cor do símbolo

- Superfície: marca externa
- Hoje: antes, símbolo de anéis finos com linha crimson e nome em serif (v1)
  (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: marca acromática e escala tipográfica do site; nenhuma
  cópia de símbolo (`references/atlas-palantir.md`)
- O que a DR-09 diz: DC-GC-09-001 (Founder decide), DC-GC-09-016 (sem importar a
  marca)
- Opções: SUBSTITUIR: símbolo D2 "Lâmina" e wordmark Hanken Grotesk 600 em caixa
  alta, tracking 0,1 em; uma cor só (a variante crimson foi feita e depois
  retirada pelo Nobel, pode voltar). As alternativas votadas estão na página da
  rodada
- Gate aplicado: rodada de aprovação no repositório do DS (cinco rodadas em
  `exploracao/logo/`; arquivos em `~/Orison/Tatico/logos/v2-neutro/`); nenhum
  gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F01 · Cor base

- Superfície: todas
- Hoje: antes, preto e off-white quentes; crimson como CTA e negativo
  (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: rampa neutra fria e intents do Blueprint
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: F-GC-09-02, DC-GC-09-002, DC-GC-09-004
- Opções: SUBSTITUIR: neutra fria N2 (escolhida pela usabilidade em sessões
  longas), azul só para ação, verde, laranja e vermelho só para resultado;
  crimson só identidade. As alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f01-cor.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F02 · Tipografia de interface

- Superfície: todas
- Hoje: antes, Cormorant 300 nos títulos, Montserrat 300 e 400
  (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: escala do Blueprint e do site
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: F-GC-09-07, PG-GC-09-03
- Opções: REFINAR: Montserrat 400, 500 e 600 em todo texto e número (tabular);
  Hanken 500 só em título de marca; piso de 12 px; escala não encolhe no
  celular. As alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f02-tipografia.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F03 · Espaço e densidade

- Superfície: produto e operador móvel
- Hoje: antes, base 8, controle sem altura fixa
  (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: grade de 4 px e controles de 30 a 40 px do Blueprint
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: PG-GC-09-03, DC-GC-09-019
- Opções: SUBSTITUIR: base 4, controle de 36 px, 44 px no toque, linha de tabela
  de 36 px. As alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f03-espaco.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F04 · Forma e profundidade

- Superfície: todas
- Hoje: antes, raio 0 em tudo, calha de 2 px (`references/baseline-orison.md`,
  "Antes: DS v3.0")
- Referência Palantir: raio de 4 px e elevação por níveis
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: DC-GC-09-016
- Opções: REFINAR: superfície 0, controle 4 px, tag 3 px; sombra só no que
  flutua; foco de 2 px; a calha fica só como assinatura de marca. As
  alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f04-forma.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F05 · Iconografia

- Superfície: todas
- Hoje: antes, sem catálogo (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: ícones do Blueprint (Apache-2.0), não importáveis como DS
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: DC-GC-09-016
- Opções: ADICIONAR: desenho Lucide (ISC) com traço 2 e pontas retas, 16 e 20
  px; o catálogo cresce ícone por ícone (49 em 06-11-2026). As alternativas
  votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f05-iconografia.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F06 · Semântica operacional

- Superfície: produto e operador móvel
- Hoje: antes, quatro badges positivo, alerta, negativo
  (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: intents de componente, não taxonomia de negócio
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: DC-GC-09-003, DC-GC-09-004, DC-GC-09-005, DC-GC-09-008
- Opções: ADICIONAR: oito estados (em andamento neutro), risco acromático por
  forma com "Não classificado", estágio de evidência com faixa e selo, cadeia de
  estado com motivo, owner e remediação. As alternativas votadas estão na página
  da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f06-semantica.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F07 · Componentes básicos

- Superfície: produto
- Hoje: antes, Primary crimson e Ghost (`references/baseline-orison.md`, "Antes:
  DS v3.0")
- Referência Palantir: Button, Callout, Tabs e Toast do Blueprint
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: DC-GC-09-016
- Opções: SUBSTITUIR: primário azul, secundário com contorno, mínimo, perigo;
  alerta com barra lateral; abas sublinhadas; toast no canto inferior direito,
  falha não some sozinha. As alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f07-componentes.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F08 · Padrões de operação

- Superfície: produto
- Hoje: antes, command layout da v3 (`references/baseline-orison.md`, "Antes: DS
  v3.0")
- Referência Palantir: shell, Selection e Object Table do Foundry e do Gotham
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: MAP-GC-09-C, PG-GC-09-01
- Opções: ADICIONAR: bancada com navegação escura, fila e inspetor de 360 px;
  filtros como chips; estado vazio alinhado ao texto. As alternativas votadas
  estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f08-padroes.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F09 · Visualização de dados

- Superfície: produto e material com resultado
- Hoje: antes, crimson como série principal (`references/baseline-orison.md`,
  "Antes: DS v3.0")
- Referência Palantir: escala qualitativa da Palantir (reprovada no validador de
  daltonismo) (`references/atlas-palantir.md`)
- O que a DR-09 diz: DC-GC-09-009, F-GC-09-05
- Opções: SUBSTITUIR: quatro séries próprias validadas; KPI com baseline,
  janela, critério e selo; barras com ponta arredondada. As alternativas votadas
  estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f09-dados.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F10 · Componentes complementares

- Superfície: produto
- Hoje: antes, inexistentes (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: Tooltip, Tag, Menu, Dialog e Toast do Blueprint; menu de
  contexto do Workshop (`references/atlas-palantir.md`)
- O que a DR-09 diz: DC-GC-09-004, DC-GC-09-008
- Opções: ADICIONAR: dica invertida, tag removível, seleção em massa (lote só no
  mesmo risco, irreversível nunca), segmentado neutro, menu com perigo isolado,
  confirmação com impacto, desfazer antes do writeback, progresso neutro. As
  alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f10-complementares.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F11 · Padrões de aplicação

- Superfície: produto
- Hoje: antes, inexistentes (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: Object View e Data Lineage do Foundry, Graph do Gotham,
  AIP Analyst (`references/atlas-palantir.md`)
- O que a DR-09 diz: MAP-GC-09-C, DC-GC-09-009
- Opções: ADICIONAR: página do objeto com abas, comparação atual × proposto,
  trace na cadeia, linhagem em grafo, rede em lista que abre grafo simples ou
  aprofundado (composição do Nobel), histórico com janela, assistente fixo. As
  alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f11-aplicacao.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F12 · Peças de marca

- Superfície: marca externa, proposta e deck
- Hoje: antes, templates da v3 (cartão, assinatura, capa, banner)
  (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: escala tipográfica do site e campanhas
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: MAP-GC-09-B, MAP-GC-09-D, DC-GC-09-011, DC-GC-09-013,
  DC-GC-09-018
- Opções: SUBSTITUIR: crimson como filete de 3 px; hero com o símbolo em escala;
  banner editorial; deck com capa escura e slides claros; proposta escura com o
  quadro da decisão; assinatura, LinkedIn e cartão. Textos provisórios. As
  alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f12-marca.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F13 · Componentes e estados

- Superfície: produto e operador móvel
- Hoje: antes, inexistentes (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: Selection, Filter List, Skeleton, Drawer, Mobile
  Navigation Bar; achados do REA sobre frescor (`references/atlas-palantir.md`)
- O que a DR-09 diz: PG-GC-09-03, DC-GC-09-008
- Opções: ADICIONAR: seções recolhíveis, facetas no chip, frescor visível e
  recarga honesta, dado pessoal mascarado, formulário de action no diálogo,
  período, comentários, anexos, gaveta, barra inferior no celular, "sem
  permissão". As alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f13-estados.html`; origem em `docs/cobertura-palantir.md`);
  nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F14 · Interfaces de aplicação

- Superfície: produto
- Hoje: antes, inexistentes (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: shell, App Pairing e Commands, Inbox, Object Explorer,
  Target Workbench, Gaia, AIP Analyst (`references/atlas-palantir.md`)
- O que a DR-09 diz: MAP-GC-09-C, PG-GC-09-05
- Opções: ADICIONAR: shell com trilho, "Enviar para" e vistas pareadas, inbox,
  busca com Ctrl K, quadro por estado (mudar de coluna só pela action), mapa
  como vista leve, ferramentas do canvas, assistente com resposta em andamento,
  ícone de objeto neutro. As alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f14-interfaces.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F15 · Telas de sistema

- Superfície: produto
- Hoje: antes, inexistentes (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: fora do alicerce da Palantir
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: DC-GC-09-004
- Opções: ADICIONAR: entrada em painel dividido, pessoas com inspetor, quatro
  papéis com teto de risco para aprovar, convite com impacto, configurações com
  barra de alterações. As alternativas votadas estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f15-sistema.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)

### 06-11-2026 · F16 · Movimento de interação

- Superfície: todas
- Hoje: antes, Motion System v3 (80 a 1400 ms, hero 3D)
  (`references/baseline-orison.md`, "Antes: DS v3.0")
- Referência Palantir: 120 a 340 ms no estudo de frontend; 100 ms no Blueprint
  (`references/atlas-palantir.md`)
- O que a DR-09 diz: DC-GC-09-011, DC-GC-09-017
- Opções: SUBSTITUIR: movimento só para estado, continuidade e progresso; menu,
  dica e popover sem movimento; diálogo, gaveta, aviso, seleção pareada que leva
  até o objeto, dados do antigo ao novo, recarga, rede contínua, reprodução do
  histórico, etapa nova; reduced motion instantâneo. As alternativas votadas
  estão na página da rodada
- Gate aplicado: rodada de aprovação no repositório do DS
  (`exploracao/fusao/f16-movimento.html`); nenhum gate da Elpis ainda
- Estado: decisão ratificada
- Dono da decisão: Nobel
- Notas: 06-11-2026 · implantado no DS v4 (registro em
  `designSystem/docs/fusao-palantir.md`)
