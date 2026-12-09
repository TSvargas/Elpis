# Arquitetura 3D na Web

> **Propósito**: modelo mental da camada 3D em interfaces da Orison — por que
> motor WebGL2 procedural zero-dependência, quais os 4 arquétipos validados e
> como o 3D se integra aos tokens do DS, superfícies e níveis de uso.
>
> **Confiança**: 0.95
>
> **Fonte**: `~/Orison/Tatico/marketplace-design/` (commits `446ecdb` e
> `cbe4026`, tag `3d`: `gemeo-digital-operacional`, `gestao-de-linhas-3d`,
> `diagnostico-estrutural-3d`, `microrrede-de-energia-3d`), `catalog.json` e
> `AGENTS.md` do hub, validados em 09-12-2026.
>
> **Validado em**: 09-12-2026

---

## Visão geral

Interfaces 3D na Orison só existem quando a dimensão espacial resolve uma
incerteza que tabela, lista ou gráfico 2D não resolvem com a mesma velocidade
(localização física de ativo em planta/prédio, roteamento de fluxos industriais
ou energéticos, diagnóstico espacial de anomalias). Estética 3D sem função
decisória falha no gate de [custo de design](../../../comercial/design/concepts/custo-de-design.md).

---

## Princípios arquiteturais

### 1. Local-first e zero dependência externa

Todo motor 3D do marketplace roda em **WebGL2 puro (GLSL ES 3.00)** com
geometria procedural gerada em `Float32Array`/`Uint16Array`, sem CDN, sem
bundler obrigatório e sem pacotes externos pesados (`three.js` + `.glb` de
megabytes). Cada tela completa fica entre `120 KB` e `232 KB` (motor de
`47–85 KB` não minificado), abre offline e degrada automaticamente para
**Canvas 2D** caso o ambiente não disponha de WebGL2 ou perca o contexto
(`webglcontextlost`).

### 2. Separação rígida em 7 arquivos por tela

| Arquivo | Papel |
| --- | --- |
| `produto.md` | Contrato do marketplace (`ds`, `niveis`, `tags: [3d, ...]`, `campos`) |
| `exemplo.json` | Payload sintético MOCK alinhado a `data-campo` |
| `dados.js` | Cenários, telemetria, cálculos de simulação, câmeras e âncoras 3D |
| `motor3d.js` | Cena procedural, shaders, câmera, picking, otimizações e fallback 2D |
| `interacoes.js` | Estado operacional (Níveis 2 e 3), sincronia 2D↔3D, gráficos e atalhos |
| `passos.js` | Fluxo guiado passo a passo para o Nível 1 (1 foco e 1 ação por vez) |
| `index.html` | Layout responsivo, tokens CSS do DS e marcações `data-so-nivel` |

### 3. Quatro arquétipos 3D validados

| Arquétipo | Quando usar | Referência no hub |
| --- | --- | --- |
| **Maquete modular com Raio-X** | Planta industrial ou edifício com seleção de ativo/andar e modos de camada | `gemeo-digital-operacional` |
| **Planta fabril com fluxos** | Operação contínua (tanque central, linhas paralelas, timeline e fluxo no piso) | `gestao-de-linhas-3d` |
| **Scanner estrutural SDF + Plexus** | Diagnóstico anatômico ou de máquina rotativa com malha orgânica e hotspots | `diagnostico-estrutural-3d` |
| **Diorama de ilhas em rede** | Sistemas distribuídos (energia/logística) com fluxos bidirecionais e simulador | `microrrede-de-energia-3d` |

---

## Integração com variáveis do Design System

- **Zero cor fixa no motor 3D:** o motor lê tokens vivos via
  `getComputedStyle(document.documentElement)` (`--color-canvas`, `--color-surface`,
  `--color-raised`, `--color-border`, `--text-primary`, `--text-muted`,
  `--color-action`, `--color-accent-vivid`, `--color-danger`, `--color-warning`,
  `--color-success`, `--data-1`, `--data-2`) e reage ao vivo via
  `MutationObserver` a `data-ds`, `data-theme`, `data-accent` e `data-nivel`.
- **Três camadas preservadas:** no 3D, cor semântica nunca vira tinta opaca
  decorativa sobre o modelo inteiro; concentra-se em *rim-light* Fresnel, bordas,
  LEDs e halos de piso, sempre acompanhada de rótulo HTML textual.
- **Três níveis de uso reais:**
  - **Nível 1 (`data-so-nivel="1"`):** cena 3D em modo guiado, linguagem
    cotidiana, sem siglas nem painéis simultâneos, 1 decisão por passo.
  - **Nível 2 (`data-so-nivel="2 3"`):** bancada operacional completa (palco 3D,
    controles, gráficos, tabelas e ação reversível).
  - **Nível 3 (`data-so-nivel="3"`):** telemetria WebGL2 (`draw calls`,
    `tris/vértices`, `fps`), barra de atalhos de teclado e drawer de payload JSON.
- **Superfície móvel (`< 900 px`):** compensação automática de distância da
  câmera em aspecto retrato, barra inferior do DS e controles compactos com alvo
  de toque ≥ `44 px`.

---

## Relacionados

- [Modelagem procedural 3D](modelagem-procedural-3d.md) — hierarquia, SDF e materiais.
- [Modelagem e materiais 3D](../patterns/modelagem-e-materiais-3d.md) — receita prática.
- [Movimentação e interatividade 3D](../patterns/movimentacao-e-interatividade-3d.md) — câmera e picking.
- [Otimização e auditoria WebGL2](../patterns/otimizacao-e-auditoria-webgl2.md) — orçamentos e Chrome audit.
- [Uso comercial de 3D em peças e demos](../../../comercial/design/patterns/usar-3d-em-pecas-e-demos.md) — adaptação para vendas.
