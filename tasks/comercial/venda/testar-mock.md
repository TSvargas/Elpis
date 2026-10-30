---
id: testar-mock
version: v2
agents: [revisor-comercial]
requires_tasks: []
kb_domains: [venda, design]
effect: read
integrations: []
argument-hint: "[mock demo pronto para ir ao prospect: dados, nomes, lógica e rótulos]"
---

# Testar mock

Aplica o Neutral Mock Demo Gate (PG-GC-07-02) a uma demonstração antes de ela ir
ao prospect: diz se os dados são legítimos, se a semântica é neutra, se tudo
está rotulado como ilustrativo e se o próximo passo evita personalização grátis.
Aplica também a parte de apresentação do Demo and Paid Handoff Gate
(PG-GC-09-04), com resultado próprio, e encaminha a parte de caixa e checkpoint.

Origem: PG-GC-07-02, MC-GC-07-03, DC-GC-07-007, DC-GC-07-008, DC-GC-07-025,
F-GC-07-04, F-GC-07-17, CT-GC-07-03 e CT-GC-07-09, em
`~/Palantir/conversao/dr-07.md`; PG-GC-09-04, DC-GC-09-006 e DC-GC-09-007, em
`~/Palantir/conversao/dr-09.md`.

Linguagem: mock demo é CANDIDATO (Mock Demo: demonstração sintética e
ilustrativa); Function e Action, como na DR-03; adoption, outcome e write-back
(writeback) são CANDIDATO.

## Entradas

| Entrada                                        | Origem | Obrigatória |
| ---------------------------------------------- | ------ | ----------- |
| O mock: dados, tipos, relations, lógica, telas | Nobel  | sim         |
| Origem de cada dado usado                      | Nobel  | sim         |
| Horas gastas e previstas                       | Nobel  | sim         |
| Próximo passo proposto ao prospect             | Nobel  | sim         |

## Pré-condições

- `kb/comercial/venda/concepts/mock-neutro.md` e
  `kb/comercial/design/concepts/estagio-de-evidencia.md` lidos nesta sessão.
- O mock existe; este gate não o constrói. A Elpis não tem biblioteca de mocks
  (handoff da DR-11, Gate B).
- Gate B já aberto. Decisão do Nobel em 29-10-2026 sobre a entrada mock demo do
  Léxico ("não implementar antes de Gate B"): nenhum mock vai a prospect antes
  dele. Antes do Gate B, a task só pode rodar como ensaio interno, e o veredito
  nunca é "pode ir ao prospect".

## Execução

Responda às sete condições do PG-GC-07-02, com a evidência de cada uma:

1. Os dados são sintéticos, públicos ou autorizados, sem informação confidencial
   obtida sem direito?
2. Nomes, tipos, relations, Functions e Actions são fictícios ou semanticamente
   neutros, sem sugerir que a Orison já conhece o significado local?
3. O cliente é convidado a contestar exemplos e pressupostos, não a adotá-los?
4. O artefato é reutilizável, e as horas do Founder e técnicas são limitadas e
   valoradas à tarifa interna?
5. Lógica, output, boundary, Action e ROI são só ilustrativos, sem writeback
   real, adoption nem result claim?
6. A elicitação semântica nova e independente depois da contratação e do acesso
   está prevista como obrigatória, sem o mock servir de source of truth?
7. O próximo passo é proposta, contrato ou pausa, e nunca personalização grátis
   sem limite?

Codificabilidade, pela fonte: boilerplate e mock podem ser automatizados;
framing, relevância e validação institucional continuam humanos (CT-GC-07-03).
Rótulos que a DC-GC-07-008 exige: premissas hipotéticas, inputs falsos e outputs
ilustrativos; nenhuma alegação de baseline real, adoption, ROI ou conformidade
semântica específica.

Depois, o PG-GC-09-04, com resultado separado:

