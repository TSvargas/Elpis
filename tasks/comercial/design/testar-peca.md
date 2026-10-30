---
id: testar-peca
version: v1
agents: [revisor-design]
requires_tasks: []
kb_domains: [design, venda, implantacao]
effect: read
integrations: []
argument-hint: "[peça antes de publicar: site, proposta, deck, demo, caso ou post, com a versão e a evidência de cada claim]"
---

# Testar peça

Aplica o Evidence/Claim Gate (PG-GC-09-02) a uma peça antes de ela ser publicada
ou entregue: diz em que estágio de evidência está cada claim, se o rótulo
aparece onde a promessa é feita, se outcome tem baseline e fonte, se o cliente
autorizou o que é dele e se as limitações estão no mesmo artefato. Devolve o
conteúdo proposto para o cartão de peça.

Origem: PG-GC-09-02, MAP-GC-09-B, DC-GC-09-005, DC-GC-09-009, DC-GC-09-012,
DC-GC-09-014, DC-GC-09-015, F-GC-09-05, F-GC-09-06 e F-GC-09-09, em
`~/Palantir/conversao/dr-09.md`.

Linguagem: outcome, adoption, production e mock demo são CANDIDATO; capability é
NÃO TRADUZIDO e aparece só como rótulo da fonte (CAPABILITY).

## Entradas

| Entrada                                         | Origem          | Obrigatória |
| ----------------------------------------------- | --------------- | ----------- |
| A peça, com versão e superfície (site, deck…)   | Nobel ou agente | sim         |
| Cada claim e o lugar em que aparece             | Nobel ou agente | sim         |
| Evidência de cada claim (path, dado, gate)      | Nobel           | sim         |
| Autorização do cliente para dado, tela, nome    | Nobel           | se houver   |
| Cartões do loop (First Loop, adoption, outcome) | registros       | se houver   |

## Pré-condições

- `kb/comercial/design/concepts/estagio-de-evidencia.md` e
  `kb/comercial/design/concepts/narrativa.md` lidos nesta sessão.
- A peça existe; este gate não a escreve nem a reescreve.
- Material de cliente fica onde está: cite o path, sem copiar dado para a
  resposta além do necessário.

## Execução

Separe a peça em claims: cada frase, número, tela ou logo que promete algo. Para
cada claim, o estágio vem do loop, não da peça. LIVE é loop em produção, com
direitos autorizados (MAP-GC-09-B).

Responda às sete perguntas do PG-GC-09-02, claim a claim quando couber:

1. É capability, demo sintética, produção, adoption ou outcome?
2. O rótulo aparece na própria superfície em que a promessa é feita?
3. O contexto sintético de dados e de semântica está explícito?
4. Para outcome: há baseline, threshold, período e fonte do resultado?
5. Reconciliação técnica e validação semântica aparecem como fatos separados?
6. O cliente aprovou o uso de dados, screenshot, nome e referência, quando
   pertinentes?
7. Objeções e limitações estão no mesmo artefato, não escondidas na
   documentação?

Falha da fonte: o claim não se publica; corrige-se ou rebaixa-se o estágio.

Confira também a voz (DC-GC-09-012, F-GC-09-09): a peça promete outcome antes do
checkpoint, ou trata "inevitável" como garantia de resultado ao cliente? Isso é
promessa acima da evidência: exige correção antes de publicar. E a abertura
(DC-GC-09-013): começa pela decisão do interlocutor ou por "IA" e plataforma?

Caso de cliente como prova social: só depois de outcome observado e autorização
(F-GC-09-06); produção em série de referências espera o gatilho da DC-GC-09-015.

Regras locais, não da fonte:

- O estágio se prova pelos registros do deployment lifecycle (DR-04): LIVE pede
  o parecer PRONTO PARA LIVE da `testar-prontidao-live` e evidência datada de
  que o loop entrou em operação real no escopo autorizado (o marco First Loop
  Live); ADOPTED, a `testar-adoption`; OUTCOME, a `testar-outcome`. O parecer de
  prontidão sozinho não prova LIVE. Sem esses registros, o estágio máximo é MOCK
  ou CAPABILITY.
- Sem evidência para um claim, o estágio dele é o mais baixo que a evidência
  sustenta, e o veredito diz qual rebaixamento resolve.
- A abertura decision-first entra como achado e hipótese de teach-back
  (HP-GC-09-001), não como bloqueio editorial.
- A task devolve o cartão preenchido na resposta; quem conduz o grava, se
  quiser, a partir de `artefatos/templates/design/peca.md`.
- Dado de cliente não vai a estagiário.

## Critérios de aceite

- [ ] Cada claim tem estágio, rótulo e evidência apontados.
- [ ] Nenhum estágio foi dado pela aparência da peça.
- [ ] Outcome sem baseline, período, critério ou fonte não passa.
- [ ] O cartão proposto tem versão da peça e local de cada claim.

## Saída

Na resposta, neste formato:

```text
Peça: ... · Versão: ... · Superfície: ...
Claim 1: "..." (onde)
  Estágio: CAPABILITY | MOCK | LIVE | ADOPTED | OUTCOME · evidência: ...
  2 Rótulo na superfície: SIM | NÃO
  3 Contexto sintético explícito: SIM | NÃO | NÃO SE APLICA
  4 Baseline, threshold, período, fonte: COMPLETOS | FALTAM ({o quê}) | N/A
  5 Reconciliação ≠ validação semântica: SEPARADAS | FUNDIDAS | N/A
  6 Autorização do cliente: SIM | NÃO | NÃO SE APLICA
Claim 2: ...
7 Limitações no mesmo artefato: SIM | NÃO
Voz: PROPORCIONAL | PROMESSA ACIMA DA PROVA ({onde}; corrigir)
Abertura: PELA DECISÃO | POR "IA" OU PLATAFORMA (achado, não bloqueio)
Veredito: PUBLICAR | REBAIXAR ({claim} → {estágio}) | NÃO PUBLICAR ({claims})
Cartão proposto: (conteúdo para artefatos/templates/design/peca.md)
```

## Falhas conhecidas

| Falha                                    | Resposta                              |
| ---------------------------------------- | ------------------------------------- |
| "Em produção" num mock bem acabado       | Pergunta 1; estágio vem do loop       |
| Rótulo só no rodapé ou no alt da imagem  | Pergunta 2; na superfície da promessa |
| Depoimento usado como prova de resultado | F-GC-09-06; precisa de medida         |
| Logo de cliente sem autorização          | Pergunta 6; não publicar              |
| Limitação só na documentação técnica     | Pergunta 7; trazer para a peça        |
| "Reduz 30% dos custos" sem baseline      | Pergunta 4; rebaixar ou medir         |
| "Em operação" com só o PRONTO PARA LIVE  | Regra local; falta o First Loop Live  |
| "Resultado inevitável" no site           | DC-GC-09-012; corrigir antes          |
