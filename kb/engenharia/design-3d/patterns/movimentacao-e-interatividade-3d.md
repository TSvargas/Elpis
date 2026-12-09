# Movimentação e interatividade 3D

> **Propósito**: receita validada de câmera orbital amortecida, animações
> semânticas em GPU, picking O(1) e sincronia bidirecional 2D↔3D respeitando o
> DS, acessibilidade, celular e movimento reduzido.
>
> **Confiança**: 0.95
>
> **Fonte**: `motor3d.js` e `interacoes.js` das 4 interfaces da tag `3d` em
> `~/Orison/Tatico/marketplace-design/` (commits `446ecdb` e `cbe4026`),
> validados em 09-12-2026.
>
> **Validado em**: 09-12-2026

---

## Quando usar

Ao implementar controles de câmera, efeitos visuais animados, seleção 3D,
marcadores espaciais ou integração entre palco 3D e painéis 2D.

## 1. Câmera orbital amortecida e enquadramento seguro

- **Parametrização esférica:** `{ yaw, pitch, dist, tx, ty, tz }` com limites
  rígidos de `pitch` (ex.: `0.22..1.22 rad` em maquetes para nunca atravessar o
  piso; `-0.55..0.65 rad` em scanners flutuantes) e de `dist`.
- **Amortecimento independente de FPS:** `k = 1 - Math.exp(-12 * dt)` (com `dt`
  limitado a `0.05 s`).
- **Fly-to de presets e ativos:** interpolação *ease-out* cúbica (`520 ms`)
  calculando sempre o **menor caminho angular** em `yaw` (`[-π, +π]`); qualquer
  arraste do usuário cancela `this.fly` imediatamente.
- **Compensação automática para retrato (celular `< 900 px`):** quando
  `aspect < 1`, ampliar `distEf = dist * (1 + (1 - aspect) * fator)` (ex.:
  `0.55` a `0.92` conforme largura da cena) para enquadrar o conjunto sem cortar
  laterais.
- **Gestos:** 1 dedo/botão esquerdo orbita; 2 dedos pinça zoom; botão direito ou
  `Shift + drag` faz pan (com clamp de `tx/tz`); `wheel` com `{ passive: false }`
  e `touch-action: none` no canvas.

## 2. Animação semântica (nunca teatro decorativo)

Alinhado a [custo de design](../../../comercial/design/concepts/custo-de-design.md), movimento no 3D só
comunica estado, direção de fluxo, progresso ou rotação funcional:

- **Fluxos direcionais e bidirecionais no piso:** fita com atributo `aDist`
  (distância acumulada); o fragment shader avalia
  `fract(vDist * freq - uTime * uSpeed)`. Velocidade positiva/negativa inverte o
  sentido ao vivo (ex.: BESS carregando vs descarregando).
- **Rotação mecânica na GPU:** em máquinas rotativas (turbina), passar
  `uniform mat4 uModel` (rotação em X) apenas para o VAO do rotor — estator
  parado, rotor girando sem tocar vértices na CPU.
- **Varredura e pulsos de foco:** banda gaussiana `exp(-pow((y - uScanY)*k, 2))`
  em scanners; anel concêntrico no piso (`FS_FLOOR`) sob ativo crítico/selecionado.
- **Movimento reduzido (`prefers-reduced-motion: reduce`):** obrigatório em
  todos os motores — congela auto-giro, fluxos, rotor e pulso em estado legível e
  torna `voarPara` instantâneo.

## 3. Interatividade espacial e sincronia 2D↔3D

### Picking GPU por Color-ID com `SCISSOR_TEST` 1×1

- Em vez de raycasting complexo na CPU, cada ativo/ilha recebe um código inteiro
  `1..254` codificado no canal R.
- No clique (ou hover *throttled* `≥ 75 ms` em desktop), renderiza apenas os
  VAOs selecionáveis num FBO fixo `256×256` com `gl.enable(gl.SCISSOR_TEST)` e
  `gl.scissor(px, py, 1, 1)` — a GPU rasteriza **1 único pixel** e `readPixels`
  devolve o ID em O(1) usando `Uint8Array(4)` pré-alocado.

### Marcadores e hotspots em HTML projetado (nunca texto em textura WebGL)

- Projetar cada âncora 3D pela matriz `vp` (`proj × view`) para coordenadas CSS
  e posicionar `<button>` reais com `transform: translate3d(x, y, 0)`.
- Vantagens: nitidez Retina, leitura automática dos tokens tipográficos e de cor
  do DS, foco por teclado e acessibilidade nativa.
- **Regra de clareza espacial:** espaçar âncoras 3D para evitar colisão de pins
  em desktop e celular; **não desenhar linhas conectoras SVG cruzando painéis ou
  cards** (preferir sincronia limpa por destaque de estado no hotspot + card).

### Sincronia bidirecional completa

- Clicar no 3D seleciona o ativo/linha/ilha nos gráficos, tabelas e cards; clicar
  na lista, minimapa SVG, timeline de meses, simulador 24h ou atalhos de teclado
  (Nível 3: `1..3`, `←/→`, `F`, `G`, `R`, `X`, `/`) atualiza câmera, destaque e
  direção dos fluxos no 3D.
- **Nível 1 (`passos.js`):** o mesmo `motor3d.js` opera em modo guiado
  (`compacto: true`), focando automaticamente o ativo do passo atual com botão
  simples de visão geral / girar visão.

## Relacionados

- [Arquitetura 3D na Web](../concepts/arquitetura-3d-web.md) — contrato de níveis.
- [Modelagem e materiais 3D](modelagem-e-materiais-3d.md) — geometria e shaders.
- [Otimização e auditoria WebGL2](otimizacao-e-auditoria-webgl2.md) — loop sob demanda.
