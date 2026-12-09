# Design e interfaces 3D · referência rápida

> **Fonte**: coleção `tag: 3d` em `~/Orison/Tatico/marketplace-design/`
> (commits `446ecdb` e `cbe4026`), `concepts/` e `patterns/` de
> `kb/engenharia/design-3d/`, validados em 09-12-2026.
>
> **Validado em**: 09-12-2026

## Regra central

3D entra apenas quando a dimensão espacial resolve uma incerteza que 2D não
resolve com a mesma velocidade. O foco principal são **telas operacionais**;
uso comercial (demo, mock, site, deck) segue a ponte em
`kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md` com rótulo `MOCK` ou
`CAPABILITY` explícito.

## Stack e estrutura (7 arquivos, zero dependência)

- **Motor:** WebGL2 puro (GLSL ES 3.00), geometria procedural, sem CDN/bundler,
  **fallback Canvas 2D automático** (`!webgl2` ou `webglcontextlost`).
- **Arquivos:** `produto.md`, `exemplo.json`, `dados.js`, `motor3d.js`,
  `interacoes.js`, `passos.js` (Nível 1) e `index.html`.
- **Tokens vivos:** zero `#hex` no motor; lê `getComputedStyle` +
  `MutationObserver` cobrindo `orison`/`cursor`, `dark`/`light`, acentos
  (`orange`/`blue`/`green`), desktop (`1440×900`), celular (`390×844`) e níveis
  `[1, 2, 3]`.

## Quatro arquétipos validados (`tag: 3d`)

| Arquétipo | Referência | Draw calls | Geometria |
| --- | --- | :---: | --- |
| Maquete modular + Raio-X | `gemeo-digital-operacional` | `15–16` | `7.606` / `1.738 tris` |
| Planta fabril + fluxos | `gestao-de-linhas-3d` | `11` | `4.196 tris` |
| Scanner SDF + Plexus | `diagnostico-estrutural-3d` | `9` | `2.718` / `742 vért.` |
| Diorama de ilhas em rede | `microrrede-de-energia-3d` | `10` | `4.824 tris` |

## Modelagem sem "blocos de montar" nem "bonecos"

- **3 escalas:** *Macro* (chanfros, recuos, telhados/cúpulas, Loomis), *Meso*
  (plataformas, pórticos U/H, pipe-racks, cabos catenários, carros fastback),
  *Micro* (shader `aMat 0..6`: concreto, aço, aço escovado, vidro, solar,
  aletas, LED + *Baked AO*).
- **Paleta arquitetônica:** aço escuro/porcelana acetinada; cor semântica só em
  Fresnel, bordas, LEDs e halo de piso (nunca tinta chapada de brinquedo).
- **Orgânicos:** SDF (`smin`) + Newton + Spatial Hash Plexus O(N) + espaço
  negativo em cavidades + blending aditivo no escuro (`SRC_ALPHA, ONE`).

## Movimentação e interatividade

- **Câmera:** órbita amortecida (`1 - exp(-12*dt)`), fly-to ease-out cúbico no
  menor arco `yaw`, limites de `pitch`/`dist` e compensação portrait (`aspect<1`).
- **Animação semântica:** fluxos bidirecionais no shader, rotor GPU via
  `uModel`, varredura tomográfica; **colapso total em `prefers-reduced-motion`**.
- **Interação:** Picking GPU Color-ID com `SCISSOR_TEST` 1×1 em FBO `256²`;
  pins em HTML `translate3d` (nunca texto WebGL, sem linhas SVG cruzando painéis);
  sincronia bidirecional 2D↔3D + atalhos e JSON no Nível 3.

## Orçamento e otimização obrigatória

- **Metas:** `≤ 18` draw calls, `≤ 10.000` tris (ou `≤ 4.000` vértices Plexus),
  pasta `≤ 260 KB`, `0` erros console, `0` overflow horizontal.
- **Pacote WebGL2:** VBO intercalado 32B + `Uint16Array`, fluxos batched em 1
  draw call (`aFlowIdx`), arestas estáticas em 1 VAO, shadow map `1024²` em
  cache com PCF 4-tap Poisson, `powerPreference: 'default'`, `stencil: false`,
  loop zero-GC, DPR adaptativo (`≤ 1.75`) e throttling `30 fps` em repouso.

## Agente e tasks (`engenharia/design-3d`)

`operador-design-3d` (`/agente:operador-design-3d`): `projetar-cena-3d`,
`construir-interface-3d`, `otimizar-motor-3d` e `auditar-interface-3d`.
Revisão independente de DS, claims e operador segue no `revisor-design`.
