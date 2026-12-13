---
id: construir-interface-3d
version: v3
executor: worker
perfil: profundo
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [operador-design-3d]
requires_tasks:
  - tasks/engenharia/digitaltwin/projetar-cena-3d.md
kb_domains: [digitaltwin, design]
effect: write
integrations: []
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Construir interface 3D

Implementa uma interface 3D em 7 arquivos locais (WebGL2 sem dependências
externas com fallback Canvas 2D) a partir de especificação aprovada em
`projetar-cena-3d`, com foco principal em telas operacionais e suporte a
adaptação para demos e mocks comerciais, seguindo o contrato do Marketplace de
Design (`orison`/`cursor`, temas claro/escuro, acentos, desktop/celular e níveis
1–3), em status `rascunho`.

Origem: `~/Orison/Tatico/marketplace-design/AGENTS.md`,
`~/Orison/Tatico/marketplace-design/scripts/marketplace.py`,
`~/Orison/Tatico/marketplace-design/scripts/ponte.py` e a coleção da tag `3d`
(revisões `446ecdb`, `cbe4026` e `a873351`). Consulte as receitas em
`kb/engenharia/digitaltwin/patterns/` e a ponte comercial em
`kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md`.

## Entradas

| Entrada                                                                             | Origem        | Obrigatória |
| ----------------------------------------------------------------------------------- | ------------- | ----------- |
| Especificação de `projetar-cena-3d`                                                 | Chief / Nobel | sim         |
| Destino exato (`produtos/interfaces/<id>/` ou pasta externa) e concessão de escrita | Quem conduz   | sim         |
| Catálogo `catalog.json` e cópia sincronizada dos DS                                 | Hub e Elpis   | sim         |

## Pré-condições

- Concessão explícita de escrita para o destino (hub `marketplace-design` ou
  pasta de projeto fora do hub). Esta task não concede escrita por conta própria
  nem autoriza `git commit`, `git push`, edição do DS ou alteração de status
  para `aprovado`.
- Exigir decisão favorável ao 3D na especificação. Uma saída 2D encerra o fluxo.
- Ler `AGENTS.md` do hub,
  `kb/engenharia/digitaltwin/concepts/arquitetura-3d-web.md`,
  `kb/engenharia/digitaltwin/patterns/iluminacao-e-leitura-3d.md`,
  `kb/engenharia/digitaltwin/patterns/modelagem-e-materiais-3d.md`,
  `kb/engenharia/digitaltwin/patterns/movimentacao-e-interatividade-3d.md`,
  `kb/engenharia/digitaltwin/patterns/otimizacao-e-auditoria-webgl2.md` e,
  quando adaptar para uso comercial,
  `kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md`.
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
  do hub. Não altera DS, auxiliar compartilhado, catálogo sem pedido nem publica
- **Writeback externo:** não; apenas filesystem local no destino concedido
- **Execução pelo tier:** MEDIUM: escopo e destino autorizados antes da escrita;
  produto permanece em `status: rascunho` até aprovação do Nobel
- **Side effects:** `marketplace construir` atualiza índice e JSON da API local.
  nenhum token do DS ou arquivo de produto paralelo é alterado
- **Postcondition:** 7 arquivos coerentes com o contrato, zero hex fixo, zero
  dependência externa, `marketplace verificar --produtos`, `construir` e
  `verificar` passando com 0 erro
- **Audit:** relatório na resposta ao Chief com paths criados/alterados,
  contagem de draw calls/tris/vértices, tamanho da pasta e saída literal dos
  gates
- **Reconciliação:** rodar `marketplace verificar --produtos`,
  `marketplace construir` e `marketplace verificar`, seguido de
  `tasks/engenharia/digitaltwin/auditar-interface-3d.md`

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. **Estruturar contrato e dados (`produto.md`, `exemplo.json`, `dados.js`).**
   Definir `niveis: [1, 2, 3]`, `tags: [3d, ...]`, `status: rascunho`,
   `evidencia: MOCK`, `ds_versao` do catálogo, limites de `campos` alinhados a
   `data-campo` e `exemplo.json`. Em `dados.js`, concentrar cenários, câmeras,
   âncoras e cálculos. Em `produto.md` registrar os elementos do cenário,
   relações, limites, hipótese, comparador 2D e erro a observar. Usar os mesmos
   IDs, unidades e revisão para a lista, o corte e o modelo. Derivar medidas do
   inventário, sem usar deslocamentos visuais de inspeção. Manter hipótese
   separada da referência. Revalidar alvo e validade antes da proposta local.
   Bloquear com motivo, permitir restaurar e desfazer.
