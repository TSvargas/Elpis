# Design, apresentação e narrativa

> **Propósito**: como a Orison se mostra, do logo à tela do operador. Reúne a
> norma visual vigente, o Orison Design System, conforme o catálogo de design
> (~/Orison/Tatico/marketplace-design/catalog.json), e as regras de como uma
> peça ou uma interface mostra decisões e evidência: marca separada de estado,
> risco e evidência; estágio de evidência em toda peça; narrativa que abre pela
> decisão do cliente; teste com operador no celular; design como custo de
> adoption.
>
> **Fonte**: catálogo `~/Orison/Tatico/marketplace-design/` (`catalog.json`),
> com a norma institucional padrão em `references/design-system.md` e
> `references/systems/orison.md` (`DESIGN.md` v4.9.0 de
> `~/Orison/Tatico/marketplace-design/sistemas/orison/`, base aprovada em
> 06-11-2026, logo v3 em 27-11-2026 e F17 em 27 e 28-11-2026) e os sistemas
> abstraídos por superfície em `references/systems/` (`cursor.md` v1.1.0,
> aprovação da v1.0.0 após R01 em 27-11-2026, acentos R02 em 28-11-2026). As
> regras de evidência, narrativa e teste com operador são próprias da Orison e
> transversais a todo sistema. Canon na Ontology em código: pendente.
>
> **Validado em**: 13-12-2026 (ponte Digital Twin, `a873351`)

---

## Como esta KB se relaciona com os Design Systems

O repositório `~/Orison/Tatico/marketplace-design/` é a fonte; os sistemas ficam
em `sistemas/{id}/`. Em cada sistema, se o código (`src/tokens/tokens.css`) e o
`DESIGN.md` divergirem, o código vence. Esta KB guarda as cópias literais dos
`DESIGN.md` para consulta local dos agentes e destila as regras transversais da
Orison.

Exceção à conversão Palantir, decidida pelo Nobel: esta KB não recebe DR-09 nem
referências Palantir. A fonte é só o catálogo, e a versão de cada sistema vale
pelo catálogo.

As cópias se conferem e se atualizam por script a partir do `catalog.json`:

```bash
python3 scripts/comercial/sincronizar-design-system.py                    # confere o padrão (orison)
python3 scripts/comercial/sincronizar-design-system.py --todos            # confere todo o catálogo
python3 scripts/comercial/sincronizar-design-system.py --todos --copiar   # atualiza todo o catálogo
python3 scripts/comercial/sincronizar-design-system.py --listar           # lista sistemas registrados
```

Toda task de design confere a cópia antes de citar a norma. Mudança visual nova
ou entrada de novo sistema segue `patterns/mudar-o-design-system.md`.

## Marketplace de peças prontas

O catálogo registra `marketplace` e `systems`. A tela estática, servida por
`marketplace abrir`, lê a API. `index.html` leva aos DS e aos produtos; o
backend `marketplace` permite buscar sem navegar pela vitrine. Antes de desenhar
peça nova, consultar `marketplace buscar <termos>` e `marketplace mostrar <id>`
ou `marketplace mostrar "Nome do produto"`. O manifesto `produto.md` governa os
campos e limites; o exemplo é MOCK, não dado da conta.

A ordem é norma do DS, produto da prateleira e instância. Copiar a pasta do
produto para o destino indicado por quem conduz, fora do marketplace
(DC-GA-145). Departamento só no conteúdo ou nas etiquetas do hub, nunca em path
ou campo departamental. O contrato completo e os gates do marketplace estão no
`AGENTS.md` do hub; a referência técnica fica em
`kb/engenharia/arquitetura/references/consumir-design-systems.md`.

`tasks/comercial/design/montar-peca.md`, do `arquiteto-ativos`, prepara a
instância e a conferência de claims; o `revisor-design` recebe a entrega para o
gate independente `testar-peca`. Sem dado, usar `SEM EVIDÊNCIA`, nunca analogia.
Produto novo segue `tasks/elpis/criacao/abstrair-ativo-de-design.md`, também do
`arquiteto-ativos`; fica `rascunho` até decisão do Nobel.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                            | O que cobre                                   |
| ---------------------------------- | --------------------------------------------- |
| `concepts/identidade.md`           | Logo, crimson, dois temas, peças              |
| `concepts/catalogo-de-sistemas.md` | Norma institucional (`orison`) vs. abstrações |
| `concepts/tres-camadas.md`         | Marca ≠ estado ≠ risco ≠ evidência            |
| `concepts/estagio-de-evidencia.md` | Estágios, claims, outcome, demo honesta       |
| `concepts/loop-visivel.md`         | Bancada, cadeia de estado, falha aberta       |
| `concepts/operador-movel.md`       | Regras móveis do DS e teste com operador      |
| `concepts/custo-de-design.md`      | Custo de adoption, movimento, reuso           |
| `concepts/narrativa.md`            | Decision-first, voz proporcional à prova      |

