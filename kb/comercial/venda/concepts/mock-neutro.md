# Mock neutro

> **Propósito**: o que uma demonstração com dados sintéticos pode e não pode
> provar antes do contrato, e por que a semântica dela precisa ser neutra e
> refeita depois do acesso.
>
> **Confiança**: 0.8
>
> **Fonte**: `~/Palantir/conversao/dr-07.md`, MC-GC-07-03, F-GC-07-04,
> F-GC-07-17, CT-GC-07-03, CT-GC-07-09, DC-GC-07-007, DC-GC-07-008, DC-GC-07-025
> e PG-GC-07-02 (Bloco II, fechada após revisão Founder + Opus; captura de
> 18-10-2026)
>
> **Validado em**: 29-10-2026

---

## Visão geral

O mock comprime a representação da solução possível, não o problema real
(F-GC-07-04). Reduz a incerteza do comprador a custo baixo e previsível, mas não
comprova outcome. Tem dois riscos: o protótipo sedutor que promete o que dados e
acessos reais não sustentam, e a ancoragem, quando o cliente adota sem crítica
as definições fictícias da Orison (F-GC-07-17). A resposta da fonte é semântica
neutra no mock e elicitação nova, liderada pelo cliente, depois do pagamento e
do acesso.

Linguagem: mock demo é CANDIDATO (Mock Demo: demonstração sintética e
ilustrativa); o Léxico o deixa em TESTAR e manda não implementá-lo antes do Gate
B. Outcome, adoption e production são CANDIDATO; Function e Action, como na
DR-03.

---

## O conceito

### O mecanismo

**MC-GC-07-03 · Proof Without Pre-Funding Deployment** (ADAPTAR · ADICIONAR):
problema abstrato e material público ou fictício viram uma demonstração ou um
outline de first loop, a custo baixo e previsível. Reduz a incerteza de quem
compra; não comprova outcome. A demonstração nunca requer credencial, write em
source of truth, contract real de Authority nem semântica validada. Mock ≠
production. Falha: protótipo que promete resultado incompatível com dados e
acessos reais.

### As decisões

- **DC-GC-07-007 · Demonstration does not require production access** (TESTAR ·
  ADICIONAR): material ilustrativo de problemas selecionados pode usar dados
  mock ou sintéticos e templates, sem acesso à infraestrutura do prospect.
- **DC-GC-07-008 · Mock Demo is not Proof** (CONVERTER · ADICIONAR): rotular com
  clareza as premissas hipotéticas, os inputs falsos e os outputs ilustrativos;
  não alegar baseline real, adoption, ROI nem conformidade semântica específica.
- **DC-GC-07-025 · Neutral Mock Semantics / Fresh Elicitation** (ADAPTAR ·
  REFINAR): nomes, definições e premissas do mock são neutros ou fictícios;
  depois do contrato, a elicitação é limpa, liderada pela autoridade semântica
  do cliente, sem confirmar as estruturas da demo por mera familiaridade.

### As tensões

- **CT-GC-07-03 · Mock codificável × semântica e legitimidade:** o artefato
  fictício pode ser automatizado; a adequação ao problema real e a conveniência
  comercial, não.
- **CT-GC-07-09 · Mock generic semantics × customer meaning:** uma demo
  semanticamente sugestiva pode enviesar a validação; neutralizar e repetir a
  elicitação real.

### PG-GC-07-02 · Neutral Mock Demo Gate

Sete condições, resumidas: dados sintéticos, públicos ou autorizados; nomes,
tipos, relations, Functions e Actions fictícios ou neutros; o cliente é
convidado a contestar, não a adotar; artefato reutilizável, com horas limitadas
e valoradas à tarifa interna; lógica, output, boundary, Action e ROI só
ilustrativos, sem writeback, adoption nem result claim; elicitação semântica
nova e independente depois da contratação e do acesso; o próximo passo é
proposta, contrato ou pausa, nunca personalização grátis sem limite.
Codificabilidade, pela fonte: boilerplate e mock podem ser automatizados;
framing, relevância e validação institucional continuam humanos. Execução em
`tasks/comercial/venda/testar-mock.md`.

---

## Na Elpis

Leitura da conversão, não da fonte. A Elpis não tem biblioteca de mocks nem
gerador: mock library é handoff da DR-11 e só existe quando decidida no Gate B,
e o Léxico manda não implementar o Mock Demo antes disso. Decisão do Nobel em
29-10-2026 sobre essa entrada: nenhum mock vai a prospect antes do Gate B. O
gate existe como inteligência e não concede essa permissão; o teste da
HP-GC-07-002 espera o Gate B. A elicitação nova depois do acesso é a mesma da
semantic authority do cliente (DR-03, DR-04): `testar-viabilidade` a exige antes
do build.

---

## Referência rápida

| Pergunta                                  | Resposta                         |
| ----------------------------------------- | -------------------------------- |
| O mock pode usar dado real do prospect?   | Só autorizado; nunca sem direito |
| O cliente gostou dos tipos do mock, vale? | Não; elicitação nova pós-acesso  |
| O mock mostra ROI?                        | Só ilustrativo, rotulado         |
| Mock serve de segundo contexto?           | Não (MC-GC-07-08, LEARN)         |
| Personalizar o mock de graça?             | Não; proposta, contrato ou pausa |

---

## Relacionados

- [Percurso comercial](percurso-comercial.md) — MAP-GC-07-C, a prova antes do
  caixa
- [Paid-first e viabilidade](paid-first.md) — a elicitação no checkpoint
- `kb/campo/funcoes/concepts/codificabilidade.md` — o que se automatiza
