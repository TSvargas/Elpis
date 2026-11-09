# Ciclo de vida

> **Propósito**: o ciclo de vida dos artifacts da Orison, vindo da DR-06 do Gate
> A: classificar um artifact em três eixos, separar os rights de ownership,
> manter a especificidade legítima sem fork, decidir quando algo vira shared ou
> domain e fechar um Project sem deixar artifact órfão. É o Artifact Lifecycle,
> não o Deployment Lifecycle da DR-04 (`kb/campo/implantacao/`).
>
> **Fonte**: `~/Palantir/conversao/dr-06.md` (fechada no Gate A em 01-10-2026
> após revisão Founder + adversarial, versão pós-Closure; Notion
> `3ec78d0d085981f5b916e05d250f5b77`). Canon na Ontology em código: pendente.
>
> **Validado em**: 24-10-2026

---

## Pergunta que a DR responde

Como a Orison separa shared capability, domain pattern, representação
customer-specific, integration binding, workflow (sem qualificação na fonte) ou
application e artifact de deployment, e quem define, versiona, mantém, suporta,
migra e depreca cada um, sem apagar a particularidade institucional que produz
valor?

Função da unidade na fonte: fechar a arquitetura de ownership do Gate A,
distinguindo o que um artifact faz, de quais semantics depende e quem assume o
lifecycle futuro dele; decidir o destino de `Product → Integration → Project`;
preservar a specificity legítima sem forks, debt artificial ou manutenção do
lado do cliente que destrua o valor da Orison.

A resposta da DR: a Orison pode ser profundamente customer-specific sem virar
consultoria artesanal nem fábrica de forks, porque specificity e lifecycle são
tratados em separado. O leverage compartilhado vem de mechanisms e contracts; o
valor local, de semantics, authority e Operational Workflows reais; o
stewardship técnico customer-specific é da Orison por default. O maior output é
o Three-Axis Artifact Model; a decisão econômica central,
`Productization = Obligation Consolidation contra o contrafactual N-copy`; a
correção mais importante da Ground Truth, manter
`Product → Integration → Project` só como macro de criação e navegação, com o
Deployment Lifecycle e o Artifact Lifecycle por baixo. Nenhuma página canônica
de Projetos, Product, Tático, Elpis/Umbrella ou Controladoria foi alterada pela
DR.

### Três eixos (Executive adjudication, reproduzido da fonte)

`Artifact type ≠ semantic scope ≠ lifecycle ownership`: a classificação exige
três eixos independentes (detalhe em `concepts/tres-eixos.md`).

```text
EIXO A · ARCHITECTURAL ROLE
o que o artifact faz no sistema?

×

EIXO B · SEMANTIC SCOPE
de qual realidade ele depende?

×

EIXO C · LIFECYCLE / STEWARDSHIP
quem assume contract, versioning, maintenance, compatibility, support e deprecation?
```

### Maintainable specificity (Executive adjudication, reproduzido da fonte)

```text
SHARED ORISON MECHANICS
        +
DOMAIN PATTERNS quando realmente invariantes
        +
CUSTOMER-SPECIFIC REPRESENTATION / LOGIC / AUTHORITY
        +
EXTERNAL BINDINGS
        +
APPLICATIONS / WORKFLOWS
```

Sem transformar cada deployment em fork. "WORKFLOWS" é texto da fonte, sem
qualificação.

### Dois lifecycles (Executive adjudication, reproduzido da fonte)

```text
SHARED / PRODUCT LIFECYCLE
field signal → candidate → abstraction → shared ownership → maintenance/evolution

ACCOUNT / DEPLOYMENT LIFECYCLE
first loop → integration/instantiation → project/deployment → adoption/outcome → operation/evolution/expansion
```

Project pode terminar; stewardship técnico não termina junto. Detalhe em
`concepts/dois-ciclos.md`.

Registro de fechamento na fonte: aprovada na revisão Founder; revisão
adversarial incorporada (o Promotion Gate compara o lifecycle shared contra N
cópias divergentes sob stewardship Orison; packaged reuse carrega maintenance
footprint; Interface/Shape convertida como princípio, tooling adiado até segundo
contexto real). Decisões centrais preservadas: Three-Axis, Ownership Stack,
"Productization = Future Obligation Acceptance" (refinada no Closure, ver
`concepts/produtizacao.md`) e "Project pode fechar, artifact órfão não". O
status da DR ainda diz que o Gate aguarda o closure check; o Closure foi
aprovado depois.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                               | O que cobre                                      |
| ------------------------------------- | ------------------------------------------------ |
| `concepts/tres-eixos.md`              | MAP-GA-06-A, Artifact Classification Gate        |
| `concepts/ownership-e-stewardship.md` | MAP-GA-06-B, DC-GA-119, Stewardship Gate         |
| `concepts/especificidade.md`          | MAP-GA-06-G, Maintainable Specificity            |
| `concepts/escopos.md`                 | Shared, domain, customer, Interface, MAP-GA-06-C |
| `concepts/binding-externo.md`         | External Binding, Integration Boundary Gate      |
| `concepts/produtizacao.md`            | N cópias, MAP-GA-06-E, gates de promoção final   |
| `concepts/dois-ciclos.md`             | MAP-GA-06-D/F, macro, Project Closure            |

### Referências

Aplicação ao piloto, acrescentada em 27-10-2026:
[base experimental e deployment](concepts/base-e-deployment.md), com confiança
0.70. Fonte própria: pedido do Nobel e pesquisa REA de 26-10-2026; não modifica
a destilação da DR-06 nem declara produto compartilhado pronto.

