# Constituição — abertos na origem

> **Propósito**: o que a DR-00.1 deixou sem decisão — hipóteses, contradição,
> lacunas, um finding que pede decisão posterior e uma decisão adiada — e o que
> o Closure Check corrigiu, vigia e manteve adiado, com o estado que a fonte
> declarou. Nada aqui é regra.
>
> **Fonte**: `~/Palantir/conversao/dr-00.1.md` (Gate A, fechada em 19-09-2026;
> versão pós-Closure de 01-10-2026) e `~/Palantir/conversao/closure-check.md`
> (aprovado em 01-10-2026)
>
> **Validado em**: 25-10-2026

O estado de cada item é o declarado na origem em 01-10-2026. Ele só muda quando
uma DR posterior adjudica o item citando o ID; tratar o tema sem citar o ID não
encerra nada e vira observação sobre a origem. Os handoffs da DR e a recepção
nas DRs de destino ficam no mapa de conversão
(`artefatos/conversao/dr-00.1.md`).

Linguagem: outcome e product são CANDIDATO no Léxico, e capability é NÃO
TRADUZIDO; aparecem aqui como texto da fonte.

## Hipóteses

Status epistemológico: não comprovadas. Use só como hipótese marcada.

### HP-GA-001 · IA Vertical como instanciação, não identidade

A definição atual de IA Vertical pode sobreviver como forma de oferta ou
composição, enquanto a teoria da Orison se torna mais ampla.

- **Estado na origem:** aberta; adjudicar em DR-01/02.

### HP-GA-002 · Mudança de workflow pode ser necessária

A regra "sem alterar a ordem de funcionamento prévia" pode ser restritiva demais
para transformação operacional. O workflow em questão é o processo do cliente
(Operational Workflow, no Léxico).

- **Estado na origem:** aberta; adjudicar em DR-04.
- **Observação da conversão:** a DR-04 trata o tema em DC-GA-079 (Minimum
  Necessary Operational Change) e CT-GA-020, sem citar o ID; segue aberta.

### HP-GA-003 · Connections → Intelligence → Visualization pode não ser a arquitetura final

Preservar como baseline histórico e testar.

- **Estado na origem:** aberta; testar em DR-02/03.

### HP-GA-004 · Outcome attribution

"Sem resultado documentado, não há entrega" permanece forte, mas o padrão de
atribuição causal e o momento em que o outcome encerra ou expande um deployment
ficam por definir.

- **Estado na origem:** aberta; definir em DR-04/12.
- **Observação da conversão:** a DR-04 trata o tema em DC-GA-083, DC-GA-084 e
  HP-GA-026, sem citar o ID; segue aberta.

## Contradição

### CT-GA-001 · Workflow invariável?

Em 09-2026, o `Modelo de Negócios` afirmava que a solução melhora o processo
"sem alterar a ordem de funcionamento prévia". Isso pode conflitar com
transformação operacional real quando o processo do cliente precisa mudar. A
DR-00.1 não adjudica.

- **Estado na origem:** aberta; handoff DR-04.
- **Observação da conversão:** a DR-04 trata o tema em DC-GA-079 e CT-GA-020,
  sem citar o ID; segue aberta.

## Lacunas

Requisitos para as conversões seguintes, não decisões. Descrevem a Ground Truth
de Tático na data da DR (09-2026).

### GP-GA-001 · Learning loop ausente

Tático não tinha formulação explícita para transformar outcome e field learning
em "capability reutilizável" (texto da fonte).

- **Estado na origem:** aberta, como requisito das conversões posteriores.

### GP-GA-002 · Granularidade ausente

Tático não tinha unidades explícitas causal × comercial × jurídica.

- **Estado na origem:** aberta, como requisito das conversões posteriores.

## Finding que pede decisão posterior

### F-GA-00.1-02 · Unidade atual é estreita

Em 09-2026, o `Modelo de Negócios` organizava a oferta como IA Vertical /
Infraestrutura de IA acoplada a um processo-alvo: útil como possível forma de
oferta, mais estreita que a teoria causal do programa. A fonte manda decidir
depois.

- **Estado na origem:** decisão posterior; ligado a HP-GA-001.

## Decisão adiada

### DC-GA-007 · Categoria econômica/organizacional da Orison

**Eixo A: ADIAR · Eixo B: N/A.** Não forçar agora a Orison às categorias
produto, serviço ou engenharia operacional.

- **Gatilho de reabertura:** quando (a) Product → Integration → Project tiver
  sido convertido na DR-06 do Gate **e** (b) houver modelo econômico
  suficientemente definido para avaliar estrutura de oferta e precificação.
  Revisão final em DR-12. As duas condições são exigidas juntas.
- **Estado na origem:** adiada; nada implementado.
- **Observação da conversão:** a DR-06 converte o macro (DC-GA-128 a 132),
  o que cumpre a condição (a), sem citar este ID; a (b) segue com a DR-12, e a
  decisão continua adiada.

## Closure Check

Fonte: `~/Palantir/conversao/closure-check.md` (aprovado em 01-10-2026). O
Closure não reabre unidade; corrige a integração entre elas. As quatro
correções e os cinco watch items ficam aqui com o estado que a fonte declarou.

