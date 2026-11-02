# Conduzir uma implantação

> **Propósito**: conduzir à mão um deployment pelo lifecycle da DR-04, gate a
> gate, com entradas, saídas, checkpoints e retornos, enquanto não existe
> Execution Workflow para isso.
>
> **Confiança**: 0.70 (ainda não rodou num loop real)
>
> **Fonte**: `~/Palantir/conversao/dr-04.md`, MAP-GA-04-A e PG-GA-04-01 a 08;
> gates de campo de `~/Palantir/conversao/dr-05.md`, PG-GA-05-01 a 06;
> classificação e encerramento de `~/Palantir/conversao/dr-06.md`,
> PG-GA-06-01 e PG-GA-06-07; os três ramos depois do outcome de
> `~/Palantir/conversao/closure-check.md`, MAP-GA-CC-A, DC-GA-141 e
> DC-GA-147; condução manual por decisão do Nobel em 21-10-2026
>
> **Validado em**: 25-10-2026

---

## Quando usar

Em todo loop real, interno ou de cliente. A ordem das etapas é a da fonte
(MAP-GA-04-A); os checkpoints, os retornos e o papel de cada um são regra local
da Elpis.

Linguagem: adoption, outcome, operator e production são CANDIDATO; workflow vai
qualificado.

---

## Quem faz o quê

- **Condutor:** o Nobel, ou quem ele designar na Orison. Responde pela
  continuidade entre etapas e pelo registro.
- **Revisores:** o `revisor-implantacao` aplica os gates de Campo (DR-04 e
  DR-05) e o encerramento do Project, o `ontologista` os da Ontology e o
  `revisor-arquitetura` a classificação de artifacts e a promoção. Todos só
  propõem veredito.
- **Cliente:** sponsor, operational owner, data/semantic authority e operator
  decidem e legitimam. A Orison nunca ocupa essas funções (F-GA-04-27).
- **Registro:** o First Loop Contract preenchido guarda marcos, feedback,
  blockers e fechamento. Ele pertence ao deployment, não à KB; o lugar físico
  das instâncias está adiado (DC-GA-145).

---

## Sequência

1. **First Loop.** Entrada: problema candidato, em geral vindo de
   `/task:avaliar-problema-conta`. Gate: `/task:testar-first-loop`. Saída:
   First Loop Contract com as oito respostas e o threshold. Checkpoint: sponsor
   ou operational owner concorda com o threshold. Marco: Start. No percurso
   comercial privado da DR-07, a entrada vem do pattern
   `kb/comercial/venda/patterns/conduzir-venda.md` depois do checkpoint
   VIÁVEL, com o threshold fixado relativo à baseline e ratificado pelo
   cliente (PG-GC-07-03), e o gate confere o loop com essa evidência. A DR-07
   não posiciona o Start em relação ao checkpoint: registre a data efetiva do
   Start como evento, sem inferi-la da execução do gate.
2. **Cobertura.** Gate: `/task:testar-atores`, com o Actor Coverage e o
   Field Function Coverage. Saída: cartão Actor Coverage. Checkpoint: os dois
   resultados são COBERTO, com cada função institucional e o access numa pessoa
   do cliente.
3. **Acesso e foundation.** Gate: `/task:testar-prontidao-build`. Checkpoint:
   blockers do loop resolvidos. Marco: Foundation Ready.
4. **Representação.** Gates da DR-03 com o `ontologista`: admissão de Object
   Type e State Contract, só para o que o loop exige (DC-GA-073). Checkpoint: o
   semantic owner valida meaning.
5. **Lógica e proposta.** `/task:testar-function-action` para cada operação, e
   a lógica validada contra as regras e os casos do loop por quem detém a regra
   no cliente (F-GA-04-10).
6. **Ação operacional.** Gate: `/task:testar-mudanca-operacional`. Com Action
   técnica, também `/task:testar-action-contract` e `/task:testar-authority`.
   Checkpoint: quem tem authority aprova a mudança.
7. **Prontidão para live.** Antes, a baseline medida e registrada no cartão
   Outcome Evidence, ou a exceção explícita registrada no First Loop Contract,
   que abre o live mas não o outcome. Gate: `/task:testar-prontidao-live`.
8. **First Loop Live.** Marco. Depois de cada Action externa,
   `/task:testar-reconciliacao`.
9. **Adoption.** Cartão Adoption Evidence preenchido ao longo do período. Gate:
   `/task:testar-adoption`. Marco: Adopted.
10. **Outcome.** Gate: `/task:testar-outcome`, contra o threshold acordado.
    Marco: Outcome Observed. Outcome Validated pede também a validação do
    cliente, registrada à parte do veredito técnico (DC-GC-10-007).
11. **Fechamento.** `Outcome Validated`, `Hypothesis Falsified` ou `Explicitly
    Abandoned`, com learning registrado (DC-GA-084). Daí saem os três ramos
    abaixo; o próximo loop entra pelo DEEPEN.
12. **Encerramento do Project.** Gate: `/task:testar-encerramento`
    (PG-GA-06-07). Checkpoint: nenhum artifact órfão. O stewardship técnico
    dos artifacts customer-specific continua depois do Project (DC-GA-132).

