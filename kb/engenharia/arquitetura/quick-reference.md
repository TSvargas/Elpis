# Arquitetura — referência rápida

> **Atualizado**: 11-12-2026
>
> **Fonte**: `~/Palantir/conversao/dr-02.md` (Gate A, fechada em 28-09-2026)

---

## Decisões da DR-02

- **DC-GA-026** (CONVERTER/REFINAR) Um único sistema convergente.
- **DC-GA-027** (CONVERTER/ADICIONAR) Access ≠ Representation.
- **DC-GA-028** (ADAPTAR/SUBSTITUIR) `Connections → Intelligence →
  Visualization` deixa de ser core architecture.
- **DC-GA-029** (ADAPTAR/REFINAR) Visualization é superfície, não terminal.
- **DC-GA-030** (ADAPTAR/REFINAR) Intelligence decomposta em
  Representation/State e Logic/AI.
- **DC-GA-031** (CONVERTER/ADICIONAR) Authority + Action first-class.
- **DC-GA-032** (CONVERTER/SUBSTITUIR) Vertical = composição.
- **DC-GA-033** (CONVERTER/ADICIONAR) Problema novo ≠ camada nova.
- **DC-GA-034** (ADAPTAR/ADICIONAR) Artifact em eixos: tipo ≠ lifecycle.
- **DC-GA-035** (CONVERTER/ADICIONAR) Promoção interna só com invariant e
  multi-target.
- **DC-GA-036** (origem: ADIAR/N/A) Construir e testar motor já no piloto pela
  1B de 11-12-2026; não abre control plane próprio na Elpis. Fonte e contrato
  em [abertos-na-origem.md](abertos-na-origem.md).
- **DC-GA-037** (CONVERTER/ADICIONAR) Instalação ≠ deployment.
- **DC-GA-038** SUPERSEDIDA pelo Closure Check (DC-GA-144/145).
- **DC-GA-039** (ADAPTAR/REFINAR) `Connections` sempre qualificado.
- **DC-GA-040** (DESCARTAR/N/A) Taxonomia de sistemas de topo agora.
- **DC-GA-041** (CONVERTER/REFINAR) IA integrada; agents não são verdade nem
  authority.
- **DC-GA-042** (ADAPTAR/REFINAR) Catálogo de verticais deixa de ser mapa
  arquitetural.
- **DC-GA-043** (CONVERTER/ADICIONAR) Reconciliation Reality ↔
  Representation.
- **DC-GA-044** (ADAPTAR/REFINAR) Operational × Execution Workflow.
- **DC-GA-045** (ADAPTAR/REFINAR) Field→Core adaptado e testável, com
  obrigação de evidência.

Linguagem: State, adoption, outcome, offering, reuse e lifecycle ownership são
CANDIDATO; control plane, capability, agent e application são NÃO TRADUZIDO
(agent não é o agente da Elpis; capability não é a "capacidade" da camada de
criação);
"platform" é REJEITADO e só aparece citado.

---

## Decisões frequentes

| Situação                                | Faça                           |
| --------------------------------------- | ------------------------------ |
| Proposta de camada ou módulo de topo    | `/task:testar-camada`          |
| Promover solução interna ou de campo    | `/task:testar-promocao`        |
| Vertical ou offering nova               | `/task:testar-vertical`        |
| Reutilizar ou criar nome de arquitetura | `/task:testar-nome`            |
| Escrever `Connections` ou `workflow`    | Qualificar sempre              |
| Medir bootstrap técnico                 | Separado de adoption e outcome |

---

## Simplicity Gate da DR-02

DESCARTAR: as quatro "platforms" da Palantir como blueprint; `Vertical =
Foundry temático`; hierarquia única de artifacts; Visualization como terminal
obrigatório; `Elpis = FDE`.

ADIAR na origem (exceção 1B para o piloto acima): entrega estilo Apollo;
classificação final da Elpis/Umbrella (naming físico pela DC-GA-145);
nomenclatura final das camadas antes das DR-03/06 (a DR-06 manteve adiado o
naming final de Product, Offering e Shared Capability); qualquer sistema de
topo novo.

CONVERTER ou ADAPTAR agora: arquitetura convergente; Access ≠ Representation;
Representation/State antes de Logic/AI; Authority/Action first-class; IA
integrada ao operational system; vertical = composição; problema novo ≠ camada
nova; Internal Problem → Reusable Capability; tipo separado de lifecycle;
instalação separada de deployment.

---

## Não faça

- ❌ Criar camada, sistema de topo ou vertical permanente para um problema novo.
- ❌ Tratar dashboard como terminal do loop.
- ❌ Deixar um modelo reconstruir o contexto institucional a cada execução.
- ❌ Dar authority ou status de fonte de verdade a um agent.
- ❌ Promover artifact por repetição ou narrativa, sem lifecycle owner.
- ❌ Presumir que mutação interna e writeback ficam consistentes sozinhos.
- ❌ Usar `Connections` ou `workflow` sem qualificador.

---

## Links rápidos

- [Loop funcional](concepts/loop-funcional.md) — MAP-GA-02-A e MAP-GA-02-B
- [Abertos na origem](abertos-na-origem.md) — hipóteses, ADIAR e DESCARTAR
- `~/Palantir/conversao/dr-02.md` — texto aprovado no Gate A
