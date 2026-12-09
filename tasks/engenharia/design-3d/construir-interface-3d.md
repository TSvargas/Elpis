---
id: construir-interface-3d
version: v2
executor: worker
perfil: profundo
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [operador-design-3d]
requires_tasks:
  - tasks/engenharia/design-3d/projetar-cena-3d.md
kb_domains: [design-3d, design]
effect: write
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Construir interface 3D

Implementa uma interface 3D autocontida em 7 arquivos (WebGL2 zero-dependência
com fallback Canvas 2D) a partir de especificação aprovada em `projetar-cena-3d`,
com foco principal em telas operacionais e suporte a adaptação para demos e
mocks comerciais, seguindo o contrato do Marketplace de Design (`orison`/`cursor`,
temas claro/escuro, acentos, desktop/celular e níveis 1–3), em status `rascunho`.

Origem: `~/Orison/Tatico/marketplace-design/AGENTS.md`,
`~/Orison/Tatico/marketplace-design/scripts/marketplace.py`,
`~/Orison/Tatico/marketplace-design/scripts/ponte.py` e as 4 interfaces
validadas da tag `3d` (commits `446ecdb` e
`cbe4026`, 09-12-2026); receitas em `kb/engenharia/design-3d/patterns/` e ponte
comercial em `kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md`.

## Entradas

| Entrada | Origem | Obrigatória |
| --- | --- | --- |
| Especificação de `projetar-cena-3d` | Chief / Nobel | sim |
| Destino exato (`produtos/interfaces/<id>/` ou pasta externa) e concessão de escrita | Quem conduz | sim |
| Catálogo `catalog.json` e cópia sincronizada dos DS | Hub e Elpis | sim |

## Pré-condições

- Concessão explícita de escrita para o destino (hub `marketplace-design` ou
  pasta de projeto fora do hub). Esta task não concede escrita por conta própria
  nem autoriza `git commit`, `git push`, edição do DS ou alteração de status para
  `aprovado`.
- Ler `AGENTS.md` do hub, `kb/engenharia/design-3d/patterns/modelagem-e-materiais-3d.md`,
  `kb/engenharia/design-3d/patterns/movimentacao-e-interatividade-3d.md`,
  `kb/engenharia/design-3d/patterns/otimizacao-e-auditoria-webgl2.md` e, quando
  adaptar para uso comercial, `kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md`.
- Conferir que a pasta destino não sobrescreve produto alheio sem autorização.
- Conferir ausência de marca, logo, nome ou dado confidencial de terceiro no
  briefing; dados de exemplo permanecem sintéticos e rotulados `MOCK`.

## Action Contract

- **Natureza:** escrita de engenharia local; não é Ontology Action
- **Alvo e mudança:** pasta autorizada da interface 3D (`produto.md`,
  `exemplo.json`, `dados.js`, `motor3d.js`, `interacoes.js`, `passos.js`,
  `index.html`) e, quando no hub, regeneração de `api/produtos/<id>.json` e
  pontes via `marketplace construir`
- **Execution principal:** o Nobel pela sessão autorizada; a identidade do
  agente não concede permissão de escrita
- **Right exigido:** EXECUTE sob concessão explícita de destino e escopo
- **Risk tier:** MEDIUM: arquivos locais reversíveis × API/pontes compartilhadas
  do hub; não altera DS, catálogo sem pedido nem publica
- **Writeback externo:** não; apenas filesystem local no destino concedido
- **Execução pelo tier:** MEDIUM: escopo e destino autorizados antes da escrita;
  produto permanece em `status: rascunho` até aprovação do Nobel
- **Side effects:** `marketplace construir` atualiza índice e JSON da API local;
  nenhum token do DS ou arquivo de produto paralelo é alterado
- **Postcondition:** 7 arquivos coerentes com o contrato, zero hex fixo, zero
  dependência externa, `marketplace verificar --produtos`, `construir` e
  `verificar` passando com 0 erro
- **Audit:** relatório na resposta ao Chief com paths criados/alterados, contagem
  de draw calls/tris/vértices, tamanho da pasta e saída literal dos gates
