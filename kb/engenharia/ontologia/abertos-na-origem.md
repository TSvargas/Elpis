# Ontology — abertos na origem

> **Propósito**: o que a DR-03 deixou sem decisão — hipóteses, contradições,
> lacunas, decisões adiadas, a reclassificada e as descartadas — com o estado
> que a fonte declarou. Nada aqui é regra.
>
> **Fonte**: `~/Palantir/conversao/dr-03.md` (Gate A, fechada em 29-09-2026,
> versão pós-Closure)
>
> **Validado em**: 21-10-2026

O estado de cada item é o declarado na origem. Ele só muda quando uma DR
posterior adjudica o item citando o ID; tratar o tema sem citar o ID não encerra
nada e vira observação sobre a origem. Os handoffs da DR e a recepção nas DRs de
destino ficam no mapa de conversão (`artefatos/conversao/dr-03.md`). "Observação
da conversão" marca leitura da Elpis, não da fonte.

Linguagem: Object, Link, State, Policy e Type Mapping são CANDIDATO; agent e
"semantic layer" são NÃO TRADUZIDO, termos da fonte. "Contract" é contract
técnico. `workflow` e `Connections` vão qualificados; "meta-workflow", na fonte,
é o Execution Workflow da Elpis anterior à reforma.

## Hipóteses (itens em quarentena)

Status epistemológico: não comprovadas. Use só como hipótese marcada.

### HP-GA-016 · A Ontology em código hospeda a linguagem/representation/state da Ontology

Fortemente compatível.

- **Estado na origem:** testar no desenho técnico posterior ao Gate, sem
  definir o protocolo pela ferramenta.

### HP-GA-017 · Elpis/Umbrella implementa grande parte do Engine/Toolchain

Compatível com meta-workflows, agents, Connections·Orquestração e execução.

- **Estado na origem:** a DR-05 define os limites humanos e institucionais.
- **Observação da conversão:** a DR-05 trata os limites em DC-GA-094,
  MAP-GA-05-D e HP-GA-028 (`kb/campo/funcoes/`), sem citar o ID; segue aberta.

### HP-GA-018 · Connections organizacional pode virar typed Links entre Objects

- **Estado na origem:** testar em loops reais; não preservar departamentos como
  Objects ou Links só para salvar o mapa histórico.

### HP-GA-019 · Cinco rights são suficientes inicialmente

`READ/PROPOSE/EXECUTE/APPROVE/ADMIN` devem sobreviver aos primeiros loops.

- **Estado na origem:** adicionar granularidade só mediante falha.

### HP-GA-020 · State Contract reduz drift entre a Ontology em código e systems externos

- **Estado na origem:** validar primeiro em loops com Asaas, Cal e CRM.

### HP-GA-021 · Meta-workflows Elpis são bons protótipos de Action contracts

- **Estado na origem:** validar quais invariantes transferem e quais são
  específicos de gestão de ativos.

## Contradições

### CT-GA-012 · Notion como Ground Truth × Representation ≠ universal source of truth

- **Estado na origem:** resolver por escopo: canon documental pode ter uma
  fonte; estado operacional pode ter várias fontes authoritative.
- **Observação da conversão:** a DR trata o tema em DC-GA-051, sem citar o ID.

### CT-GA-013 · Elpis Decisor/Produtor × Authority real

A separação é boa, mas parte do scope de write ainda era contract em prosa e
permission de tooling, sem representar a legitimidade institucional.

- **Observação da conversão:** a DR trata o tema em MC-03-002 e DC-GA-054, sem citar
  o ID.

### CT-GA-014 · "ferramenta = Ontology" × Ontology como protocolo

Um substrate pode hospedar linguagem, state e conhecimento, mas a Ontology não é
definida pela ferramenta.

- **Observação da conversão:** a DR trata o tema em DC-GA-047, sem citar o ID.

### CT-GA-015 · "Elpis = motor da Ontology" × AI/runtime plural

Elpis/Umbrella pode executar grande parte da toolchain, mas authority, source
systems e Actions humanas ou do cliente ficam fora do runtime.

- **Observação da conversão:** a fronteira funcional fechou na DC-GA-144 (Closure,
  via DC-GA-069), sem citar o ID.

### CT-GA-016 · Single mutation gate × external systems

O meta-workflow único funciona dentro da Elpis; no mundo real, Actions podem
tocar vários sistemas com falha parcial e reconciliação.

- **Observação da conversão:** a DR trata o tema em MC-03-004 e DC-GA-059, sem citar
  o ID.

### CT-GA-017 · Client dependency desejada × artificial lock-in

A Ontology pode criar embeddedness legítima por profundidade operacional; não
deve criar dependência ocultando dado ou significado, nem dificultar a saída.

- **Observação da conversão:** o Simplicity Gate da DR descarta "artificial lock-in
  como objetivo", sem citar o ID.

## Lacunas

Descrevem a Ground Truth de 09-2026; requisitos, não decisões.

### GP-GA-014 · Ontology Protocol Orison não existe formalmente

Faltam primitives, contracts e lifecycle independentes do substrate.

### GP-GA-015 · State Contract ausente

Sem template de identity/source/provenance/freshness/write/reconciliation.

