# Custo de design

> **Propósito**: por que a Orison julga uma interface por erro, compreensão e
> manutenção, não por gosto, e o que isso impõe ao movimento e a todo elemento
> visual novo.
>
> **Confiança**: 0.85
>
> **Fonte**: `references/design-system.md` (`DESIGN.md` v4.9.0), seções Motion,
> Icons e Do's and Don'ts; gate de simplicidade e reuso, regra própria da Orison
> mantida pelo Nobel em 07-11-2026
>
> **Validado em**: 28-11-2026

---

## Visão geral

Estética não compensa erro de operador. Uma interface se mede por erro,
compreensão, ação segura, adoption e esforço de manutenção, incluindo a hora do
Founder. Daí três consequências: o movimento só existe quando informa; todo
elemento novo precisa provar que resolve uma incerteza que o catálogo atual não
resolve; e nenhum sistema proprietário de terceiro entra inteiro. Sistemas
abstraídos e aprovados pertencem ao catálogo, com escolha por superfície.

---

## O conceito

### Movimento para feedback, não teatro

As regras seguintes são do Orison; cursor segue sua própria norma sincronizada.

O DS, conforme o catálogo de design, limita o movimento a estado, continuidade,
progresso e conclusão:

- Feedback de 120 ms (hover, pressão, chevron de seção).
- Menu, dica e popover sem movimento; a dica só mantém o atraso de 300 ms.
- Diálogo 200 ms, gaveta 240 ms, aviso 200 ms com saída de 160 ms.
- Seleção pareada: a vista desliza até o objeto, que pulsa uma vez.
- Dados que mudam passam do valor antigo ao novo em 300 ms.
- A barra de recarga corre porque é progresso; o esqueleto fica parado.
- Nada de entrada de página, lista em cascata ou hero cinematográfico.
- F17 acrescenta stream, varredura, shimmer e caret nos papéis técnicos.
- Movimento reduzido torna tudo instantâneo, inclusive no JavaScript.

Os tokens estão em `src/tokens/motion-tokens.css` do DS.

### Catálogo antes de criação

O Orison tem componentes, padrões e ícones Lucide, traço 2. Um elemento novo
começa perguntando se algo do catálogo já resolve. Ícone cresce um por vez, com
rótulo. Componente de outro sistema só entra isolado, com requisito, teste e
direitos de uso. Sistema completo abstraído exige a rodada geral e o registro no
catálogo; não se troca o padrão institucional por gosto.

### O gate de simplicidade e reuso

1. Que incerteza do comprador ou do operador o elemento elimina?
2. Há alternativa mais simples no DS ou em texto, ícone ou diagrama já
   existente?
3. O custo de fazer e de manter, em horas Founder, está registrado?
4. O elemento serve com a mesma semântica à proposta, ao mock, ao produto e ao
   suporte?
5. A evidência a favor é observação, inferência, hipótese ou outcome?
6. Há gatilho que justifique a complexidade adicional?

Falha: ADIAR o elemento ou usar a alternativa simples. Passou: o elemento vai
como rodada de aprovação no DS (`patterns/mudar-o-design-system.md`), nunca
direto aos tokens. Execução em
`tasks/comercial/design/testar-elemento-visual.md`.

### Custo e retorno por mecanismo

| Mecanismo              | Output verificável            | Retorno testável         |
| ---------------------- | ----------------------------- | ------------------------ |
| Gramática de decisão   | teach-back claro              | menos confusão           |
| Semântica na UI        | estágio e risco distintos     | menos erro de ação       |
| Prova de reconciliação | estado reconciliado e owner   | auditoria possível       |
| Tipo legível no móvel  | conclusão sem erro de leitura | menos atrito             |
| Claims rotulados       | material com estágio          | menos promessa excessiva |
| Caso                   | referência genuína            | evidência reutilizável   |

---

## Na Elpis

A hora do Founder segue a tarifa interna provisória da venda até a DR-12
(`kb/comercial/venda/concepts/economia-da-conta.md`). O revisor não cria nem
altera o DS: propõe veredito, e a mudança é do Nobel no repositório do DS.

---

## Referência rápida

| Pergunta                               | Resposta                   |
| -------------------------------------- | -------------------------- |
| Tela bonita compensa erro de operador? | Não                        |
| Animação para impressionar?            | Não; só estado e progresso |
| Menu ou dica com animação?             | Não; sem movimento         |
| Importar um design system de terceiro? | Não; só componente isolado |
| Elemento novo sem custo em horas?      | Não passa no gate          |
| Elemento aprovado vai aos tokens?      | Não direto; rodada no DS   |

---

## Relacionados

- [Operador móvel](operador-movel.md) — o custo de adoção no celular
- [Identidade](identidade.md) — o que a marca não faz
- `kb/comercial/venda/concepts/economia-da-conta.md` — a hora do Founder
