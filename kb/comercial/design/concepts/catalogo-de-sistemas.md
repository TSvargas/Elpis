# Catálogo de Design Systems

> **Propósito**: escolher a norma por superfície e incorporar sistemas futuros
> sem diluir a identidade nem as regras de prova.
>
> **Confiança**: 0.90
>
> **Fonte**: `~/Orison/Tatico/marketplace-design/catalog.json` e `README.md`,
> `sistemas/cursor/docs/rodadas.md` (R01, 27-11-2026; R02, 28-11-2026),
> `~/Orison/Tatico/marketplace-design/sistemas/orison/docs/fusao-palantir.md` (F17), cópias locais
> `references/systems/`, `~/dotfiles/docs/theme.md` (T01 e R02) e `AGENTS.md` do
> hub de Design Systems (marketplace, 28-11-2026).
>
> **Validado em**: 28-11-2026

## Sistemas registrados e escolha

O catálogo é a fonte dos ids, versões, caminhos, superfícies e sistema padrão.
Todos os sistemas ficam em `marketplace-design/sistemas/{id}/`, inclusive
`orison`. Consulte o catálogo antes de citar versões.

| ID       | Versão conferida | Uso                                                            |
| -------- | ---------------- | -------------------------------------------------------------- |
| `orison` | 4.9.0            | Padrão institucional, produto, marca, propostas, decks e mocks |
| `cursor` | 1.1.0            | Terminal, CLI, agentes, editor, diffs e documentação técnica   |

Sem escolha registrada para a superfície, vale o padrão `orison`. O cursor é um
sistema da Orison abstraído do Cursor, aprovado pelo Nobel após a R01 em
27-11-2026; a R02 trouxe três acentos em 28-11-2026. A captura técnica informa a
abstração; não constitui aprovação. Seu catálogo inclui produto operacional, mas
isso não troca o padrão institucional sem decisão explícita.

## O que muda por sistema

O Orison mantém neutros frios, ação azul, Montserrat na interface, Hanken nos
títulos de marca e o filete crimson só na marca. A F17 trouxe os padrões de
código, terminal, agentes, editor e documentação do cursor revestidos no design
original do Orison, conforme `sistemas/orison/docs/fusao-palantir.md`. Inclui
unidades, seção Movimento, fontes OFL auto-hospedadas e vitrine autocontida.

O cursor usa papel quente e obsidiana, botão principal em tinta invertida, Geist
na interface, JetBrains Mono no código e terminal, fontes OFL auto-hospedadas,
sintaxe e ANSI derivadas da origem. Geometria, iconografia e movimento seguem
sua norma; não aplicar Montserrat nem ação azul do Orison como requisitos do
cursor.

Acentos cursor: laranja padrão, azul e verde. No escuro, o sinal laranja é
`#ff9159`, mais claro que o anterior. Seleção por `data-accent="blue"` ou
`"green"`, inclusive em trecho da página; sem atributo vale laranja. Mudam
sinal, foco, link, cursor, seleção e série em foco; superfícies, status,
sintaxe, ANSI e séries categóricas permanecem. Consulte os tokens para valores.

## Marca e invariantes

Ambos usam o logo v3 da Orison: "Orison" em Geist 500, caixa baixa com O
maiúsculo, em contorno; descritor "AI Engineering" em Geist 400 nos usos
previstos. Arquivos em `~/Orison/Tatico/logos/v3/`; nunca redesenhar nem copiar
logo ou fonte proprietária da referência estudada.

Estágio de evidência explícito (`CAPABILITY`, `MOCK`, `LIVE`, `ADOPTED`,
`OUTCOME`), estado separado de risco e reconciliação separada de outcome valem
em todos os sistemas. Contraste de texto ≥ 4,5:1 e controle/foco ≥ 3:1, dois
temas e movimento reduzido passam pelos gates do sistema escolhido. A vitrine
não prova uso nem resultado no cliente.

## Consumo e extensibilidade

Cada sistema entrega `DESIGN.md`, `tokens.css`, `motion-tokens.css`, export
DTCG, `verify-system.mjs`, unidades e vitrine. O código vence o documento; a
Elpis espelha a norma por script em `references/systems/{id}.md`. O Orison tem
também o alias `references/design-system.md`. Quem conduz confere com
`python3 scripts/comercial/sincronizar-design-system.py --sistema <id>`.

Sistema novo segue captura com evidência, destilação e rodada geral única no
repositório do DS antes da implementação no molde. Depois de aprovado e
verificado, entra em `catalog.json`, sincroniza pelo script e ganha tema por
entrada em `~/dotfiles/theme/temas.toml`, geração e conferência das paletas. O
método está em `tasks/elpis/criacao/abstrair-design-system.md`; mudanças
incrementais seguem
[mudar o design system](../patterns/mudar-o-design-system.md).

O ambiente consome os tokens pelo catálogo, via `theme/gerar.py`.
`theme --palantir` corresponde ao Orison; `theme --cursor` retoma a última
variante, laranja no primeiro uso. `theme --cursor-orange`, `--cursor-blue` e
`--cursor-green` escolhem explicitamente. Configurar tema exige escopo no
dotfiles; revisar design na Elpis não concede essa escrita.

## Marketplace e instância

O catálogo distingue `systems` (norma) e `marketplace` (produtos). A tela
estática `index.html` lê a API servida por `marketplace abrir`; o CLI usa
`~/Orison/Tatico/marketplace-design/scripts/marketplace.py`. `construir` gera a API e pontes. Antes de desenhar peça
nova, buscar por função com `marketplace buscar <termos>` e ler o produto com
`marketplace mostrar <id>` ou `marketplace mostrar "Nome do produto"`; em caso de
ambiguidade, usar o id exato. `listar`, `buscar` e `mostrar` aceitam `--json`.

Reusar produto adequado respeitando `produto.md`: campos e limites, `ds`, `ds_versao`,
formato, status, origem e instruções. `index.html` compõe classes do DS e
`exemplo.json` é MOCK. A aprovação do produto não prova os claims da instância.
Produtos de navegação da categoria `design-systems` não são necessariamente peças
montáveis. O contrato completo fica no `AGENTS.md` do hub.

A pasta é `produtos/<categoria>/<id>/`; departamento só no conteúdo ou em
etiquetas, nunca em path nem em campo departamental. A instância fica fora do
marketplace, no destino indicado por quem conduz (DC-GA-145). Preencher só os
campos permitidos com fontes da conta; ausências recebem `SEM EVIDÊNCIA`, nunca
analogia ou número do exemplo. Resolver os recursos do DS no destino e devolver
a peça ao `revisor-design` para `testar-peca`.

Montagem: `tasks/comercial/design/montar-peca.md`. Produto novo:
`tasks/elpis/criacao/abstrair-ativo-de-design.md`. Ambos são mantidos pelo
`arquiteto-ativos`, preservando a revisão somente de leitura do
`revisor-design`. Sem produto adequado, propor abstração; sem componente adequado,
voltar ao DS por rodada. Não redesenhar token ou componente no produto.

## Relacionados

- [Identidade](identidade.md) — logo e marca institucional.
- [Estágio de evidência](estagio-de-evidencia.md) — prova transversal.
- Consumo no código:
  `kb/engenharia/arquitetura/references/consumir-design-systems.md`.