- **Reconciliação:** rodar `marketplace verificar --produtos`, `marketplace construir`
  e `marketplace verificar`, seguido de `tasks/engenharia/design-3d/auditar-interface-3d.md`

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. **Estruturar contrato e dados (`produto.md`, `exemplo.json`, `dados.js`).**
   Definir `niveis: [1, 2, 3]`, `tags: [3d, ...]`, `status: rascunho`,
   `evidencia: MOCK`, `ds_versao` do catálogo, limites de `campos` alinhados a
   `data-campo` e `exemplo.json`. Em `dados.js`, concentrar cenários, câmeras,
   âncoras 3D bem espaçadas e modelos de cálculo fechados.
2. **Construir motor WebGL2 v2+ (`motor3d.js`).** Implementar com zero
   dependência externa:
   - Leitor vivo de tokens CSS (`getComputedStyle` + `MutationObserver`);
   - Primitivas sofisticadas (macro/meso) ou SDF + Spatial Hash Plexus;
   - VBO intercalado de 32 bytes + `Uint16Array` + materiais procedurais `aMat`;
   - Fluxos batched em 1 draw call, arestas estáticas agrupadas, shadow map
     `1024²` em cache com PCF 4-tap Poisson (quando aplicável), picking Scissor
     1×1 em FBO `256²`, loop zero-GC, DPR adaptativo, `prefers-reduced-motion` e
     fallback Canvas 2D completo.
3. **Construir interações, Nível 1 e layout (`interacoes.js`, `passos.js`, `index.html`).**
   - Incluir `<script src="../../_ds/ds.js" data-ds="orison" data-niveis="1 2 3"></script>`,
     fallback `<noscript>` e `item.css`; zero `#hex` em CSS/style inline; zero
     `data-theme` fixo; zero `var(--token-inexistente)` (cuidado com template
     literals que confundam `ponte.py`).
   - Implementar projeção HTML `translate3d` para pins/hotspots (sem linhas SVG
     cruzando painéis), sincronia bidirecional 2D↔3D, telemetria `[data-stats-3d]`
     e drawer JSON no Nível 3, fluxo guiado sem jargão no Nível 1 e barra
     inferior do DS abaixo de `900 px`.
4. **Validar gates determinísticos do hub.** Quando no marketplace, executar
   `marketplace verificar --produtos`, `marketplace construir` e
   `marketplace verificar` (ou `python3 scripts/marketplace.py <cmd>`). Corrigir
   qualquer erro no escopo e devolver se o erro vier de arquivo alheio.
5. **Encaminhar para auditoria visual e gates independentes.** Acionar ou devolver
   ao Chief para `tasks/engenharia/design-3d/auditar-interface-3d.md` (capturas
   WebGL2), revisão independente do `revisor-design` (`testar-interface` /
   `testar-peca`) e, quando houver uso comercial (demo ou mock neutro), revisão
   do `revisor-comercial` (`testar-mock`).

## Critérios de aceite

- [ ] 7 arquivos completos, zero dependências externas e pasta ≤ `260 KB`.
- [ ] Zero `#hex`, zero marca de terceiro, `MOCK` explícito na superfície.
- [ ] Motor WebGL2 cumpre modelagem 3 escalas, `aMat`, fallback 2D e `reduced-motion`.
- [ ] Níveis 1, 2 e 3 e superfícies `1440×900` e `390×844` implementados.
- [ ] `marketplace verificar` passa com 0 erro; produto mantido em `rascunho`.

## Saída

Interface 3D criada no destino autorizado e relatório enxuto ao Chief com paths,
orçamentos estáticos e resultado dos gates, pronta para `auditar-interface-3d`.

## Falhas conhecidas

| Falha | Resposta |
| --- | --- |
| `ponte.py` acusa token quebrado por template literal | Usar array explícito de `var(--data-N)` ou ler via `getComputedStyle` |
| Aparência de blocos ou boneco simples na 1ª revisão | Aplicar `kb/engenharia/design-3d/patterns/modelagem-e-materiais-3d.md` (chanfros, `aMat`, SDF+Plexus) |
| Draw calls acima de 18 | Executar `tasks/engenharia/design-3d/otimizar-motor-3d.md` |
| Erro de gate em produto alheio no hub | Registrar path/causa e devolver ao Chief sem editar arquivo fora do escopo |
