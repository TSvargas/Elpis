---
id: testar-promocao
version: v4
agents: [revisor-arquitetura]
requires_tasks: []
kb_domains: [ciclo-de-vida, arquitetura, funcoes, competencia-decisoria]
effect: read
integrations: []
argument-hint: "[solução ou artifact local, origem (interna ou campo), onde mais se quer usar e o escopo pretendido]"
---

# Testar promoção

Diz se uma solução nascida de um problema interno ou de campo pode passar a um
lifecycle domain ou shared, ou deve ficar local, em três fases com resultado
próprio: candidatura, Domain Pattern (quando proposto) e gate final de
lifecycle. Prepara a entrada de evidência para o registro de ativos e o cartão
de lifecycle, inclusive quando a resposta é recusa.

Origem: PG-GA-02-02, MC-02-006, DC-GA-035 e MAP-GA-02-E (origem interna);
MC-02-001, DC-GA-045, F-GA-02-12, F-GA-02-21, CT-GA-011 e HP-GA-015 (origem de
campo), em `~/Palantir/conversao/dr-02.md`; PG-GA-05-04, PG-GA-05-06,
DC-GA-101 a 103, DC-GA-108, MC-05-005, MC-05-006 e MAP-GA-05-F (origem de
campo), em `~/Palantir/conversao/dr-05.md`; PG-GA-06-02, PG-GA-06-05,
PG-GA-06-06, DC-GA-117, DC-GA-123 a 125, DC-GA-127, MC-06-007 a 009,
MAP-GA-06-E, F-GA-06-14 a 17, F-GA-06-28, GP-GA-041 e GP-GA-042 (testadas, não
encerradas), em `~/Palantir/conversao/dr-06.md`; PG-GC-10-04 (itens 5 e 6),
F-GC-10-03, DC-GC-10-013 e DC-GC-10-015, em `~/Palantir/conversao/dr-10.md`.

Linguagem: capability é NÃO TRADUZIDO e fica em inglês; não é a "capacidade"
da camada de criação. Reuse, packaged reuse, lifecycle ownership, shared
product capability e mock demo são CANDIDATO; promotion (Selective Promotion) e
Productization (consolidação de obrigações) são TRADUZIDO; core é TRADUZIDO
como Shared Mechanism · Shared Capability · Domain Pattern e aparece só
citado.

## Entradas

| Entrada                                         | Origem          | Obrigatória |
| ----------------------------------------------- | --------------- | ----------- |
| A solução ou o artifact local, com path         | Nobel ou agente | sim         |
| Origem: interna (Orison, Umbrella) ou de campo  | Nobel ou agente | sim         |
| Problema original e onde a solução já funcionou | documentos      | sim         |
| Segundo alvo ou contexto pretendido             | Nobel ou agente | não         |
| Escopo pretendido: domain ou shared universal   | Nobel ou agente | não         |
| Cópias atuais sob stewardship da Orison         | registros       | não         |
| Quem manteria a versão consolidada              | Nobel           | não         |

## Pré-condições

- `kb/engenharia/ciclo-de-vida/concepts/produtizacao.md` lido nesta sessão;
  na origem interna, também `kb/engenharia/arquitetura/concepts/promocao.md`;
  na de campo, `kb/campo/funcoes/concepts/promocao-seletiva.md`; na fase 2,
  `kb/engenharia/ciclo-de-vida/concepts/escopos.md`.
- Material de cliente fica onde está: cite o path, não copie dados de cliente
  para a resposta além do necessário.

## Execução

As três fases correm em sequência e cada uma entrega resultado próprio; a
recusa numa fase encerra o caminho, com o trace. Juntas por decisão do Nobel
em 24-10-2026: a fonte separa os gates, não os arquivos.

