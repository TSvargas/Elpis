# Modelagem e materiais procedurais 3D

> **Propósito**: receita de primitivas geométricas, materiais procedurais no
> fragment shader (`aMat`) e geração orgânica SDF + Plexus para construir cenas
> 3D sofisticadas sem dependências externas.
>
> **Confiança**: 0.95
>
> **Fonte**: `motor3d.js` das 4 interfaces da tag `3d` em
> `~/Orison/Tatico/marketplace-design/` (commit `cbe4026`), validados em
> 09-12-2026 via Chrome Headless WebGL2.
>
> **Validado em**: 09-12-2026

---

## Quando usar

Ao criar ou remodelar qualquer cena 3D procedural no marketplace ou em projeto
da Orison, para evitar aparência de blocos simples ou bonecos cilíndricos.

## 1. Layout de vértice intercalado e Baked AO

Usar **1 único VBO intercalado de 32 bytes/vértice** (`8 floats`: `px, py, pz,
nx, ny, nz, shade, matId`) com índices `Uint16Array` (sempre que `vértices <
65535`). Em toda face lateral vertical, aplicar **Baked Vertex AO** nos vértices
inferiores (`sh * 0.88`) e destaque suave nos superiores (`sh * 1.04`) — dá peso
e profundidade de maquete a custo zero em runtime.

## 2. Catálogo de primitivas arquitetônicas e industriais

| Primitiva | Uso típico | Detalhe que elimina "bloco" |
| --- | --- | --- |
| `addBevelPad` / `addIslandPad` | Pátios, diques e ilhas | 2 degraus chanfrados (octogonal) + mureta fina ou borda `mat=6` |
| `addChamferBox` | Torres corporativas, bases | 8 faces com cantos chanfrados + `matTop` separado das paredes |
| `addIndustrialHall` | Galpões, compressores | Telhado duas águas com beiral, pórticos externos, lanternim e exaustores |
| `addSawtoothHall` | Linhas de preparo/produção | Telhado *shed* (3 dentes) com face vertical envidraçada (`mat=3`) |
| `addTowerPlatform` | Destilação / reatores | Plataforma circular + 8 postes + corrimão + escada lateral |
| `addLatticeTower` / `addPylon` | Flare / subestação AT | Treliça X em 5–8 vãos, cruzetas triangulares, isoladores e `addCatenary` |
| `addHorizCyl` | Trocadores, conservadores | Cilindros horizontais sobre berços + buchas cerâmicas |
| `addSolarPanel` | Usina fotovoltaica | Face inclinada `mat=4`, costas `mat=1` e cavalete metálico em A |
| `addEVCar` | Eletropostos / frotas | Perfil *fastback* 2D extrudado (capô, para-brisa `mat=3`, teto, lanterna `mat=6`, 4 rodas) |

## 3. Tabela canônica de materiais procedurais (`aMat`)

O fragment shader lê `int m = int(vMat + 0.5)` e calcula micro-superfícies em
espaço de mundo (`vWorldPos`, `vNorm`), sem texturas externas nem polígonos extras:

| `matId` | Material | Técnica GLSL |
| :---: | --- | --- |
| `0` | Concreto / base técnica | Especular baixo (`pow=16`, `str=0.06–0.08`) |
| `1` | Aço estrutural / pintura | Acetinado padrão (`pow=36–40`, `str=0.16–0.20`) |
| `2` | Aço escovado / tanque metálico | Costuras horizontais `abs(fract(y*1.15)-0.5)`, `pow=68–76`, Fresnel extra |
| `3` | Cortina de vidro arquitetônica | Mullions por `fract(hor)` × `fract(y)` + janelas acesas por `hash21` (só faces laterais) |
| `4` | Painel fotovoltaico | Grade fina de células em `(x, z)` + brilho especular `pow=84–88` |
| `5` | Veneziana / aleta / radiador | Ripas horizontais `smoothstep` em `fract(y*5.2..6.0)` nas faces laterais |
| `6` | Emissivo / LED / sinalização | Soma controlada em `uGlowCol` / `uFresCol` (ajustada por `uIsDark`) |

## 4. Receita orgânica: SDF + Spatial Hash Plexus (Scanners 3D)

1. **Definir o campo implícito (`sdfBody`):** combinar cápsulas (`sdCapsule`) e
   elipsoides (`sdEllipsoid`) com `smin(a, b, k)` para fundir pescoço, trapézios,
   peitoral, tronco, deltoides e braços numa superfície única sem costuras.
2. **Amostrar e projetar:** gerar candidatos estratificados e projetar na
   isosuperfície `sdf = 0` em 5–6 passos de Newton (`projectToSdf`), aplicando
   filtro de distância mínima (*blue-noise* aproximado).
3. **Subestruturas ósseas + espaço negativo:** amostrar neurocrânio (Fibonacci
   com têmporas achatadas), omitir pontos nas cavidades orbitais e nasal, e traçar
   arcos ósseos densos (zigomas, mandíbula em U, 24 vértebras com processos,
   clavículas em S, esterno, 10 pares de costelas, pelve e pulmões volumétricos).
4. **Conectar por `buildPlexus(wb, nodes, maxDist, maxK)`:** usar *spatial hash
   grid* (`cellSize = maxDist`) para ligar cada nó aos `k` vizinhos mais próximos
   em O(N) (`< 5 ms` no boot), atribuindo peso luminoso `aW` por região.
5. **Blending por tema:** `gl.blendFunc(SRC_ALPHA, ONE)` no escuro (efeito
   radiográfico) e `ONE_MINUS_SRC_ALPHA` no claro (gravura técnica nítida).

## 5. Armadilhas já corrigidas (não repetir)

| Armadilha | Correção obrigatória |
| --- | --- |
| Teto inteiro de prédio brilhando azul | Usar `matTop = 0` na coroa; `mat = 6` só na face lateral do filete |
| Painel `mat=6` de linha crítica ficando azul | Em `mat=6`, usar `uFresCol` ou `uGlowCol` do ativo, nunca `uAccent` fixo |
| Contorno corporal com braços colados como tubos | Fundir deltoide + braço + tronco via `smin` no SDF |
| Crânio parecendo bola oval com "óculos" | Achatar têmporas, abrir vazio real nas órbitas e esculpir mandíbula em U |
| Cubos vermelhos representando fábrica | Montar pórticos U/H, ponte rolante, marquise e tint sutil (`≤ 24%`) + Fresnel |

## Relacionados

- [Modelagem procedural 3D](../concepts/modelagem-procedural-3d.md) — fundamentos.
- [Movimentação e interatividade 3D](movimentacao-e-interatividade-3d.md) — câmera e fluxo.
- [Otimização e auditoria WebGL2](otimizacao-e-auditoria-webgl2.md) — orçamento e testes.
