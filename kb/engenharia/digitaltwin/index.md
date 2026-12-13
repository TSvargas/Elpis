# Digital Twin e interfaces 3D

> **Propósito**: decidir se a representação espacial ajuda o operador, compor o
> cenário, construir a interface e testar a decisão e o custo.
>
> **Fonte**: decisões do Nobel em 09-12-2026 e 13-12-2026, estudo interno
> `digital-twin-orison` e tag `3d` em `~/Orison/Tatico/marketplace-design/`,
> revisões `446ecdb`, `cbe4026` e `a873351`. Canon na Ontology em código
> pendente.
>
> **Validado em**: 13-12-2026

## Onde começar

Leia a [referência rápida](quick-reference.md). Antes do motor, escreva o erro
que a vista espacial pode evitar e qual alternativa 2D permite verificar essa
hipótese. Um gêmeo pode ter vistas distintas. A tag `3d` identifica a coleção
Digital Twin de modelos demonstrativos do marketplace.

| Pergunta                                                             | Leitura                                                                        |
| -------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| Há uma decisão espacial? O que está sincronizado? Como medir adoção? | [Gêmeo digital e decisão](concepts/gemeo-digital-e-decisao.md)                 |
| Que elementos, relações e exceções precisam aparecer?                | [Selecionar elementos do cenário](patterns/selecionar-elementos-do-cenario.md) |
| Como montar a tela, definir estados e resolver dependências?         | [Arquitetura 3D na Web](concepts/arquitetura-3d-web.md)                        |
| O que dá forma à peça e o que se move?                               | [Modelagem procedural](concepts/modelagem-procedural-3d.md)                    |
| Como construir volumes, superfícies orgânicas e materiais?           | [Modelagem e materiais](patterns/modelagem-e-materiais-3d.md)                  |
| Como separar plano, fundo, apoio, seleção e risco?                   | [Iluminação e leitura](patterns/iluminacao-e-leitura-3d.md)                    |
| Como navegar, selecionar e recuperar contexto?                       | [Movimentação e interatividade](patterns/movimentacao-e-interatividade-3d.md)  |
| O que medir antes de otimizar ou encerrar?                           | [Otimização e auditoria WebGL2](patterns/otimizacao-e-auditoria-webgl2.md)     |

## Uso por agente

O `operador-design-3d` usa `tasks/engenharia/digitaltwin/` para projetar,
construir, otimizar e auditar. O `revisor-design` confere DS, uso e evidência de
forma independente. O `revisor-comercial` verifica o uso em mock neutro. A
[ponte comercial](../../comercial/design/patterns/usar-3d-em-pecas-e-demos.md)
orienta demos e peças. A norma visual e os estágios de evidência permanecem em
`kb/comercial/design/`.

## Fontes e limites

Consulte `marketplace listar --tag 3d` para a coleção atual e
`marketplace mostrar ID --json` para o contrato de montagem. Valem o
`AGENTS.md`, o `catalog.json` e a verificação do marketplace. Uma aprovação do
Nobel diz respeito ao produto visual. O cliente conserva o significado dos
dados, a autoridade sobre a operação e a validação de qualquer resultado de
campo.
