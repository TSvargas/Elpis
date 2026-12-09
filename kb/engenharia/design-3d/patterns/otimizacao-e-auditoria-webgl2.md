# Otimização e auditoria WebGL2

> **Propósito**: pacote de otimizações de GPU/memória e protocolo de auditoria
> visual headless em Chrome WebGL2 para garantir interfaces 3D leves, estáveis e
> verificáveis nos dois Design Systems, temas, níveis e celular.
>
> **Confiança**: 0.95
>
> **Fonte**: `motor3d.js` e auditorias headless Chrome das 4 interfaces da tag
> `3d` em `~/Orison/Tatico/marketplace-design/` (commit `cbe4026`), validados em
> 09-12-2026.
>
> **Validado em**: 09-12-2026

---

## Quando usar

Antes de declarar qualquer interface 3D pronta e sempre que uma cena ultrapassar
o orçamento de draw calls, memória ou fluidez em GPU integrada / celular.

## 1. Pacote obrigatório de otimização WebGL2

| Técnica | Implementação concreta | Ganho medido |
| --- | --- | --- |
| **VBO intercalado + `Uint16Array`** | 1 VBO de 32 bytes/vértice (`pos+norm+shade+mat`) e índices 16-bit quando `< 65535` vértices | Menos trocas de buffer e −50% banda de índice |
| **Batching de fluxos (`aFlowIdx`)** | Unir todas as trilhas/barramentos num único VAO com arrays de uniforms `uColors[N]`/`uSpeeds[N]` | 3–6 draw calls caem para **1 draw call** |
| **Arestas estáticas unificadas** | Concatenar arestas de piso, estáticos e envoltória num único VAO; desenhar arestas de ativos só em foco/alerta | Reduz até 10 draw calls por frame |
| **Shadow Map estático em cache** | FBO `1024²` (`768²` compacto) renderizado **1 única vez** por cenário + **PCF 4-tap Poisson** | **0 draw calls** de sombra no loop + −55% lookups/px vs 3×3 |
| **Picking Scissor 1×1** | FBO fixo `256²` + `gl.SCISSOR_TEST` em `(px, py, 1, 1)` + `Uint8Array(4)` pré-alocado | 256 KB fixos, 1 pixel rasterizado, zero resize |
| **Contexto econômico** | `powerPreference: 'default'`, `stencil: false`, `preserveDrawingBuffer: false` | Evita acordar dGPU e poupa 25% do buffer de profundidade |
| **Loop zero-GC + DPR adaptativo** | Matrizes `Float32Array(16)` e vetores pré-alocados; cap DPR `1.75` (`1.5` móvel), reduz para `0.75×` se > `24 ms` por 6 frames | Sem pausas de GC nem travamento em hardware fraco |
| **Demand frameloop + throttling** | Pausa 100% em aba oculta (`visibilitychange`), fora da tela (`IntersectionObserver`) e `reduced-motion`; animações de repouso (pulso/fluxo sem drag) a `30 fps`, drag/fly a `60 fps` | 0% GPU ocioso e −50% consumo em monitoramento contínuo |
| **Fallback Canvas 2D** | Ativado automaticamente se `!webgl2` ou `webglcontextlost`, usando o mesmo `dados.js` | Tela nunca quebra em ambiente sem GPU |

## 2. Orçamentos de referência validados (09-12-2026)

| Arquétipo (tela validada) | Draw calls | Geometria | Pasta total |
| --- | :---: | --- | :---: |
| Maquete modular (`gemeo-digital-operacional`) | `15–16` | `7.606` / `1.738 tris` | `232 KB` |
| Planta fabril (`gestao-de-linhas-3d`) | `11` | `4.196 tris` | `124 KB` |
| Scanner SDF + Plexus (`diagnostico-estrutural-3d`) | `9` | `2.718` / `742 vértices` | `120 KB` |
| Diorama em rede (`microrrede-de-energia-3d`) | `10` | `4.824 tris` | `128 KB` |

**Metas para novas telas 3D:** `≤ 18 draw calls`, `≤ 10.000 tris` (ou `≤ 4.000`
vértices em Plexus), pasta autocontida `≤ 260 KB`, `0` requisições externas.

## 3. Protocolo de auditoria visual em Chrome Headless WebGL2

Gate automatizado (`marketplace verificar`) valida contrato, tokens e ausência de
hex solto, mas **não substitui inspeção visual do render WebGL2**. Toda tela 3D
passa pela bateria mínima em Chrome headless (`--headless=new --enable-webgl
--use-gl=angle --use-angle=swiftshader`):

1. **Matriz mínima de capturas (salvas fora do git, em pasta temporária):**
   - `orison` escuro Nível 2 ou 3 (`1440×900`) — vista padrão e troca de modo/cenário.
   - `orison` claro Nível 2 (`1440×900`) — legibilidade de maquete/wireframe em fundo claro.
   - `cursor` escuro ou claro com acento (`orange`/`blue`/`green`) Nível 3 (`1440×900`) — checar `MutationObserver`, telemetria WebGL2, atalhos e drawer JSON.
   - Celular (`390×844`) Nível 1 e Nível 2 — checar compensação portrait da câmera, barra inferior do DS e botões sem corte.
2. **Checagens programáticas obrigatórias em cada captura:**
   - `Runtime.exceptionThrown` e `Console.messageAdded(error)` = **0 erros**.
   - `document.documentElement.scrollWidth <= window.innerWidth + 1` = **0 overflow horizontal**.
   - Telemetria `[data-stats-3d]` confirma `WebGL2` ativo e draw calls dentro do orçamento.
3. **Inspeção visual humana/Chief nas imagens geradas:**
   - Sem aparência de blocos simples ou bonecos cilíndricos;
   - Sem sobreposição ilegível de pins/hotspots;
   - Sem linhas/elementos cruzando texto de painéis;
   - Sem tabela com barra de rolagem horizontal indesejada ou quebra de número (`white-space: nowrap`).

## Relacionados

- [Arquitetura 3D na Web](../concepts/arquitetura-3d-web.md) — orçamentos e níveis.
- [Modelagem e materiais 3D](modelagem-e-materiais-3d.md) — layout 32B e `aMat`.
- `tasks/engenharia/design-3d/auditar-interface-3d.md` — execução da bateria.
