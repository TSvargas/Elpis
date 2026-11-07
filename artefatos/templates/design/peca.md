# Peça · {título} · {versão}

Cartão de peça externa: site, proposta, deck, demo, caso, post. Um por versão.
Guarda o estágio de evidência, o rótulo, a evidência, o consentimento e os
limites de cada claim (`kb/comercial/design/concepts/estagio-de-evidencia.md`).
A `tasks/comercial/design/testar-peca.md` devolve o conteúdo proposto; quem
conduz grava.

## 1. A peça

| Campo              | Valor                                         |
| ------------------ | --------------------------------------------- |
| Superfície         | {site · proposta · deck · demo · caso · post} |
| Versão e data      | {versão} · {DD-MM-AAAA}                       |
| Autor              | {pessoa}                                      |
| Público e contexto | {para quem, em que etapa do percurso}         |
| Onde está          | {path ou URL da versão}                       |
| Versão do DS       | {v4.7.0 ou a vigente}                         |

## 2. Claims

Um bloco por claim: cada frase, número, tela ou logo que promete algo.

```text
Claim: "{texto}" · local: {página, slide, seção}
Estágio: CAPABILITY | MOCK | LIVE | ADOPTED | OUTCOME
Rótulo na superfície: {texto do rótulo ou selo} | AUSENTE
Evidência: {path, gate passado e data} | SEM EVIDÊNCIA
Outcome: baseline {valor · data} · threshold {valor} · período {janela} ·
  fonte {quem mediu} · validação do cliente {pessoa · data} | N/A
Reconciliação técnica e validação semântica: {cada uma, separada} | N/A
Limite declarado no artefato: {texto e local}
```

## 3. Cliente e consentimento

| Campo                          | Valor                               |
| ------------------------------ | ----------------------------------- |
| Cliente ou caso                | {nome} · ou NÃO HÁ                  |
| Autorização de uso             | {dados · telas · nome · referência} |
| Quem autorizou e em que função | {pessoa · função · DD-MM-AAAA}      |
| Período coberto                | {de · até}                          |

## 4. Revisões

| Data         | Veredito da `testar-peca`            | O que mudou       |
| ------------ | ------------------------------------ | ----------------- |
| {DD-MM-AAAA} | {PUBLICAR · REBAIXAR · NÃO PUBLICAR} | {claim · estágio} |
