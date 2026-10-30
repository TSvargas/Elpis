# Fontes de design

> **Propósito**: o manifesto de todas as fontes de design, apresentação e
> narrativa reunidas para a DR-09: onde estão, de que revisão, que natureza e
> precedência têm, que direitos carregam e como abrir. O bruto fica onde está; a
> Elpis guarda o mapa e as sínteses.
>
> **Confiança**: 0.9 — caminhos, datas e hashes conferidos em 30-10-2026.
>
> **Fonte**: os próprios arquivos listados abaixo; adjudicação final da
> `~/Palantir/conversao/dr-09.md` ("preservar os 114 EV e o Design System Atlas
> como insumos para a transferência posterior à Elpis"); direção do Nobel em
> 30-10-2026 (reunir as fontes e centralizar).
>
> **Validado em**: 30-10-2026

---

## Precedência

Do que governa ao que só informa:

1. **Gate fechado:** `~/Palantir/conversao/dr-09.md`. Governa conteúdo, estados
   e limites.
2. **Correções do KIT-09:** valem onde o Gate as incorporou (CT-K09-01 a 10).
3. **DR-09 bruta:** observação pública com classe e confiança por registro
   (EVIDÊNCIA VISUAL, NARRATIVA CORPORATIVA, INFERÊNCIA, DEPOIMENTO EXTERNO,
   HIPÓTESE, UNKNOWN). Insumo, não decisão.
4. **Pesquisas de frontend:** pacote público e imagem oficial valem como
   evidência do artefato; teste sintético prova só o cenário testado;
   reconstrução autoral (o HTML de 13-10) é referência de composição, não
   comportamento extraído.
5. **Estudos do Tatico:** C confirmado, O observado, P proposta daquele estudo.
6. **Baseline Orison:** no DS, o código (`tokens.css`) vence o documento.

Pesquisa e fonte externa informam; não autorizam escrita nem mudam regra
sozinhas. Fontes que se contradizem ficam anotadas e vão ao Nobel.

---

## Corpus do Gate

- `~/Palantir/conversao/dr-09.md` — Gate de Conversão de Marca, Semântica e
  Prova; FECHADA em 29-10-2026, captura de 29-10-2026; 46 IDs e 7 handoffs.
  sha256 `4b5880a101daba5a…`. Fonte local da transposição:
  `~/Palantir/fontes/bloco-ii/dr-09.md` (`cf84fcf81579f54b…`). Notion
  `40878d0d08598119a503eb85ff75fd9e`, verificação nativa não feita.

## Insumos preservados pela adjudicação final

- `~/Palantir/fontes/drs/dr-09.md` — DR-09 bruta, "Branding, Design e
  Categoria", pesquisa de 28-10-2026 (250 KB, página do Notion com tabelas
  HTML): 9 MC, 114 EV, 14 VA, 13 CT, 12 GP, Crosswalk, Design System Atlas,
  correspondência com o DS Orison, Linguagem, handoffs e final adversarial.
  `aa40b77576447470…`. Síntese em `atlas-palantir.md`, `correspondencia.md` e
  `evidencias.md`.
- `~/Palantir/fontes/kits/dr-09.md` — KIT-09 auditado: MAP-K09-A, disposição dos
  MC-09, CT-K09-01 a 10, auditoria do DS Orison, hipóteses A, B e C.
  `c75695cdce69c7cf…`.

## Pesquisas de frontend da Palantir (fora do Gate)

- `~/Palantir/pesquisas/frontend-palantir-2026-10-13.md` — estudo do Opus de
  13-10-2026 sobre o frontend do Gotham e do Foundry (fontes públicas e REA de
  25 pacotes npm). `fc1c43d6e69a4a7c…`.
- `~/Palantir/pesquisas/frontend-palantir-2026-10-13.html` — reconstrução
  autoral de 35 páginas com dados fictícios (2,2 MB; publicada como artifact
  privado). `fee4cc698a26e652…`. Movimentos, navegação e telas interpoladas são
  escolhas da reconstrução.
- `~/Palantir/pesquisas/frontend-anexos/` — `host-ledger.md` (47 achados do
  protocolo host↔widget e do PACK), `ui-ledger.md` (38 achados de Blueprint e
  OSDK React), `ui-inventario.md` (componentes, hooks, 87 cores, 706 + 719
  ícones), grafo dos pacotes de widgets.
