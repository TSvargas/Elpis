---
id: projetar-cena-3d
version: v1
executor: chief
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

# Projetar cena 3D

Analisa uma referência visual ou demanda operacional (com foco principal em
telas operacionais de engenharia e suporte à adaptação para demos e peças
comerciais) e produz a especificação técnica completa de uma interface 3D WebGL2
zero-dependência antes de qualquer código: arquétipo, hierarquia de modelagem
(macro/meso/micro), tabela de materiais procedurais, câmera e animações
semânticas, sincronia 2D↔3D, orçamentos de GPU/bundle e adaptação aos Design
Systems, superfícies e níveis de uso 1–3.

Origem: lições destiladas da construção e remodelagem v1→v3 das 4 interfaces da
tag `3d` em `~/Orison/Tatico/marketplace-design/` (commits `446ecdb` e
`cbe4026`, 09-12-2026), `kb/engenharia/design-3d/` e
`kb/comercial/design/patterns/usar-3d-em-pecas-e-demos.md`.

## Entradas

| Entrada | Origem | Obrigatória |
| --- | --- | --- |
| Referência visual (captura/print) ou problema operacional | Nobel ou Chief | sim |
| Domínio(s) e seletor desejado (ex.: 1 ou 2 cenários) | Briefing | sim |
| DS padrão, superfície alvo e níveis de uso (`[1, 2, 3]`) | Catálogo / briefing | sim |
| Finalidade e destino (tela operacional, demo/mock comercial, marketplace `rascunho` ou instância) | Quem conduz | sim |

## Pré-condições

- Consultar `marketplace buscar <termos>` e `marketplace listar --tag 3d` antes
  de propor interface nova; se um produto da prateleira já resolve o problema,
  recomendar reuso ou adaptação em vez de duplicar.
- Rodar `python3 scripts/comercial/sincronizar-design-system.py --todos` para
  conferir que as normas locais dos DS (`orison` e `cursor`) estão em dia.
- Ler na KB `design-3d`: `concepts/arquitetura-3d-web.md` e
  `concepts/modelagem-procedural-3d.md`; na KB `design`:
  `concepts/custo-de-design.md` e, quando houver uso comercial (demo, mock,
  deck ou site), `patterns/usar-3d-em-pecas-e-demos.md`.
- Garantir que o uso de 3D responde a uma incerteza espacial real (ou, no
  comercial, a uma demonstração de capacidade que uma imagem 2D não explica no
  mesmo tempo); sem função decisória clara, devolver recomendação de interface 2D.

## Execução

1. **Classificar arquétipo e justificativa espacial.** Escolher o arquétipo mais
   adequado entre os quatro validados (Maquete modular com Raio-X, Planta fabril
   com fluxos, Scanner estrutural SDF + Plexus, Diorama de ilhas em rede) ou
   justificar variação mínima. Explicitar que dado/decisão melhora com o 3D.
2. **Desenhar a hierarquia de modelagem (sem aspecto de blocos).** Especificar
   para cada objeto principal:
   - *Macro:* proporções reais (ou cânones de Loomis em anatomia), plataformas
     chanfradas, recuos, telhados/cúpulas.
   - *Meso:* articulações funcionais reconhecíveis (plataformas de torre,
     *pipe-racks*, pórticos U/H, cabos catenários, veículos *fastback*, ossos
     faciais e espaço negativo em órbitas).
   - *Micro:* atribuição de `matId` (`0..6`) no fragment shader e *Baked AO*.
3. **Definir movimentação, câmera e interatividade.** Declarar presets de
   câmera (`yaw`, `pitch`, `dist`, `tx`, `ty`, `tz`), limites seguros de
   `pitch`/`dist`, fator de compensação em retrato (`aspect < 1`), animações
   semânticas (fluxos, rotor GPU, varredura), estratégia de *picking* 1×1, lista
   de âncoras HTML projetadas (com espaçamento sem colisão) e atalhos Nível 3.
4. **Fixar orçamento de otimização e degradação.** Estabelecer metas explícitas
   (draw calls ≤ `18`, triângulos ≤ `10.000` ou vértices Plexus ≤ `4.000`,
   pasta ≤ `260 KB`, shadow map `1024²` em cache quando aplicável, fallback
   Canvas 2D e colapso em `prefers-reduced-motion`).
5. **Mapear variáveis do marketplace e adaptação comercial (se aplicável).**
   Detalhar como a tela responde a `orison` vs `cursor`, `dark` vs `light`,
   acentos (`orange`/`blue`/`green`), desktop (`1440×900`) vs celular (`390×844`
   com barra inferior) e níveis `1`, `2` e `3` (garantindo dados sintéticos
   rotulados `MOCK` e zero marca de terceiro). Quando a entrega alimentar uma
   demo comercial, mock neutro ou peça de venda, declarar também: estágio de
   evidência visível (`MOCK` ou `CAPABILITY`), roteiro de 1º clique em Nível 1
   sem jargão, enquadramento limpo para captura estática em propostas/decks e
   enquadramento do custo em horas do Founder (`testar-elemento-visual`).

## Critérios de aceite

- [ ] Reuso na tag `3d` conferido antes de propor criação.
- [ ] Justificativa espacial explícita; se fraca, recomendação 2D devolvida.
- [ ] Modelagem detalhada em 3 escalas (macro, meso, micro `aMat`) sem blocos puros.
- [ ] Câmera, compensação móvel, picking, âncoras e `reduced-motion` definidos.
- [ ] Orçamento de draw calls, geometria, tamanho e fallback 2D declarados.
- [ ] Cobertura completa de DS, temas, acentos, celular, níveis 1–3 e (quando comercial) estágio `MOCK`/`CAPABILITY` especificada.

## Saída

Especificação técnica enxuta em resposta ao Chief/Nobel (sem criar arquivos no
repositório), pronta para alimentar `tasks/engenharia/design-3d/construir-interface-3d.md`.

## Falhas conhecidas

| Falha | Resposta |
| --- | --- |
| 3D proposto apenas por estética decorativa | Devolver alternativa 2D e citar `custo-de-design` |
| Referência contém marca/texto de terceiro | Limpar domínio e rótulos antes do projeto |
| Cena excede orçamento de GPU no papel | Substituir detalhe geométrico por `aMat` no shader ou SDF/Plexus |
| Câmera sem plano para celular `390×844` | Definir compensação de `aspect < 1` e barra inferior antes de codar |