Em qualquer etapa:

- **Gatilho de revalidação:** quando ocorrer, `/task:testar-revalidacao`.
- **Feedback:** entra no First Loop Contract quando acontece (F-GA-04-19).
- **Blocker:** é classificado como Technical, Institutional ou Human
  (DC-GA-087).
- **Promessa de prazo:** nomeia o relógio (DC-GA-086).
- **Insight material:** `/task:testar-aprendizado` e uma entrada no Field
  Learning Record do deployment (DR-05).
- **Atividade humana recorrente:** `/task:avaliar-trabalho-humano` antes de
  automatizá-la.
- **Artifact material criado ou ligado a sistema externo:**
  `/task:classificar-artifact` e uma entrada no cartão de classificação do
  loop (DR-06).

Depois do outcome, três ramos paralelos (DC-GA-141, MAP-GA-CC-A); nenhum
espera os outros:

- **SUSTAIN** (DC-GA-147), mantém o loop verdadeiro: a seção "Operação depois
  do live" do First Loop Contract diz quem acompanha, onde se observa a saúde
  operacional, o runbook e o escalation; `/task:testar-reconciliacao` depois de
  cada Action externa; `/task:testar-revalidacao` quando um gatilho ocorre; o
  stewardship técnico segue o cartão de classificação; com o loop adotado,
  `/task:testar-operacao-cliente` antes de reduzir a operação conduzida pela
  Orison. A saúde operacional não tem gate na fonte, e a Elpis não inventa um.
- **DEEPEN**, o próximo problema da conta: volta à
  `/task:avaliar-problema-conta` para o novo par Problem × Account
  (Selection re-entry), reaproveitando a evidência ainda válida, e só então ao
  passo 1. Um outcome bom no problema A não torna o problema B elegível.
- **LEARN**: `/task:testar-aprendizado` para o insight e, no reusable signal,
  `/task:testar-promocao`, da candidatura ao gate final; o trace vai para o
  registro de ativos.

O lugar destes gates no lifecycle é regra local, não da fonte: as DR-05 e
DR-06 dizem quando cada gate se aplica (cada first loop, insight material,
atividade recorrente, redução da operação Orison-led, promotion ou recusa,
artifact material, encerramento do Project), e o Closure Check dá os três
ramos, não a ordem dentro deles.

---

## Retornos

Regra local: o que fazer quando um gate não passa.

| Gate                  | Não passou                                         | Volta para                       |
| --------------------- | -------------------------------------------------- | -------------------------------- |
| First Loop            | respostas insuficientes                            | reduzir escopo ou recusar        |
| Cobertura             | função órfã ou access órfão                        | cliente nomeia; build parado     |
| Prontidão para build  | blocker do loop                                    | resolver e reavaliar             |
| Representação         | loop pede mais do que o previsto                   | passo 1, revisar escopo          |
| Mudança operacional   | sem authority para aprovar                         | operational owner                |
| Mudança operacional   | sem caminho até quem muda o estado                 | declarar o caminho               |
| Prontidão para live   | sem baseline nem exceção registrada, ou item falho | o item; live bloqueado           |
| Adoption              | workaround que neutraliza, uso esporádico          | feedback e rework                |
| Outcome               | FALSIFICADO no `testar-outcome`                    | fechamento como Falsified        |
| Outcome               | EVIDÊNCIA INSUFICIENTE                             | o elo que falta; sem fechar      |
| Operação pelo cliente | condição sem evidência                             | estado atual; o que falta        |
| Encerramento          | artifact órfão ou item sem resposta                | nomear o steward; Project aberto |

O threshold não muda depois de observado o resultado. Mudança de escopo antes
do live passa pelo change control simples do First Loop Contract (DC-GA-076).

---

## Script primeiro

Candidatos a script depois da primeira execução manual conferida:

- presença dos campos dos cartões;
- ordem das datas: baseline antes do live, threshold antes do build;
- contagem de ocorrências de uso por período;
- comparação numérica da métrica com o threshold;
- completude do cartão de classificação de artifacts, já em
  `scripts/engenharia/conferir-classificacao.py` (25-10-2026).

Ficam com julgamento: suficiência causal, legitimidade institucional,
confounders e attribution confidence.

---

## Quando virar Execution Workflow

Depois do primeiro loop real, interno ou de cliente, conduzido por este
pattern. O Execution Workflow herda a sequência que funcionou e declara o mapping
Operational × Execution Workflow (DC-GA-080): o que observa, recomenda,
executa ou deixa humano, e sob que authority envelope. Até lá, conduzir à mão é
a validação que antecede a automação.

---

## Relacionados

- [Loop operacional](../concepts/loop-operacional.md) — MAP-GA-04-A
- `artefatos/templates/implantacao/` — os cartões do loop e o Field Learning
  Record
- `artefatos/templates/ciclo-de-vida/` — classificação de artifacts e
  lifecycle ownership
- `kb/campo/funcoes/quick-reference.md` — os gates da DR-05
- `kb/engenharia/ontologia/quick-reference.md` — os gates da DR-03
