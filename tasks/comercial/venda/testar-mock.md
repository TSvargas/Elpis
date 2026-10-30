---
id: testar-mock
version: v1
agents: [revisor-comercial]
requires_tasks: []
kb_domains: [venda]
effect: read
integrations: []
argument-hint: "[mock demo pronto para ir ao prospect: dados, nomes, lógica e rótulos]"
---

# Testar mock

Aplica o Neutral Mock Demo Gate (PG-GC-07-02) a uma demonstração antes de ela ir
ao prospect: diz se os dados são legítimos, se a semântica é neutra, se tudo
está rotulado como ilustrativo e se o próximo passo evita personalização grátis.

Origem: PG-GC-07-02, MC-GC-07-03, DC-GC-07-007, DC-GC-07-008, DC-GC-07-025,
F-GC-07-04, F-GC-07-17, CT-GC-07-03 e CT-GC-07-09, em
`~/Palantir/conversao/dr-07.md`.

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

- `kb/comercial/venda/concepts/mock-neutro.md` lido nesta sessão.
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

Regras locais, não da fonte:

- Qualquer condição NÃO bloqueia o envio; SEM EVIDÊNCIA na 1 também.
- Dado do prospect, mesmo autorizado, não vai a estagiário.

## Critérios de aceite

- [ ] As sete condições respondidas, com evidência.
- [ ] Cada nome ou tipo que sugere semântica do prospect está apontado.
- [ ] O veredito não trata o mock como prova.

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
```

## Falhas conhecidas

| Falha                                     | Resposta                                  |
| ----------------------------------------- | ----------------------------------------- |
| Tipos com os nomes internos do prospect   | Condição 2; neutralizar                   |
| "Economia de 30%" na tela, sem rótulo     | Condição 5; ROI só ilustrativo e rotulado |
| Prospect pede "só mais um ajuste" no mock | Condição 7; proposta, contrato ou pausa   |
| Mock aprovado vira a Ontology do cliente  | Condição 6; elicitação nova pós-acesso    |
