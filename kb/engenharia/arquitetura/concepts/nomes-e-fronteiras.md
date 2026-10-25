# Nomes e fronteiras

> **Propósito**: quando um nome arquitetural pode ser reutilizado, por que
> `Connections` e `workflow` exigem qualificador e por que a Elpis não se
> classifica por analogia.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-02.md`, PG-GA-02-04, DC-GA-038,
> DC-GA-039, DC-GA-044, F-GA-02-15, F-GA-02-16, F-GA-02-18 e F-GA-02-20 (Gate
> A, fechada em 28-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

Linguagem pública e naming mudam mais rápido que função: a Orison nomeia
artefatos só depois de boundary, contract e ownership estarem estáveis
(F-GA-02-18). Homonímia não prova identidade funcional, e o mesmo nome em
funções diferentes apaga boundaries.

Linguagem: Connections e workflow são TRADUZIDO no Léxico com qualificador
obrigatório; FDE é TRADUZIDO e aposentado como vocabulário Orison; "platform",
"control plane" e FDE aparecem aqui só como texto citado da fonte ("platform" é
REJEITADO, "control plane" é NÃO TRADUZIDO); capability e "sistema operacional
da empresa / Enterprise OS" são NÃO TRADUZIDO; Link é CANDIDATO.

---

## O conceito

### Connections, três funções sob um nome

Em 09-2026 `Connections` designava ao mesmo tempo integração técnica, mapa
interdepartamental e orquestração da Elpis; o nome não pode ser promovido a
conceito arquitetural sem desambiguação (F-GA-02-15; CT-GA-006 e GP-GA-010 em
[abertos-na-origem.md](../abertos-na-origem.md)). Durante o Gate, toda ocorrência
carrega qualificação funcional (`Data/Integration`, `Organizational
Relations`, `Elpis Orchestration` ou outra boundary explícita), e o nome final
fica aberto (DC-GA-039 · ADAPTAR/REFINAR). O Léxico registra os qualificadores
como Connections·Integração, Connections·Relações e Connections·Orquestração.

### Workflow, duas identidades

`Operational Workflow` é o fluxo real de trabalho e decisão do cliente;
`Execution Workflow` é a coordenação digital de agents, tools e tasks da Elpis e
da Umbrella. Podem se mapear, mas não compartilham automaticamente identidade,
authority envelope ou lifecycle (F-GA-02-20). Durante o Gate se distingue o
Operational Workflow, processo institucional real sob authority da equipe do
cliente, do Execution Workflow, sob authority técnica ou delegada; homonímia
não autoriza colapso (DC-GA-044 · ADAPTAR/REFINAR). O contrato de mapeamento
entre os dois é lacuna (GP-GA-013).

### PG-GA-02-04 · Naming/Boundary Gate

Antes de reutilizar um nome arquitetural: a função é a mesma? O contract é o
mesmo? O authority envelope é o mesmo? O owner e o lifecycle são os mesmos? O
nome reduz ou aumenta a ambiguidade? Se não, qualificar ou renomear: homonímia
não autoriza fusão. Aplicações imediatas: `Connections` e `Workflow` exigem
qualificação durante o Gate. Execução em
`tasks/engenharia/arquitetura/testar-nome.md`.

### A Elpis sem classificação por analogia

O estado de 09-2026 mostrava harness, toolchain e orquestração mais uma
capacidade replicável de Projetos; chamar a Elpis de "platform", "control plane"
ou FDE apagaria boundaries diferentes (F-GA-02-16). O Protocolo Macro declarava
"Elpis é o FDE"; a DR-05 mostrou que FDE é um conjunto de funções com partes
humanas e institucionais não automatizáveis (CT-GA-009); a conversão dela
está em `kb/campo/funcoes/concepts/sistema-de-campo.md`. A DC-GA-038, que
adiava a classificação, foi superada pelo Closure Check: a boundary funcional
fechou na DC-GA-144, e naming, substrate e topologia física de runtime seguem
adiados pela DC-GA-145, ambas convertidas com o Closure.

### Achados na Elpis em 10-2026

1. "Plataforma" aparece na camada de criação no sentido de sistema externo de
   terceiro (Meta Ads, Asaas). Decisão do Nobel em 20-10-2026: o termo fica,
   qualificado na diretriz de criação; não é a "platform" da Palantir, rejeitada
   como categoria arquitetural. É a resposta "qualificar" do PG-GA-02-04.
2. A Elpis se descreve como "sistema operacional agêntico" no `AGENTS.md`, no
   `ARCHITECTURE.md` e no `README.md`. O Léxico mantém "sistema operacional da
   empresa / Enterprise OS" NÃO TRADUZIDO, e o naming físico está adiado
   (DC-GA-145), e o Closure Check o mantém adiado. Segue como observação.
3. A "capacidade" da camada de criação (`criar-capacidade`) não é a capability
   da DR-02. O termo da Elpis fica; capability segue em inglês e marcado.
4. O workflow da Elpis é um Execution Workflow, registrado no `ARCHITECTURE.md`
   e na diretriz de criação.
5. Subtópicos da Elpis nascem com a unidade que fixa a fronteira (F-GA-02-18),
   decisão do Nobel em 20-10-2026 (`artefatos/topicos.yaml`).

---

## Referência rápida

| Nome          | Regra                                          |
| ------------- | ---------------------------------------------- |
| Connections   | Sempre com qualificador funcional (DC-GA-039)  |
| workflow      | Operational ou Execution (DC-GA-044)           |
| Elpis         | Não classificar por analogia (F-GA-02-16)      |
| Nome novo     | Só com boundary, contract e owner estáveis     |
| Nome repetido | PG-GA-02-04: qualificar ou renomear            |

---

## Relacionados

- [Loop funcional](loop-funcional.md) — onde as superfícies e os dois
  workflows (Operational e Execution) atravessam o loop
- `~/Palantir/fontes/lexico/` — estado de cada termo
