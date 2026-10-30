# Estágio de evidência

> **Propósito**: por que toda peça externa diz em que estágio está a prova que
> ela mostra, o que cada estágio permite alegar e quando um caso vira
> referência.
>
> **Confiança**: 0.8
>
> **Fonte**: `~/Palantir/conversao/dr-09.md`, MAP-GC-09-B, F-GC-09-05,
> F-GC-09-06, DC-GC-09-005, DC-GC-09-006, DC-GC-09-007, DC-GC-09-009,
> DC-GC-09-014, DC-GC-09-015, PG-GC-09-02 e PG-GC-09-04 (Bloco II, FECHADA em
> 29-10-2026 por aprovação Founder após adversarial Opus; captura de 29-10-2026)
>
> **Validado em**: 30-10-2026

---

## Visão geral

A Palantir não comprovou efeito da estética isolada em confiança ou closing; o
outcome não fica demonstrado nos artefatos analisados. A Orison torna os
próprios limites e provas explícitos quando existirem: toda peça diz o que
representa e o que não comprova, com o rótulo onde a hipótese aparece, sem
prometer inevitabilidade e sem subir de estágio pela estética.

Linguagem: mock demo, outcome, adoption e production são CANDIDATO; capability é
NÃO TRADUZIDO, rótulo da fonte; "evidence stage / claim stage" é candidato
indicado ao Léxico pela DR-09.

---

## O conceito

### MAP-GC-09-B · Comunicação comercial com etiqueta de estágio (da fonte)

```text
CONTATO CONSULTIVO → PRIMEIRA INCERTEZA DO COMPRADOR
↓
COMUNICAR PROBLEMA/DECISÃO REAL EM LÍNGUA DO CLIENTE
↓
MOSTRAR MECANISMO E LIMITAÇÕES COM ETIQUETA

- CAPABILITY: função tecnicamente demonstrada, não efeito de cliente
- MOCK/ILUSTRATIVO: inputs falsos explícitos, significado neutro
- LIVE/OPERAÇÃO: loop em produção e direitos autorizados
- ADOPTED: operador incorporou o fluxo
- OUTCOME: mudança medida vs baseline e critério
  ↓
  CTA compatível com evidência → PROPOSTA
  ↓
  DR-07: CONTRATO + CAIXA → ACCESS → VIABILITY CHECKPOINT
  ↓
  BUILD VIÁVEL → LIVE → RECONCILIATION → ADOPTION → OUTCOME
  ↓
  CLIENT REFERENCE, SOMENTE COM CONSENTIMENTO E MEDIDA VERIFICÁVEL
```

### Os findings

- **F-GC-09-05:** evidência de outcome exige baseline, janela e critério; a
  Orison não encena primeiro loop para simular adoção.
- **F-GC-09-06:** um caso ou depoimento não substitui medida. Prova social só
  depois de resultado observado e autorização.
- **F-GC-09-10:** as quatro correções anteriores (efeito da estética, ciclo do
  bootcamp, mock e sessão paga) são dependências fechadas da análise; a DR-07
  não se reabre. No KIT-09 elas são as correções CT-K09-01 a 04.

### As decisões

- **DC-GC-09-005 · Evidence Stage Label** (CONVERTER · ADICIONAR): toda promessa
  externa ou demonstração indica capability, mock, uso produtivo, adoption ou
  outcome medido; nada sobe de estágio por estética.
- **DC-GC-09-006 · Mock Must Stay Honest** (CONVERTER · REFINAR): duas
  alternativas de demo testáveis, ambas rotuladas como ilustração com dados
  sintéticos. Experimento sem rótulo: DESCARTADO; reabre só se nenhuma
  informação for omitida e a ética for validada.
- **DC-GC-09-007 · Paid Real Session = DR-07 Checkpoint** (ADAPTAR · REFINAR):
  dado real só depois de contrato, caixa recebido, autoridade de acesso e escuta
  e cobertura institucional, no checkpoint de viabilidade, com fallback
  pré-pactuado. Bootcamp subsidiado não volta.