### Correções de Closure

#### CT-GA-038 · Expansion linear no mapa constitucional × dois eixos reais

A DR-00.1 ainda mostrava a sequência linear; as DR-01/05/06 mostraram dois
eixos a partir do outcome (reproduzidos da fonte):

```text
Feedback → Learning → Reuse/Productization → Expansion
```

```text
Outcome
├─→ Account Deepening / Next Loop
└─→ Field Learning → Reuse/Productization / Learning Transfer
```

- **Estado na origem:** disposição proposta (corrigir o mapa constitucional,
  sem reabrir decisão de unidade), executada pela DC-GA-141 no texto
  pós-Closure da DR-00.1 (`concepts/loop-causal.md`).

#### CT-GA-039 · Future Obligation Acceptance × stewardship já existente

A DC-GA-123 nasceu antes da consequência econômica plena das DC-GA-119/124: na
Orison, artifacts customer-specific já geram obrigação futura.

- **Estado na origem:** disposição executada; definição e PG-GA-06-06
  corrigidos para consolidação contra N obrigações paralelas (DC-GA-142;
  `kb/engenharia/ciclo-de-vida/concepts/produtizacao.md`).

#### CT-GA-040 · ADIAR Ontology em código/Umbrella com gatilho DR-05/06 já satisfeito

As DR-02/03 adiaram a classificação da Elpis/Umbrella até as boundaries de
Representation, Human × System e Ownership fecharem; elas fecharam. O que fecha
e o que segue adiado (reproduzidos da fonte):

```text
REPRESENTATION / STATE
deve ser independente do runtime de execução

ENGINE / TOOLCHAIN / EXECUTION
pode ser implementado majoritariamente por Umbrella/Elpis
sem possuir semantic/operational authority
```

```text
Ontology em código = produto/runtime X
Umbrella = produto/runtime Y
substrate físico
naming final
deployment topology
```

- **Estado na origem:** disposição executada; boundary funcional fechada
  (DC-GA-144), atribuição física e naming seguem ADIAR (DC-GA-145).

#### CT-GA-041 · Mapa mestre sem Reconciliation/Sustain

A primeira versão transversal saltava de Operational Action para Production e
só representava expansão e aprendizado depois do outcome.

- **Estado na origem:** disposição executada; runtime e deployment separados
  no mapa mestre, Reconciliation constitucional (DC-GA-146) e SUSTAIN como
  terceiro ramo (DC-GA-147; `concepts/arquitetura-transversal.md`).

### Watch items (não bloqueiam o Gate)

- **WI-GA-01 · Project duration × Outcome horizon:** alguns outcomes podem
  exigir horizonte maior que o Project de build; a DR-12 testa economics e
  tempo; se preciso, o Project faz handoff formal da medição para
  Operation/Evolution sem declarar o deployment causalmente fechado.
- **WI-GA-02 · Promotion economics sem thresholds numéricos:** intencional;
  pertence à DR-12.
- **WI-GA-03 · Selection Function operacional:** workflow comercial (texto da
  fonte, sem qualificação), estágios de evidência, score dos graduais e
  handoff Acquisition → First Loop pertencem à DR-07. Observação da conversão:
  a DR-07 (`kb/comercial/venda/`) entrega o fluxo comercial (MAP-GC-07-A), os
  relógios (DC-GC-07-012) e o handoff para Projetos com owner do checkpoint
  (PG-GC-07-04), sem score dos graduais e sem citar este ID; o watch item
  segue como a fonte o declarou.
- **WI-GA-04 · Artifact/Knowledge registry:** contracts e traces definidos;
  registry, versão e history pertencem à DR-11.
- **WI-GA-05 · Security beyond minimum authority:** Authority Contract e
  credential ceiling existem; enforcement granular e security topology
  pertencem à DR-13.

### ADIAR audit

Gatilhos não satisfeitos, que seguem válidos na fonte: aparato formal de
founder-control; deployment "control plane" ao estilo Palantir; maquinaria de
branching, proposals e protected resources; security topology fina; mapping
Foundry/Gotham; tooling de interfaces; Product Council/RFC; "platform" de
packaging e versioning; compensation e orchestration universais; definição de
categoria antes das DR-09/12. Gatilho satisfeito e corrigido no Closure: a
boundary funcional Ontology em código × Elpis/Umbrella (DC-GA-144, DC-GA-145). Observação
da conversão: a DR-09 (`kb/comercial/design/`, 30-10-2026) fechou sem definir
categoria; a entrada segue como a fonte a declarou.

### Fila de consolidação lexical

A fonte manda consolidar o Léxico logo depois do Gate e antes da DR-07. No
Léxico capturado em 19-10-2026, a fila aparece executada: workflow, Connections,
core, FDE, maintainable customization, Ontology, Action, authority, integration
e O&M (Sustain) estão TRADUZIDO. A fila manda distinguir os quatro sentidos de
product; é a entrada de product no Léxico que o mantém CANDIDATO até a
canonização. Offering também segue CANDIDATO, com a adjudicação indicada para a
DR-09 na entrada dele; a DR-09 fechou sem adjudicar o termo. Observação da
conversão, sem adjudicar o Léxico.
