# Design — abertos na origem

> **Propósito**: o que a DR-09 deixou sem decisão (hipóteses, adiados com
> gatilho, descartados com premissa de reabertura, perguntas adversariais), as
> observações sobre a origem e as pendências de unidades anteriores que ela
> recebeu, com o estado declarado na fonte. Nada aqui é regra.
>
> **Fonte**: `~/Palantir/conversao/dr-09.md` (Bloco II, FECHADA em 29-10-2026
> por aprovação Founder após adversarial Opus; captura de 29-10-2026)
>
> **Validado em**: 30-10-2026

O estado de cada item é o declarado na origem. Ele só muda quando uma DR
posterior adjudica o item citando o ID; tratar o tema sem citar o ID não encerra
nada e vira observação. Os handoffs da DR e a recepção nas DRs de destino ficam
também no mapa de conversão (`artefatos/conversao/dr-09.md`). "Observação da
conversão" marca leitura da Elpis, não da fonte.

Linguagem: mock demo, outcome, adoption, operator e production são CANDIDATO;
capability é NÃO TRADUZIDO.

## Hipóteses de teste

Status epistemológico: não executadas; a DR as registra como hipóteses de teste.
Use só como hipótese marcada.

### HP-GC-09-001 · Abertura pela decisão gera melhor teach-back

Uma frase aberta pela decisão, na língua do comprador, gera teach-back melhor
que um headline de "IA" ou de plataforma. Testar em conversas reais, sem
porcentagem sem n. Conceito: `concepts/narrativa.md`.

### HP-GC-09-002 · Estados e risk tiers por vários canais reduzem erro

Estados e risk tiers diferenciados por vários canais reduzem erro de ação do
operador; simular com cenários de consequência. Conceito:
`concepts/command-center.md`; teste na `testar-interface`.

### HP-GC-09-003 · A cadeia verificável aumenta o entendimento de valor

Baseline × execução × reconciliação × outcome numa superfície verificável
aumenta o entendimento do cliente sobre valor, sem prometer atribuição causal
total. Conceito: `concepts/command-center.md`.

### HP-GC-09-004 · Ajuste contextual de tipo no mobile melhora a conclusão

Ajuste contextual de corpo e label no mobile melhora a conclusão da tarefa;
observar antes e depois, aparelho e papel do usuário. Conceito:
`concepts/operador-movel.md`.

### HP-GC-09-005 · Duas versões de mock igualmente identificadas

Duas versões de mock igualmente identificadas permitem testar hierarquia e
confiança sem fraude; medir compreensão, não ganho automático de closing. Ligada
à DC-GC-09-006 e à `testar-mock`. Observação da conversão: espera o Gate B, pela
decisão do Nobel de 29-10-2026 de não levar mock a prospect antes dele.

### HP-GC-09-006 · Limitação no mesmo artefato reduz objeção

Limitações e estágio do claim no mesmo artefato comercial reduzem objeções e
disputas sem prejudicar a compreensão. Ligada ao PG-GC-09-02 e à `testar-peca`.

### HP-GC-09-007 · Caso consentido com baseline vale mais que logo

Um caso real consentido, com baseline e reconciliação, é mais útil que um logo
isolado, depois de haver outcome; execução futura. Ligada à DC-GC-09-015 e à
`testar-peca`.

## Adiados, testes e descartados

### DC-GC-09-001 · Brand Baseline Revisable

**A: TESTAR · B: N/A nesta etapa.** O DS vigente é ponto de comparação; o
Founder decide com a Elpis o que manter, refinar ou substituir. O Gate-09 não
implementa nada. Terreno: `artefatos/decisoes-design.md`.

### DC-GC-09-015 · Reference Factory Deferred

**A: ADIAR · B: N/A.** Gatilho: pelo menos um First Loop com outcome observado,
autorização do cliente, custo de produção sustentável e uso comercial
demonstrável. Nenhum AIPCon, merch ou palco simulado antes disso.

### DC-GC-09-017 · Palantir Motion and Visual Evidence Deferred

**A: ADIAR · B: N/A.** Gatilho: início efetivo do design visual do Gate B, com
capturas originais e inspeção de vídeo, contraste, mobile e origem; não
retrabalhar todas as fontes antes disso.

