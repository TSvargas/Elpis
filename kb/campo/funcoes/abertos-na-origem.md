# Funções de campo — abertos na origem

> **Propósito**: o que a DR-05 deixou sem decisão — hipóteses, contradições,
> lacunas e o que o Simplicity Gate da DR adiou ou descartou — com o estado que
> a fonte declarou, e as pendências de unidades anteriores que ela recebeu.
> Nada aqui é regra.
>
> **Fonte**: `~/Palantir/conversao/dr-05.md` (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

O estado de cada item é o declarado na origem. Ele só muda quando uma DR
posterior adjudica o item citando o ID; tratar o tema sem citar o ID não encerra
nada e vira observação. Os handoffs da DR e a recepção nas DRs de destino ficam
no mapa de conversão (`artefatos/conversao/dr-05.md`). "Observação da
conversão" marca leitura da Elpis, não da fonte.

Linguagem: FDE é TRADUZIDO como Field System e aparece só citado; reuse,
lifecycle ownership, adoption e operator são CANDIDATO; capability é NÃO
TRADUZIDO; workflow vai qualificado.

## Hipóteses (itens em quarentena)

Status epistemológico: não comprovadas. Use só como hipótese marcada.

### HP-GA-028 · Umbrella absorve a maior parte de A/B e parte de C

Na Codifiability Frontier. Testar em deployments; não assumir antes de medir a
intervenção humana real.

### HP-GA-029 · Primeira contratação de Projetos mais consultative/field

Plausível se a Umbrella comprimir o technical build; decisão das DR-10/12 depois
do workload real. Observação da conversão: recebida tematicamente pela DR-10
(`kb/conselho/competencia-decisoria/`), que não cria estrutura de funções
(DC-GC-10-014 · DESCARTAR · N/A) e não cita este ID; segue hipótese, à espera do
workload real e da DR-12.

### HP-GA-030 · O Founder pode cobrir de início a função Consultative/Field

Compatível com authority e trust atuais, mas economicamente finito; medir horas
e bus factor.

### HP-GA-031 · Client-operated + Orison-platform-supported como estado desejável

Para muitos deployments. Não presumir que toda conta quer ou precisa do mesmo
nível de autonomia. "platform" é REJEITADO no Léxico e aparece só como texto da
fonte.

### HP-GA-032 · Field Learning Record começa como artifact leve no deployment

Evitar "knowledge platform" antes da DR-11; testar o mínimo suficiente.

- **Observação da conversão:** o cartão
  `artefatos/templates/implantacao/field-learning-record.md` é o teste; não
  confirma a hipótese.

### HP-GA-033 · Forja/Road Paving reposicionada como Productization Function

A DR-06 decide se a mecânica atual é salvageable ou deve ser substituída.

- **Observação da conversão:** a DR-06 substitui o Road Paving por Selective
  Promotion (DC-GA-127) e deixa a Forja como hipótese (HP-GA-039), sem citar
  este ID; segue aberta (`kb/engenharia/ciclo-de-vida/abertos-na-origem.md`).

## Contradições e tensões

### CT-GA-024 · `Elpis = FDE` × field system multilateral

O harness cobre só o subset técnico e sistemático; a identidade literal deve
desaparecer.

- **Observação da conversão:** a DR-05 substitui a equivalência em DC-GA-092 e
  MC-05-008 (`concepts/sistema-de-campo.md`); a contradição fica registrada
  como a fonte a declara.

### CT-GA-025 · Automação máxima × authority e meaning customer-owned

Mais automation não autoriza o sistema a inventar rights ou semantics.

### CT-GA-026 · Road Paving × selective promotion

Repetição é signal, não condição suficiente para Productization.

### CT-GA-027 · Self-sufficiency × "managed platform/support"

Client ownership não exige zero vendor dependence; é preciso separar operation
autonomy de shared infrastructure.

### CT-GA-028 · Field autonomy × shared consistency

Solução local precisa de velocidade; shared capability precisa de abstraction
e disciplina de lifecycle.

### CT-GA-029 · Codification × tacit loss

Formalizar cedo demais pode apagar o context ou a exception que torna o
mecanismo correto.

### CT-GA-030 · Human residual × "consultoria artesanal"

Trabalho humano legítimo não deve virar desculpa para repetição não acumulada.

## Lacunas

Lacunas da Ground Truth que a DR-05 nomeou. O mecanismo que a DR define não as
encerra: o canon segue pendente na Ontology em código.

### GP-GA-031 · Field Function Contract ausente

Não existe template explícito de quem fornece reality, access, meaning,
authority e adoption e de quem formaliza, constrói e observa.

- **Na Elpis:** seção "Funções de campo" do cartão
  `artefatos/templates/implantacao/actor-coverage.md` e
  `tasks/campo/implantacao/testar-atores.md`.

### GP-GA-032 · Codifiability classification ausente

A Orison não classifica field work por grau de automação legítima.

- **Na Elpis:** `tasks/campo/funcoes/avaliar-trabalho-humano.md`.

### GP-GA-033 · Field Learning Record ausente

Correções, exceptions, failure modes e reusable signals ainda podem ficar presos
em conversa ou indivíduo.

- **Na Elpis:** cartão `field-learning-record` e
  `tasks/campo/funcoes/testar-aprendizado.md`.

### GP-GA-034 · Promotion Candidate Gate ausente

Forja/Road Paving não distingue repeat, invariant, abstraction e lifecycle
obligation.

- **Na Elpis:** fase 1 de `tasks/engenharia/ciclo-de-vida/testar-promocao.md`.
- **Observação da conversão:** a DC-GA-102 e o PG-GA-05-04 aceitam segundo
  contexto plausível; o MAP-GA-05-F pergunta pelo teste. A fonte não diz se
  plausível sem teste basta para a candidatura. O Nobel decide caso a caso
  (24-10-2026): a task registra os estados e leva o contexto a ele.

### GP-GA-035 · Customer Enablement/Handoff Gate ausente

Adoption existe no deployment, mas não há definição de quando o cliente ganhou
ownership operacional suficiente.

- **Na Elpis:** `tasks/campo/funcoes/testar-operacao-cliente.md`.

### GP-GA-036 · Human residual economics ausente

A DR-12 precisa medir onde horas humanas permanecem e se aumentam outcome e
leverage.

### GP-GA-037 · Productization ownership ainda aberto

A DR-06 decide quem assume o lifecycle futuro quando o artifact deixa de ser
local.

- **Observação da conversão:** a DR-06 cria o technical lifecycle owner
  (MC-06-008) e o gate final (DC-GA-124, PG-GA-06-02, PG-GA-06-06) sem citar
  este ID; segue aberta.

## Adiados e descartados pelo Simplicity Gate da DR

Com ID:

- **DC-GA-109 · staffing FDE/DS/Product fixo**: ADIAR, gatilho em
  `concepts/sistema-de-campo.md`.
- **DC-GA-110 · agent classes espelhando FDE/DS/Product**: DESCARTAR, premissa
  de reabertura em `concepts/sistema-de-campo.md`.
- **DC-GA-111 · Product Council ou promotion ceremony universal**: ADIAR,
  gatilho em `concepts/promocao-seletiva.md`.

Sem ID. DESCARTAR: copiar job titles FDE/DS/Delta/Product; `Elpis = FDE` como
identidade literal; zero-human deployment como objetivo; field pod de quatro
pessoas obrigatório; auto-productization depois de N repetições; reusable
artifact = product; self-sufficiency = zero Orison support; agent classes
espelhando o organograma Palantir.

ADIAR: staffing model fixo por deployment; contratação "FDE" ou "Deployment
Strategist"; Product Council ou RFC universal de promotion; thresholds numéricos
rígidos de recurrence ou promotion; knowledge infrastructure (DR-11); economics
de human residual e Productization (DR-12); organização formal de Consultative,
Engineering e Productization (DR-10). Observação da conversão: a DR-10 respondeu
com lista de decisões e competências, não com organização nem staffing
(DC-GC-10-001 · CONVERTER · ADICIONAR; DC-GC-10-014); o adiamento segue, com
workload e economics na DR-12.

## Recebidas de unidades anteriores

A DR-05 trata os temas sem citar os IDs; todos seguem abertos na origem:

- CT-GA-004 (DR-01, `kb/conselho/doutrina/`), Done-For-You × residual humano e
  institucional → DC-GA-094, DC-GA-105 e DC-GA-106.
- CT-GA-005 (DR-01, `kb/conselho/doutrina/`), Road Paving automático ×
  Productization seletiva → CT-GA-026, DC-GA-102 e PG-GA-05-04; a DR-06 também
  recebeu o tema.
- CT-GA-009 (DR-02, `kb/engenharia/arquitetura/`) e CT-GA-021 (DR-04,
  `kb/campo/implantacao/`), `Elpis = FDE` → CT-GA-024 e DC-GA-092.
- HP-GA-017 (DR-03, `kb/engenharia/ontologia/`), quanto do Engine/Toolchain a
  Elpis/Umbrella implementa → DC-GA-094, MAP-GA-05-D e HP-GA-028.
- GP-GA-018 (DR-03, `kb/engenharia/ontologia/`), semantic authority por
  deployment → F-GA-05-05 e MC-05-002.

O handoff de credential ceiling da DR-03 vira a DC-GA-098; receber o handoff
não comprova a validação prática do ceiling.
