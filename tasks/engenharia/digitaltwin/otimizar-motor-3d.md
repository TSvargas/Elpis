---
id: otimizar-motor-3d
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [operador-design-3d]
requires_tasks: []
kb_domains: [digitaltwin, design]
effect: write
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Otimizar motor 3D

Identifica um gargalo demonstrável em `motor3d.js` e aplica a menor mudança que
preserve leitura, interação e API pública. Sem benefício verificável, encerra
com a medida de referência e o motivo para manter o motor.

Origem em `~/Orison/Tatico/marketplace-design/`, revisões `cbe4026` e `a873351`,
e `kb/engenharia/digitaltwin/patterns/otimizacao-e-auditoria-webgl2.md`.

## Entradas

| Entrada                                                                      | Origem                  | Obrigatória   |
| ---------------------------------------------------------------------------- | ----------------------- | ------------- |
| Path do `motor3d.js` alvo e concessão de escrita                             | Chief / Nobel           | sim           |
| Medição atual (draw calls, tris/vértices, FPS, tamanho)                      | Telemetria ou auditoria | se disponível |
| Restrições de API pública (métodos chamados por `interacoes.js`/`passos.js`) | Código do produto       | sim           |

## Pré-condições

- Concessão explícita de escrita no arquivo alvo. Não alterar contratos de
  `produto.md`, `exemplo.json` nem arquivos de outros produtos.
- Ler integralmente o `motor3d.js` alvo e verificar todos os métodos e callbacks
  consumidos por `interacoes.js` e `passos.js`.
- Ler `kb/engenharia/digitaltwin/patterns/otimizacao-e-auditoria-webgl2.md`.

## Action Contract

- **Natureza:** escrita de engenharia local; não é Ontology Action
- **Alvo e mudança:** `motor3d.js` autorizado, com ajuste localizado de buffer,
  shader, geometria, FBO ou loop, preservando a API pública
- **Execution principal:** o Nobel pela sessão autorizada
- **Right exigido:** EXECUTE com concessão explícita sobre o arquivo alvo
- **Risk tier:** LOW: refatoração local reversível em um único módulo de motor
  3D, sem escrita externa nem mudança de contrato de interface
- **Writeback externo:** não; apenas edição local no arquivo autorizado
- **Execução pelo tier:** LOW delegada com audit e medição antes × depois
- **Side effects:** nenhuma mudança em API pública, tokens ou layout HTML; pode
  alterar a contagem reportada em `[data-stats-3d]`
- **Postcondition:** ganho medido na métrica escolhida, 0 erros de
  console/shader, `marketplace verificar` em 0 erro e visual preservado/superior
- **Audit:** tabela comparativa antes × depois (draw calls, tris/vértices, FBOs,
  bytes, tempos, backend, tamanho) entregue na resposta ao Chief
- **Reconciliação:** executar `marketplace verificar` e bateria visual em
  `tasks/engenharia/digitaltwin/auditar-interface-3d.md` para comprovar ausência
  de regressão visual ou de interação

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. **Medir antes.** Fixar versão, backend, viewport, DPR, câmera, estado,
   semente, cenário e repetições. Medir construção, primeiro quadro, operação e
   repouso separadamente. Registrar geometria única, chamadas por passe,
   trabalho submetido, bytes e intervalos de quadro. Capturar a referência.
2. **Escolher uma intervenção.** Priorizar o custo dominante. Em malhas, testar
   menos segmentos, atributos compactos, índices compatíveis e união de vértices
   idênticos. Em chamadas, agrupar fluxos e arestas de estado comum. Em
   preenchimento, medir sombra, transparência, DPR e materiais. Em repouso,
   testar render sob demanda. Consultar o padrão da KB para parâmetros. Se o
   custo estiver fora do módulo concedido, devolver o achado.
3. **Conferir invariantes.** Verificar valores finitos, normais, limites de
   índices, offsets, quinas, sombras, alertas e transformações dos móveis.
   Conferir cor e passe de IDs, toque e mouse, movimento reduzido, suspensão
   móvel, retomada, perda e recriação de contexto e caminho sem WebGL2.
4. **Medir depois.** Repetir nas mesmas condições. Separar ganho de upload,
   geometria, tempo e memória. Encaminhar ao Chief para auditoria da matriz.
   Descartar apenas o próprio experimento se houver regressão ou ganho
   indistinguível da variação observada. Preservar todas as mudanças alheias.

## Critérios de aceite

- [ ] API e contrato de seleção preservados nos dois caminhos.
- [ ] Medição reproduzível por estado e passe, metas e desvios declarados.
- [ ] Alteração retida apenas com ganho comprovado e sem regressão observada.
- [ ] Gates aplicáveis e auditoria com resultado explícito, sem presumir
      execução.

## Saída

Entregar a comparação e o `motor3d.js` ajustado quando houver ganho. Se a
decisão for manter, relatar o motivo e separar as limitações do teste.

## Falhas conhecidas

| Falha                            | Resposta                                                                            |
| -------------------------------- | ----------------------------------------------------------------------------------- |
| Índice estoura 65.535 vértices   | Fallback automático para `Uint32Array` + `gl.UNSIGNED_INT` por malha                |
| Shader não compila após batching | Verificar limite de uniform arrays e `flat out int` em GLSL ES 3.00                 |
| Picking erra alvo após resize    | Checar mapeamento `cssX/cssW * pickW` e inversão Y `H - 1 - floor(cssY * H / cssH)` |
| Regressão visual em tema claro   | Reauditar `uIsDark` e intensidade de `mat=6` / Fresnel no modo claro                |
