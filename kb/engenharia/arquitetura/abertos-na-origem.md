# Arquitetura — abertos na origem

> **Propósito**: o que a DR-02 deixou sem decisão — hipóteses, contradições,
> lacunas, decisões adiadas, a superada e as descartadas — com o estado que a
> fonte declarou. Nada aqui é regra.
>
> **Fonte**: `~/Palantir/conversao/dr-02.md` (Gate A, fechada em 28-09-2026)
>
> **Validado em**: 20-10-2026

O estado de cada item é o declarado na origem. Ele só muda quando uma DR
posterior adjudica o item citando o ID; tratar o tema sem citar o ID não encerra
nada e vira observação sobre a origem. Os handoffs da DR e a recepção nas DRs de
destino ficam no mapa de conversão (`artefatos/conversao/dr-02.md`). "Observação
da conversão" marca leitura da Elpis, não da fonte.

Decisão posterior do Nobel aparece separada do estado na origem, com fonte,
data e escopo; não reclassifica retroativamente o Gate A.

Linguagem: "platform" é REJEITADO e "control plane", capability e environment
são NÃO TRADUZIDO, todos como texto citado da fonte; Link, State e offering são
CANDIDATO; "core" é texto da fonte (termo aposentado). Connections e workflow
vão qualificados.

## Hipóteses (itens em quarentena)

Status epistemológico: não comprovadas. Use só como hipótese marcada.

### HP-GA-010 · Connections organizacional pode reaparecer como relations/links na Ontology

Plausível e alinhada às notas do Founder, mas não canonizar por semelhança de
nome.

- **Estado na origem:** a DR-03 deve testar a função.

### HP-GA-011 · Umbrella pode se tornar Toolchain/Runtime da Ontology

Compatível com o rumo de 09-2026.

- **Estado na origem:** boundary concreta depende das DR-03/05.

### HP-GA-012 · Catálogo de verticais pode sobreviver como domain packaging

Não como arquitetura central.

- **Estado na origem:** testar depois contra a Selection Function e a DR-07.
- **Observação da conversão:** a DR-07 diz que a unidade vendida é o First Loop
  dentro de Problem × Account, não a vertical genérica (DC-GC-07-001,
  F-GC-07-05; `kb/comercial/venda/`). Restringe a leitura do catálogo sem
  adjudicar a existência dele como domain packaging e sem citar este ID. A
  DR-09 (`kb/comercial/design/`, 30-10-2026) não trata catálogo de verticais;
  segue aberta.

### HP-GA-013 · Applications/Workflows podem ser interfaces compostas sobre o loop causal, não camada única

Título da fonte; "Workflows" não vem qualificado nela, e a hipótese vale para
Operational e Execution Workflow até as DR-03/04 fecharem a posição.

- **Estado na origem:** as DR-03/04 devem fechar a posição.

### HP-GA-014 · Shared Orison Mechanisms podem ser poucos e estáveis, com grande parte da variedade em domain/customer instantiation

- **Estado na origem:** as DR-03/06 adjudicam.
- **Observação da conversão:** a DR-06 define os escopos (DC-GA-116 a 118) e
  deixa Domain Pattern como hipótese de leverage (HP-GA-036), sem citar este
  ID; segue aberta.

### HP-GA-015 · Field→Core funciona na Orison com gate de promoção explícito

- **Teste:** nos primeiros deployments, observar se um artifact nascido no
  campo consegue ser reutilizado num segundo contexto depois de separar
  specificity de invariant, sem transferir assumptions locais.
- **Estado na origem:** falha em generalizar mantém o artifact local; sucesso
  não promove automaticamente sem lifecycle owner.
- **Observação da conversão:** a DR-06 torna o lifecycle owner condição do
  gate final (DC-GA-124, PG-GA-06-06), sem citar este ID; a hipótese segue
  sem teste em deployment real.

## Contradições

### CT-GA-006 · Connections × Connections × Connections