- `~/Palantir/pesquisas/frontend-rea-2026-10-26/` — consolidação REA de
  26-10-2026 (303 MB no disco; não copiar): README (`b1a29ebde8f8d41f…`),
  `design/relatorio.md` (`863b5dd5c614f4b7…`), `design/tokens-verificados.json`
  (87 cores e dimensões com linha de origem, `619f3e9ad21b1aa7…`), duas imagens
  oficiais da documentação (`object-table.png`, `aip-analyst-config.png`),
  tarballs do Blueprint core 6.21.0 e colors 5.1.16 com SRI conferido, `react/`,
  `widgets/` e `fontes-publicas.md` (`2f800e6beb65fcf0…`). Índice de 143
  registros REA e validação em `qa/`.

## Estudos no Tatico (não versionados)

- `~/Orison/Tatico/design-palantir.md` — "Palantir Design Reference" v1.1
  (pesquisa de 10-10-2026, revisão de 11-10-2026), no molde do `orisonDesign.md`
  v3.0, com C/O/P por bloco e as famílias site, produto e campanha.
  `e8ca76116b26a664…`.
- `~/Orison/Tatico/palantir-overview/` — página local interativa do estudo
  (HTML, CSS, JS sem build). `tokens.js` (`a88c1533ae18c7de…`) é a fonte única
  dos tokens da página e exporta CSS e JSON DTCG (87 cores BP6, 170 BP7);
  réplicas autorais de componentes Blueprint; demonstração com seis ocorrências
  fictícias; quatro imagens oficiais em `assets/` com origem e sha256 em
  `assets/sources.json`. Abrir: `index.html` no navegador, ou
  `rtk proxy npm --prefix ~/Orison/Tatico/palantir-overview run dev` e
  http://127.0.0.1:4173/; testes com `run check`.

## Baseline Orison

- `~/Orison/Tatico/designSystem/` — repositório `@orison/design-system` 3.0.0,
  remoto `github.com/orisoncorp/designSystem`, último commit `330e75e`
  (10-08-2026): `orisonDesign.md` v3.0 (`2971e0cd34b22952…`), `orisonMotion.md`
  v3.0 (`c068fa8c3ded35e5…`), `src/tokens/tokens.css` (`a7723a444ab3ce08…`),
  `src/tokens/motion-tokens.css`, brand book em 38 seções. `DESIGN.md`
  3.0-grafite.1 (`0e3af6d278237a85…`) não está rastreado.
- `~/Orison/Tatico/logos/` — 15 PNG de símbolo, lockups e wallpapers.
- `~/dotfiles/docs/visualization.md` (`3f88c369189125bc…`) e
  `~/dotfiles/kitty/.config/kitty/palette-viva.conf` — tradução para o terminal
  e paleta grafite implementada.
- `~/Umbrella/OrisonOS/_system/canvas/CANVAS_DESIGN_SYSTEM_AUDIT.md` — tema
  Obsidian Orison; só leitura.

Síntese em `baseline-orison.md`.

## O que não é fonte

- As páginas do Notion "Design System Orison", "Motion Design System" e "Brand
  Prompts", e as páginas da DR-09 e do KIT no Notion: o Notion não é fonte da
  verdade; a Elpis usa as capturas locais.
- O artifact privado do HTML de 13-10: cópia de apresentação do arquivo local.

---

## Direitos

- Blueprint, Plottable e ícones Blueprint: Apache-2.0. Ler valores e estudar é
  livre; reusar código exige a licença.
- Símbolo, wordmark, fontes Alliance, imagens, vídeos e textos da Palantir:
  propriedade da Palantir; aqui são só referência de estudo. As imagens ficam
  onde estão e não entram na Elpis nem em peça da Orison.
- Hash prova a identidade do arquivo, não concede direito de uso. A DC-GC-09-016
  só reabre componente isolado com requisito, teste e direitos.

---

## Lacunas da coleta

- Nenhum vídeo foi assistido e nenhuma screenshot foi preservada pela DR-09
  bruta; o Visual Evidence Atlas tem proveniência textual (CT-K09-05, GP-09-005,
  GP-09-006).
- Wordmark, guia e rationale de marca da Palantir: ausentes (GP-09-008).
- Brasil, PME e usabilidade móvel: sem fonte (GP-09-004, GP-09-012).
- Nova captura, inspeção de vídeo ou reextração esperam o gatilho da
  DC-GC-09-017: início efetivo do design visual do Gate B.
