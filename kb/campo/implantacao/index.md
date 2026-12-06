# Implantação

> **Propósito**: o deployment lifecycle da Orison, vindo da DR-04 do Gate A:
> como uma capability deixa de ser software disponível e vira mudança
> operacional real, do first loop ao outcome e ao feedback, com as funções
> institucionais do lado do cliente.
>
> **Fonte**: `~/Palantir/conversao/dr-04.md` (fechada no Gate A em 30-09-2026
> após revisão Founder + adversarial; edição de 01-10-2026; Notion
> `3eb78d0d085981b6a5b6ddabb7e19ff1`). Canon na Ontology em código: pendente.
>
> **Validado em**: 21-10-2026

---

## Pergunta que a DR responde

O que precisa ser verdade, em sequência causal, para que uma capability Orison
deixe de ser software disponível e se torne mudança operacional real, e qual é o
menor lifecycle capaz de governar isso sem transformar deployment em burocracia?

A resposta da DR: Projetos deixa de ser uma fábrica que compila
`Template → Blueprint → Sistema rodando` e passa a fechar loops operacionais
completos. O maior output é o MAP-GA-04-A (Deployment Lifecycle Orison v0). A
maior correção da Ground Truth é trocar "100% ready para o Project" por
prontidão do first loop e trocar "sistema rodando" como terminal por adoption,
outcome e feedback. A tensão mais importante vai à DR-06: o macro administrativo
pode sobreviver sem ser confundido com o lifecycle causal. Nenhuma página
canônica de Projetos, Product, Elpis/Umbrella, Tático ou Controladoria foi
alterada pela DR.

Registro de fechamento na fonte: aprovada na revisão Founder; revisão
adversarial incorporada (success criterion obrigatório e ex ante; baseline
medida antes do First Loop Live; Validated ou Falsified julgado contra o
critério pré-acordado; as quatro funções de Actor Coverage pertencem só ao
cliente); handoffs absorvidos da DR-03: risk tier, credential ceiling, semantic
revalidation e Operational × Execution Workflow.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                               | O que cobre                                         |
| ------------------------------------- | --------------------------------------------------- |
| `concepts/loop-operacional.md`        | MAP-GA-04-A, fechamento do loop                     |
| `concepts/first-loop.md`              | Scope compression, First Loop Contract              |
| `concepts/cobertura-institucional.md` | Quatro funções do cliente, prontidão                |
| `concepts/nivel-de-uso.md`            | Classificação da forma de tela para cada ator       |
| `concepts/representacao-e-logica.md`  | Meaning conjunto, revalidação semântica             |
| `concepts/acao-operacional.md`        | MAP-GA-04-E, mudança mínima de Operational Workflow |
| `concepts/production.md`              | Production Readiness                                |
| `concepts/adoption.md`                | Adoption Gate, uso real repetido                    |
| `concepts/outcome.md`                 | MAP-GA-04-G, Outcome Gate                           |
| `concepts/tempo-e-bootstrap.md`       | Bootstrap, relógios, MAP-GA-04-F                    |
| `concepts/tres-sistemas.md`           | MAP-GA-04-B, diagnóstico                            |
| `concepts/macro-e-implantacao.md`     | MAP-GA-04-D, hipótese para a DR-06                  |

### Padrões (< 200 linhas cada)

| Arquivo                            | O que cobre                               |
| ---------------------------------- | ----------------------------------------- |
| `patterns/conduzir-implantacao.md` | Condução manual do lifecycle, gate a gate |

### Referências

| Arquivo                | O que cobre                                      |
| ---------------------- | ------------------------------------------------ |
| `quick-reference.md`   | DC-GA-071 a 090, Simplicity Gate da DR, não faça |
| `abertos-na-origem.md` | Hipóteses, tensões, lacunas, adiados, recebidas  |

Cartões: `artefatos/templates/implantacao/`.

---

## Ordem de carregamento

| Nível             | Arquivos                         | Quando usar                    |
| ----------------- | -------------------------------- | ------------------------------ |
| **Básico**        | `quick-reference.md`             | Primeira consulta              |
| **Intermediário** | o concept do tema                | Antes de aplicar um gate da DR |
| **Avançado**      | pattern e `abertos-na-origem.md` | Ao conduzir um loop real       |

---

## Uso por agente

| Agente                | Arquivos primários                | Quando carrega                |
| --------------------- | --------------------------------- | ----------------------------- |
| `revisor-implantacao` | quick-reference, concept e cartão | Em toda task de gate da DR-04 |
| `ontologista`         | `representacao-e-logica`          | Na revalidação semântica      |

---

## Linguagem

Termos do programa usados neste domínio, com o estado no Léxico capturado em
19-10-2026 (`~/Palantir/fontes/lexico/`). CANDIDATO é termo do Gate ainda sem
tradução aprovada: vale como linguagem de análise, não como canon. NÃO TRADUZIDO
aparece só como texto da fonte.

| Termo                 | Estado        | Uso aqui                                     |
| --------------------- | ------------- | -------------------------------------------- |
| deployment            | TRADUZIDO     | Implantação; termo Orison Operational Loop   |
| integration           | TRADUZIDO     | Integration, o stage do macro                |
| workflow              | TRADUZIDO     | Operational ou Execution, sempre qualificado |
| Action, authority     | TRADUZIDO     | Como na DR-03                                |
| FDE                   | TRADUZIDO     | Field System (DR-05); a Elpis não é o FDE    |
| adoption              | CANDIDATO     | Uso real repetido no Operational Workflow    |
| outcome               | CANDIDATO     | Mudança medida contra a baseline             |
| operator              | CANDIDATO     | Função do cliente                            |
| production            | CANDIDATO     | Gate técnico-operacional, não uso            |
| installation, product | CANDIDATO     | Só como texto da fonte                       |
| SME                   | CANDIDATO     | Do lado do cliente                           |
| capability            | NÃO TRADUZIDO | Termo da fonte; não é a capacidade da Elpis  |
| agents                | NÃO TRADUZIDO | Só no MAP-GA-04-A; não é o agente da Elpis   |

Sem entrada no Léxico, ficam como termos da fonte: first loop, sponsor,
operational owner, baseline, threshold, bootstrap, readiness, attribution.

A "integração" da Elpis (registro de MCP, CLI e API em
`artefatos/contracts/INTEGRATION_CONTRACTS.yaml`) não é a Integration da DR-04;
no Léxico, ela seria External Binding. Observação, sem renomeio.

---

## Dependências externas

- `kb/engenharia/ontologia/` — State Contract, Action Contract, authority e
  reconciliação, que os gates de prontidão consultam.
- `kb/conselho/doutrina/` — a Selection Function que entrega o primeiro loop
  candidato.
- `kb/engenharia/ciclo-de-vida/` — o macro adjudicado, os dois lifecycles e o
  encerramento do Project (DR-06).
- Handoffs da DR-04 e a recepção nas DRs de destino:
  `artefatos/conversao/dr-04.md`.