Aplicação ao piloto, acrescentada em 29-10-2026:
[validação de runtime, modelo e integração](concepts/validacao-runtime-modelo.md),
com confiança 0.70. Separa provas de funcionamento, inferência e binding; os
resultados datados ficam na biblioteca e no QA do piloto, não nesta KB.

| Arquivo                | O que cobre                                     |
| ---------------------- | ----------------------------------------------- |
| `quick-reference.md`   | DC-GA-113 a 140, gates, Simplicity Gate da DR   |
| `abertos-na-origem.md` | Hipóteses, tensões, lacunas, adiados, recebidas |

Cartões: `artefatos/templates/ciclo-de-vida/` (`artifact-classification` e
`lifecycle-ownership`).

---

## Ordem de carregamento

| Nível             | Arquivos               | Quando usar                    |
| ----------------- | ---------------------- | ------------------------------ |
| **Básico**        | `quick-reference.md`   | Primeira consulta              |
| **Intermediário** | o concept do tema      | Antes de aplicar um gate da DR |
| **Avançado**      | `abertos-na-origem.md` | Ao classificar ou promover     |

---

## Uso por agente

| Agente                | Arquivos primários                       | Quando carrega                   |
| --------------------- | ---------------------------------------- | -------------------------------- |
| `revisor-arquitetura` | quick-reference, concept e cartão        | Classificação e promoção         |
| `revisor-implantacao` | `dois-ciclos`, `ownership-e-stewardship` | No encerramento do Project       |
| `ontologista`         | `escopos`                                | Interface/Shape e Domain Pattern |

---

## Linguagem

Termos do programa usados neste domínio, com o estado no Léxico capturado em
19-10-2026 (`~/Palantir/fontes/lexico/`). CANDIDATO é termo do Gate ainda sem
tradução aprovada: vale como linguagem de análise, não como canon. NÃO TRADUZIDO
aparece só como texto da fonte.

| Termo                       | Estado        | Uso aqui                                                         |
| --------------------------- | ------------- | ---------------------------------------------------------------- |
| core                        | TRADUZIDO     | Shared Mechanism · Shared Capability · Domain Pattern; só citado |
| Productization              | TRADUZIDO     | Consolidação de obrigações                                       |
| promotion                   | TRADUZIDO     | Selective Promotion                                              |
| maintainable customization  | TRADUZIDO     | Maintainable Specificity                                         |
| integration                 | TRADUZIDO     | Stage, External Binding ou camada; sempre qualificado            |
| O&M                         | TRADUZIDO     | Sustain: Technical Stewardship + Semantic Revalidation           |
| workflow                    | TRADUZIDO     | Operational ou Execution, sempre qualificado                     |
| Function, Action, Ontology  | TRADUZIDO     | Como na DR-03                                                    |
| product                     | CANDIDATO     | Quatro sentidos; uso sem qualificação é falha                    |
| reuse, packaged reuse       | CANDIDATO     | Linguagem de análise                                             |
| lifecycle ownership         | CANDIDATO     | Linguagem de análise                                             |
| offering, configuration     | CANDIDATO     | Linguagem de análise                                             |
| customer-specific artifact  | CANDIDATO     | Linguagem de análise                                             |
| shared product capability   | CANDIDATO     | Exige ownership central, não só reuse                            |
| Object, Object Type, State  | CANDIDATO     | Como na DR-03                                                    |
| adoption, outcome, operator | CANDIDATO     | Como nas DR-04 e DR-05                                           |
| capability                  | NÃO TRADUZIDO | Termo da fonte; Shared Capability entra pela tradução de core    |
| application, primitive      | NÃO TRADUZIDO | Termos da fonte                                                  |
| platform                    | REJEITADO     | Só citado ("mini-platform", "packaging platform")                |

Sem entrada no Léxico, ficam como termos da fonte: artifact, stewardship,
Ownership Stack, Domain Pattern (entra pela tradução de core), Customer
Instantiation, External Binding, Interface/Shape Contract, stop state, N-copy.
"Ciclo de vida" no nome do domínio é o Artifact Lifecycle; o Deployment
Lifecycle é da DR-04.

A própria DR-06 adverte sobre dois termos: "core" é lexicalmente perigoso, e a
Orison prefere o termo do escopo (F-GA-06-24); "product" é sobrecarregado
(offering, stage, shared capability ou commercial package) e cada uso pede
qualificação na canonização (F-GA-06-25, GP-GA-044, HP-GA-038).

---

## Dependências externas

- `kb/engenharia/arquitetura/` — a promoção de origem interna, a composição
  vertical provisória (MAP-GA-02-C) e os dois eixos da DR-02 (MAP-GA-02-D).
- `kb/campo/funcoes/` — o Promotion Candidate Gate e a decisão do Founder sobre
  stewardship (DR-05).
- `kb/campo/implantacao/` — o Deployment Lifecycle e o macro como hipótese
  (DR-04).
- `kb/engenharia/ontologia/` — mechanics × semantics, authority e credential
  ceiling (DR-03, DR-05).
- `kb/conselho/competencia-decisoria/` — a DR-10: promover field → core cria
  owner de manutenção e custo futuro (F-GC-10-03); Productization é promoção
  explícita, e field signal não cria core, lifecycle owner nem rights de reuso
  (DC-GC-10-013 · CONVERTER · MANTER); itens 5 e 6 do PG-GC-10-04 na
  `testar-promocao`; divergência de versões na `testar-divergencia-versoes`.
- Handoffs da DR-06 e a recepção nas DRs de destino:
  `artefatos/conversao/dr-06.md`.
