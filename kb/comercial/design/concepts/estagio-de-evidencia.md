# Estágio de evidência

> **Propósito**: por que toda peça e toda tela dizem em que estágio está a prova
> que mostram, o que cada estágio permite alegar e quando um caso vira
> referência.
>
> **Confiança**: 0.85
>
> **Fonte**: `references/design-system.md` (`DESIGN.md` v4.7.0), seções Evidence
> Stage, Brand Pieces e Do's and Don'ts; regras de claim, demo e referência
> próprias da Orison, mantidas pelo Nobel em 07-11-2026
>
> **Validado em**: 07-11-2026

---

## Visão geral

Estética não sobe o estágio de uma prova. Toda promessa externa diz o que
representa e o que não comprova, com o rótulo no lugar em que a promessa
aparece. A Orison não encena loop para simular adoção, não chama de outcome o
que é reconciliação e não usa depoimento no lugar de medida.

---

## O conceito

### Os cinco estágios

| Selo no DS     | Rótulo     | O que é                                      |
| -------------- | ---------- | -------------------------------------------- |
| capability     | CAPABILITY | Função tecnicamente demonstrada, sem efeito  |
| ilustrativo    | MOCK       | Inputs falsos explícitos, significado neutro |
| em operação    | LIVE       | Loop em produção com direitos autorizados    |
| adotado        | ADOPTED    | O operador incorporou o fluxo                |
| outcome medido | OUTCOME    | Mudança medida contra baseline e critério    |

No DS, a tela inteira sintética leva a faixa dourada de ambiente; um número leva
o selo tracejado quando estágios se misturam. Todo KPI de outcome traz baseline,
janela, critério e selo.

### Percurso comercial com etiqueta

```text
contato consultivo → primeira incerteza do comprador
→ problema e decisão reais, na língua do cliente
→ mecanismo e limites, com o rótulo do estágio
→ CTA compatível com a evidência → proposta
→ contrato e caixa → acesso → checkpoint de viabilidade
→ build viável → em operação → reconciliação → adoção → outcome
→ referência de cliente, só com consentimento e medida verificável
```

### Regras

- **Rótulo na promessa:** capability, mock, uso produtivo, adoption ou outcome
  medido, na superfície em que a promessa é feita; nada sobe de estágio por
  acabamento.
- **Demo honesta:** sempre rotulada como ilustração com dado sintético. Demo sem
  rótulo, inclusive como experimento, está descartada.
- **Dado real só no percurso pago:** depois de contrato, caixa recebido,
  autoridade de acesso e cobertura institucional, no checkpoint de viabilidade
  (`kb/comercial/venda/concepts/paid-first.md`).
- **Outcome:** só medido, com baseline, período, critério, validação do cliente
  e limite da atribuição.
- **Prova social:** caso ou depoimento só depois de outcome observado e
  autorização do cliente; não substitui medida.
- **Fábrica de referências:** adiada até haver um First Loop com outcome
  observado, autorização do cliente, custo de produção sustentável e uso
  comercial demonstrável. Nenhum evento, palco ou merch antes.

### O gate de evidência e claim

1. A peça é capability, demo sintética, produção, adoption ou outcome?
2. O rótulo aparece na superfície que faz a promessa?
3. O contexto sintético de dados e de significado está explícito?
4. Para outcome, há baseline, threshold, período e fonte?
5. Reconciliação técnica e validação semântica aparecem como fatos separados?
6. O cliente aprovou dados, tela, nome e referência?
7. Objeções e limitações estão no mesmo artefato?

Falha: o claim não se publica; corrige-se ou rebaixa-se o estágio. Execução em
`tasks/comercial/design/testar-peca.md`.

### O gate da demo

Na demo de pré-venda: etiqueta visível de ilustração, inputs fictícios e
limites; significado neutro, com a elicitação real depois; experimento só entre
versões igualmente rotuladas; pedido de dado, credencial ou engenharia real
exige antes o percurso pago; o checkpoint mede baseline real e tem saída
contratual; nada se chama live, adoption ou ROI quando é mock ou viabilidade.
Execução: `testar-mock` (itens 1, 2, 3 e 6), `testar-fechamento` (4) e
`testar-viabilidade` (5), em `tasks/comercial/venda/`.

---

## Na Elpis

O estágio vem do loop, não da peça: LIVE pede o PRONTO PARA LIVE e o First Loop
Live datado, no escopo autorizado; ADOPTED e OUTCOME, a `testar-adoption` e a
`testar-outcome`. Nenhum mock vai a prospect sem passar pela `testar-mock`. O
cartão `artefatos/templates/design/peca.md` guarda o claim de uma peça; o
registro versionado de todos os claims ainda não existe.

---

## Referência rápida

| Pergunta                              | Resposta                       |
| ------------------------------------- | ------------------------------ |
| Demo bonita pode dizer "em produção"? | Não; o estágio vem do loop     |
| Um depoimento prova outcome?          | Não; precisa de medida         |
| Testar demo com e sem rótulo?         | Não; as duas versões rotuladas |
| Sessão com dado real antes do caixa?  | Não; checkpoint pago           |
| Onde fica a limitação da peça?        | No artefato da promessa        |

---

## Relacionados

- [Narrativa](narrativa.md) — voz proporcional à prova
- [Loop visível](loop-visivel.md) — a cadeia verificável no produto
- `kb/comercial/venda/concepts/mock-neutro.md` — o mock da venda
- `kb/comercial/venda/concepts/demanda-e-prova-social.md` — prova social
