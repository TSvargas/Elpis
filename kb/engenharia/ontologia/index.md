# Ontology

> **Propósito**: a Ontology como protocolo operacional da Orison, vinda da
> DR-03 do Gate A: representação, lógica, Action governada, authority,
> reconciliação, history e lifecycle, com o Template v0 que espera a semântica
> de cada deployment.
>
> **Fonte**: `~/Palantir/conversao/dr-03.md` (fechada no Gate A em 29-09-2026
> após revisão Founder + adversarial; versão pós-Closure capturada em
> 01-10-2026; Notion `3ea78d0d0859812886c4cfa4aeb51200`). Canon no OrisonOS:
> pendente.
>
> **Validado em**: 21-10-2026

---

## Pergunta que a DR responde

Qual é o menor protocolo capaz de transformar realidade fragmentada em
representação operacional compartilhada, permitir que lógica proponha mudanças,
fazer Actions atravessarem authority explícita, reconciliar efeitos internos e
externos e produzir feedback, sem reconstruir Foundry dentro da Orison?

A resposta da DR: a peça central da arquitetura Palantir transfere quase
integralmente no nível causal e quase nada no nível de maquinaria. O maior
output é o MAP-GA-03-G (Template v0). O maior refinamento da Ground Truth é
reconhecer que a Elpis já tinha proto-Actions e padrões de authority, sem
confundi-la com a Ontology inteira. O maior corte de complexidade é adiar
branching, segurança, mapping e runtime. O maior princípio de transferência é
Shared Mechanics × Institutional Semantics. Nenhuma página canônica de Projetos,
Elpis/Umbrella, Controladoria ou OrisonOS foi alterada pela DR.

Registro de fechamento na fonte: aprovada na revisão Founder; revisão
adversarial incorporada (risk tier no Action Contract, semantic owner separado
de data/source owner, reconciliação técnica separada da revalidação semântica,
`workflow` como fronteira Operational × Execution); constraints preservadas:
scope da credencial ≤ Authority Contract e IDs imutáveis no OrisonOS.

---

## Navegação rápida

### Conceitos (< 150 linhas cada)

| Arquivo                                 | O que cobre                               |
| --------------------------------------- | ----------------------------------------- |
| `concepts/protocolo.md`                 | MAP-GA-03-A, protocolo antes do substrate |
| `concepts/mecanica-e-semantica.md`      | MAP-GA-03-B, o que padronizar             |
| `concepts/linguagem-primitiva.md`       | Primitive Language v0, admissão, loop     |
| `concepts/estado-e-fonte.md`            | State Contract, dois donos                |
| `concepts/function-e-action.md`         | MAP-GA-03-C/E, Action Contract, tier      |
| `concepts/authority.md`                 | MAP-GA-03-D, rights v0, ceiling           |
| `concepts/reconciliacao.md`             | MAP-GA-03-F, técnica e semântica          |
| `concepts/historico-e-ciclo-de-vida.md` | Audit, lifecycle v0, Change Gate          |
| `concepts/engine-e-toolchain.md`        | MAP-GA-03-G, fronteira com o OrisonOS     |

### Referências

| Arquivo                | O que cobre                                        |
| ---------------------- | -------------------------------------------------- |
| `quick-reference.md`   | DC-GA-046 a 070, Simplicity Gate da DR, não faça   |
| `abertos-na-origem.md` | Hipóteses, contradições, lacunas, ADIAR, DESCARTAR |

Cartões do Template v0: `artefatos/templates/ontologia/`.

---

## Ordem de carregamento

| Nível             | Arquivos               | Quando usar                            |
| ----------------- | ---------------------- | -------------------------------------- |
| **Básico**        | `quick-reference.md`   | Primeira consulta                      |
| **Intermediário** | o concept do tema      | Antes de aplicar um gate da DR         |
| **Avançado**      | `abertos-na-origem.md` | Ao decidir algo que a DR deixou aberto |

---