Roteamento (regra local, não da fonte): a fase 3 exige a candidatura da fase 1
(PROMOTION CANDIDATE ou CANDIDATA), porque o PG-GA-06-06 se aplica depois do
PG-GA-05-04. Pedido direto de Domain Pattern roda a fase 2, mas só segue à
fase 3 com a fase 1 feita. Um desfecho "domain" da fase 1 pode ir à fase 2;
para chegar à fase 3, a fase 1 é refeita com as perguntas medidas dentro do
domínio. A fonte não diz se esse desfecho dispensa nova candidatura; a regra
de refazer a fase 1 foi confirmada pelo Nobel em 25-10-2026. O trace do
PG-GA-05-06 acompanha todas as fases.

### Fase 1 · Candidatura

#### Origem interna: PG-GA-02-02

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

#### Origem de campo: PG-GA-05-04 e PG-GA-05-06

Responda às sete perguntas do Promotion Candidate Gate (PG-GA-05-04), com a
evidência de cada resposta:

1. O pattern ocorreu novamente?
2. Qual invariant permanece ao remover customer-specific context?
3. A abstraction preserva meaning correto?
4. Existe segundo contexto real/plausível para teste?
5. O reuse reduz effort/aumenta capability materialmente?
6. Que future obligation nasce se centralizarmos?
7. Vale assumir essa obrigação?

Resposta positiva produz **promotion candidate**, não shared "core" automático
(regra do gate); a promoção é decidida na fase 3 (DC-GA-124). Cada pergunta
segue o MAP-GA-05-F: sem repetição, local learning ou artifact; sem invariant
separável, legitimate specificity; abstraction que perde meaning, domain ou
customer pattern; segundo contexto que falha, fica local ou domain; leverage
que não paga a obrigação futura, reuse without central promotion. Os desfechos
"domain" do MAP-GA-05-F só nomeiam um possível Domain Pattern: elevar a Domain
Pattern passa pela fase 2.

Reuse ≠ Productization ≠ promotion: reuso mede consumo; Productization implica
abstraction, interface e lifecycle; promotion muda ownership ou reach
(DC-GA-101). Semantics, thresholds, approval topology, credentials, unique
integrations e differentiated Operational Workflow não são dívida só por serem
específicos (DC-GA-103). A cadeia da DR-02 continua valendo: repetição é
signal, não promoção (CT-GA-011), Field→Core é hipótese operacional, não
fato provado (F-GA-02-21), e sem lifecycle owner não há promoção automática
(HP-GA-015, hipótese). O trace abaixo cumpre o registro que MC-02-001 exige e
a cadeia de evidência da DC-GA-045.

Monte o trace do Field→Core Evidence Gate (PG-GA-05-06), que vale para toda
promotion ou recusa material, passe ou não o gate: origem do signal; local
artifact; recurrence evidence; invariant proposto; reuse/second-context test;
decisão `promote / keep local / domain pattern / reject`; razão; lifecycle
owner quando houver promotion. Os primeiros deployments registram promotion
ou recusa e a razão (DC-GA-108). O trace fecha na fase em que o caminho
termina.

### Fase 2 · Domain Pattern Gate (PG-GA-06-05)

Sempre que se propõe elevar um artifact do cliente a Domain Pattern, venha da
fase 1, de pedido direto ou do escopo pretendido na fase 3. Responda às seis
perguntas, com evidência:

1. Aparece em mais de uma instituição ou contexto do domínio?
2. O invariant sobrevive sem customer names, thresholds ou authority
   específicos?
3. A abstraction reduz effort ou aumenta capability?
4. Manter o domain contract é mais simples ou barato que manter N copies
   divergentes sob stewardship da Orison?
5. Existe uma shape operacional comum que justificaria Interface sem colapsar
   meanings diferentes?
6. A future liability é aceitável?

Interface/Shape é princípio (DC-GA-139): a pergunta 5 registra a shape comum,
se houver; o tooling de interfaces segue ADIADO até o segundo contexto real
(DC-GA-140). Domain Pattern vale dentro de uma classe de problema ou domínio,
sem virar assumption universal (DC-GA-117). Passar aqui leva o artifact à
fase 3 com escopo domain; o lifecycle domain só nasce lá, com owner.

### Fase 3 · Gate final de lifecycle (PG-GA-06-02 e PG-GA-06-06)