### GP-GA-016 · Action Contract ausente

Sem template de inputs, preconditions, authority, efeito esperado, side
effects, audit e tratamento de falha.

### GP-GA-017 · Authority Contract ausente

Havia Decisor/Produtor, sem modelo geral de read/propose/execute/approve/admin
+ legitimidade institucional.

### GP-GA-018 · Semantic Authority por deployment ausente

Quem valida significado, definições concorrentes e exceções com o SME ou owner
do cliente fica para as DR-04/05.

- **Observação da conversão:** a DR-04 nomeia a Data/Semantic Authority do
  cliente e o semantic owner dos gatilhos (DC-GA-074, DC-GA-088), sem citar o
  ID; segue aberta para a DR-05. A DR-05 trata o tema em F-GA-05-05 e
  MC-05-002 (meaning jointly formalized, customer-legitimized), também sem
  citar o ID; segue aberta.

### GP-GA-019 · Reconciliation Protocol ausente

Havia práticas locais, como a conciliação com o Asaas, sem protocolo
transversal.

### GP-GA-020 · Ontology Change Lifecycle ausente

Sem a sequência comum create → validate → test → approve → activate → observe →
evolve/deprecate.

### GP-GA-021 · Client semantics packaging/ownership aberto

A DR-06 fecha shared mechanics × domain/customer artifacts × lifecycle
ownership.

- **Observação da conversão:** a DR-06 trata o tema em DC-GA-116 a 119 e
  MC-06-004 (`kb/engenharia/ciclo-de-vida/`), sem citar este ID; segue
  aberta.

### GP-GA-022 · Semantic Revalidation Protocol ausente

Falta definir que eventos obrigam a revalidar o significado mesmo sem
divergência técnica.

## Decisões adiadas

### MC-03-006 · parte adiada: maquinaria completa de mudança

**ADIAR** branch, proposal e protected resource até haver colaboração
concorrente, breaking changes ou risco operacional que pague a complexidade (o
lifecycle mínimo é ADAPTAR/ADICIONAR).

### MC-03-007 e DC-GA-064 · Foundry/Gotham Type Mapping

**Eixo A: ADIAR · Eixo B: N/A.**

- **Gatilho:** dois domínios de representação reais precisarem compartilhar
  conceitos mantendo lifecycle e runtime independentes.

### DC-GA-062 · Maquinaria completa de governança de mudança da Palantir

**Eixo A: ADIAR · Eixo B: N/A.** Branching, proposals, protected resources,
frameworks de migração de schema e topologia complexa de policy.

- **Gatilho:** primeiro caso em que mudança direta controlada não é segura ou
  reversível o suficiente.

### DC-GA-063 · Maquinaria de segurança fina

**Eixo A: ADIAR · Eixo B: N/A.** Não reproduzir markings, matrizes de policy
por Object ou Property nem sistemas por célula.

- **Gatilho:** dados, regulação ou segmentação de clientes exigirem enforcement
  além de rights simples com scope.

### ADIAR do Simplicity Gate da DR-03

Branching/proposals/protected resources; segurança fina por Object, Property ou
célula; type mapping estilo Foundry↔Gotham; framework complexo de migração de
schema; orquestração genérica de compensação; atribuição física e naming final
Ontology em código × Elpis/Umbrella depois da fronteira funcional; implementação física
da Engine/Toolchain.

## Decisão reclassificada

### DC-GA-069 · Ontology em código × Elpis/Umbrella boundary

**GATILHO SATISFEITO · RECLASSIFICADA NO CLOSURE CHECK.** Fronteira funcional
fechada pela DC-GA-144: Representation/State existe independente do runtime;
Elpis/Umbrella pode implementar Engine/Toolchain/Execution sob Authority
Contracts e sem authority semântica ou operacional própria. Atribuição física,
naming, storage e topologia de deployment seguem ADIADOS pela DC-GA-145, cujo
gatilho é o desenho conjunto Ontology em código + Umbrella depois da canonização
(CT-GA-040, em `kb/conselho/constituicao/abertos-na-origem.md`).

## Decisões descartadas

### DC-GA-065 · Framework universal de transação distribuída e rollback

**Eixo A: DESCARTAR · Eixo B: N/A.**

- **Razão:** não existe garantia geral nem na Palantir; construir uma abstração
  universal agora seria complexidade falsa.
- **Premissa de reabertura:** uma classe recorrente de Actions multi-sistema
  exigir orquestração ou compensação comum.

### DC-GA-066 · Ontology da empresa inteira de antemão

**Eixo A: DESCARTAR · Eixo B: N/A.**

- **Razão:** viola loop-first e cria taxonomia sem prova operacional.
- **Premissa de reabertura:** nenhuma; o crescimento continua incremental por
  loops mesmo em escala.

### DESCARTAR do Simplicity Gate da DR-03

Sem razão e premissa próprias na fonte, além das DC-GA-065 e 066: Ontology como
mero "semantic layer"; Ontology da empresa inteira de antemão; digital twin
universal exaustivo; fonte de verdade única para toda a realidade; write
implícito por agent ou Function; framework universal de transação; premissa
universal de event sourcing ou state machine; ledger de audit monolítico;
lock-in artificial como objetivo.