O mesmo nome designa integração de dados, relações interdepartamentais e
orquestração interna. Homonímia não prova identidade funcional.

- **Observação da conversão:** a DR trata o tema em DC-GA-039, sem citar o ID.

### CT-GA-007 · Visualization como output × Action como transformação

O modelo de 09-2026 trata visualização como camada final; a teoria emergente
trata mudança de estado como terminal operacional.

- **Observação da conversão:** a DR trata o tema em DC-GA-029, sem citar o ID.

### CT-GA-008 · Vertical = Foundry temático × Vertical = composition

A Ground Truth cria mini-plataformas; a DR-02 sustenta composição sobre
mecanismos compartilhados.

- **Observação da conversão:** a DR trata o tema em DC-GA-032, sem citar o ID;
  a DR-06 fecha a composição final (DC-GA-126), também sem citá-lo.

### CT-GA-009 · Elpis = FDE × Elpis como harness/toolchain

O Protocolo Macro declara "Elpis é o FDE"; a DR-05 mostrou que FDE é conjunto
de funções com partes humanas e institucionais não automatizáveis. A
equivalência literal não sobrevive.

- **Observação da conversão:** descartada no Simplicity Gate da DR-02; correção
  definitiva encaminhada à DR-05. A DR-05 substitui a equivalência em CT-GA-024
  e DC-GA-092 (`kb/campo/funcoes/concepts/sistema-de-campo.md`), sem citar o
  ID; segue aberta.

### CT-GA-010 · LLM como núcleo operacional único × Logic plural

O modelo de 09-2026 concentra cognição em LLM; a arquitetura Palantir e a DR-03
exigem também rules, Functions, lógica determinística, models e authority.

- **Observação da conversão:** a DR trata o tema no MAP-GA-02-A (Logic/AI plural) e
  em DC-GA-041, sem citar o ID.

### CT-GA-011 · Road Paving automático × selective productization

Specificity repetida é signal, não promoção automática.

- **Observação da conversão:** a DR trata o tema em MC-02-001, sem citar o ID;
  Road Paving é redefinido na DR-06, que o substitui por Selective Promotion
  (DC-GA-127), também sem citar o ID; segue aberta.

## Lacunas

Descrevem a Ground Truth de 09-2026; requisitos, não decisões.

### GP-GA-007 · Operational Representation/State ausente como camada explícita

Vivia implicitamente entre Connections e Intelligence.

### GP-GA-008 · Authority/Action ausentes como boundaries arquiteturais explícitas

Intelligence podia decidir ou executar sem contract claro.

### GP-GA-009 · Taxonomia de artifacts mistura tipo e lifecycle

Não havia separação formal entre o que é e quem possui, mantém ou reutiliza.

- **Observação da conversão:** a DR-06 cria o Three-Axis Artifact Model
  (DC-GA-113) e nomeia a lacuna de novo como GP-GA-038, sem citar este ID;
  segue aberta.

### GP-GA-010 · Semântica de Connections precisa ser desambiguada

Três conceitos diferentes compartilham o mesmo nome.

### GP-GA-011 · Boundary Elpis/Umbrella × Ontology × runtime não está explícita

Não resolver por analogia nesta DR.

### GP-GA-012 · Reconciliação Reality ↔ Representation sem protocolo Orison

A DR-03 deve definir state ownership, writeback, failure handling e
reconciliation mínima.

### GP-GA-013 · Operational Workflow × Execution Workflow sem contrato de mapeamento

As DR-03/04/05 devem decidir quando um Execution Workflow representa, assiste
ou executa um Operational Workflow.

## Decisões adiadas

### MC-02-003 e DC-GA-036 · Infraestrutura de entrega estilo Apollo

**Na origem: Eixo A: ADIAR · Eixo B: N/A.** Título da DC-GA-036: "Apollo-like
control plane".

