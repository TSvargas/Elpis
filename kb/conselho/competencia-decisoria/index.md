# Competência decisória

> **Propósito**: como a Orison concentra a execução em Founder + Elpis e
> distribui a legitimidade de cada decisão entre a Orison, o cliente e
> terceiros, vindo da DR-10, terceira unidade convertida do Bloco II: lista de
> decisões materiais no lugar de organograma; função, executor e authority
> separados; verificação independente sem dupla assinatura universal; release
> separado de Action; contrato de indisponibilidade do Founder; economia da
> divergência de versões; ownership e outcome do cliente. Registra decisões e
> as suas autoridades, não cargos.
>
> **Fonte**: `~/Palantir/conversao/dr-10.md` (Bloco II, FECHADA em 29-10-2026
> por aprovação Founder com adversarial Opus incorporado; KIT-10 e DR-10 bruta
> auditados; captura de 29-10-2026; Notion `40878d0d0859819f8271cc0b0fe00019`).
> Canon na Ontology em código: pendente.
>
> **Validado em**: 02-11-2026

---

## Pergunta que a DR responde

Como concentrar execução em Founder + Elpis e distribuir legitimidade
corretamente entre Orison e cliente, preservando accountability, não
circularidade, capacidade de SUSTAIN e direito de saída?

Escopo declarado na fonte: conversão teórica de mecanismos, sem novos cargos,
comitês, organograma, alteração de Elpis ou Connections, contracts, produto ou
páginas departamentais canônicas. A DR-11 consolida memória; a DR-12 dimensiona
custo; a DR-13 especifica segurança e authority; a DR-14 e o Gate B decidem
implementação.

A regra central: uma lista fechada de decisões materiais com owner, executor,
verificação independente quando necessária, fundamento, fallback e gatilho de
separação substitui um organograma prematuro. As regras de risco da Action do
Gate A continuam as mesmas (DC-GA-056); tool access e escrita via Elpis não
criam legitimidade.

A adjudicação final: PASS, DR-10 fechada com aprovação Founder e adversarial
Opus. O principal resultado é registrar decisões e as suas autoridades, não
cargos. Não reabrir o Gate A; não antecipar a DR-11.

**Limite da conversão** (DC-GC-10-020): as tasks e o cartão deste domínio
avaliam desenhos, evidências e lacunas; não implantam a política organizacional
descrita. Nenhum processo, contrato, campo obrigatório ou registro oficial nasce
daqui antes do Gate B.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                                  | O que cobre                      |
| ---------------------------------------- | -------------------------------- |
| `concepts/competencia-e-execucao.md`     | MAP-A, verificação, PG-01        |
| `concepts/release-e-action.md`           | MAP-B, DC-GA-056, tier, PG-02    |
| `concepts/indisponibilidade.md`          | MAP-C, ausência do Founder, PG-03 |
| `concepts/ownership-e-outcome.md`        | Outcome do cliente, PG-04        |
| `concepts/divergencia-de-versoes.md`     | MAP-D, versões, PG-05            |
| `concepts/organizacao-sem-organograma.md` | Echo/Delta/Dev, B2G, DC-020, I/O |

### Referências

| Arquivo                | O que cobre                                       |
| ---------------------- | ------------------------------------------------- |
| `quick-reference.md`   | DC-GC-10-001 a 020, gates, mapas                  |
| `abertos-na-origem.md` | Candidatos, adiados, handoffs, observações, recebidas |

Cartão de decisão material:
`artefatos/templates/competencia-decisoria/decisao-material.md`.

---

## Ordem de carregamento

| Nível             | Arquivos               | Quando usar              |
| ----------------- | ---------------------- | ------------------------ |
| **Básico**        | `quick-reference.md`   | Primeira consulta        |
| **Intermediário** | o concept do tema      | Antes de aplicar um gate |
| **Avançado**      | `abertos-na-origem.md` | Ao tocar pendência       |

---

## Uso por agente

O domínio não tem agente próprio (decisão do Nobel em 02-11-2026): cada gate
roda com o dono do objeto que ele testa.

| Agente                | Task                                       | Gate        |
| --------------------- | ------------------------------------------ | ----------- |
| `revisor-doutrina`    | `testar-decisao-material`                  | PG-GC-10-01 |
| `ontologista`         | `testar-release-action`                    | PG-GC-10-02 |
| `revisor-implantacao` | `testar-indisponibilidade`                 | PG-GC-10-03 |
| `revisor-implantacao` | `testar-atores`, `testar-outcome`,         | PG-GC-10-04 |
|                       | `testar-adoption` (itens 1 a 4)            |             |
| `revisor-arquitetura` | `testar-promocao` (itens 5 e 6)            | PG-GC-10-04 |
| `revisor-arquitetura` | `testar-divergencia-versoes`               | PG-GC-10-05 |

As quatro tasks novas ficam em `tasks/conselho/competencia-decisoria/`. O
domínio não assume a manutenção dos contracts da Ontology
(`kb/engenharia/ontologia/`) nem a memória futura da DR-11.

---

## Linguagem

Termos do programa usados neste domínio, com o estado no Léxico capturado em
19-10-2026 (`~/Palantir/fontes/lexico/`). CANDIDATO vale como linguagem de
análise, não como canon.

| Termo                                | Estado        | Uso aqui                      |
| ------------------------------------ | ------------- | ----------------------------- |
| authority / decision authority       | TRADUZIDO     | Authority Stack, DR-03        |
| Action, Function                     | TRADUZIDO     | Como na DR-03                 |
| paid-first                           | TRADUZIDO     | Como na DR-07                 |
| workflow                             | TRADUZIDO     | Operational ou Execution      |
| outcome, adoption, operator          | CANDIDATO     | Como nas DR-04 e DR-05        |
| Audit, Permission                    | CANDIDATO     | Registro e right técnico      |
| write-back, reuse                    | CANDIDATO     | Elo do loop; reuso por        |
|                                      |               | contrato                      |
| capability                           | NÃO TRADUZIDO | Só para dizer o que           |
|                                      |               | competência não é             |
| Echo, Delta, Dev; plataforma         | REJEITADO     | Só citando a Palantir         |

"Competência" é a palavra da fonte (MAP-GC-10-A: "de quem é a competência?") e
nomeia o subtópico; não é entrada do Léxico nem a capability da DR-05. Sem
entrada no Léxico, ficam como termos da fonte: decision rights, release, risk
tier, unavailability mode, tabletop, SLA, IRT, B2G. "Founder" é o Nobel.

---

## Dependências externas

- `kb/engenharia/ontologia/` — Action Contract, Authority Contract, risk tier
  (DC-GA-056) e reconciliação (DR-03).
- `kb/engenharia/ciclo-de-vida/` — Artifact Lifecycle, stewardship
  (DC-GA-119) e promoção contra N obrigações (DR-06 e Closure).
- `kb/campo/implantacao/` e `kb/campo/funcoes/` — atores, adoption, outcome e
  a fronteira cliente × Orison (DR-04 e DR-05).
- `kb/comercial/venda/` — paid-first e checkpoint de viabilidade (DR-07).
- `kb/conselho/doutrina/` — exceção doutrinária e ADMISSIBILITY (DR-01).
- Handoffs da DR-10 e a recepção nas unidades anteriores:
  `artefatos/conversao/dr-10.md`.