1. A demo tem etiqueta visível de ilustração, inputs fictícios e limites?
2. Os dados usam semântica neutra, com elicitação independente prevista depois?
3. Se há experimento, ele compara duas apresentações igualmente transparentes,
   sem enganar o prospect? Demo sem rótulo está DESCARTADA (DC-GC-09-006).
4. A demo pede dado, credencial ou engenharia real do cliente? Então o percurso
   da DR-07 vem antes (instrumento válido, caixa, aprovação e acesso):
   encaminhe à `testar-fechamento` e à `testar-viabilidade`; esta task não
   produz esse veredito.
5. Checkpoint com baseline real, threshold relativo e saída contratual: é a
   `testar-viabilidade`, depois do caixa; aqui só se encaminha.
6. O material evita chamar de live, adoption ou ROI o que ainda é mock ou
   viabilidade?

Falha da fonte no PG-GC-09-04: não executar nem converter discurso em claim.
Sessão com dado real é o checkpoint da DR-07, não prova grátis de pré-venda
(DC-GC-09-007).

Regras locais, não da fonte:

- Qualquer condição NÃO bloqueia o envio; SEM EVIDÊNCIA na 1 também. No
  PG-GC-09-04, NÃO em 1, 2, 3 ou 6 também bloqueia.
- Dado do prospect, mesmo autorizado, não vai a estagiário.

## Critérios de aceite

- [ ] As sete condições respondidas, com evidência.
- [ ] Cada nome ou tipo que sugere semântica do prospect está apontado.
- [ ] O veredito não trata o mock como prova.
- [ ] O PG-GC-09-04 tem resultado próprio, e os itens 4 e 5 só encaminham.

## Saída

Na resposta, neste formato:

```text
Mock: ... · Prospect: ...
1 Dados: SINTÉTICOS | PÚBLICOS | AUTORIZADOS | SEM DIREITO — origem
2 Semântica: NEUTRA | SUGESTIVA ({nomes ou tipos})
3 Convite a contestar: SIM | NÃO
4 Reuso e horas: ... h gastas · ... h previstas × tarifa interna
5 Rótulos ilustrativos: COMPLETOS | FALTAM ({o quê})
6 Elicitação nova pós-acesso: PREVISTA | AUSENTE
7 Próximo passo: PROPOSTA | CONTRATO | PAUSA | PERSONALIZAÇÃO SEM LIMITE
Veredito: PODE IR AO PROSPECT | BLOQUEADO ({condições})
PG-GC-09-04
1 Etiqueta de ilustração: VISÍVEL | AUSENTE
2 Semântica neutra e elicitação depois: SIM | NÃO
3 Experimento: NENHUM | DUAS VERSÕES ROTULADAS | SEM RÓTULO (DESCARTADO)
4 Pede dado ou acesso real: NÃO | SIM → testar-fechamento, testar-viabilidade
5 Checkpoint: NÃO SE APLICA | → testar-viabilidade
6 Evita live, adoption e ROI: SIM (MOCK) | NÃO (CHAMA DE LIVE, ADOPTION OU ROI)
Resultado PG-GC-09-04: PASSA | NÃO PASSA ({itens})
```

## Falhas conhecidas

| Falha                                     | Resposta                                  |
| ----------------------------------------- | ----------------------------------------- |
| Tipos com os nomes internos do prospect   | Condição 2; neutralizar                   |
| "Economia de 30%" na tela, sem rótulo     | Condição 5; ROI só ilustrativo e rotulado |
| Prospect pede "só mais um ajuste" no mock | Condição 7; proposta, contrato ou pausa   |
| Mock aprovado vira a Ontology do cliente  | Condição 6; elicitação nova pós-acesso    |
| Testar a demo com e sem rótulo            | PG-GC-09-04, 3; descartado na fonte       |
| "Sessão grátis com os seus dados"         | PG-GC-09-04, 4; percurso pago da DR-07    |
