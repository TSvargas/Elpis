# Arquitetura 3D na Web

> **Propósito**: ligar dado, representação, interação e Design System numa
> interface local com ou sem WebGL2.
>
> **Confiança**: 0.95
>
> **Fonte**: contratos, `AGENTS.md` e motores da coleção `3d` em
> `~/Orison/Tatico/marketplace-design/`, revisões `446ecdb`, `cbe4026` e
> `a873351`.
>
> **Validado em**: 13-12-2026

---

## Visão geral

Comece pela [decisão e validade](gemeo-digital-e-decisao.md) e pela
[seleção dos elementos](../patterns/selecionar-elementos-do-cenario.md). A
arquitetura deve permitir ocultar o 3D, manter o caminho de trabalho e verificar
se a dimensão espacial acrescenta valor.

## Princípios arquiteturais

### 1. Uma referência e várias vistas

Separe a referência observada, a hipótese de simulação e o estado de interface
(câmera, filtros, seleção). Calcule lista, corte, posição e elegibilidade da
ação a partir dos mesmos IDs. Um objeto pode ter várias malhas, um lote de
desenho pode conter vários objetos. Mantenha o mapa dos IDs explícito.

WebGL2 puro e GLSL ES 3.00 permitem montar geometria procedural local sem CDN.
Forneça alternativa Canvas 2D e acesso por controles HTML. Teste inicialização,
perda e restauração separadamente. Sirva por HTTP local para resolver fontes,
sprite e arquivos relativos.

### 2. Composição do produto

O arranjo recorrente da coleção divide a tela em sete arquivos locais.

| Arquivo         | Papel                                                                  |
| --------------- | ---------------------------------------------------------------------- |
| `produto.md`    | Contrato do marketplace (`ds`, `niveis`, `tags: [3d, ...]`, `campos`)  |
| `exemplo.json`  | Payload sintético MOCK alinhado a `data-campo`                         |
| `dados.js`      | Cenários, telemetria, cálculos de simulação, câmeras e âncoras 3D      |
| `motor3d.js`    | Cena procedural, shaders, câmera, picking, otimizações e fallback 2D   |
| `interacoes.js` | Estado operacional (Níveis 2 e 3), sincronia 2D↔3D, gráficos e atalhos |
| `passos.js`     | Fluxo guiado passo a passo para o Nível 1 (1 foco e 1 ação por vez)    |
| `index.html`    | Layout responsivo, tokens CSS do DS e marcações `data-so-nivel`        |

Consulte `marketplace mostrar ID --json` antes de copiar. Resolva todas as
`dependencias`, incluindo `produtos/_ds/` e, quando declarado,
`produtos/_3d/cena.js`. Carregue o auxiliar antes do motor. A infraestrutura de
buffers e desenho pode ser comum. O produto conserva o domínio, a câmera, as
malhas e as regras. Teste a cópia no destino autorizado com a árvore de
dependências declarada. A autorização para uma tela não inclui alterar o
auxiliar.

### 3. Composições de partida

| Arquétipo                      | Quando usar                                                                    | Referência no hub                                     |
| ------------------------------ | ------------------------------------------------------------------------------ | ----------------------------------------------------- |
| **Maquete modular com Raio-X** | Planta industrial ou edifício com seleção de ativo/andar e modos de camada     | `gemeo-digital-operacional`                           |
| **Planta fabril com fluxos**   | Operação contínua (tanque central, linhas paralelas, timeline e fluxo no piso) | `gestao-de-linhas-3d`                                 |
| **Inspeção em camadas**        | Estrutura ilustrativa ou conjunto mecânico com âncoras e corte                 | `diagnostico-estrutural-3d`                           |
| **Diorama de ilhas em rede**   | Sistemas distribuídos (energia/logística) com fluxos bidirecionais e simulador | `microrrede-de-energia-3d`                            |
| **Seção por altura**           | Pilhas, pisos e objetos ocluídos em vista explodida                            | `patio-de-conteineres-3d` e `logistica-hospitalar-3d` |
| **Conflito por revisão**       | Par isolado, corte e alternativa recalculada                                   | `coordenacao-de-obra-3d`                              |
| **Rede em níveis**             | Cruzamento aparente, conexão física e janela                                   | `conexoes-de-bagagem-3d`                              |

---

## Integração com variáveis do Design System

- **Zero cor fixa no motor 3D:** o motor lê tokens vivos via
  `getComputedStyle(document.documentElement)` (`--color-canvas`,
  `--color-surface`, `--color-raised`, `--color-border`, `--text-primary`,
  `--text-muted`, `--color-action`, `--color-accent-vivid`, `--color-danger`,
  `--color-warning`, `--color-success`, `--data-1`, `--data-2`) e reage ao vivo
  via `MutationObserver` a `data-ds`, `data-theme`, `data-accent` e
  `data-nivel`.
- **Três camadas preservadas:** no 3D, cor semântica nunca vira tinta opaca
  decorativa sobre o modelo inteiro; concentra-se em _rim-light_ Fresnel,
  bordas, LEDs e halos de piso, sempre acompanhada de rótulo HTML textual.
- **Três níveis de uso reais:**
  - **Nível 1 (`data-so-nivel="1"`):** cena 3D em modo guiado, linguagem
    cotidiana, sem siglas nem painéis simultâneos, 1 decisão por passo.
  - **Nível 2 (`data-so-nivel="2 3"`):** bancada operacional completa (palco 3D,
    controles, gráficos, tabelas e ação reversível).
  - **Nível 3 (`data-so-nivel="3"`):** telemetria WebGL2 (`draw calls`,
    `tris/vértices`, `fps`), barra de atalhos de teclado e drawer de payload
    JSON.
- **Superfície móvel (`< 900 px`):** compensação automática de distância da
  câmera em aspecto retrato, barra inferior do DS e controles compactos com alvo
  de toque ≥ `44 px`.

---

Nível de uso e superfície são independentes. No catálogo use `data-niveis`
coerente com `produto.md` e deixe `ds.js` escolher a forma. Na instância leve só
as formas dos atores definidos pelo Campo, sem seletor de nível. Exponha ID,
fonte e revisão no nível técnico. Leia breakpoints e tokens do DS ativo.

## Relacionados

- [Modelagem procedural 3D](modelagem-procedural-3d.md) — hierarquia, SDF e
  materiais.
- [Modelagem e materiais 3D](../patterns/modelagem-e-materiais-3d.md) — receita
  prática.
- [Movimentação e interatividade 3D](../patterns/movimentacao-e-interatividade-3d.md)
  — câmera e picking.
- [Otimização e auditoria WebGL2](../patterns/otimizacao-e-auditoria-webgl2.md)
  — orçamentos e Chrome audit.
- [Uso comercial de 3D em peças e demos](../../../comercial/design/patterns/usar-3d-em-pecas-e-demos.md)
  — adaptação para vendas.
