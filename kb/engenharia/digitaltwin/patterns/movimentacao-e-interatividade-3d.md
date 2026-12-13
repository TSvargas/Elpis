# Movimentação e interatividade 3D

> **Propósito**: manter a orientação, a seleção e o significado ao trocar de
> vista, câmera ou dispositivo.
>
> **Confiança**: 0.95
>
> **Fonte**: `AGENTS.md`, motores, interações e fluxos da tag `3d` em
> `~/Orison/Tatico/marketplace-design/`, revisões `446ecdb`, `cbe4026` e
> `a873351`.
>
> **Validado em**: 13-12-2026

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
- **Fly-to de presets e ativos:** interpolação _ease-out_ cúbica (`520 ms`)
  calculando sempre o **menor caminho angular** em `yaw` (`[-π, +π]`); qualquer
  arraste do usuário cancela `this.fly` imediatamente.
- **Compensação automática para retrato (celular `< 900 px`):** quando
  `aspect < 1`, ampliar `distEf = dist * (1 + (1 - aspect) * fator)` (ex.:
  `0.55` a `0.92` conforme largura da cena) para enquadrar o conjunto sem cortar
  laterais.
- **Gestos:** 1 dedo/botão esquerdo orbita; 2 dedos pinça zoom; botão direito ou
  `Shift + drag` faz pan (com clamp de `tx/tz`); `wheel` com
  `{ passive: false }` e `touch-action: none` no canvas.

Use os valores acima como ponto de partida. Calcule o enquadramento pela área
útil do palco descontando os controles. Confira após rotação do aparelho,
redimensionamento e abertura de um painel. Ofereça foco solicitado, volta ao
conjunto e desfazer a mudança de vista sem perder a seleção.

## 2. Movimento com significado

Alinhado a
[custo de design](../../../comercial/design/concepts/custo-de-design.md),
movimento no 3D só comunica estado, direção de fluxo, progresso ou rotação
funcional:

- **Fluxos direcionais e bidirecionais no piso:** fita com atributo `aDist`
  (distância acumulada); o fragment shader avalia
  `fract(vDist * freq - uTime * uSpeed)`. Velocidade positiva/negativa inverte o
  sentido ao vivo (ex.: BESS carregando vs descarregando).
- **Rotação mecânica na GPU:** em máquinas rotativas (turbina), passar
  `uniform mat4 uModel` (rotação em X) apenas para o VAO do rotor — estator
  parado, rotor girando sem tocar vértices na CPU.
- **Varredura e pulsos de foco:** banda gaussiana `exp(-pow((y - uScanY)*k, 2))`
  em scanners; anel concêntrico no piso (`FS_FLOOR`) sob ativo
  crítico/selecionado.
- **Movimento reduzido (`prefers-reduced-motion: reduce`):** obrigatório em
  todos os motores — congela auto-giro, fluxos, rotor e pulso em estado legível
  e torna `voarPara` instantâneo.

Diferencie tempo da operação, tempo simulado e relógio do shader. A rotação
automática da câmera depende de escolha explícita. Em cena de revisão ou
comparação, mantenha a vista imóvel. Indique direção também por seta ou rótulo,
inclusive em pausa. Vazão zero deve interromper o deslocamento. Ao retomar após
pausa, reinicie o delta de tempo sem saltar a câmera.

Com movimento reduzido, congele também fases em uniforms e transições CSS. A
interação direta ainda responde. Em referência fixa e sem entrada, compare dois
quadros distantes. Verifique a estabilidade dos marcadores durante a primeira
projeção e após mudar o domínio.

## 3. Gestos e seleção

- Defina `touch-action: none` no canvas e `pan-x pan-y` no palco. Teste pinça
  sobre a cena e sobre um cartão, rolagem do restante da página e escala da
  página.
- Guarde a origem do ponteiro. Antes de alcançar 10 px no toque ou 3 px no
  mouse, preserve a câmera para que o tremor natural continue sendo clique.
  Depois do limiar, arraste não seleciona. Dois contatos iniciam pinça e
  cancelam o clique pendente. Limpe captura e estado em `pointercancel`.
- Teste o centro e o entorno do alvo. No toque considere raio de 22 px CSS.
  Priorize o acerto direto e, no entorno, o alvo visível mais próximo com
  desempate estável. Confira dois vizinhos e uma área vazia. No mouse preserve a
  precisão. A lista oferece o mesmo caminho por clique simples e teclado.

### Escolha do método de seleção

Para poucos marcadores, teste distância em coordenadas CSS depois de filtrar
camada, recorte e visibilidade. Para superfícies densas, considere um passe de
IDs com profundidade. Reserve zero para fundo. O canal R com IDs `1..254` é uma
opção para cenas pequenas. Desative mistura e dithering nesse passe. Mantenha a
transformação do quadro visível e trate oclusores de forma explícita.

Crie o framebuffer (FBO) sob demanda. Para largura `W` e altura `H` do FBO,
subtraia a origem do retângulo CSS. Rejeite pontos externos. Calcule
`floor(x * W / larguraCSS)` e `H - 1 - floor(y * H / alturaCSS)`. Recorte nas
bordas. Um FBO de `256×256` com `SCISSOR_TEST` de um pixel serve ao clique
preciso se a resolução distinguir os vizinhos. Para o dedo converta o raio nos
dois eixos ou compare âncoras projetadas. Evite uma leitura por pixel.
Reaproveite o array, limite hover e restaure viewport, scissor, profundidade e
framebuffer. `readPixels` pode sincronizar CPU e GPU mesmo para um único pixel.

### Âncoras no HTML

Projete a posição local por modelo, vista e projeção. Descarte pontos atrás da
câmera ou fora do recorte antes de converter para CSS. Use botões HTML com nome,
foco visível e estado selecionado. Posicione rótulo e linha no mesmo quadro da
cena. Mantenha a ponta no alvo. Para afastar o texto, use linhas de chamada
restritas ao palco, sem cruzar cartões ou controles.

Comece sem exibir o marcador na origem. Evite transição de posição, inclusive a
duração residual do DS em movimento reduzido. Meça o retângulo real do texto.
Reserve espaço para o selecionado, distribua os demais e oculte sobreposições
residuais. Um marcador oculto continua acessível pela lista e pode ser revelado
por foco, camada ou corte. Não deixe botões invisíveis na ordem de tabulação.

### Estado bidirecional

Use uma única seleção por cenário e ID. Lista, minimapa, cena, inspetor,
controle de tempo e comparador leem o mesmo estado. Ao trocar de cenário limpe
seleção incompatível, hipótese e proposta local. Recalcule a validade. Ao mudar
só a câmera, preserve a decisão. O nível 1 usa a mesma lógica com um foco por
passo. No nível 3 documente os atalhos, limite-os à área ativa e respeite campos
editáveis. Confira Enter, setas, retorno à vista geral, navegação por Tab e foco
após atualizar o painel.

## Relacionados

- [Arquitetura 3D na Web](../concepts/arquitetura-3d-web.md) — contrato de
  níveis.
- [Modelagem e materiais 3D](modelagem-e-materiais-3d.md) — geometria e shaders.
- [Otimização e auditoria WebGL2](otimizacao-e-auditoria-webgl2.md) — loop sob
  demanda.