## Uso por agente

| Agente        | Arquivos primários                | Quando carrega                |
| ------------- | --------------------------------- | ----------------------------- |
| `ontologista` | quick-reference, concept e cartão | Em toda task de gate da DR-03 |

---

## Referência no OrisonOS

A Canonical Ontology Language vive em `../OrisonOS/_system/ontology/`. Em
21-10-2026 ela está na versão 0.1.0 (Bootstrap II-A, de 05-09-2026, revisão
humana pendente), anterior à DR-03 do Gate. Por isso esta KB mantém `canon:
pendente` e trata o II-A como referência separada. O delta item a item está em
`artefatos/conversao/delta-orisonos-ii-a.md`; em resumo, o II-A ainda não traz
State Contract, Authority Contract composto, risk tier, a separação entre
semantic owner e data owner nem os gates, e chama de "ratified core terms" os
termos que o Léxico mantém CANDIDATO.

---

## Linguagem

Termos do programa usados neste domínio, com o estado no Léxico capturado em
19-10-2026 (`~/Palantir/fontes/lexico/`). CANDIDATO é termo do Gate ainda sem
tradução aprovada: vale como linguagem de análise, não como canon. NÃO TRADUZIDO
aparece só como texto da fonte.

| Termo                  | Estado        | Uso aqui                                    |
| ---------------------- | ------------- | ------------------------------------------- |
| Ontology               | TRADUZIDO     | Protocolo operacional, não ferramenta       |
| Action                 | TRADUZIDO     | Mutação técnica governada                   |
| Function               | TRADUZIDO     | Lógica que propõe, nunca muta               |
| authority              | TRADUZIDO     | Authority Stack, contract composto          |
| workflow               | TRADUZIDO     | Operational ou Execution (DC-GA-070)        |
| Connections            | TRADUZIDO     | Só qualificado (DC-GA-068)                  |
| contrato               | TRADUZIDO     | Contract jurídico; os da DR-03 são técnicos |
| deployment             | TRADUZIDO     | Onde a semântica concreta entra             |
| Object, Object Type    | CANDIDATO     | Instância e schema; não "objeto" genérico   |
| Property, Link         | CANDIDATO     | Só o que o loop usa                         |
| State                  | CANDIDATO     | Estado composto, não fonte universal        |
| Permission, Policy     | CANDIDATO     | Partes da authority, não ela                |
| Audit, Provenance      | CANDIDATO     | Superfícies distintas, sem ledger único     |
| Lineage, Type Mapping  | CANDIDATO     | Lineage ≠ audit; mapping adiado             |
| write-back             | CANDIDATO     | Side effect externo; ≠ Action               |
| SME, adoption, outcome | CANDIDATO     | Só como texto da fonte                      |
| agent                  | NÃO TRADUZIDO | Termo da fonte; não é o agente da Elpis     |
| primitive              | NÃO TRADUZIDO | Aqui, primitiva da linguagem                |
| semantic layer         | NÃO TRADUZIDO | Só para a parcela semântica, citado         |
| environment            | NÃO TRADUZIDO | Só no MAP-GA-03-D reproduzido               |
| Enterprise OS          | NÃO TRADUZIDO | Não descreve a Ontology                     |

---

## Dependências externas

- `kb/engenharia/arquitetura/` — o loop funcional da DR-02 que a DR-03
  detalha.
- `kb/conselho/constituicao/` — o loop causal e o Simplicity Gate.
- `kb/conselho/competencia-decisoria/` — a DR-10 preserva a DC-GA-056 sem
  mudança (DC-GC-10-003 · CONVERTER · MANTER), separa release de Action
  (DC-GC-10-004 · CONVERTER · ADICIONAR) e deixa a herança de tier e o
  `unavailability_mode` como candidatos da DR-13; a `testar-release-action` é do
  `ontologista`.
- Handoffs da DR-03 e a recepção nas DRs de destino:
  `artefatos/conversao/dr-03.md`.