- **Gatilho:** múltiplos environments ou runtimes de cliente começarem a gerar
  custo de deployment manual, incompatibilidade, drift, risco de rollback ou
  release, ou overhead de manutenção recorrente.

**Decisão posterior do Nobel · 1B · 11-12-2026:** para o repositório do produto,
`~/Orison/Engenharia/piloto`, fica superado o adiamento de MC-02-003 e
DC-GA-036. O motor de atualização será construído e testado já no piloto, sem
esperar o segundo deployment: release assinada por digest, canal por conta,
pull, migração com backup, rollback, recall e pacote offline. É decisão de
construção e teste, não evidência de implementação ou aceite.

Fonte da decisão: `~/Orison/Engenharia/piloto/AGENTS.md`, seção "Decisões do
Founder · servidor, frota e sensores". Contrato de construção e teste:
`~/Orison/Engenharia/piloto/docs/servidor-e-frota.md`. A 1B não abre control
plane próprio na Elpis; esse permanece fora do programa por ora em
`artefatos/ativos/dark-factory/programa.md`.

### ADIAR do Simplicity Gate da DR-02

- Infraestrutura de entrega estilo Apollo até existir complexidade real de
  frota e release (estado histórico; superado para o piloto pela 1B acima).
- Classificação final da Elpis/Umbrella como "platform", runtime ou "control
  plane": a boundary funcional fechou na DC-GA-144 (Closure); naming e runtime
  físico seguem adiados pela DC-GA-145.
- Nomenclatura final das camadas antes das DR-03/06. A DR-06 mantém adiado o
  naming final de Product, Offering e Shared Capability.
- Qualquer novo sistema de topo ("top-level platform" na fonte).

## Decisão superada

### DC-GA-038 · Elpis/Umbrella sem classificação prematura

**SUPERSEDIDA PELO CLOSURE CHECK.** O gatilho DR-03/05/06 foi satisfeito. A
boundary funcional fechou pela DC-GA-144: Representation/State permanece
independente do runtime, e Elpis/Umbrella pode implementar
Engine/Toolchain/Execution sob Authority Contracts. Naming, substrate e
topologia física de runtime continuam ADIADOS pela DC-GA-145 (CT-GA-040, em
`kb/conselho/constituicao/abertos-na-origem.md`).

## Decisões descartadas

### DC-GA-040 · Não criar taxonomia de plataformas Orison agora

**Eixo A: DESCARTAR · Eixo B: N/A.** Título citado da fonte.

- **Razão:** não há problema que exija múltiplos top-level software systems;
  copiar quatro "platforms" criaria boundary artificial.
- **Premissa de reabertura:** surgir capability com runtime, lifecycle, users e
  operating boundary realmente independentes.

### DESCARTAR do Simplicity Gate da DR-02

Sem razão e premissa próprias na fonte, além da DC-GA-040:

- as quatro "platforms" da Palantir como blueprint organizacional da Orison
  (DC-GA-040);
- `Vertical = Foundry temático` como princípio arquitetural (F-GA-02-17,
  DC-GA-032);
- uma hierarquia única
  `Platform → Product → Module → Capability → Primitive → Application → Workflow`
  (F-GA-02-14, DC-GA-034);
- Visualization como terminal obrigatório (DC-GA-029);
- a equivalência literal `Elpis = FDE` (CT-GA-009).

## Pendências de DRs anteriores que a DR-02 toca sem citar

Seguem abertas, porque a DR-02 não cita o ID:

- **HP-GA-003** (DR-00.1) · `Connections → Intelligence → Visualization` pode
  não ser a arquitetura final: a DR-02 decide o conteúdo em DC-GA-028.
- **HP-GA-001** (DR-00.1) e **HP-GA-005** (DR-01) · IA Vertical como forma de
  oferta: a DR-02 trata vertical como composição (DC-GA-032) e o catálogo como
  domain packaging (DC-GA-042), sem nomear IA Vertical.
