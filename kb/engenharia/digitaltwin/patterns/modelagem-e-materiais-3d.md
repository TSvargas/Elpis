# Modelagem e materiais procedurais 3D

> **Propósito**: construir silhuetas e materiais procedurais com detalhe
> adequado à escala.
>
> **Confiança**: 0.95
>
> **Fonte**: primitivas e shaders da coleção `3d` em
> `~/Orison/Tatico/marketplace-design/`, revisões `446ecdb`, `cbe4026` e
> `a873351`.
>
> **Validado em**: 13-12-2026

---

## Quando usar

Ao criar ou remodelar qualquer cena 3D procedural no marketplace ou em projeto
da Orison, para evitar aparência de blocos simples ou bonecos cilíndricos.

## 1. Separar autoria e envio para a GPU

Na maquete, oito valores (`px, py, pz, nx, ny, nz, shade, matId`) descrevem o
vértice na autoria. O formato de envio pode ser compactado. Preserve as normais
distintas nas quinas e o material de cada face. Um gradiente suave de sombra
pré-calculada na base (por exemplo, 0,88 na base e 1,04 no topo) pode sugerir
contato. Confira se ele ainda faz sentido em perfis inclinados.

## 2. Catálogo de primitivas arquitetônicas e industriais

| Primitiva                      | Uso típico                 | Detalhe que elimina "bloco"                                                                |
| ------------------------------ | -------------------------- | ------------------------------------------------------------------------------------------ |
| `addBevelPad` / `addIslandPad` | Pátios, diques e ilhas     | 2 degraus chanfrados (octogonal) + mureta fina ou borda `mat=6`                            |
| `addChamferBox`                | Torres corporativas, bases | 8 faces com cantos chanfrados + `matTop` separado das paredes                              |
| `addIndustrialHall`            | Galpões, compressores      | Telhado duas águas com beiral, pórticos externos, lanternim e exaustores                   |
| `addSawtoothHall`              | Linhas de preparo/produção | Telhado _shed_ (3 dentes) com face vertical envidraçada (`mat=3`)                          |
| `addTowerPlatform`             | Destilação / reatores      | Plataforma circular + 8 postes + corrimão + escada lateral                                 |
| `addLatticeTower` / `addPylon` | Flare / subestação AT      | Treliça X em 5–8 vãos, cruzetas triangulares, isoladores e `addCatenary`                   |
| `addHorizCyl`                  | Trocadores, conservadores  | Cilindros horizontais sobre berços + buchas cerâmicas                                      |
| `addSolarPanel`                | Usina fotovoltaica         | Face inclinada `mat=4`, costas `mat=1` e cavalete metálico em A                            |
| `addEVCar`                     | Eletropostos / frotas      | Perfil _fastback_ 2D extrudado (capô, para-brisa `mat=3`, teto, lanterna `mat=6`, 4 rodas) |

## 3. Exemplo de paleta procedural local

Confirme o contrato de cada shader. Na maquete, `int(vMat + 0.5)` escolhe o
material. O ID 4 de um painel fotovoltaico pode representar água em outra cena.
Para superfícies fixas use posição e normal no mundo quando o padrão precisar de
continuidade entre objetos. Em peças móveis use coordenadas locais para a
textura acompanhar o giro. Filtre padrões finos com `fwidth`.

| `matId` | Material                       | Técnica GLSL                                                                             |
| :-----: | ------------------------------ | ---------------------------------------------------------------------------------------- |
|   `0`   | Concreto / base técnica        | Especular baixo (`pow=16`, `str=0.06–0.08`)                                              |
|   `1`   | Aço estrutural / pintura       | Acetinado padrão (`pow=36–40`, `str=0.16–0.20`)                                          |
|   `2`   | Aço escovado / tanque metálico | Costuras horizontais `abs(fract(y*1.15)-0.5)`, `pow=68–76`, Fresnel extra                |
|   `3`   | Cortina de vidro arquitetônica | Mullions por `fract(hor)` × `fract(y)` + janelas acesas por `hash21` (só faces laterais) |
|   `4`   | Painel fotovoltaico            | Grade fina de células em `(x, z)` + brilho especular `pow=84–88`                         |
|   `5`   | Veneziana / aleta / radiador   | Ripas horizontais `smoothstep` em `fract(y*5.2..6.0)` nas faces laterais                 |
|   `6`   | Emissivo / LED / sinalização   | Soma controlada em `uGlowCol` / `uFresCol` (ajustada por `uIsDark`)                      |

## 4. Superfícies implícitas e rede de pontos

1. **Definir o campo implícito (`sdfBody`):** combinar cápsulas (`sdCapsule`) e
   elipsoides (`sdEllipsoid`) com `smin(a, b, k)` para fundir pescoço,
   trapézios, peitoral, tronco, deltoides e braços numa superfície única sem
   costuras.
2. **Amostrar e projetar:** gerar candidatos estratificados e projetar na
   isosuperfície `sdf = 0` em 5–6 passos de Newton (`projectToSdf`), aplicando
   filtro de distância mínima (_blue-noise_ aproximado).
3. **Construir a estrutura.** Modele os ossos e cavidades conforme
   [forma e articulação](../concepts/modelagem-procedural-3d.md). Combine
   superfícies, malha e pontos por camada. Use semente reproduzível por parte
   para que uma alteração local preserve as amostras do restante do corpo.
4. **Conectar vizinhos.** Com célula igual ao raio máximo, procure candidatos na
   célula e nas vizinhas, filtre por distância e retenha até `k` ligações. Evite
   duplicatas, ligações entre camadas e pontes sobre cavidades. Meça
   concentração por célula e custo de construção. Muitas amostras no mesmo
   espaço ainda podem produzir comparação quadrática.
5. **Conferir em movimento.** Verifique posição e normal finitas, índice dentro
   do lote, costuras, faces invertidas e cavidades em vista oblíqua. Confira
   transparência e profundidade com a camada externa ligada e desligada.

## 5. Falhas frequentes

| Armadilha                                       | Correção obrigatória                                                          |
| ----------------------------------------------- | ----------------------------------------------------------------------------- |
| Teto inteiro de prédio brilhando azul           | Usar `matTop = 0` na coroa; `mat = 6` só na face lateral do filete            |
| Painel `mat=6` de linha crítica ficando azul    | Em `mat=6`, usar `uFresCol` ou `uGlowCol` do ativo, nunca `uAccent` fixo      |
| Contorno corporal com braços colados como tubos | Fundir deltoide + braço + tronco via `smin` no SDF                            |
| Crânio parecendo bola oval com "óculos"         | Achatar têmporas, abrir vazio real nas órbitas e esculpir mandíbula em U      |
| Cubos vermelhos representando fábrica           | Montar pórticos U/H, ponte rolante, marquise e tint sutil (`≤ 24%`) + Fresnel |

## Relacionados

- [Modelagem procedural 3D](../concepts/modelagem-procedural-3d.md) —
  fundamentos.
- [Movimentação e interatividade 3D](movimentacao-e-interatividade-3d.md) —
  câmera e fluxo.
- [Otimização e auditoria WebGL2](otimizacao-e-auditoria-webgl2.md) — orçamento
  e testes.