- **DC-GC-09-009 · Outcome with Baseline and Provenance** (CONVERTER · REFINAR):
  outcome só se comunica medido, com baseline, período, critério, validação do
  cliente e limites da atribuição. O app futuro deve deixar inspecionar o
  caminho causal; a implementação não está comprovada.
- **DC-GC-09-014 · Documentary Claim Registry** (ADAPTAR · ADICIONAR): guardar
  evidência, autor, versão, cliente e consentimento, período e estágio de cada
  claim de site, proposta, demo e caso; handoff da DR-11.
- **DC-GC-09-015 · Reference Factory Deferred** (ADIAR · N/A): gatilho, pelo
  menos um First Loop com outcome observado, autorização do cliente, custo de
  produção sustentável e uso comercial demonstrável. Nenhum AIPCon, merch ou
  palco simulado antes disso.

### PG-GC-09-02 · Evidence/Claim Gate

Sete perguntas, resumidas: a peça é capability, demo sintética, produção,
adoption ou outcome; o rótulo aparece na superfície que faz a promessa; o
contexto sintético de dados e de semântica está explícito; há baseline,
threshold, período e fonte para alegar outcome; reconciliação técnica e
validação semântica aparecem como fatos separados; o cliente aprovou dados,
screenshot, nome e referência; objeções e limitações estão no mesmo artefato.
Falha: o claim não se publica; corrige-se ou rebaixa-se o estágio. Execução em
`tasks/comercial/design/testar-peca.md`.

### PG-GC-09-04 · Demo and Paid Handoff Gate

Seis perguntas sobre a demo pré-venda: etiqueta visível de ilustração, inputs
fictícios e limites; semântica neutra e elicitação independente depois; duas
apresentações igualmente transparentes quando há experimento; pedido de dado,
credencial ou engenharia real exige antes o percurso da DR-07; o checkpoint mede
baseline real, aprova threshold relativo e tem saída contratual; nada chama de
live, adoption ou ROI o que é mock ou viabilidade. Falha: não executar nem
converter discurso em claim. Execução: `testar-mock` (itens 1, 2, 3 e 6),
`testar-fechamento` (4) e `testar-viabilidade` (5), em `tasks/comercial/venda/`.
Hipóteses ligadas, não executadas: HP-GC-09-005, HP-GC-09-006 e HP-GC-09-007
(`abertos-na-origem.md`).

---

## Na Elpis

Leitura da conversão, não da fonte. O estágio vem do loop, não da peça: LIVE
pede o PRONTO PARA LIVE e o First Loop Live datado, no escopo autorizado;
ADOPTED e OUTCOME, a `testar-adoption` e a `testar-outcome` (DR-04). Decisão do
Nobel em 29-10-2026: nenhum mock vai a prospect antes do Gate B; o experimento
das duas demos (DC-GC-09-006, HP-GC-09-005) espera esse gate. O cartão
`artefatos/templates/design/peca.md` guarda o claim de uma peça; o registro
versionado completo é handoff da DR-11.

---

## Referência rápida

| Pergunta                                 | Resposta                       |
| ---------------------------------------- | ------------------------------ |
| Demo bonita pode dizer "em produção"?    | Não; o estágio vem do loop     |
| Um depoimento prova outcome?             | Não (F-GC-09-06)               |
| Mock rotulado contra não rotulado?       | Não; as duas versões rotuladas |
| Sessão com dado real antes do caixa?     | Não; checkpoint da DR-07       |
| Onde fica a limitação da peça?           | No artefato da promessa        |
| Quando nasce a "fábrica" de referências? | No gatilho da DC-GC-09-015     |

---

## Relacionados

- [Narrativa](narrativa.md) — voz proporcional à prova
- [Command Center](command-center.md) — a cadeia verificável no produto
- `kb/comercial/venda/concepts/mock-neutro.md` — o mock da DR-07
- `kb/comercial/venda/concepts/demanda-e-prova-social.md` — prova social