Entram a PROMOTION CANDIDATE de campo, a CANDIDATA interna e o artifact que
passou a fase 2. Primeiro o Lifecycle Ownership Gate (PG-GA-06-02), que vale
para as duas origens porque a fonte o aplica "antes de declarar algo
productized/shared": quem define o contract? Quem versiona? Quem corrige bugs?
Quem mantém compatibility? Quem faz security hardening? Quem suporta os
deployments existentes? Quem migra? Quem depreca? Quem paga o custo futuro?
Sem owner explícito → reuse ou package, não productization (regra do gate).

Depois o Final Promotion Gate (PG-GA-06-06), seguindo o MAP-GA-06-E:

1. A evidência de invariant e reuse é suficiente?
2. O scope final é domain ou shared universal?
3. Contract e compatibility boundary estão claros?
4. O lifecycle owner está nomeado?
5. O custo do lifecycle shared ou domain foi estimado?
6. A obrigação consolidada custa menos, ou produz capability materialmente
   maior, que as N obrigações paralelas que a Orison já mantém?
7. A centralização reduz a maintenance liability total, aumenta capability
   ou os dois?
8. A diferença paga migration, compatibility, support e deprecation
   adicionais?

Se não, o artifact fica no stop state apropriado: local, packaged ou
domain-specific (regra do gate). Packaged reuse é estado legítimo (DC-GA-125),
mas não é "barato por default" na Orison: o maintenance footprint fica
explícito (MC-06-009). Productization é consolidar N obrigações
customer-specific que a Orison já mantém sob um contract comum, quando isso
supera mantê-las em paralelo (DC-GA-123); reuse alto não basta (F-GA-06-17).
O contrafactual é `central lifecycle cost` contra `distributed maintenance
liability`, nunca centralizar contra custo zero (DC-GA-124, F-GA-06-28).
A estimativa de custo da pergunta 5 é obrigatória, em número quando houver
dado; o que não existe é threshold de decisão, que é da DR-12.

O resultado preenche o cartão
`artefatos/templates/ciclo-de-vida/lifecycle-ownership.md`, também na recusa
e no stop state.

### PG-GC-10-04 · itens 5 e 6 (DR-10)

O Ownership and Outcome Gate da DR-10 roda repartido
(`kb/conselho/competencia-decisoria/concepts/ownership-e-outcome.md`). Aqui
rodam os itens 5 e 6, cada um com resultado próprio, em qualquer fase
alcançada:

5. O artefato criado virou passivo? Quem manterá?
6. Pode reusar software ou pattern de maneira contratualmente lícita?

Promover field → core cria owner de manutenção e custos futuros, antes e depois
da adoção (F-GC-10-03); field signal não cria core, lifecycle owner nem rights
de reuso, e a cláusula de propriedade intelectual da DR-08 permanece
(DC-GC-10-013 · CONVERTER · MANTER). Falha do gate: declarar promoção ao core
por preferência do Builder.

Regras locais, não da fonte:

- Item 5 usa o maintenance footprint e o lifecycle owner da fase 3; no
  encerramento de Project, consome também o parecer da `testar-encerramento`.
- Item 6 distingue três casos: material interno da Orison (a resposta é MATERIAL
  PRÓPRIO, sem autorização de cliente a pedir); material de cliente ou protegido
  (pede o contrato ou a autorização que permite levá-lo a outro contexto);
  nenhum reuso proposto (NÃO SE APLICA). Com material de cliente sem essa base,
  a resposta é SEM BASE CONTRATUAL, e nenhum desfecho que recomende reuso sai
  sem ressalva: nem PRODUCTIZE/PROMOTE, nem REUSE SEM PROMOÇÃO CENTRAL, nem
  packaged reuse. A candidatura continua avaliável; a falta de base não presume
  autorização. A cláusula de propriedade intelectual vem da DR-08 (DC-GC-08-010
  e 011), fechada na origem e com conversão para a Elpis pendente por decisão do
  Nobel: a dependência fica por referência.
