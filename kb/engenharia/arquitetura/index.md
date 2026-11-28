# Arquitetura

> **Propósito**: a arquitetura funcional mínima da Orison, vinda da DR-02 do
> Gate A: sistema convergente, loop funcional, lógica e IA, composição vertical,
> promoção, tipo e ciclo de vida, nomes e fronteiras.
>
> **Fonte**: `~/Palantir/conversao/dr-02.md` (fechada no Gate A em 28-09-2026
> após revisão Founder + adversarial; Notion
> `3e978d0d0859817e9bf5f9db88393ca1`). Canon na Ontology em código: pendente.
>
> **Validado em**: 20-10-2026

---

## Pergunta que a DR responde

Qual é a menor arquitetura convergente capaz de permitir à Orison conectar
realidade, representar estado, raciocinar, agir, aprender e reutilizar
capabilities entre problemas e clientes, sem transformar cada vertical, agent ou
problema numa nova "platform"?

A resposta da DR: a Orison deixa de ser um catálogo de verticais sobre
`Connections → Intelligence → Visualization` e passa a ser um sistema
convergente de mecanismos, no qual problemas e domínios diferentes são
composições sobre boundaries compartilhadas. O maior output é o MAP-GA-02-A. A
maior correção de Ground Truth é vertical ≠ mini-plataforma. O maior descarte é
a taxonomia de várias "platforms" como blueprint. O maior adiamento é a
infraestrutura de entrega estilo Apollo. O maior aviso semântico é o nome
`Connections`, usado para funções diferentes. Nenhuma página canônica de Tático,
Projetos, Product ou Elpis foi alterada pela DR.

Registro de fechamento na fonte: aprovada na revisão Founder; revisão
adversarial incorporada (loop fechado de volta à realidade por writeback e
reconciliation, adoption antes de outcome, `workflow` desambiguado, Field→Core
como hipótese testável); handoffs preservados para as DR-03/04/05/06/07/11/12.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                            | O que cobre                                 |
| ---------------------------------- | ------------------------------------------- |
| `concepts/loop-funcional.md`       | MAP-GA-02-A/B, Access ≠ Representation      |
| `concepts/logica-e-ia.md`          | IA sobre contexto governado, logic plural   |
| `concepts/sistema-convergente.md`  | Convergência, New Architecture Layer Gate   |
| `concepts/composicao-vertical.md`  | MAP-GA-02-C, Vertical Composition Gate      |
| `concepts/promocao.md`             | MAP-GA-02-E, promoção interna e de campo    |
| `concepts/tipo-e-ciclo-de-vida.md` | MAP-GA-02-D, dois eixos de artifact         |
| `concepts/nomes-e-fronteiras.md`   | Connections, workflow, Naming/Boundary Gate |

### Referências

| Arquivo                | O que cobre                                        |
| ---------------------- | -------------------------------------------------- |
| `quick-reference.md`   | DC-GA-026 a 045, Simplicity Gate da DR, não faça   |
| `abertos-na-origem.md` | Hipóteses, contradições, lacunas, ADIAR, DESCARTAR |

---

## Aplicação técnica separada da DR-02

[Consumir Design Systems no código](references/consumir-design-systems.md):
catálogo, verdade executável dos tokens, export DTCG, unidades, gates e tema do
ambiente. Fonte: catálogo e repositórios dos DS, F17 e R01/R02, mais
`~/dotfiles/docs/theme.md`, conferidos em 28-11-2026. Aplicação solicitada pelo
Nobel nessa data; não altera a fonte nem os gates da DR-02.

## Ordem de carregamento

| Nível             | Arquivos               | Quando usar                            |
| ----------------- | ---------------------- | -------------------------------------- |
| **Básico**        | `quick-reference.md`   | Primeira consulta                      |
| **Intermediário** | o concept do tema      | Antes de aplicar um gate da DR         |
| **Avançado**      | `abertos-na-origem.md` | Ao decidir algo que a DR deixou aberto |

---

## Uso por agente

| Agente                | Arquivos primários                  | Quando carrega                |
| --------------------- | ----------------------------------- | ----------------------------- |
| `revisor-arquitetura` | quick-reference e o concept do gate | Em toda task de gate da DR-02 |

---

## Linguagem

Termos do programa usados neste domínio, com o estado no Léxico capturado em
19-10-2026 (`~/Palantir/fontes/lexico/`). CANDIDATO é termo do Gate ainda sem
tradução aprovada: vale como linguagem de análise, não como canon. NÃO TRADUZIDO
e REJEITADO aparecem só como texto da fonte.

| Termo               | Estado        | Uso aqui                                 |
| ------------------- | ------------- | ---------------------------------------- |
| Action              | TRADUZIDO     | Mutação técnica governada                |
| authority           | TRADUZIDO     | Authority, antes da Action               |
| Connections         | TRADUZIDO     | Só com qualificador (DC-GA-039)          |
| workflow            | TRADUZIDO     | Operational ou Execution (DC-GA-044)     |
| integration         | TRADUZIDO     | Access/Integration (camada)              |
| Function            | TRADUZIDO     | Lógica que propõe, nunca muta            |
| Ontology            | TRADUZIDO     | Só como texto da fonte (HP-GA-010/011)   |
| deployment          | TRADUZIDO     | ≠ instalação (DC-GA-037)                 |
| Productization      | TRADUZIDO     | Uso interno sozinho não é (DC-GA-035)    |
| promotion           | TRADUZIDO     | Selective Promotion (DR-05/06)           |
| core                | TRADUZIDO     | Aposentado; só como texto da fonte       |
| FDE                 | TRADUZIDO     | Aposentado; só em `Elpis = FDE`, citado  |
| State               | CANDIDATO     | Representation/State                     |
| adoption, outcome   | CANDIDATO     | Depois da reconciliation, no loop        |
| installation        | CANDIDATO     | Bootstrap técnico, medido à parte        |
| offering, product   | CANDIDATO     | Vertical/offering como composição        |
| reuse               | CANDIDATO     | Eixo 2 do MAP-GA-02-D                    |
| lifecycle ownership | CANDIDATO     | Owner da capability promovida            |
| write-back, Link    | CANDIDATO     | Writeback no loop; relations (HP-GA-010) |
| capability          | NÃO TRADUZIDO | Em inglês; não é a "capacidade" da Elpis |
| agent               | NÃO TRADUZIDO | Termo da fonte; não é o agente da Elpis  |
| application         | NÃO TRADUZIDO | Superfície que atravessa o loop          |
| primitive           | NÃO TRADUZIDO | Só na hierarquia descartada              |
| control plane       | NÃO TRADUZIDO | Só em título citado (DC-GA-036)          |
| environment         | NÃO TRADUZIDO | Só no gatilho citado da DC-GA-036        |
| Enterprise OS       | NÃO TRADUZIDO | Observação sobre a Elpis                 |
| platform/plataforma | REJEITADO     | Só citado; "plataforma" da Elpis é outro |

---

## Dependências externas

- `kb/conselho/constituicao/` — o loop causal e o Simplicity Gate, que a DR-02
  especializa na arquitetura.
- `kb/conselho/doutrina/` — field learning e promoção não automática
  (DC-GA-018), HP-GA-005.
- `kb/engenharia/ciclo-de-vida/` — os três eixos, a composição final e o gate
  final de promoção (DR-06), que fecham o que esta KB deixou provisório.
- Handoffs da DR-02 e a recepção nas DRs de destino:
  `artefatos/conversao/dr-02.md`.