### DC-GC-09-011 · hero cinematográfico

Dentro da DC-GC-09-011 (ADAPTAR · REFINAR), o hero cinematográfico sem retorno
demonstrado permanece em ADIAR, sem gatilho próprio além do retorno demonstrado.

### DC-GC-09-016 · Large Design System Import Rejected

**A: DESCARTAR · B: N/A.** Premissa de reabertura: só componente isolado, com
requisito, teste e direitos de uso.

### DC-GC-09-018 · No Founder-Persona Copy

**A: DESCARTAR · B: N/A.** Premissa de reabertura: evidência própria e decisão
explícita de marca.

### DC-GC-09-006 · experimento sem rótulo

Dentro da DC-GC-09-006 (CONVERTER · REFINAR), o experimento com demo sem rótulo
está DESCARTADO. Reabertura: só se nenhuma informação for omitida e a ética for
validada.

## Handoffs

Estado na origem: encaminhado. Recebido não significa resolvido.

- **DR-10:** responsáveis funcionais por brand, UX, technical evidence e
  aprovação de claim. Hoje o Nobel decide e o `revisor-design` só revisa.
  Recebido tematicamente pela DR-10 (`kb/conselho/competencia-decisoria/`):
  mecanismo de competência, sem nomeação individual de responsáveis; segue
  aberto.
- **DR-11:** registro versionado de mock, visual evidence, claims,
  consentimento, erros e recortes de case. Hoje existe só o cartão de peça.
- **DR-12:** valor da hora Founder, manutenção do sistema visual e custo de erro
  de adoção. Hoje vale a tarifa interna provisória da DR-07.
- **DR-13:** authority e risco, acessibilidade, governança de dados, demo e
  prova.
- **DR-14:** coerência de comunicação no organismo completo.
- **Gate B / Brand v2:** decidir testes e mudanças normativas depois de
  evidência; não criar agora tokens de cor nem tipografia nova.
- **Léxico:** não importar design tokens nem nome de fonte da Palantir; termos
  candidatos operational semantic layer, evidence stage / claim stage e
  reconciliation evidence (este, só depois de fechamento).

## Perguntas adversariais da origem

A DR-09 deixa oito perguntas para Founder e Opus, sem ID: se a separação brand ×
operational intent resolve o crimson sem redesign; se proposta, aprovação,
execução, reconciliação, falha e risk tier formam eixos corretos sem estado
redundante; se baseline, reconciliação e outcome visíveis estão descritos como
objetivo, sem alegar implementação da Orison nem incapacidade da Palantir; se o
teste mobile privilegia operador e segurança sem decretar pixels nem violação
WCAG; se o tom externo proporcional preserva a identidade sem prometer outcome
inevitável; se os experimentos de mock ficam honestos e coerentes com
paid-first; se cada camada tem custo de manutenção em horas Founder e o
Simplicity Gate barra teatro; qual mudança pode esperar um First Loop real sem
comprometer adoção.

## Observações sobre a origem

- **DS lido pela DR:** F-GC-09-07, o KIT-09 e a correspondência da bruta citam
  corpo de 11 px, label de 9 px, micro de 8 px, raios de 2 e 4 px e display de
  56 a 18 px com tracking em px. O `orisonDesign.md` v3.0 do repositório
  (`3ac95ae`, 10-08-2026) tem piso de 12 px, só raio 0 ou full e tracking em em,
  e descreve esses valores como os da v2.0. O KIT cita a página do Notion como
  fonte. Mantêm-se: crimson igual a negative-hi (F-GC-09-02), surface mais
  escura que midnight, dark-first e as duas famílias. Decisão do Nobel em
  30-10-2026: a baseline revisável da Elpis é a v3.0, com a variante grafite
  como alternativa registrada; o texto da DR não muda e o PG-GC-09-03 vale
  inteiro. Nota de 06-11-2026: o Nobel decidiu a revisão e o DS passou à v4.7
  (piso de 12 px, raio 4 em controle, crimson só identidade); a baseline foi
  atualizada e o PG-GC-09-03 continua pendente.