- O trace desta task e a entrada no registro de ativos são o equivalente
  funcional do "Promotion Log" citado na DC-GC-10-015 · ADAPTAR · REFINAR;
  nenhum log novo.

### Leitura das respostas

Regras locais, não da fonte:

- **Segundo alvo** é outro uso ou contexto, com propósito ou dono distinto.
  Outra entrada do mesmo procedimento (mais uma unidade da mesma conversão,
  mais um lote do mesmo relatório) é recurrence, não segundo alvo.
- Cada evidência de funcionamento diz o tipo: teste sintético, uso documentado
  ou eficácia operacional medida.
- **Origem interna:** o segundo alvo é um contexto em que a abstração roda sem
  a particularidade do primeiro; teste sintético não basta, e segundo alvo
  hipotético deixa a pergunta 4 sem resposta (TOOLING INTERNO). Essa regra
  não vale para a origem de campo.
- **Origem de campo:** a pergunta 4 do PG-GA-05-04 aceita segundo contexto
  real ou plausível para teste, e a DC-GA-102 fala em plausível ou testado.
  Registre separados os estados: contexto identificado e plausível (sem teste,
  com o contexto, a diferença relevante e o teste pretendido), teste
  sintético e uso documentado, com o resultado. O MAP-GA-05-F pergunta pelo
  teste (pass ou fail); a fonte não diz se plausível sem teste basta. Com
  plausível sem teste, o veredito vem marcado "segundo contexto não testado"
  e o caso vai ao Nobel com o contexto, que decide caso a caso (decisão de
  24-10-2026). O mesmo vale para a pergunta 1 da fase 3. Um mock demo não é
  segundo contexto: productizar demo mock sem evidência de segundo contexto é
  a falha do MC-GC-07-08 (DR-07). Isso não proíbe teste sintético de código ou
  scaffolding, que entra como teste sintético.
- **PG-GA-06-06 na origem interna** é regra local: o contrafactual de N cópias
  também existe para material interno (cópias por filebase, por exemplo), mas
  as cópias são evidência do caso, nunca presumidas.
- **Lifecycle owner** é um papel definido (o Nobel ou um agente nomeado) que
  assumiu por escrito as respostas do PG-GA-06-02. Ser dono da task que usa a
  solução não basta, e "a Elpis" ou "o sistema" não é owner. Na origem de
  campo, a falta de owner não rebaixa a PROMOTION CANDIDATE; ela pesa na fase
  3.
- **Domain Pattern** só é reconhecido com a fase 2 aprovada e o lifecycle
  domain decidido na fase 3. Antes disso, o nome é "possível domain pattern,
  não validado", e o stop state domain-specific não aprova o gate.
- **Avaliação retrospectiva**, de material já promovido: o veredito descreve a
  evidência que existe e não desfaz a promoção; o que falta vai ao Nobel como
  pendência de registro.

### Entrada para o registro

Por decisão do Nobel em 20-10-2026, a evidência, inclusive a recusa, vai para
`artefatos/registro-de-ativos.md`. A task só prepara a entrada e o cartão; a
gravação acontece na conversa principal, com aprovação do Nobel. Assumir o
lifecycle é decisão de quem o assume, por escrito, com o APPROVE do Nobel; o
veredito desta task é proposta.

## Critérios de aceite

- [ ] Fase 1: a seção da origem foi aplicada inteira, cada item com evidência
      ou marcado sem resposta.
- [ ] Interna: veredito TOOLING INTERNO ou CANDIDATA; CANDIDATA exige
      invariant demonstrado, segundo alvo e owner (DC-GA-035).
- [ ] Campo: as sete perguntas do PG-GA-05-04 respondidas, o veredito é um
      dos desfechos do MAP-GA-05-F ou PROMOTION CANDIDATE, e o trace do
      PG-GA-05-06 está completo, também na recusa.
- [ ] Fase 2 aplicada a toda proposta de Domain Pattern; nenhum desfecho da
      fase 1 aparece como Domain Pattern reconhecido.
- [ ] Fase 3: as nove perguntas do PG-GA-06-02 e as oito do PG-GA-06-06
      respondidas; PRODUCTIZE/PROMOTE só com owner nomeado e a comparação com
      as N obrigações; o stop state traz o maintenance footprint.
