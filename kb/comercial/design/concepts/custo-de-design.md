# Custo de design

> **Propósito**: por que design se julga pelo custo de adoção, de erro e de
> manutenção, por que motion serve a feedback e não a teatro, e por que a Orison
> não importa um design system grande nem retrabalha a evidência visual antes da
> hora.
>
> **Confiança**: 0.8
>
> **Fonte**: `~/Palantir/conversao/dr-09.md`, F-GC-09-08, DC-GC-09-011,
> DC-GC-09-016, DC-GC-09-017, DC-GC-09-019, PG-GC-09-05 e a tabela I/O · Cost ·
> Return (Bloco II, FECHADA em 29-10-2026 por aprovação Founder após adversarial
> Opus; captura de 29-10-2026)
>
> **Validado em**: 30-10-2026

---

## Visão geral

Estética não compensa erro de operador. A DR-09 mede uma interface por erro,
compreensão, ação segura, adoption e esforço de manutenção, incluindo a hora do
Founder, cujo valor vem da DR-12. Daí três consequências: animação só quando
informa uma transição; nada de copiar o Blueprint ou o site da Palantir como
design system da Orison; e nenhuma rodada de captura de vídeo e evidência visual
da Palantir antes de o design visual do Gate B começar de fato.

Linguagem: adoption e outcome são CANDIDATO no Léxico.

---

## O conceito

### Os findings

- **F-GC-09-08:** o Motion System da Orison foi lido, mas o comportamento de
  interfaces reais e os vídeos da Palantir não foram testados por inteiro. Não
  escolher cinemática a partir de transcrições.

### As decisões

- **DC-GC-09-019 · Design is Adoption Cost** (CONVERTER · ADICIONAR): julgar a
  UI por erro, compreensão, safe action, adoption e esforço de manutenção,
  incluindo o custo-hora do Founder (DR-12).
- **DC-GC-09-011 · Motion for Feedback, not Theater** (ADAPTAR · REFINAR):
  animação comunica transição de estado, progresso, falha ou conclusão; testar
  reduced motion, desempenho e distração. Hero cinematográfico sem retorno
  demonstrado fica em ADIAR.
- **DC-GC-09-016 · Large Design System Import Rejected** (DESCARTAR · N/A): não
  copiar o Blueprint, as cores, a quantidade de ícones, os componentes ou o site
  da Palantir como DS Orison; produto, contexto, ciclo de vida e maturidade são
  outros. Reabre só para componente isolado, com requisito, teste e direitos de
  uso.
- **DC-GC-09-017 · Palantir Motion and Visual Evidence Deferred** (ADIAR · N/A):
  gatilho, início efetivo do design visual do Gate B, com capturas originais e
  inspeção de vídeo, contraste, mobile e origem; não retrabalhar todas as fontes
  antes disso.

### PG-GC-09-05 · Simplicity / Capacity / Visual Reuse Gate

Sete perguntas, resumidas: que incerteza do comprador ou do operador o elemento
novo elimina; há alternativa mais simples em linguagem, texto, ícone ou diagrama
já existente; o custo inicial e de manutenção em horas Founder está registrado;
o elemento serve com a mesma semântica à proposta, ao mock, ao produto e ao
suporte; a evidência é observação, inferência, hipótese ou outcome; guardar o
Atlas visual agora é necessário, só as capturas usadas em decisão; há gatilho do
Gate B ou da DR-12 que justifique a complexidade. Falha: ADIAR o componente ou o
efeito, em vez de criar um mini-Blueprint. Execução em
`tasks/comercial/design/testar-elemento-visual.md`.

### I/O · Cost · Return (resumo da fonte)

| Mecanismo            | Output verificável            | Retorno testável        |
| -------------------- | ----------------------------- | ----------------------- |
| Category grammar     | teach-back claro              | menos confusão, não CAC |
| Semantic UI          | estágio e risco distintos     | menos erro de ação      |
| Reconciliation proof | estado reconciliado e owner   | auditoria possível      |
| Mobile typography    | conclusão sem erro de leitura | menos atrito            |
| Claims               | material rotulado             | menos overclaim         |
| Case                 | referência genuína            | evidência reutilizável  |

Na fonte, cada linha tem também input (descrição do problema, estado e
authority, event e baseline reais, operador e aparelho, estágio e evidência,
outcome e consentimento) e custo (discovery e copy, design e engenharia,
observability e UI, teste e manutenção, escrita e versão, acompanhamento e
prova).

---

## Na Elpis

Leitura da conversão, não da fonte. Transferir a pesquisa para a Elpis, como a
adjudicação final pede, é organizar e destilar o que já foi coletado, com
proveniência; não é nova captura, inspeção de vídeo ou reextração, que a
DC-GC-09-017 adia (`references/fontes.md`). O DS e o Motion System atuais
continuam intactos (DC-GC-09-020). A hora do Founder segue a tarifa interna
provisória da DR-07 até a DR-12
(`kb/comercial/venda/concepts/economia-da-conta.md`).

---

## Referência rápida

| Pergunta                               | Resposta                      |
| -------------------------------------- | ----------------------------- |
| Tela bonita compensa erro de operador? | Não (DC-GC-09-019)            |
| Animação para impressionar?            | ADIAR sem retorno demonstrado |
| Adotar o Blueprint como DS Orison?     | Não; só componente isolado    |
| Capturar os vídeos da Palantir agora?  | Não; gatilho da DC-GC-09-017  |
| Elemento novo sem custo em horas?      | Não passa no PG-GC-09-05      |

---

## Relacionados

- [Operador móvel](operador-movel.md) — o custo de adoção no celular
- [Marca revisável](marca-revisavel.md) — a baseline e o Gate B
- `kb/comercial/venda/concepts/economia-da-conta.md` — a hora do Founder