- **Experimentos da bruta:** o 2º (mock rotulado × não rotulado) foi corrigido
  pelo KIT (CT-K09-03) e pela DC-GC-09-006; o 4º (propostas com e sem "o que
  este material não prova") conflita com o item 7 do PG-GC-09-02 e não foi
  corrigido na origem. Fica como hipótese histórica incompatível; a HP-GC-09-006
  é a forma que o Gate preserva (`references/evidencias.md`).
- **DC-GC-09-020 e a Elpis:** a decisão manda manter "Elpis atuais" intactos, e
  a adjudicação final manda transferir a pesquisa à Elpis e criar os itens de
  inteligência. Observação da conversão: lida como proibição de canonizar as
  propostas da DR-09 como norma visual e de mudar DS, Motion e Brand Prompts,
  não como proibição de converter a unidade. A conversão não toca em nenhum
  deles.
- **MAP-GC-09-B** vem na fonte como linhas de Markdown com quebras forçadas, não
  como bloco de código; o concept o reproduz num bloco de texto.
- **Handoffs:** a seção da fonte lista sete destinos, inclusive Gate B / Brand
  v2 e Léxico; o mapa conta os sete.

## Recebidas de unidades anteriores

A DR-09 trata temas que unidades anteriores deixaram abertos. Nenhuma dessas
pendências é citada pela DR-09 pelo ID; todas seguem abertas.

- **F-GA-01-15 (DR-01):** category-building segue a substância; o posicionamento
  não fecha antes da arquitetura e da DR-09. A DR-09 entrega a gramática
  decision-first a testar (DC-GC-09-013) e a fronteira da voz (DC-GC-09-012),
  não uma categoria. Segue encaminhado.
- **DC-GA-024 (DR-01):** category definition em ADIAR, com gatilho que inclui a
  execução da DR-09. A DR-09 fechou sem definir categoria e sem citar o ID; a
  decisão segue adiada.
- **HP-GA-009 (DR-01):** vocabulário de categoria só exploratório até as DR-09
  e 12. A DR-09 não canoniza termo de categoria e manda não importar slogans da
  Palantir. Segue aberta.
- **CT-GA-002 (DR-01):** "não somos tech / não vendemos software" × software
  como infraestrutura operacional. A DR-09 trata a narrativa externa (voz
  proporcional, decision-first) sem citar o ID. Segue aberta.
- **HP-GA-012 (DR-02):** catálogo de verticais como domain packaging. A DR-09
  não trata catálogo de verticais. Segue aberta, também na nota da DR-07.
- **DC-GA-007 e o ADIAR audit do Closure Check:** "category definition antes das
  DR-09/12". A DR-09 fechou sem definir categoria; seguem como a fonte os
  declarou.
- **Offering (Léxico, CANDIDATO):** a entrada indica adjudicação na DR-09. A
  DR-09 não adjudica o termo; segue CANDIDATO.
- **Handoffs à DR-09** das DR-01 (category-building e narrativa externa), DR-06
  (naming e categoria distinguem a identidade da Orison de Offering, Vertical e
  package) e DR-07 (category signal, client references e conteúdo visual de
  casos com outcome real): recebidos nos mapas de conversão. A DR-09 não trata
  Offering, Vertical nem package; as referências de cliente ficam na
  DC-GC-09-015 e no PG-GC-09-02.

## Decisões locais da conversão

Do Nobel, 30-10-2026, não da fonte:

- Lugar: subtópico `comercial/design`; a DR-09 saiu de Conselho no
  `topicos.yaml`, e a categoria continua em `conselho/doutrina`.
- Agente novo `revisor-design`, só de leitura e proposta, com `testar-peca`,
  `testar-interface` e `testar-elemento-visual`.
- Baseline revisável: `orisonDesign.md` v3.0 do repositório, com a variante
  grafite registrada como alternativa. Substituída em 06-11-2026 pelo DS v4.7,
  por decisão do Nobel (`artefatos/decisoes-design.md`).
- As decisões de design não são executadas agora; o terreno fica em
  `artefatos/decisoes-design.md`, sem regra rígida.
- A DR-08 será convertida em momento propício, com gate explícito do Nobel; a
  sequência seguiu para a DR-09.
