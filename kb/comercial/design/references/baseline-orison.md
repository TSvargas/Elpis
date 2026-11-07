# Baseline Orison

> **Propósito**: descrever o sistema visual que a Orison tem hoje, para o Nobel
> e o `revisor-design` compararem com as referências da Palantir. Descreve; não
> decide nem recomenda.
>
> **Confiança**: 0.85 para os valores (lidos dos arquivos citados em
> 06-11-2026); as marcas da DR-09 são leitura da conversão.
>
> **Fonte**: `~/Orison/Tatico/designSystem/` (`@orison/design-system` 4.7.0,
> commit `2ec11c4` de 06-11-2026, no `main` do DS): `DESIGN.md` v4.7.0,
> `src/tokens/tokens.css`, `src/tokens/motion-tokens.css`, o registro das
> rodadas em `docs/fusao-palantir.md` e a auditoria de cobertura em
> `docs/cobertura-palantir.md`; `~/Orison/Tatico/logos/` (README da v2); a v3.0
> na tag `ds-v3.0` do mesmo repositório. Decisões do Nobel de 06-11-2026,
> registradas em `artefatos/decisoes-design.md`.
>
> **Validado em**: 06-11-2026

---

## Como ler

São três coisas diferentes, que não se fundem numa configuração única:

1. **DS v4.7**, o sistema vigente desde 06-11-2026. No repositório,
   `src/tokens/tokens.css` é a implementação e o `DESIGN.md` o acompanha: se
   divergirem, o código vence e o documento é corrigido.
2. **DS v3.0**, o sistema anterior, preservado na tag `ds-v3.0`; resumido abaixo
   para comparação.
3. **Aplicações e consumidores**: logos, terminal, OrisonOS e skills que leem um
   DESIGN.md.

O DS v4 nasceu da revisão de marca que a DR-09 deixa ao Founder (DC-GC-09-001):
dezesseis rodadas de aprovação no repositório do DS (F01 a F16), com a Palantir
como referência pesada, sem cópia literal (DC-GC-09-016). O registro de cada
rodada, com as opções e a escolha, está em `docs/fusao-palantir.md` do DS.

---

## DS v4.7

### Identidade

- North Star: "A Bancada de Decisão". Marca neutra que recua; quem fala é a
  operação.
- Logo v2: símbolo D2 "Lâmina" (anéis cortados no eixo, linha central passando
  pelo corte; decidir vem de _de-caedere_, cortar fora) e wordmark em Hanken
  Grotesk 600, caixa alta, tracking 0,1 em, em contorno. Uma cor só; a variante
  crimson do logo foi retirada pelo Nobel e pode voltar.
- Dois temas dos mesmos tokens: escuro para marca e comunicação, claro para
  produto.

### Cor

- Neutra fria (rampa do Blueprint): canvas `#f6f7f9`, superfície `#ffffff`,
  borda `#d3d8de`, borda de controle `#738091`, texto `#1c2127` e `#5f6b7c`; no
  escuro, canvas `#1c2127` e superfície `#252a31`.
- Azul só para ação, link, foco, aba ativa e seleção: `#2d72d2` (hover
  `#215db0`, pressionado `#184a90`).
- Verde, laranja e vermelho só para resultado (`#238551`, `#c87619`, `#cd4246`),
  nunca para estado em andamento nem série de dados.
- Crimson `#8b1a1a` só identidade: nas peças de marca, um filete de 3 px por
  peça. Nunca ação, erro, risco, dado, texto ou fundo.
- Dourado de ambiente (`#fbd065` com texto `#5c4405`) avisa que a tela é
  sintética ou demonstração.
- Dados: quatro séries próprias, em ordem fixa (índigo `#7961db`, turquesa
  `#00a396`, rosa `#db2c6f`, ouro `#eda100`), validadas para daltonismo em todos
  os pares nos dois temas. Até quatro séries por gráfico.

### Tipografia

- Montserrat 400, 500 e 600 para texto, interface e todos os números
  (tabulares); Hanken Grotesk 500 só em títulos de marca. Cormorant e peso 300
  saíram.
- Escala: título 24, seção 18, corpo e UI 16, UI densa 14 (só tabela no
  desktop), meta 14, rótulo 13, KPI 28, display 56, 40 e 32. Piso de 12 px; a
  escala não encolhe no celular.

### Layout, forma e profundidade

- Base 4 px; controle 36 px no desktop e 44 px no toque; linha de tabela 36 px;
  barra superior 48 px; navegação 200 px; inspetor 360 px; assistente 320 px.
  Breakpoints 1280, 900 e 600 px.
- Raio: superfície 0, controle 4 px, tag 3 px, marca circular 9999 px.
- Sombra só no que flutua: nível 1 (menu, popover) e nível 3 (diálogo, gaveta,
  aviso). Painel da página não tem sombra.

### Semântica operacional

- Estado: oito estados (Proposta, Aguardando aprovação, Aprovada, Writeback
  enviado, Reconciliando, Reconciliada, Divergente, Falhou), tag com ícone e
  texto; em andamento é neutro, só o resultado tem cor. No inspetor, cadeia
  vertical com hora, ator e, na falha, motivo, owner e remediação.
- Risco: acromático, por forma (baixo em texto, médio com contorno, alto e
  irreversível preenchidos em tinta); sem contrato, "Não classificado".
