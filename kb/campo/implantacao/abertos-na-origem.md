# Implantação — abertos na origem

> **Propósito**: o que a DR-04 deixou sem decisão — hipóteses, contradições,
> lacunas e o que o Simplicity Gate da DR adiou — com o estado que a fonte
> declarou, e as pendências de unidades anteriores que ela recebeu. Nada aqui é
> regra.
>
> **Fonte**: `~/Palantir/conversao/dr-04.md` (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

O estado de cada item é o declarado na origem. Ele só muda quando uma DR
posterior adjudica o item citando o ID; tratar o tema sem citar o ID não encerra
nada e vira observação. Os handoffs da DR e a recepção nas DRs de destino ficam
no mapa de conversão (`artefatos/conversao/dr-04.md`). "Observação da
conversão" marca leitura da Elpis, não da fonte.

Linguagem: adoption, outcome, production, operator e product são CANDIDATO; FDE
é TRADUZIDO como Field System (DR-05); workflow vai qualificado.

## Hipóteses (itens em quarentena)

Status epistemológico: não comprovadas. Use só como hipótese marcada.

### HP-GA-022 · O macro sobrevive como administrativo, com o lifecycle abaixo

`Product → Integration → Project` sobrevive como macro administrativo com o
Deployment Lifecycle abaixo. Forte compatibilidade.

- **Estado na origem:** a DR-06 adjudica.
- **Observação da conversão:** a DR-06 mantém o macro só como administrativo
  e de criação (DC-GA-128), sem citar este ID; segue aberta
  (`kb/engenharia/ciclo-de-vida/concepts/dois-ciclos.md`).

### HP-GA-023 · Integration continua como gate binário por first loop

O binário protege o build contra blocker, mas a unidade muda de "deployment
inteiro" para "dependencies mínimas do loop que começa".

- **Estado na origem:** a DR-06 fecha.
- **Observação da conversão:** a DR-06 redefine o Integration stage pela
  prontidão e instanciação mínima do first loop (DC-GA-130), sem citar este
  ID; segue aberta.

### HP-GA-024 · First production em dias para casos simples

A primeira production capability pode continuar sendo entregue em dias para
casos simples.

- **Estado na origem:** manter como hipótese comercial; não equiparar a adoption
  ou outcome até haver dados reais.

### HP-GA-025 · Cinco marcos temporais bastam inicialmente

`Start / Foundation Ready / First Loop Live / Adopted / Outcome Observed`.

- **Estado na origem:** adicionar relógios só quando o diagnóstico exigir.

### HP-GA-026 · Outcome encerra sem causal inference perfeita

Outcome pode ser critério de encerramento econômico sem exigir causal inference
perfeita.

- **Estado na origem:** usar attribution confidence explícita; a DR-12 calibra o
  rigor pelo impacto econômico.

### HP-GA-027 · Project depois do First Loop Live, ou fase operacional

O Project pode continuar depois do First Loop Live para cobrir adoption e
outcome, ou pode haver uma fase operacional distinta.

- **Estado na origem:** a boundary administrativa fica para a DR-06;
  causalmente, adoption e outcome permanecem no deployment.
- **Observação da conversão:** a DR-06 põe adoption e outcome dentro do
  Project (DC-GA-131) e deixa Operation/Evolution como lifecycle persistente,
  não necessariamente stage (HP-GA-035), sem citar este ID; segue aberta. O
  Closure Check registra a tensão de horizonte (WI-GA-01).

## Contradições e tensões

### CT-GA-018 · "Sistema rodando" como fim do Project × deployment completo

O deployment só se completa depois de adoption e outcome; o macro atual termina
cedo demais se tratado como definição de entrega total.

- **Observação da conversão:** a DR trata o tema em DC-GA-084, sem citar o ID.

### CT-GA-019 · Integration "100% ou não começa" × first loop iterativo

O gate binário é útil para blockers do loop atual, mas exigir completion total
da instituição antes do build viola a scope compression.

- **Observação da conversão:** a DR trata o tema em DC-GA-075, sem citar o ID.

### CT-GA-020 · "Sem alterar a ordem do processo" × transformação operacional

Preservar o Operational Workflow do cliente é preferência de simplicidade, não
restrição absoluta.

- **Observação da conversão:** a DR trata o tema em DC-GA-079, sem citar o ID.

### CT-GA-021 · "Elpis é o FDE" × fronteiras humanas e institucionais

A DR-04 mostra que access, meaning, authority e adoption não se reduzem a
harness.

- **Estado na origem:** adjudicação final na DR-05.
- **Observação da conversão:** a DR-05 substitui a equivalência em CT-GA-024
  e DC-GA-092 (`kb/campo/funcoes/concepts/sistema-de-campo.md`), sem citar o
  ID; segue aberta.

### CT-GA-022 · Entrega em 3 a 10 dias × T-outcome desconhecido

A promessa pode valer para build ou bootstrap de certos casos, não para
transformation de ponta a ponta sem evidência.

- **Observação da conversão:** a DR trata o tema em DC-GA-086 e HP-GA-024, sem
  citar o ID.

### CT-GA-023 · PRD aprovado como completeness × semantic learning no build

O spec inicial precisa bastar para iniciar o loop, mas não pode fingir que
exceptions e meaning já são conhecidos por inteiro.

- **Observação da conversão:** a DR trata o tema em DC-GA-076, sem citar o ID.

## Lacunas

Descrevem a Ground Truth de 09-2026; requisitos, não decisões. "Na Elpis" marca
o estado de 10-2026, que não encerra a lacuna.

### GP-GA-023 · Deployment Lifecycle Orison não formalizado

O Protocolo Macro organiza macro stages, não gates causais completos.

- **Na Elpis:** MAP-GA-04-A e os gates em `kb/campo/implantacao/`.

### GP-GA-024 · Actor Coverage Map ausente

Não existe checklist transversal de sponsorship, operational owner,
semantic/data legitimacy e operator.

- **Na Elpis:** cartão `artefatos/templates/implantacao/actor-coverage.md`.

### GP-GA-025 · First Loop Contract ausente

Falta template mínimo para decision, operator, before/after state, data, Action
path e outcome.

- **Na Elpis:** cartão `artefatos/templates/implantacao/first-loop-contract.md`.

### GP-GA-026 · Production Readiness Gate geral ausente

A Elpis tinha quality gates locais; não havia gate comum que cobrisse technical
reliability, authority, reconciliation e safe operation.

- **Na Elpis:** `tasks/campo/implantacao/testar-prontidao-live.md`.

### GP-GA-027 · Adoption evidence ausente

Não existia definição operacional de "adotado".

- **Na Elpis:** cartão `artefatos/templates/implantacao/adoption-evidence.md` e
  `tasks/campo/implantacao/testar-adoption.md`.

### GP-GA-028 · Outcome Evidence v0 ausente

Resultado é exigido na tese, mas faltava contract mínimo de baseline,
intervention, use, metric, time e confounders.

- **Na Elpis:** cartão `artefatos/templates/implantacao/outcome-evidence.md`.

### GP-GA-029 · Time instrumentation ausente

Não há marcos comuns para medir onde o deployment consome tempo.

- **Na Elpis:** os cinco marcos no First Loop Contract.

### GP-GA-030 · Dono dos gatilhos de revalidação não operacionalizado

A DR-03 definiu o conceito; o deployment precisa nomear owner e triggers.

- **Na Elpis:** `tasks/engenharia/ontologia/testar-revalidacao.md`.

## Adiados pelo Simplicity Gate da DR

Sem ID na fonte. Ficam fora até a DR indicada ou até a falha que os justifique:

- instrumentação detalhada de todos os T-\* desde o primeiro deployment;
- framework estatístico sofisticado de attribution e counterfactual para todo
  caso;
- metodologia de change management para a organização inteira;
- processo universal de production, branching e release;
- staffing model fixo por deployment (DR-05; a DR-05 o adia de novo em
  DC-GA-109).

## Recebidas de unidades anteriores

A DR-04 trata os temas sem citar os IDs; todos seguem abertos na origem:

- HP-GA-002 e CT-GA-001 (DR-00.1, `kb/conselho/constituicao/`; a DR-01
  encaminhou a resolução de CT-GA-001 à DR-04), Operational Workflow que precisa
  mudar → DC-GA-079 e CT-GA-020.
- HP-GA-004 (`kb/conselho/constituicao/`), outcome attribution e quando o
  outcome encerra ou expande → DC-GA-083, DC-GA-084 e HP-GA-026.
- GP-GA-018 (`kb/engenharia/ontologia/`), semantic authority por deployment →
  DC-GA-074 e DC-GA-088.
