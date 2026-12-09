# Operador móvel

> **Propósito**: o que o DS, conforme o catálogo de design, já garante para a
> tela no celular e por que isso não dispensa o teste com operador e aparelho
> reais.
>
> **Confiança**: 0.8
>
> **Fonte**: `references/design-system.md` (`DESIGN.md` v4.9.0), seções
> Overview, Typography, Layout, Navigation e Do's and Don'ts; gate do operador
> móvel, regra própria da Orison mantida pelo Nobel em 07-11-2026
>
> **Validado em**: 28-11-2026

---

## Visão geral

O operador decide a adoption. Uma interface que ele não lê no celular, sob a luz
e o tempo reais do trabalho, custa erro e abandono, qualquer que seja a
qualidade visual dela. O DS, conforme o catálogo de design, fixa regras que
protegem a leitura no aparelho, mas regra de escala não é teste: nenhuma tela do
DS foi usada por um operador de PME no celular dele.

---

## O conceito

### O que o DS garante

- **Texto:** corpo e UI de 16 px que não encolhem no celular; piso de 12 px;
  tabela densa em 14 px só no desktop, volta a 16 no celular.
- **Toque:** controles de 44 px abaixo de 900 px.
- **Navegação:** abaixo de 900 px a navegação vira gaveta sob barra superior
  fixa; a bancada ganha barra inferior com as regiões.
- **Layout:** abaixo de 1280 px o inspetor desce para baixo da fila; abaixo de
  600 px, coluna única.
- **Leitura:** contraste medido nos dois temas; estado e risco sempre com texto
  e ícone, nunca só por cor.
- **Movimento reduzido:** tudo fica instantâneo, inclusive no JavaScript.

### O gate do operador móvel

1. Qual aparelho, viewport e contexto real de uso do operador?
2. Ele lê corpo, rótulo e a consequência da Action sem zoom forçado?
3. Encontra o estado, o risco e o botão certo sem explicação longa?
4. Completa a tarefa, reconhece a falha, revisa e interrompe ação de risco?
5. Alvos de toque e foco claros, contraste, redundância não cromática e resposta
   a movimento reduzido adequados?
6. Erros, tempo, tentativas e atrito ficam registrados, sem benchmark universal
   inventado?

Falha: revisar tipo, hierarquia, contraste e interação para aquele contexto e
levar a mudança como rodada no DS (`patterns/mudar-o-design-system.md`).
Execução em `tasks/comercial/design/testar-interface.md`.

Critério do teste: o operador completa a tarefa, identifica o risco, consente ou
rejeita a Action e lê a falha sem confusão nem zoom obrigatório, com variações
realistas de iluminação e viewport.

---

## Na Elpis

O teste com operador está pendente e é a principal evidência que falta ao DS.
Sem registro de teste, os itens do gate saem FALTA EVIDÊNCIA, e a tela não passa
por inspeção visual. O operador e a adoption são do loop
(`kb/campo/implantacao/concepts/adoption.md`).

---

## Referência rápida

| Pergunta                         | Resposta                         |
| -------------------------------- | -------------------------------- |
| O DS encolhe o texto no celular? | Não; 16 px, piso de 12           |
| Alvo de toque no celular?        | 44 px abaixo de 900 px           |
| As regras do DS bastam?          | Não; o teste com operador decide |
| O que registrar no teste?        | Erros, tempo, tentativas         |
| Texto pequeno viola WCAG?        | Não se infere; mede-se o uso     |

---

## Relacionados

- [Três camadas](tres-camadas.md) — estado e risco legíveis
- [Custo de design](custo-de-design.md) — design como custo de adoption
- `kb/campo/implantacao/concepts/adoption.md` — o operador e a adoption