- Evidência: faixa dourada para tela sintética; selo tracejado por número
  (capability, ilustrativo, em operação, adotado, outcome medido); KPI de
  outcome sempre com baseline, janela, critério e selo.
- Permissão: quatro papéis fixos, com o teto de risco que cada um aprova;
  irreversível sempre exige confirmação digitada.

### Componentes e padrões

- Componentes: botões (primário, secundário, mínimo, perigo), campos, seleção,
  tags, alertas, aviso efêmero com desfazer antes do writeback, abas, chips,
  tabela, dica, tag removível, segmentado, menu de ações, confirmação com bloco
  de impacto, progresso neutro, seleção em massa, gaveta, filtro facetado,
  período, formulário de action, comentários, anexos, seletor de pessoa.
- Padrões: bancada (navegação, fila e inspetor com seções recolhíveis), página
  do objeto (comparação atual × proposto, trace, linhagem, rede em lista e grafo
  simples ou aprofundado, histórico com janela e reprodução, assistente fixo com
  resposta em andamento), interfaces de aplicação (shell com trilho, tabela,
  quadro e mapa do mesmo conjunto, vistas pareadas, inbox, busca com Ctrl K,
  ícone de objeto), telas de sistema (entrada, pessoas, permissões, convite,
  configurações), frescor e carregamento dos dados, dado pessoal mascarado com
  revelação registrada, barra inferior no celular.
- Movimento de interação: só onde comunica estado, continuidade ou progresso
  (diálogo, gaveta, aviso, seleção pareada, dados que mudam, recarga, rede,
  etapa nova); menu, dica e popover não se movem; movimento reduzido torna tudo
  instantâneo, inclusive no JavaScript.

### Marca e peças

Hero do site com o símbolo em escala, banner editorial, apresentação com capa
escura e slides claros, capa de proposta escura com o quadro da decisão,
assinatura de e-mail, LinkedIn e cartão de visita. Toda peça abre pela decisão
do cliente, diz o estágio da evidência onde o número aparece e o que ele não
comprova. Os textos das peças são provisórios.

### Acessibilidade e verificação

Texto ≥ 4,5:1 e borda de controle e foco ≥ 3:1 nos dois temas, foco global de 2
px, alvo de 44 px no toque, estado e risco sempre com texto e ícone, falha que
não some sozinha. `npm run verify` confere dez invariantes, entre elas o piso de
12 px, cor só por token, crimson só nas seções de marca e contraste medido dos
tokens.

---

## Antes: DS v3.0

Para comparação; detalhes na tag `ds-v3.0`.

- Escuridão intencional: fundos quase pretos e off-white quente; crimson como
  CTA, foco e negativo (`negative-hi`).
- Cormorant Garamond Light 300 nos títulos; Montserrat 300 e 400.
- Raio só 0 e full; calha de 2 px entre blocos.
- Motion System com durações de 80 a 1400 ms, hero 3D e command center.
- Voz e narrativa no próprio DS ("Calculada, Precisa, Sóbria, Inevitável").

O v4 retirou do DS a voz e a narrativa, o Motion System da v3 e o command
center; o crimson saiu da semântica.

---

## Outros consumidores

- **Terminal e diagramas:** `~/dotfiles/docs/visualization.md` ainda descreve o
  `orisonDesign.md` v3.0 e o fundo `#0a0a0a`, e o Kitty usa a paleta grafite
  (20-10-2026). Divergência registrada, não resolvida aqui.
- **OrisonOS:** o tema Obsidian Orison usa crimson `#8b1a1a` como negative/high
  (auditoria de 08-08-2026). Só leitura.
- **Logos:** v2 em `~/Orison/Tatico/logos/v2-neutro/` (PNG, favicons e SVG
  mestres), gerados por `exploracao/logo/gerador/` do DS; a v1 continua na raiz
  da pasta.
- **Skills:** `criativo-estatico-orison` produz anúncios a partir de um
  DESIGN.md; o do DS agora é o v4.7. `impeccable` é ferramenta de design, não
  fonte.

---

## Marcas da DR-09 sobre a baseline

Leitura da conversão, para orientar a revisão, sem decidir:

- **Crimson = negative-hi** (F-GC-09-02): não vale mais no DS v4, em que o
  crimson é só identidade e a falha usa o vermelho de resultado. Continua no
  tema do OrisonOS. Tema da DC-GC-09-002 e da DC-GC-09-004.
- **Estado e risco** (DC-GC-09-003 e 004): o DS v4 tem semântica própria de
  estado, de risk tier e de estágio de evidência, separada da marca.
- **Tamanhos pequenos** (F-GC-09-07): piso de 12 px; o teste com operador no
  celular (PG-GC-09-03) continua pendente.
- **Motion** (DC-GC-09-011): o v4 limita o movimento a feedback e testa reduced
  motion; desempenho e distração com operador real não foram testados. O hero
  cinematográfico saiu.
- **Command Center** (MAP-GC-09-C): a bancada, a página do objeto e a cadeia de
  estado materializam o loop como design; nada disso é produto implementado.
- **Gate B:** a decisão do Nobel muda o DS no repositório; o canon no OrisonOS e
  a Prova Real seguem pendentes.
