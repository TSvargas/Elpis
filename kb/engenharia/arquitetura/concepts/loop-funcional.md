# Loop funcional

> **Propósito**: a arquitetura funcional mínima da Orison, do acesso à
> realidade até o feedback, com Representation/State, Logic/AI, Authority e
> Action separados, e a antiga stack `Connections → Intelligence →
> Visualization` reposicionada.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-02.md`, MAP-GA-02-A, MAP-GA-02-B,
> MC-02-002, DC-GA-027 a 031, DC-GA-037 e DC-GA-043 (Gate A, fechada em
> 28-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

Em 09-2026 a arquitetura da Orison era `Connections → Intelligence →
Visualization`: captava acesso a dados, processamento e superfície de consumo,
mas comprimia representação e estado em "Intelligence", tratava Visualization
como terminal e não tornava Authority nem Action first-class (F-GA-02-04). A
DR-02 a substitui por um loop que separa as funções (MC-02-002 ·
CONVERTER/SUBSTITUIR) e rebaixa os três nomes de "arquitetura completa" a
funções e superfícies a reposicionar, preservando o que tinham de útil
(DC-GA-028 · ADAPTAR/SUBSTITUIR). A substituição é teórica e provisória: state,
writeback e reconciliation em detalhe ficam para a DR-03.

Linguagem: State, adoption, outcome, installation, production e write-back são
CANDIDATO; Action, Authority, Function, deployment e integration, TRADUZIDO;
`Connections` só qualificado ou como nome da stack antiga; application e agent
(não o agente da Elpis), NÃO TRADUZIDO. `workflow` sempre qualificado.

---

## O conceito

### MAP-GA-02-A · Arquitetura funcional mínima (reproduzido da fonte)

```text
REALITY / SOURCE SYSTEMS
        ↓
ACCESS / INTEGRATION
conectar · sincronizar · ler/escrever por boundary
        ↓
OPERATIONAL REPRESENTATION / STATE
o que existe · relações · estado · contexto persistente
        ↓
LOGIC / AI
rules · Functions · models · agents · inference
        ↓
AUTHORITY
quem/que contexto pode legitimar a mudança
        ↓
ACTION / EXECUTION
mutação / side effect governado
   ├─→ MUTATION · OPERATIONAL REPRESENTATION / STATE
   └─→ WRITEBACK via ACCESS / INTEGRATION
              ↓
       REALITY / SOURCE SYSTEMS
              ↓
       RECONCILIATION
              ↓
       OPERATIONAL REPRESENTATION / STATE
              ↓
ADOPTION / ROUTINE CHANGE
              ↓
OUTCOME
              ↓
FEEDBACK / LEARNING
resultado · observação · reconciliação · atualização · reuse signal
```

Applications, Interfaces e Visualization atravessam várias etapas sem formar
necessariamente uma camada. Operational Workflow e Execution Workflow podem se
mapear, mas não são a mesma coisa ([nomes-e-fronteiras.md](nomes-e-fronteiras.md)).

### Access ≠ Representation

Conectar CRM, ERP, planilha, banco ou API resolve acesso; não define o
significado institucional de objetos, relações, estado, previsões, regras ou
authority (F-GA-02-03). Connections·Integração dá acesso e sincronização; uma
camada distinta representa significado, relações e estado (DC-GA-027 ·
CONVERTER/ADICIONAR).

Representation/State é diferente de Logic/AI: um modelo não deve reconstruir a
realidade institucional do zero a cada execução (F-GA-02-06). "Intelligence"
deixa de ser recipiente único para semântica, inferência e execução (DC-GA-030
· ADAPTAR/REFINAR).

I/O/C/R da Operational Representation, na fonte: input dados + semântica +
relações + state; output contexto persistente comum; custo modelagem e
manutenção semântica; retorno esperado logic e agents não reconstroem contexto a
cada execução.

### Authority e Action first-class

A arquitetura distingue informar ou recomendar de executar mudança real
(F-GA-02-07) e preserva `proposta/logic → authority → action`; o detalhamento é
da DR-03 (DC-GA-031 · CONVERTER/ADICIONAR).

### Visualization é superfície

Dashboard pode ser útil, mas o terminal relevante é Action → novo estado →
Outcome; a visualização pode existir antes, durante ou depois da ação
(F-GA-02-05). Dashboards e Command Center continuam válidos quando úteis, sem
ser o terminal universal (DC-GA-029 · ADAPTAR/REFINAR).

### Dois estados que precisam reconciliar

Uma execução pode mutar a representação interna e/ou produzir side effect no
source system, e os dois caminhos podem divergir (F-GA-02-19). Action não
implica consistência automática: a arquitetura reserva caminhos distintos para
mutação da representação e writeback nos source systems, seguidos de
reconciliation explícita; contract mínimo e failure modes são da DR-03
(DC-GA-043 · CONVERTER/ADICIONAR).

### Instalação não é deployment

Reduzir bootstrap, install ou build técnico não demonstra adoption, mudança
operacional ou outcome (F-GA-02-13). O bootstrap técnico se mede separado de
deployment, adoption e outcome (DC-GA-037 · CONVERTER/ADICIONAR).

### MAP-GA-02-B · Antiga stack → função preservada (reproduzido da fonte)

```text
CONNECTIONS antigo
→ preserva função de Access / Integration
→ não representa meaning/state

INTELLIGENCE antigo
→ divide-se em Representation/State + Logic/AI
→ execution deixa de ficar implícita

VISUALIZATION antigo
→ vira Application / Interface / Observability surface
→ não é terminal universal

+
AUTHORITY / ACTION / FEEDBACK
→ adicionados como funções que faltavam
```

---

## Relacionados

- [Lógica e IA](logica-e-ia.md) e [Nomes e fronteiras](nomes-e-fronteiras.md)
- `kb/conselho/constituicao/concepts/loop-causal.md` — o loop causal servido