2. **Construir o motor.** Definir hierarquia de peças e pivôs, silhueta,
   encaixes, materiais, iluminação e câmera em `motor3d.js`. Ler tokens vivos do
   DS. Aplicar o layout de atributos e a estratégia de seleção adequados à cena.
   Preservar as quinas, oclusões, camadas e referências dos marcadores. Se usar
   `produtos/_3d/cena.js`, carregar antes do motor e conferir a dependência
   declarada na API e nas instruções de montagem. Testar pausa, restauração de
   contexto e alternativa Canvas 2D.
3. **Construir interações, Nível 1 e layout (`interacoes.js`, `passos.js`,
   `index.html`).**
   - Incluir
     `<script src="../../_ds/ds.js" data-ds="orison" data-niveis="1 2 3"></script>`,
     fallback `<noscript>` e `item.css`; zero `#hex` em CSS/style inline; zero
     `data-theme` fixo; zero `var(--token-inexistente)` (cuidado com template
     literals que confundam `ponte.py`).
   - Implementar projeção HTML `translate3d` para pins/hotspots (sem linhas SVG
     cruzando painéis), sincronia bidirecional 2D↔3D, telemetria
     `[data-stats-3d]` e drawer JSON no Nível 3, fluxo guiado sem jargão no
     Nível 1 e barra inferior do DS abaixo de `900 px`.
   - Priorizar a seleção nos rótulos, inclusive no primeiro quadro. Oferecer
     clique simples e teclado pela lista. Testar tremor, arraste, pinça, raio de
     toque, movimento reduzido, pausa móvel e retomada. O mesmo cenário alimenta
     os níveis e o caminho sem WebGL2.
4. **Validar gates determinísticos do hub.** Quando no marketplace, executar
   `marketplace verificar --produtos`, `marketplace construir` e
   `marketplace verificar` (ou `python3 scripts/marketplace.py <cmd>`). Corrigir
   qualquer erro no escopo e devolver se o erro vier de arquivo alheio.
5. **Encaminhar para auditoria visual e gates independentes.** Devolver ao Chief
   para `tasks/engenharia/digitaltwin/auditar-interface-3d.md` (capturas
   WebGL2), revisão independente do `revisor-design` (`testar-interface` /
   `testar-peca`) e, quando houver uso comercial (demo ou mock neutro), revisão
   do `revisor-comercial` (`testar-mock`).

## Critérios de aceite

- [ ] 7 arquivos completos, zero dependências externas e pasta ≤ `260 KB`.
- [ ] Zero `#hex`, zero marca de terceiro, `MOCK` explícito na superfície.
- [ ] Geometria, luz, movimento reduzido, recuperação e caminho 2D conferidos.
- [ ] Mesmo objeto, restrições e reversão em lista, cena e fluxo guiado.
- [ ] Instruções e dependências locais coincidem com as efetivamente usadas.
- [ ] Níveis 1, 2 e 3 e superfícies `1440×900` e `390×844` implementados.
- [ ] No hub, `marketplace verificar` passa com 0 erro e o produto segue em
      `rascunho`.

## Saída

Interface 3D criada no destino autorizado e relatório enxuto ao Chief com paths,
orçamentos estáticos e resultado dos gates, pronta para `auditar-interface-3d`.

## Falhas conhecidas

| Falha                                                | Resposta                                                                                                |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `ponte.py` acusa token quebrado por template literal | Usar array explícito de `var(--data-N)` ou ler via `getComputedStyle`                                   |
| Aparência de blocos ou boneco simples na 1ª revisão  | Aplicar `kb/engenharia/digitaltwin/patterns/modelagem-e-materiais-3d.md` (chanfros, `aMat`, SDF+Plexus) |
| Draw calls acima de 18                               | Executar `tasks/engenharia/digitaltwin/otimizar-motor-3d.md`                                            |
| Erro de gate em produto alheio no hub                | Registrar path/causa e devolver ao Chief sem editar arquivo fora do escopo                              |
