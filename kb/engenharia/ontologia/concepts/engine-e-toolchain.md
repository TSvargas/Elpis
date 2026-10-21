# Engine e toolchain

> **Propósito**: o Template v0 que a Orison prepara para cada deployment, quem
> implementa o protocolo e o que a fronteira entre OrisonOS e Elpis já fechou
> ou deixou adiado.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-03.md`, MAP-GA-03-G, DC-GA-067, DC-GA-069,
> DC-GA-070, DC-GA-064, MC-03-007, F-GA-03-25 e o handoff "Implementação
> pós-Gate" (Gate A, fechada em 29-09-2026, versão pós-Closure)
>
> **Validado em**: 21-10-2026

---

## Visão geral

O maior output da DR-03 é o MAP-GA-03-G: um template de engine e toolchain que
espera pela semântica concreta de cada deployment. A Orison prepara um
protocolo reutilizável que aguarda a semantic layer de cada deployment Orison
ou cliente (DC-GA-067 · CONVERTER/ADICIONAR).

Linguagem: Ontology, Action, Function e authority são TRADUZIDO; Object, Object
Type, Property, Link, State, Audit e write-back (Writeback, no template) são
CANDIDATO; "semantic layer" é NÃO TRADUZIDO e aparece como termo da fonte.
`workflow` vai sempre qualificado.

---

## O conceito

### MAP-GA-03-G · Template v0 (reproduzido da fonte, em linhas)

Language / Protocol: Object Type · Object · Property · Link · State · Function
· Action · Authority Contract · Mutation · Writeback · History / Feedback /
Audit · Lifecycle · Reconciliation.

Engine responsibilities: Resolve Identity · Read State · Traverse Relations ·
Execute Functions · Validate Action Preconditions · Evaluate Risk Tier ·
Evaluate Authority Contract · Apply Internal Mutation · Invoke External Side
Effect · Reconcile Expected × Observed State · Trigger Semantic Revalidation
when required · Record History / Audit · Manage Resource Lifecycle.

Toolchain verbs: CREATE · INSPECT · VALIDATE · CHANGE · TEST · APPROVE ·
EXECUTE · OBSERVE · EVOLVE / DEPRECATE.

Na Elpis, os campos dos contracts do template estão nos cartões de
`artefatos/templates/ontologia/`, e os gates que os preenchem e validam são as
sete tasks da DR-03. Os espaços institucionais começam sem valor presumido;
campos, invariantes e critérios vêm definidos (regra de uso local, não da
fonte).

### Fronteira funcional fechada, atribuição física adiada

A DC-GA-069 foi reclassificada no Closure Check: a fronteira funcional fechou
pela DC-GA-144. Representation/State existe independente do runtime de
execução; Elpis/Umbrella pode implementar Engine, Toolchain e Execution sob
Authority Contracts, sem authority semântica ou operacional própria. Authority,
source systems e Actions humanas ou do cliente ficam fora do runtime
(CT-GA-015). Atribuição
física, naming, storage e topologia de deployment continuam ADIADOS pela
DC-GA-145. As duas entram na conversão do Closure Check. A HP-GA-016 (OrisonOS
hospeda linguagem, representação e state) e a HP-GA-017 (Elpis/Umbrella
implementa grande parte do Engine e da Toolchain) seguem hipóteses
([abertos-na-origem.md](../abertos-na-origem.md)).

Handoff "Implementação pós-Gate": desenhar OrisonOS e Umbrella juntos a partir
do protocolo, engine e toolchain aprovados, não antes. Constraint preservada: a
identidade de Object ou Resource no OrisonOS usa ID imutável próprio.

### Workflow nas duas identidades

Operational Workflow é o processo institucional real, sob authority do cliente;
Execution Workflow coordena agents, tools e tasks da Elpis e da Umbrella, sob
authority técnica ou delegada (F-GA-03-25). Um Execution Workflow só representa
ou executa partes de um Operational Workflow quando o mapeamento está explícito
e atravessa o authority model correspondente (DC-GA-070 · ADAPTAR/REFINAR).

### Mapeamento entre ontologies: adiado

Interoperar ontologies ou runtimes independentes é válido, mas não há problema
Orison equivalente hoje (MC-03-007 e DC-GA-064 · ADIAR), gatilho em
[abertos-na-origem.md](../abertos-na-origem.md).

### Na costura com o OrisonOS (10-2026)

O OrisonOS está no Bootstrap II-A (Ontology Language, 05-09-2026, revisão
humana pendente), anterior à DR-03 do Gate; as etapas II-B (Object Model) a
II-G (adaptação Elpis/Bridge) estão bloqueadas. A Elpis lê o vault pelo sistema
de arquivos e não escreve nele. O delta entre o II-A e o Gate está em
`artefatos/conversao/delta-orisonos-ii-a.md`. Decisão do Nobel em 21-10-2026: a
Elpis é a toolchain que vai construir e atualizar o OrisonOS, testando os
limites de bridge e de credential ceiling na prática.

---

## Referência rápida

| Fechado                                | Adiado                           |
| -------------------------------------- | -------------------------------- |
| State independe do runtime (DC-GA-144) | Onde cada parte mora (DC-GA-145) |
| Elpis pode ser Engine/Toolchain        | Naming e topologia física        |
| Elpis sem authority semântica própria  | Mapeamento entre ontologies      |

---

## Relacionados

- [Mecânica e semântica](mecanica-e-semantica.md) — o que o template não fixa
- [Protocolo](protocolo.md) — protocolo antes do substrate
- `ARCHITECTURE.md` §1 e §2 — `elpis-core` e responsabilidades na Umbrella
