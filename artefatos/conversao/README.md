# Conversão Palantir

Procedimento da conversão de `~/Palantir` para a Elpis. Este arquivo, os mapas
por unidade e as ferramentas de conversão são intermediários: saem ao fim da
conversão, junto com o ponteiro no `AGENTS.md`.

## Sequência

Converta uma unidade (DR ou Closure Check) por vez, na sequência do programa,
pela camada de criação. A DR-08 fica adiada por decisão do Nobel: o gate B2G
está distante; a fonte fica no Notion e em `~/Palantir` para conversão futura. A
próxima unidade é DR-11, com cuidado adicional na ficha, construção e revisão.
Mapa mestre: `kb/conselho/constituicao/concepts/arquitetura-transversal.md`.

## Regras

O Gate fechado governa: nenhum ID novo, reclassificação, lacuna preenchida por
inferência ou pendência encerrada. Inconsistência vira observação sobre a
origem. Só adjudicação que cita o ID encerra pendência recebida. O corpus é
estratégico e não vai a Worker restrito.

Cada unidade tem mapa em `artefatos/conversao/{unidade}.md`: uma linha por ID e
handoff, destino na Elpis relativo à raiz e canon futuro na Ontology em código.
Um ID pode ter vários destinos. A relação entre a fonte Palantir e o canon
ratificado segue a seção "Proveniência" de `artefatos/diretriz-de-criacao.md`.

## Por unidade

Ficha aprovada pelo Nobel, construção, cobertura por
`tasks/engenharia/conversao/verificar-cobertura.md` com 0 erro, revisão
adversarial de fidelidade pelo Codex, registro de ativos, commit e linha
"Implementação na Elpis" em `~/Palantir/README.md`. Marque termos do Léxico
(`~/Palantir/fontes/lexico/`) CANDIDATO ou NÃO TRADUZIDO onde aparecem;
qualifique sempre `workflow`.

## Exceção: design

Decisão do Nobel: `comercial/design` tem como fonte os Design Systems do
catálogo `~/Orison/Tatico/marketplace-design/catalog.json` (padrão institucional
`orison`), com cada `DESIGN.md` copiado em
`kb/comercial/design/references/systems/` e conferido por
`scripts/comercial/sincronizar-design-system.py --todos`. Versões, só no
catálogo. Não reintroduza ali DR-09 nem referências Palantir.
