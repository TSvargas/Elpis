# Design, apresentação e narrativa

> **Propósito**: como a Orison se mostra, do logo à tela do operador. Reúne a
> norma visual vigente, o Orison Design System v4.7, e as regras de como uma
> peça ou uma interface mostra decisões e evidência: marca separada de estado,
> risco e evidência; estágio de evidência em toda peça; narrativa que abre pela
> decisão do cliente; teste com operador no celular; design como custo de
> adoption.
>
> **Fonte**: `references/design-system.md`, cópia literal do `DESIGN.md` v4.7.0
> do repositório `~/Orison/Tatico/designSystem/` (aprovado pelo Nobel em
> 06-11-2026; implementação em `src/tokens/tokens.css` e
> `src/tokens/motion-tokens.css`). As regras de evidência, narrativa e teste com
> operador são regras próprias da Orison, mantidas pelo Nobel em 07-11-2026 ao
> estipular o DS v4.7. Canon no OrisonOS: pendente.
>
> **Validado em**: 07-11-2026

---

## Como esta KB se relaciona com o DS

O repositório do DS é a fonte. Lá ficam o site, os tokens, os ícones, o logo e o
`DESIGN.md`; se o código e o documento divergirem, o código vence. Esta KB
guarda uma cópia literal do `DESIGN.md` e destila dele o que os agentes da Elpis
precisam para revisar peças, interfaces e elementos visuais.

A cópia se confere e se atualiza por script:

```bash
python3 scripts/comercial/sincronizar-design-system.py           # confere
python3 scripts/comercial/sincronizar-design-system.py --copiar  # atualiza
```

Toda task de design confere a cópia antes de citar a norma. Mudança visual nova
não nasce aqui: segue o roteiro `patterns/mudar-o-design-system.md`, com rodada
de aprovação no repositório do DS.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                            | O que cobre                              |
| ---------------------------------- | ---------------------------------------- |
| `concepts/identidade.md`           | Logo, crimson, dois temas, peças         |
| `concepts/tres-camadas.md`         | Marca ≠ estado ≠ risco ≠ evidência       |
| `concepts/estagio-de-evidencia.md` | Estágios, claims, outcome, demo honesta  |
| `concepts/loop-visivel.md`         | Bancada, cadeia de estado, falha aberta  |
| `concepts/operador-movel.md`       | Regras móveis do DS e teste com operador |
| `concepts/custo-de-design.md`      | Custo de adoption, movimento, reuso      |
| `concepts/narrativa.md`            | Decision-first, voz proporcional à prova |

### Padrões (< 200 linhas cada)

| Arquivo                             | O que cobre                          |
| ----------------------------------- | ------------------------------------ |
| `patterns/mudar-o-design-system.md` | Do pedido à rodada, ao código e à KB |

### Referências

| Arquivo                       | O que cobre                        |
| ----------------------------- | ---------------------------------- |
| `quick-reference.md`          | A norma numa página, gates e tasks |
| `references/design-system.md` | `DESIGN.md` v4.7.0, cópia literal  |

Cartão de peça: `artefatos/templates/design/peca.md`.

---

## Ordem de carregamento

| Nível             | Arquivos                      | Quando usar              |
| ----------------- | ----------------------------- | ------------------------ |
| **Básico**        | `quick-reference.md`          | Primeira consulta        |
| **Intermediário** | o concept do tema             | Antes de aplicar um gate |
| **Avançado**      | `references/design-system.md` | Valor exato, componente  |

O `design-system.md` é longo (cerca de 870 linhas, com os tokens no
frontmatter): abra a seção que interessa, não o arquivo inteiro.

---

## Uso por agente

| Agente                | Arquivos primários               | Quando carrega         |
| --------------------- | -------------------------------- | ---------------------- |
| `revisor-design`      | quick-reference, concept, cartão | Em cada task de design |
| `revisor-comercial`   | `estagio-de-evidencia`           | Na `testar-mock`       |
| `revisor-implantacao` | `loop-visivel`, `operador-movel` | Em adoption e outcome  |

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
- Canon no OrisonOS: pendente.

---

## Outros consumidores do sistema visual

- **Terminal e diagramas:** `~/dotfiles/docs/visualization.md` ainda descreve a
  v3.0 (fundo `#0a0a0a`), e o Kitty usa a paleta grafite. Divergência conhecida,
  a resolver no dotfiles.
- **OrisonOS:** o tema Obsidian Orison usa o crimson `#8b1a1a` como
  negative/high, o que o DS v4 proíbe. Só leitura daqui.
- **Logos:** v2 em `~/Orison/Tatico/logos/v2-neutro/` (PNG, favicons e SVG
  mestres), gerados por `exploracao/logo/gerador/` do DS; a v1 continua na raiz
  da pasta.
- **Skills:** `criativo-estatico-orison` produz anúncios a partir de um
  `DESIGN.md`; o da Orison é o v4.7.
- **Versão anterior:** a v3.0 (Cormorant, crimson como ação, Motion System com
  hero 3D, voz no DS) está só na tag `ds-v3.0` do repositório do DS e não volta
  sem decisão do Nobel.

---

## Dependências externas

- `kb/comercial/venda/` — mock neutro, paid-first, checkpoint de viabilidade e
  prova social.
- `kb/engenharia/ontologia/` — Action Contract, risk tier, authority e
  reconciliação: a interface os mostra e não os decide.
- `kb/campo/implantacao/` — baseline, First Loop, adoption e outcome.
- `kb/conselho/doutrina/` — categoria (DC-GA-024, adiada) e narrativa externa.
