---
id: auditar-interface-3d
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [operador-design-3d]
requires_tasks: []
kb_domains: [digitaltwin, design]
effect: read
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Auditar interface 3D

Audita contrato, renderização, interação e limites da evidência da coleção.
Distingue telemetria do navegador, inspeção visual e teste com operador.

Origem em `~/Orison/Tatico/marketplace-design/`, revisões `446ecdb`, `cbe4026` e
`a873351`, e
`kb/engenharia/digitaltwin/patterns/otimizacao-e-auditoria-webgl2.md`.

## Entradas

| Entrada                                                              | Origem           | Obrigatória |
| -------------------------------------------------------------------- | ---------------- | ----------- |
| ID(s) do(s) produto(s) 3D no marketplace ou URL local                | Chief / Nobel    | sim         |
| Pasta temporária fora do git para salvar capturas PNG                | Sessão / scratch | sim         |
| Estados/modos extras a exercitar (ex.: 2º domínio, hora 19h, Raio-X) | Briefing         | se houver   |

## Pré-condições

- Chrome/Chromium com suporte WebGL2 headless
  (`--headless=new --enable-webgl --use-gl=angle --use-angle=swiftshader`) e
  Node.js disponíveis no ambiente.
- Pasta de saída das capturas **fora de qualquer repositório git** (conforme
  `AGENTS.md`: capturas de QA e renders não entram no git).
- Ler `kb/engenharia/digitaltwin/patterns/otimizacao-e-auditoria-webgl2.md` (e,
  quando auditar demo/mock comercial,
  `kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md`).
- Se o produto estiver no marketplace, conferir antes que
  `marketplace verificar` passa com 0 erro.

## Execução

1. **Servir a árvore estática em loopback (`127.0.0.1`, porta efêmera).** Nunca
   abrir via `file://` (evita bloqueio CORS de `fetch`/fontes/SVG sprite).
2. **Derivar a matriz do catálogo.** Cruzar DS e acentos válidos, claro e
   escuro, níveis declarados, desktop `1440×900` e celular `390×844` com toque.
   Trocar domínios e camadas de interesse. Em cada captura conferir dimensões,
   fonte, tema, nível, domínio e objeto ativos. No diagnóstico operacional
   selecionar `[data-dominio=turbina]` e confirmar os controles industriais. O
   seletor do passo guiado serve ao nível 1.
3. **Instrumentar e conferir.** Separar inicialização e quadro estável.
   Verificar exceções JS, rede, console, compilação e link GLSL, erros GL,
   imagem útil, overflow do documento e dos painéis, colisões e área de toque.
   Ler `[data-stats-3d]` quando disponível. Separar vértices, triângulos, passes
   e bytes. Registrar browser, backend e DPR. Usar o protocolo da KB para
   comparar com os orçamentos e conferir o estado anterior e o posterior.
4. **Inspecionar visualmente cada PNG gerado.** Verificar objetivamente:
   - Qualidade da modelagem (silhueta sofisticada, sem aspecto de blocos de
     montar ou boneco cilíndrico; proporções e materiais coerentes nos 2 temas);
   - Legibilidade e espaçamento de pins/hotspots (sem sobreposição de rótulos);
   - Ausência de linhas/elementos cruzando textos, tabelas com rolagem
     horizontal indesejada ou números quebrando em duas linhas;
   - Enquadramento limpo no celular `390×844` sem cortar controles nem cena;
   - Quando a tela atender demo, mock ou peça comercial: selo `MOCK` ou
     `CAPABILITY` visível, zero marca/logo de terceiro e frame estático limpo
     para recorte em deck ou proposta.
5. **Percorrer a tarefa.** Alternar lista e cena nos dois sentidos e conferir o
   mesmo ID no painel. Testar alvo encoberto, foco, corte, câmera geral,
   teclado, mouse e toque. Conferir clique com tremor de 6 px no dedo e 2 px no
   mouse, toque a 20 px de um alvo isolado, arraste acima do limiar, pinça e
   escala da página. Exercitar vencimento entre seleção e confirmação, revisão
   superada, proposta, desfazer e troca de cenário quando aplicável.
6. **Testar degradação.** Conferir pausa na prévia, quadro estável em movimento
   reduzido, pausa após 20 s sem interação móvel e retomada. Forçar ausência de
   WebGL2, testar a decisão em 2D e repetir perda e restauração do contexto
   WebGL2. Verificar a primeira interação após restauro. Se a simulação de perda
   não estiver disponível, marcar o teste pendente.
7. **Emitir parecer.** Informar passou, falhou, não executado ou inaplicável com
   motivo e denominador por prova. Para cada falha registrar condição, resultado
   esperado e observado, evidência e correção mínima. Separar acordo com o
   contrato, revisão do `revisor-design`, `testar-mock` comercial e aprovação do
   Nobel. SwiftShader e viewport emulado deixam aparelho físico, bateria,
   compreensão e resultado de campo em aberto.

## Critérios de aceite

- [ ] Cobertura esperada, executada, inspecionada e pendente separadas.
- [ ] Para aprovação técnica, zero erro de console, runtime e GL, sem corte
      indevido.
- [ ] Imagens revisadas, estados confirmados, medições por quadro e backend.
- [ ] Gestos, fluxos, falhas, retorno e acessibilidade com evidência explícita.
- [ ] Limites do parecer e pendências de revisão declarados.

## Saída

Entregar ao Chief a matriz por variante, estado e backend, caminho da prova fora
do git, resultado de cada família de teste e correções por impacto na decisão.

## Falhas conhecidas

| Falha                                       | Resposta                                                                                                      |
| ------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| Canvas preto no headless Chrome             | Verificar flags `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`                          |
| Captura disparada antes do 1º frame         | Esperar sinal de render, domínio correto e projeção válida. Capturar também a transição                       |
| Pins sobrepostos em desktop ou celular      | Conferir primeiro quadro, transições CSS, prioridades e projeção. Preservar o alvo físico e deslocar o rótulo |
| Tabela com rolagem lateral em card estreito | Aplicar `table-layout: fixed; width: 100%` e `white-space: nowrap` em valores                                 |
