# Design, apresentação e narrativa

> **Propósito**: como a Orison comunica e mostra decision/action loops com
> identidade própria e confiança proporcional à evidência, vindo da DR-09,
> segunda unidade do Bloco II: marca, interface operacional e evidência como
> camadas distintas; estágio de evidência em toda peça; mock honesto; Command
> Center como loop verificável; operador móvel; design como custo de adoption;
> narrativa decision-first; marca revisável até o Gate B. Reúne também as fontes
> de design da Palantir e da Orison e o terreno da revisão de marca. Não é
> redesign nem norma visual nova.
>
> **Fonte**: `~/Palantir/conversao/dr-09.md` (Bloco II, FECHADA em 29-10-2026
> por aprovação Founder após adversarial Opus; KIT-09 e DR-09 bruta auditados;
> captura de 29-10-2026; Notion `40878d0d08598119a503eb85ff75fd9e`). Canon no
> OrisonOS: pendente.
>
> **Validado em**: 30-10-2026

---

## Pergunta que a DR responde

Como comunicar e visualizar decision/action loops com identidade própria e
confiança proporcional à evidência, sem deixar a cor da marca esconder risk
tiers, o mock se passar por produção ou a densidade visual impedir o operador de
adotar?

Estado declarado na fonte: unidade encerrada sem implementação visual. Nenhuma
norma visual Orison foi alterada, nenhuma interface foi implementada, e o Gate B
continua futuro. Todos os compromissos são teóricos e sujeitos à Prova Real.

A adjudicação executiva: o Orison Design System atual é referência inicial
revisável, não identidade imutável. As referências da Palantir (marca,
Blueprint, Foundry e AIP, atlas visual) são insumo para a escolha futura do
Founder com a Elpis, inclusive para mudança substancial. A conversão preserva a
necessidade de semântica operacional, evidência e legibilidade móvel. Manter,
refinar ou substituir fica para a transferência aprofundada da pesquisa à Elpis;
o Gate não aprova redesign, token nem componente, e nada se importa sem avaliar
função e direitos. A Palantir não comprovou efeito da estética isolada em
confiança ou closing; a Orison torna os próprios limites e provas explícitos
quando existirem.

A adjudicação final: PASS, DR-09 fechada por aprovação Founder. Preservar os 114
EV e o Design System Atlas como insumos para a transferência à Elpis e a criação
dos itens de inteligência; DS e Motion atuais intactos só operacionalmente, não
como escolhas definitivas; nenhuma alteração canônica.

**Separação** (da fonte): marca ≠ estado; estado ≠ risco; autorização ≠
execução; reconciliação ≠ outcome; demo ≠ proof. No estágio atual são protocolos
de design, não afirmações sobre produto existente.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                            | O que cobre                            |
| ---------------------------------- | -------------------------------------- |
| `concepts/tres-camadas.md`         | MAP-A, estado e risco, PG-01           |
| `concepts/estagio-de-evidencia.md` | MAP-B, claims, mock, outcome, PG-02/04 |
| `concepts/narrativa.md`            | Voz proporcional, decision-first       |
| `concepts/marca-revisavel.md`      | MAP-D, baseline revisável, Gate B      |
| `concepts/command-center.md`       | MAP-C, reconciliação visível           |
| `concepts/operador-movel.md`       | Mobile, adoption, PG-03                |
| `concepts/custo-de-design.md`      | Custo de adoption, motion, PG-05, I/O  |

### Padrões (< 200 linhas cada)

| Arquivo                                 | O que cobre                        |
| --------------------------------------- | ---------------------------------- |
| `patterns/conduzir-revisao-de-marca.md` | Roteiro aberto da revisão de marca |

### Referências

