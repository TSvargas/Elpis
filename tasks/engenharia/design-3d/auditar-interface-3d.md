---
id: auditar-interface-3d
version: v1
executor: worker
perfil: padrao
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [operador-design-3d]
requires_tasks: []
kb_domains: [design-3d, design]
effect: read
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Auditar interface 3D

Executa a auditoria técnica e visual de uma interface 3D em Chrome Headless
WebGL2 nas combinações de Design System, tema, acento, superfície e nível de
uso, coletando telemetria real da GPU, erros de console, overflow horizontal e
evidência visual fora do repositório git para subsidiar polimentos, a revisão do
`revisor-design` e a aprovação do Nobel.

Origem: protocolo de auditoria CDP Headless WebGL2 validado nas 4 interfaces da
tag `3d` em `~/Orison/Tatico/marketplace-design/` (commits `446ecdb` e
`cbe4026`, 09-12-2026) e `kb/engenharia/design-3d/patterns/otimizacao-e-auditoria-webgl2.md`.

## Entradas

| Entrada | Origem | Obrigatória |
| --- | --- | --- |
| ID(s) do(s) produto(s) 3D no marketplace ou URL local | Chief / Nobel | sim |
| Pasta temporária fora do git para salvar capturas PNG | Sessão / scratch | sim |
| Estados/modos extras a exercitar (ex.: 2º domínio, hora 19h, Raio-X) | Briefing | se houver |

## Pré-condições

- Chrome/Chromium com suporte WebGL2 headless (`--headless=new --enable-webgl
  --use-gl=angle --use-angle=swiftshader`) e Node.js disponíveis no ambiente.
- Pasta de saída das capturas **fora de qualquer repositório git** (conforme
  `AGENTS.md`: capturas de QA e renders não entram no git).
- Ler `kb/engenharia/design-3d/patterns/otimizacao-e-auditoria-webgl2.md` (e,
  quando auditar demo/mock comercial, `kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md`).
- Se o produto estiver no marketplace, conferir antes que `marketplace verificar`
  passa com 0 erro.

## Execução

1. **Servir a árvore estática em loopback (`127.0.0.1`, porta efêmera).** Nunca
   abrir via `file://` (evita bloqueio CORS de `fetch`/fontes/SVG sprite).
2. **Capturar a matriz mínima obrigatória via CDP:**
   - Desktop `1440×900` · `orison` escuro · Nível 2 ou 3 (vista padrão);
   - Desktop `1440×900` · `orison` claro · Nível 2 (contraste em fundo claro);
   - Desktop `1440×900` · `cursor` com acento (`orange`, `blue` ou `green`) ·
     Nível 3 (troca viva de tokens, barra de atalhos, telemetria e 2º modo/estado);
   - Celular `390×844` · `orison` escuro · Nível 2 (enquadramento portrait,
     barra inferior, controles sem corte) e Nível 1 (modo guiado).
3. **Coletar métricas programáticas em cada vista:**
   - Exceções JS (`Runtime.exceptionThrown`) e erros de console
     (`Console.messageAdded` nível `error`) — meta estrita: **0**;
   - Overflow horizontal (`scrollWidth > innerWidth + 1`) — meta estrita: **false**;
   - Telemetria `[data-stats-3d]` (`WebGL2` ativo, `draw calls ≤ 18`, tris/vértices, FPS).
4. **Inspecionar visualmente cada PNG gerado.** Verificar objetivamente:
   - Qualidade da modelagem (silhueta sofisticada, sem aspecto de blocos de
     montar ou boneco cilíndrico; proporções e materiais coerentes nos 2 temas);
   - Legibilidade e espaçamento de pins/hotspots (sem sobreposição de rótulos);
   - Ausência de linhas/elementos cruzando textos, tabelas com rolagem horizontal
     indesejada ou números quebrando em duas linhas;
   - Enquadramento limpo no celular `390×844` sem cortar controles nem cena;
   - Quando a tela atender demo, mock ou peça comercial: selo `MOCK` ou
     `CAPABILITY` visível, zero marca/logo de terceiro e frame estático limpo
     para recorte em deck ou proposta.
5. **Emitir parecer técnico objetivo.** Classificar cada vista como `APROVADA`
   ou `AJUSTAR` listando o defeito exato, arquivo/linha provável e correção
   recomendada; deixar explícito que auditoria visual não substitui o gate do
   `revisor-design`, o `testar-mock` do `revisor-comercial` (quando comercial)
   nem o teste com operador real no celular.

## Critérios de aceite

- [ ] Matriz mínima capturada fora do git, sem poluir o repositório.
- [ ] `0` erros de console/runtime e `0` overflow horizontal em todas as vistas.
- [ ] Telemetria WebGL2 real lida e comparada com os orçamentos da KB.
- [ ] Todas as imagens inspecionadas visualmente com achados objetivos listados.
- [ ] Limite declarado: auditoria técnica ≠ aprovação de produto nem teste de operador.

## Saída

Quadro resumido na resposta ao Chief/Nobel com tabela por vista (DS, tema,
nível, viewport, backend, draw calls, tris/vértices, erros, overflow, veredito
visual) e lista priorizada de ajustes, se houver.

## Falhas conhecidas

| Falha | Resposta |
| --- | --- |
| Canvas preto no headless Chrome | Verificar flags `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` |
| Captura disparada antes do 1º frame | Aguardar `≥ 850 ms` após navegação e `≥ 700 ms` após cliques de estado |
| Pins sobrepostos em desktop ou celular | Separar coordenadas `ancora`/`pos` em `dados.js` e re-capturar |
| Tabela com rolagem lateral em card estreito | Aplicar `table-layout: fixed; width: 100%` e `white-space: nowrap` em valores |
