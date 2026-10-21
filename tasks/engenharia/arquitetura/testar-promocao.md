---
id: testar-promocao
version: v2
agents: [revisor-arquitetura]
requires_tasks: []
kb_domains: [arquitetura, funcoes]
effect: read
integrations: []
argument-hint: "[solução ou artifact local, origem (interna ou campo) e onde mais se quer usar]"
---

# Testar promoção

Diz se uma solução nascida de um problema interno ou de campo pode virar
capability reutilizável ou deve continuar local, e prepara a entrada de
evidência para o registro de ativos, inclusive quando a resposta é recusa.

Origem: PG-GA-02-02, MC-02-006, DC-GA-035 e MAP-GA-02-E (origem interna);
MC-02-001, DC-GA-045, F-GA-02-12, F-GA-02-21, CT-GA-011 e HP-GA-015 (origem de
campo), em `~/Palantir/conversao/dr-02.md`; PG-GA-05-04, PG-GA-05-06,
DC-GA-101 a 103, DC-GA-108, MC-05-005, MC-05-006 e MAP-GA-05-F (origem de
campo), em `~/Palantir/conversao/dr-05.md`.

Linguagem: capability é NÃO TRADUZIDO e fica em inglês; não é a "capacidade"
da camada de criação. Reuse, lifecycle ownership e shared product capability
são CANDIDATO; promotion (Selective Promotion) e Productization são
TRADUZIDO; core é TRADUZIDO como Shared Mechanism · Shared Capability · Domain
Pattern e aparece só citado.

## Entradas

| Entrada                                         | Origem          | Obrigatória |
| ----------------------------------------------- | --------------- | ----------- |
| A solução ou o artifact local, com path         | Nobel ou agente | sim         |
| Origem: interna (Orison, Umbrella) ou de campo  | Nobel ou agente | sim         |
| Problema original e onde a solução já funcionou | documentos      | sim         |
| Segundo alvo ou contexto pretendido             | Nobel ou agente | não         |
| Quem manteria a versão reutilizável             | Nobel           | não         |

## Pré-condições

- `kb/engenharia/arquitetura/concepts/promocao.md` lido nesta sessão; na
  origem de campo, também `kb/campo/funcoes/concepts/promocao-seletiva.md`.
- Material de cliente fica onde está: cite o path, não copie dados de cliente
  para a resposta além do necessário.

## Execução

### Origem interna: PG-GA-02-02

Responda às cinco perguntas, com a evidência de cada resposta:

1. O problema interno é real e recorrente?
2. A solução local funciona?
3. Qual parte é invariant?
4. A abstração funciona para pelo menos um segundo alvo?
5. Quem assume versioning, compatibility e maintenance?

Sem multi-target ou sem owner, é **tooling interno**, não shared product
capability. O discriminante herdado do caso Apollo: a abstração serve dois alvos
sem depender da particularidade do primeiro (MC-02-006)? Uso interno sozinho
não é Productization (DC-GA-035).

### Origem de campo: PG-GA-05-04 e PG-GA-05-06

Responda às sete perguntas do Promotion Candidate Gate (PG-GA-05-04), com a
evidência de cada resposta:

1. O pattern ocorreu novamente?
2. Qual invariant permanece ao remover customer-specific context?
3. A abstraction preserva meaning correto?
4. Existe segundo contexto real/plausível para teste?
5. O reuse reduz effort/aumenta capability materialmente?
6. Que future obligation nasce se centralizarmos?
7. Vale assumir essa obrigação?

Até a DR-06, resposta positiva produz **promotion candidate**, não shared core
automático (regra do gate); a DR-06 adiciona lifecycle owner como gate final
(DC-GA-102). Cada pergunta segue o MAP-GA-05-F: sem repetição, local learning
ou artifact; sem invariant separável, legitimate specificity; abstraction que
perde meaning, domain ou customer pattern; segundo contexto que falha, fica
local ou domain; leverage que não paga a obrigação futura, reuse without
central promotion.

Reuse ≠ Productization ≠ promotion: reuso mede consumo; Productization implica
abstraction, interface e lifecycle; promotion muda ownership ou reach
(DC-GA-101). Semantics, thresholds, approval topology, credentials, unique
integrations e differentiated Operational Workflow não são dívida só por serem
específicos (DC-GA-103). A cadeia da DR-02 continua valendo: repetição é
signal, não promoção (CT-GA-011), Field→Core é hipótese operacional, não
fato provado (F-GA-02-21), e sem lifecycle owner não há promoção automática
(HP-GA-015, hipótese). O trace abaixo cumpre o registro que MC-02-001 exige e
a cadeia de evidência da DC-GA-045.

Depois, monte o trace do Field→Core Evidence Gate (PG-GA-05-06), que vale para
toda promotion ou recusa material, passe ou não o gate anterior: origem do
signal; local artifact; recurrence evidence; invariant proposto;
reuse/second-context test; decisão `promote / keep local / domain pattern /
reject`; razão; lifecycle owner quando houver promotion. Os primeiros
deployments registram promotion ou recusa e a razão (DC-GA-108).

### Leitura das respostas

Regras locais, não da fonte, que valem para as duas origens:

- **Segundo alvo** é outro uso ou contexto, com propósito ou dono distinto.
  Outra entrada do mesmo procedimento (mais uma unidade da mesma conversão,
  mais um lote do mesmo relatório) é recurrence, não segundo alvo.
- Cada evidência de funcionamento diz o tipo: teste sintético, uso documentado
  ou eficácia operacional medida.
- **Origem interna:** o segundo alvo é um contexto em que a abstração roda sem
  a particularidade do primeiro; teste sintético não basta, e segundo alvo
  hipotético deixa a pergunta 4 sem resposta (TOOLING INTERNO).
- **Origem de campo:** a pergunta 4 do PG-GA-05-04 aceita segundo contexto
  real ou plausível para teste, e a DC-GA-102 fala em plausível ou testado.
  Registre separados os estados: contexto identificado e plausível (sem teste,
  com o contexto, a diferença relevante e o teste pretendido), teste
  sintético e uso documentado, com o resultado. O MAP-GA-05-F pergunta pelo teste
  (pass ou fail); a fonte não diz se plausível sem teste basta para PROMOTION
  CANDIDATE. Observação da conversão: com plausível sem teste, o veredito vem
  marcado "segundo contexto não testado", e a ambiguidade vai ao Nobel, sem
  ser resolvida aqui.
- **Lifecycle owner** é um papel definido (o Nobel ou um agente nomeado) que
  assumiu por escrito versioning, compatibility e maintenance. Ser dono da task
  que usa a solução não basta. Na origem de campo, owner não é condição da
  candidatura: é o gate final da DR-06, e a falta dele não rebaixa uma
  PROMOTION CANDIDATE.
- Na origem de campo, `promote` não aparece no trace antes da DR-06: a decisão
  registrada é PROMOTION CANDIDATE, keep local, domain pattern ou reject, e a
  decisão final fica "aguarda a DR-06".
- **Avaliação retrospectiva**, de material já promovido: o veredito descreve a
  evidência que existe e não desfaz a promoção; o que falta vai ao Nobel como
  pendência de registro.

### Entrada para o registro

Por decisão do Nobel em 20-10-2026, a evidência, inclusive a recusa, vai para
`artefatos/registro-de-ativos.md`. A task só prepara a entrada; a gravação
acontece na conversa principal, com aprovação do Nobel.

## Critérios de aceite

- [ ] A seção da origem foi aplicada inteira, cada item com evidência ou
      marcado sem resposta.
- [ ] Interna: veredito TOOLING INTERNO ou CANDIDATA, nunca "promovida";
      CANDIDATA exige invariant demonstrado, segundo alvo e owner (DC-GA-035).
- [ ] Campo: as sete perguntas do PG-GA-05-04 respondidas, e o veredito é um
      dos desfechos do MAP-GA-05-F ou PROMOTION CANDIDATE; a candidatura não
      exige lifecycle owner, que é gate final da DR-06.
- [ ] Campo: o trace do PG-GA-05-06 está completo, também na recusa.
- [ ] Cada evidência de funcionamento diz o tipo; retrospectiva vem marcada.
- [ ] A entrada para o registro está pronta, também quando o veredito é recusa.

## Saída

Na resposta, neste formato:

```text
Solução: ... (path)
Origem: interna | campo · Retrospectiva: sim | não
Respostas: 1 ... 5 (interna) ou 1 ... 7 (campo), com evidência
Veredito interno: TOOLING INTERNO | CANDIDATA a capability reutilizável
Veredito de campo: LOCAL LEARNING | LEGITIMATE SPECIFICITY | DOMAIN PATTERN |
  FICA LOCAL | REUSE SEM PROMOÇÃO CENTRAL | PROMOTION CANDIDATE
Decisão final (campo): aguarda a DR-06 (lifecycle owner)
Falta para candidata (se recusa): ...
Retrospectiva (se sim): a promoção feita continua; pendência de registro: ...
Entrada para o registro de ativos:
  - Promoção (ou recusa): ...
  - Recurrence / invariant / segundo alvo: ...
  - Lifecycle owner / custo de manutenção: ...
  - Trace PG-GA-05-06 (campo): origem do signal · local artifact · recurrence ·
    invariant · reuse test · decisão · razão · lifecycle owner (se promotion)
```

## Falhas conhecidas

| Falha                                        | Resposta                                    |
| -------------------------------------------- | ------------------------------------------- |
| "Já usamos em vários lugares" sem lista      | Recurrence sem evidência; não conta         |
| Interna: segundo alvo hipotético             | Pergunta 4 sem resposta; TOOLING INTERNO    |
| Campo: contexto plausível, sem teste         | Registre o estado; marque "não testado"     |
| Owner é "a Elpis" ou "o sistema"             | Owner sem resposta; interna não é candidata |
| Campo: candidata recusada por falta de owner | Owner é gate final da DR-06                 |
| Usado em dois clientes, então é produto      | Reuse ≠ Productization ≠ promotion          |
| Pedida porque a solução "é boa"              | Qualidade local não é multi-target          |
| O veredito depende de decisão do Nobel       | Entregue o veredito e encaminhe ao Nobel    |