| Arquivo                         | O que cobre                              |
| ------------------------------- | ---------------------------------------- |
| `quick-reference.md`            | DC-GC-09-001 a 020, gates, mapas         |
| `abertos-na-origem.md`          | Hipóteses, adiados, handoffs, recebidas  |
| `references/fontes.md`          | Manifesto de todas as fontes de design   |
| `references/atlas-palantir.md`  | Repertório Palantir por camada           |
| `references/baseline-orison.md` | DS Orison v4.7 vigente e a v3.0 anterior |
| `references/correspondencia.md` | Palantir × Orison e perguntas do Gate B  |
| `references/evidencias.md`      | Índice dos EV, VA, MC, CT e GP da bruta  |

Terreno da revisão de marca: `artefatos/decisoes-design.md`. Cartão de peça:
`artefatos/templates/design/peca.md`.

---

## Ordem de carregamento

| Nível             | Arquivos                  | Quando usar              |
| ----------------- | ------------------------- | ------------------------ |
| **Básico**        | `quick-reference.md`      | Primeira consulta        |
| **Intermediário** | o concept do tema         | Antes de aplicar um gate |
| **Avançado**      | `references/` e o pattern | Na revisão de marca      |

As references são longas e servem a consulta pontual: abra a seção que
interessa, não o arquivo inteiro.

---

## Uso por agente

| Agente                | Arquivos primários                 | Quando carrega        |
| --------------------- | ---------------------------------- | --------------------- |
| `revisor-design`      | quick-reference, concept, cartão   | Em cada gate da DR-09 |
| `revisor-comercial`   | `estagio-de-evidencia`             | Na `testar-mock`      |
| `revisor-implantacao` | `command-center`, `operador-movel` | Em adoption e outcome |

---

## Linguagem

Termos do programa usados neste domínio, com o estado no Léxico capturado em
19-10-2026 (`~/Palantir/fontes/lexico/`). CANDIDATO vale como linguagem de
análise, não como canon. NÃO TRADUZIDO aparece só como texto da fonte.

| Termo                          | Estado        | Uso aqui                        |
| ------------------------------ | ------------- | ------------------------------- |
| Action, authority              | TRADUZIDO     | Como na DR-03                   |
| conta / account                | TRADUZIDO     | Account, unidade comercial      |
| paid-first                     | TRADUZIDO     | Como na DR-07                   |
| workflow                       | TRADUZIDO     | Operational ou Execution        |
| mock demo                      | CANDIDATO     | Demonstração sintética rotulada |
| outcome, adoption, operator    | CANDIDATO     | Como nas DR-04 e DR-05          |
| production, write-back, State  | CANDIDATO     | Estágios e elos do loop         |
| bootcamp, offering, product    | CANDIDATO     | Só citados; product qualificado |
| capability                     | NÃO TRADUZIDO | Só como rótulo CAPABILITY da DR |
| semantic layer                 | NÃO TRADUZIDO | Só no termo candidato da DR-09  |
| sistema operacional da empresa | NÃO TRADUZIDO | Só citando a Palantir           |
| platform / plataforma          | REJEITADO     | Só citando a Palantir           |

Termos que a DR-09 indica ao Léxico como candidatos, sem adjudicação lexical:
operational semantic layer, evidence stage / claim stage e reconciliation
evidence (este, só depois de fechamento). Sem entrada no Léxico, ficam como
termos da fonte: brand container, risk tier, Command Center, teach-back, claim,
Brand v2. "Founder" é o Nobel.

---

## Dependências externas

- `kb/comercial/venda/` — o percurso da DR-07: mock neutro, paid-first,
  checkpoint de viabilidade e prova social.
- `kb/engenharia/ontologia/` — Action Contract, risk tier, authority e
  reconciliação (DR-03); a interface os mostra e não os decide.
- `kb/campo/implantacao/` — baseline, First Loop, adoption e outcome (DR-04).
- `kb/conselho/doutrina/` — categoria (DC-GA-024, ADIAR) e narrativa externa
  (DR-01).
- Handoffs da DR-09 e a recepção nas unidades anteriores:
  `artefatos/conversao/dr-09.md`.