### Padrões (< 200 linhas cada)

| Arquivo                                | O que cobre                                                   |
| -------------------------------------- | ------------------------------------------------------------- |
| `patterns/mudar-o-design-system.md`    | Mudança no DS vigente e registro no catálogo                  |
| `patterns/usar-3d-em-pecas-e-demos.md` | Adaptação comercial de telas 3D (demos, mocks, decks e sites) |

### Referências

| Arquivo                        | O que cobre                                         |
| ------------------------------ | --------------------------------------------------- |
| `quick-reference.md`           | A norma numa página, catálogo, gates e tasks        |
| `references/design-system.md`  | `DESIGN.md` v4.9.0 (`orison`), cópia canônica       |
| `references/systems/orison.md` | Espelho no catálogo multi-sistema (`orison` v4.9.0) |
| `references/systems/cursor.md` | `DESIGN.md` v1.1.0 (`cursor` · Terminal, CLI & AI)  |

Cartão de peça: `artefatos/templates/design/peca.md`.

---

## Ordem de carregamento

| Nível             | Arquivos                     | Quando usar              |
| ----------------- | ---------------------------- | ------------------------ |
| **Básico**        | `quick-reference.md`         | Primeira consulta        |
| **Intermediário** | o concept do tema            | Antes de aplicar um gate |
| **Avançado**      | `references/systems/{id}.md` | Valor exato, componente  |

As normas são longas, com tokens no frontmatter. Identifique o DS da superfície
no catálogo e abra só a seção correspondente em `references/systems/{id}.md`;
`references/design-system.md` é o alias do Orison.

---

## Uso por agente

| Agente                | Arquivos primários                                                    | Quando carrega                              |
| --------------------- | --------------------------------------------------------------------- | ------------------------------------------- |
| `revisor-design`      | quick-reference, concept, cartão                                      | Em cada task de design                      |
| `operador-design-3d`  | `patterns/usar-3d-em-pecas-e-demos.md` + `kb/engenharia/digitaltwin/` | Telas 3D operacionais e adaptação comercial |
| `revisor-comercial`   | `estagio-de-evidencia`, `usar-3d-em-pecas-e-demos`                    | Na `testar-mock` (2D e 3D)                  |
| `revisor-implantacao` | `loop-visivel`, `operador-movel`                                      | Em adoption e outcome                       |

---

## Pendências

- Teste com operador real no celular: nenhuma tela do DS foi testada com um
  operador de PME no aparelho dele. As regras móveis do DS não substituem o
  teste (`concepts/operador-movel.md`).
- Prova Real: nada do DS é produto implementado num loop de cliente.
- Textos das peças de marca: provisórios no DS; a redação final e os arquivos de
  entrega (PNG, PDF) estão por fazer.
- Registro versionado de claims, mocks e consentimento: não existe; hoje há só o
  cartão de peça. A memória institucional que o abrigaria espera a DR-11.
- Canon na Ontology em código: pendente.

---

## Outros consumidores do sistema visual

- **Ambiente:** `~/dotfiles/docs/theme.md` descreve `theme --palantir` (DS
  Orison), `--cursor` (última variante; laranja na primeira seleção) e
  `--cursor-orange|blue|green`. `theme/gerar.py` lê tokens pelo catálogo e
  `theme/temas.toml`; não duplicar paletas na Elpis.
- **Logo v3:** `~/Orison/Tatico/logos/v3/`; "Orison" em Geist 500, caixa baixa
  com O maiúsculo; descritor "AI Engineering" em Geist 400 nos usos previstos.
- **F17:** código, terminal, agentes, editor e documentação do cursor no design
  original do Orison; decisões em `sistemas/orison/docs/fusao-palantir.md`.
  Inclui unidades, seção Movimento, fontes OFL auto-hospedadas e vitrine
  autocontida `dist/showcase.html`. Não muda o sistema padrão.
- **Skills:** consumidores de `DESIGN.md` devem receber o sistema e a versão
  escolhidos no catálogo, com a cópia conferida.
- **Versão anterior:** a v3.0 (Cormorant, crimson como ação, Motion System com
  hero 3D, voz no DS) está só na tag `ds-v3.0` do repositório do DS e não volta
  sem decisão do Nobel.

---

## Dependências externas

- `kb/engenharia/digitaltwin/` — Digital Twin e interfaces 3D sob o
  `operador-design-3d`. Cobre decisão, validade, seleção de elementos,
  modelagem, luz, movimento, interação, otimização e auditoria.
- `kb/comercial/venda/` — mock neutro, paid-first, checkpoint de viabilidade e
  prova social.
- `kb/engenharia/ontologia/` — Action Contract, risk tier, authority e
  reconciliação: a interface os mostra e não os decide.
- `kb/campo/implantacao/` — baseline, First Loop, adoption e outcome.
- `kb/conselho/doutrina/` — categoria (DC-GA-024, adiada) e narrativa externa.
