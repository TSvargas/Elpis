# Design e interfaces 3D

> **Propósito**: engenharia de telas e cenas 3D WebGL2 zero-dependência para a
> Orison — modelagem procedural em 3 escalas, materiais no shader, SDF + Plexus,
> movimentação semântica, interatividade espacial 2D↔3D, otimização GPU e
> auditoria visual headless, com ponte controlada para uso comercial em demos,
> mocks e apresentações.
>
> **Fonte**: decisão do Nobel em 09-12-2026 e coleção `tag: 3d` do
> `~/Orison/Tatico/marketplace-design/` (commits `446ecdb` e `cbe4026`:
> `gemeo-digital-operacional`, `gestao-de-linhas-3d`,
> `diagnostico-estrutural-3d`, `microrrede-de-energia-3d`). Canon na Ontology em
> código: pendente.
>
> **Validado em**: 09-12-2026

---

## Fronteira com `comercial/design`

- **`engenharia/design-3d` (esta KB):** arquitetura do motor WebGL2,
  geometria procedural, shaders, câmera, picking, otimização e auditoria
  técnica, com foco principal nas **telas operacionais 3D** do marketplace e
  das aplicações Orison.
- **`comercial/design`:** norma visual dos Design Systems (`orison` e `cursor`),
  regras de evidência (`MOCK`/`CAPABILITY`/`LIVE`), narrativa *decision-first* e
  adaptação comercial de cenas 3D em
  `kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md`.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo | O que cobre |
| --- | --- |
| `concepts/arquitetura-3d-web.md` | WebGL2 zero-dependência, 7 arquivos, 4 arquétipos, DS e níveis 1–3 |
| `concepts/modelagem-procedural-3d.md` | Hierarquia 3 escalas, paleta metálica, `aMat`, SDF + Plexus, rotor GPU |

### Padrões (< 200 linhas cada)

| Arquivo | O que cobre |
| --- | --- |
| `patterns/modelagem-e-materiais-3d.md` | Primitivas, tabela `matId 0..6`, SDF + Spatial Hash Plexus e armadilhas |
| `patterns/movimentacao-e-interatividade-3d.md` | Câmera amortecida, fluxos bidirecionais, picking 1×1, HTML projetado |
| `patterns/otimizacao-e-auditoria-webgl2.md` | VBO 32B, `Uint16`, batching, PCF 4-tap, zero-GC e auditoria Chrome |

### Referência rápida

| Arquivo | O que cobre |
| --- | --- |
| `quick-reference.md` | Regras, orçamentos de GPU, 4 arquétipos e tasks numa página |

---

## Ordem de carregamento

| Nível | Arquivos | Quando usar |
| --- | --- | --- |
| **Básico** | `quick-reference.md` | Primeira consulta e checagem de orçamento |
| **Intermediário** | `concepts/arquitetura-3d-web.md`, `concepts/modelagem-procedural-3d.md` | Ao projetar tela ou cena 3D |
| **Avançado** | os três `patterns/*.md` | Ao construir, remodelar, otimizar ou auditar |
| **Uso comercial** | `kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md` | Ao adaptar 3D para demo, mock, deck ou site |

---

## Uso por agente

| Agente | Arquivos primários | Quando carrega |
| --- | --- | --- |
| `operador-design-3d` | toda esta KB + `comercial/design` | Projeto, construção, otimização e auditoria 3D |
| `revisor-design` | `quick-reference.md` + `usar-3d-em-pecas-e-demos.md` | Revisão independente de telas e peças 3D |
| `revisor-comercial` | `kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md` | Demo e mock comercial com cena 3D |

---

## Dependências externas

- `kb/comercial/design/` — norma dos Design Systems (`orison` e `cursor`),
  custo de design, três camadas e uso comercial de 3D em peças e demos.
- `~/Orison/Tatico/marketplace-design/` — fonte dos 4 produtos da tag `3d`,
  `AGENTS.md`, `catalog.json` e
  `~/Orison/Tatico/marketplace-design/scripts/marketplace.py`.
