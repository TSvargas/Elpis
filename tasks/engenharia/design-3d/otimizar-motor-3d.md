---
id: otimizar-motor-3d
version: v1
executor: worker
perfil: padrao
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [operador-design-3d]
requires_tasks: []
kb_domains: [design-3d, design]
effect: write
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Otimizar motor 3D

Audita o desempenho e aplica o pacote validado de otimizações WebGL2 num
`motor3d.js` existente (redução de draw calls, memória de vértices/FBO, lookups
de sombra, consumo em repouso e pauses de GC) preservando ou elevando a
qualidade visual e mantendo 100% da API pública com `interacoes.js` e `passos.js`.

Origem: refatoração v1→v2/v3 dos 4 motores 3D em
`~/Orison/Tatico/marketplace-design/` (commit `cbe4026`, 09-12-2026) e
`kb/engenharia/design-3d/patterns/otimizacao-e-auditoria-webgl2.md`.

## Entradas

| Entrada | Origem | Obrigatória |
| --- | --- | --- |
| Path do `motor3d.js` alvo e concessão de escrita | Chief / Nobel | sim |
| Medição atual (draw calls, tris/vértices, FPS, tamanho) | Telemetria ou auditoria | se disponível |
| Restrições de API pública (métodos chamados por `interacoes.js`/`passos.js`) | Código do produto | sim |

## Pré-condições

- Concessão explícita de escrita no arquivo alvo. Não alterar contratos de
  `produto.md`, `exemplo.json` nem arquivos de outros produtos.
- Ler integralmente o `motor3d.js` alvo e verificar todos os métodos e callbacks
  consumidos por `interacoes.js` e `passos.js`.
- Ler `kb/engenharia/design-3d/patterns/otimizacao-e-auditoria-webgl2.md`.

## Action Contract

- **Natureza:** escrita de engenharia local; não é Ontology Action
- **Alvo e mudança:** `motor3d.js` autorizado, migrando buffers, shaders, FBOs e
  loop para o padrão otimizado WebGL2 v2+ preservando a API pública
- **Execution principal:** o Nobel pela sessão autorizada
- **Right exigido:** EXECUTE com concessão explícita sobre o arquivo alvo
- **Risk tier:** LOW: refatoração local reversível em um único módulo de motor
  3D, sem escrita externa nem mudança de contrato de interface
- **Writeback externo:** não; apenas edição local no arquivo autorizado
- **Execução pelo tier:** LOW delegada com audit e medição antes × depois
- **Side effects:** nenhuma mudança em API pública, tokens ou layout HTML; pode
  alterar a contagem reportada em `[data-stats-3d]`
- **Postcondition:** menos draw calls e/ou menor custo de GPU/VRAM, 0 erros de
  console/shader, `marketplace verificar` em 0 erro e visual preservado/superior
- **Audit:** tabela comparativa antes × depois (draw calls, tris/vértices, FBOs,
  FPS headless, tamanho) entregue na resposta ao Chief
- **Reconciliação:** executar `marketplace verificar` e bateria visual em
  `tasks/engenharia/design-3d/auditar-interface-3d.md` para comprovar ausência de
  regressão visual ou de interação

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. **Medir linha de base.** Registrar draw calls, contagem de VBOs por malha,
   tipo de índice (`Uint32` vs `Uint16`), resolução e frequência do shadow map,
   tamanho do FBO de picking, alocações no `_loop`/`_render` e tamanho em bytes.
2. **Compactar geometria e buffers.** Unificar atributos em VBO intercalado de
   32 bytes/vértice (`pos+norm+shade+mat`) e trocar índices para `Uint16Array`
   sempre que `vértices < 65535`.
3. **Aplicar batching de draw calls.**
   - Agrupar todas as trilhas/barramentos de fluxo em 1 único VAO (`aFlowIdx` +
     arrays de uniforms);
   - Concatenar todas as arestas estáticas em 1 único VAO e desenhar arestas de
     ativos apenas quando selecionados, em alerta ou em modo aramado/Raio-X;
   - Mover microdetalhes repetitivos para `aMat` no fragment shader.
4. **Otimizar FBOs e contexto.**
   - Shadow map `1024²` (`768²` compacto) estático em cache (`shadowDirty`) com
     PCF 4-tap Poisson;
   - Picking FBO fixo `256²` com `gl.SCISSOR_TEST` 1×1 e `Uint8Array(4)`
     pré-alocado (zero resize, 1 pixel rasterizado);
   - Contexto com `powerPreference: 'default'`, `stencil: false`,
     `preserveDrawingBuffer: false`.
5. **Blindar o loop de render.** Pré-alocar matrizes e vetores (zero-GC), capar
   DPR (`1.75` desktop / `1.5` celular) com queda adaptativa (`0.75×` se frame >
   `24 ms` por 6 quadros), aplicar throttling a `30 fps` em animações de repouso
   (mantendo `60 fps` em drag/fly) e pausar em aba oculta, fora da viewport e
   `prefers-reduced-motion`.
6. **Validar e comparar.** Rodar gates do hub e reexecutar
   `auditar-interface-3d` comparando antes × depois.

## Critérios de aceite

- [ ] API pública 100% preservada (`interacoes.js` e `passos.js` sem quebra).
- [ ] VBO intercalado + `Uint16Array`, picking 1×1, loop zero-GC e DPR adaptativo ativos.
- [ ] Draw calls dentro da meta (`≤ 18`) com queda verificada frente à linha de base.
- [ ] `marketplace verificar` e auditoria visual WebGL2 passam com 0 erro.

## Saída

`motor3d.js` otimizado e quadro comparativo antes × depois na resposta ao Chief.

## Falhas conhecidas

| Falha | Resposta |
| --- | --- |
| Índice estoura 65.535 vértices | Fallback automático para `Uint32Array` + `gl.UNSIGNED_INT` por malha |
| Shader não compila após batching | Verificar limite de uniform arrays e `flat out int` em GLSL ES 3.00 |
| Picking erra alvo após resize | Checar mapeamento `cssX/cssW * pickW` e inversão Y `(1 - cssY/cssH)` |
| Regressão visual em tema claro | Reauditar `uIsDark` e intensidade de `mat=6` / Fresnel no modo claro |