- [ ] Fase não alcançada por recusa anterior vem NÃO AVALIADA, sem respostas
      inventadas; STOP STATE e SEM EVIDÊNCIA não se confundem.
- [ ] Cada evidência de funcionamento diz o tipo; retrospectiva vem marcada.
- [ ] A entrada para o registro e o cartão de lifecycle estão prontos, também
      na recusa.
- [ ] Os itens 5 e 6 do PG-GC-10-04 têm resultado próprio.

## Saída

Na resposta, neste formato:

```text
Solução: ... (path)
Origem: interna | campo · Retrospectiva: sim | não
Fase 1 · respostas 1 ... 5 (interna) ou 1 ... 7 (campo), com evidência
  Veredito interno: TOOLING INTERNO | CANDIDATA a capability reutilizável
  Veredito de campo: LOCAL LEARNING | LEGITIMATE SPECIFICITY |
    POSSÍVEL DOMAIN PATTERN, NÃO VALIDADO | FICA LOCAL |
    REUSE SEM PROMOÇÃO CENTRAL | PROMOTION CANDIDATE
  Segundo contexto: testado (tipo) | plausível, não testado → Nobel
Fase 2 · PG-GA-06-05 (se proposto): respostas 1 ... 6
  Resultado: PASSA (segue à fase 3 com escopo domain) | NÃO PASSA |
    SEM EVIDÊNCIA | NÃO AVALIADA (bloqueio anterior)
Fase 3 · PG-GA-06-02: 1 ... 9 · PG-GA-06-06: 1 ... 8
  Resultado: PRODUCTIZE/PROMOTE (escopo, lifecycle owner) |
    STOP STATE (local | packaged | domain-specific; maintenance footprint) |
    SEM EVIDÊNCIA | NÃO AVALIADA (bloqueio anterior)
Falta (se recusa): ...
Retrospectiva (se sim): a promoção feita continua; pendência de registro: ...
Entrada para o registro de ativos:
  - Promoção (ou recusa): ...
  - Recurrence / invariant / segundo alvo: ...
  - Lifecycle owner / custo consolidado / N obrigações atuais: ...
  - Trace PG-GA-05-06 (campo): origem do signal · local artifact · recurrence ·
    invariant · reuse test · decisão · razão · lifecycle owner (se promotion)
Cartão: artefatos/templates/ciclo-de-vida/lifecycle-ownership.md preenchido
PG-GC-10-04 · item 5 · passivo e quem mantém: ... | NÃO AVALIADO
PG-GC-10-04 · item 6 · reuso contratualmente lícito: SIM (base) | MATERIAL PRÓPRIO | SEM BASE CONTRATUAL | NÃO SE APLICA
```

## Falhas conhecidas

| Falha                                        | Resposta                                  |
| -------------------------------------------- | ----------------------------------------- |
| "Já usamos em vários lugares" sem lista      | Recurrence sem evidência; não conta       |
| Interna: segundo alvo hipotético             | Pergunta 4 sem resposta; TOOLING INTERNO  |
| Campo: contexto plausível, sem teste         | Registre o estado; marque e leve ao Nobel |
| Owner é "a Elpis" ou "o sistema"             | Owner sem resposta                        |
| Campo: candidata recusada por falta de owner | Owner pesa na fase 3, não na candidatura  |
| Usado em dois clientes, então é produto      | Reuse ≠ Productization ≠ promotion        |
| Reuse alto, então promove                    | Pode falhar por invariant ou obrigação    |
| "Falhou o segundo contexto: domain pattern"  | Possível, não validado; fase 2            |
| Packaged reuse "sai barato"                  | Explicite o maintenance footprint         |
| Centralizar comparado a custo zero           | Compare com as N obrigações já mantidas   |
| Pedida porque a solução "é boa"              | Qualidade local não é multi-target        |
| O veredito depende de decisão do Nobel       | Entregue o veredito e encaminhe ao Nobel  |
