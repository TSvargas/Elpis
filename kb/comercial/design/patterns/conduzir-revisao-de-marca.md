# Conduzir a revisão de marca

> **Propósito**: um roteiro aberto para o Nobel trabalhar, quando quiser, uma
> questão de marca, apresentação ou narrativa: reunir baseline, referência e
> evidência, ver as opções e registrar o estado da decisão, sem ordem
> obrigatória e sem criar norma antes do Gate B.
>
> **Confiança**: 0.6 — roteiro provisório; a primeira revisão real (06-11-2026)
> seguiu o espírito dele em rodadas no repositório do DS, sem os gates da Elpis.
> Conferido só contra a fonte e contra os ativos existentes.
>
> **Fonte**: `~/Palantir/conversao/dr-09.md`, adjudicação executiva,
> DC-GC-09-001, DC-GC-09-016, DC-GC-09-018, DC-GC-09-020, PG-GC-09-05 e o
> handoff Gate B / Brand v2 (Bloco II, FECHADA em 29-10-2026; captura de
> 29-10-2026)
>
> **Validado em**: 30-10-2026

---

## Quando usar

Quando o Nobel quiser decidir, explorar ou testar um elemento de marca, de
apresentação ou de narrativa: cor, tipografia, polaridade, símbolo, voz,
categoria, template de proposta ou de deck, componente de interface. A DR-09
deixa essa decisão para a transferência aprofundada da pesquisa à Elpis, com o
Founder decidindo (DC-GC-09-001). O roteiro organiza; não decide.

## O roteiro

Os passos são sugestão. Pule, inverta ou pare onde fizer sentido.

1. **Escolher uma pergunta.** Uma por vez. Pontos de partida que a fonte já
   formula: as cinco perguntas do Gate B e a auditoria do KIT-09, em
   `references/correspondencia.md`. Pergunta nova do Nobel vale igual.
2. **Situar a superfície.** Em que contexto a resposta vale: marca externa,
   proposta ou deck, mock, produto e operador móvel, material com resultado
   (MAP-GC-09-D). Uma regra não precisa servir a todos.
3. **Reunir o que existe.** O que a Orison tem hoje
   (`references/baseline-orison.md`), o que a Palantir faz e com que rationale
   (`references/atlas-palantir.md`), a diferença estrutural
   (`references/correspondencia.md`) e o que a evidência sustenta
   (`references/evidencias.md`). Manter a classe de origem de cada dado.
4. **Abrir o bloco** em `artefatos/decisoes-design.md`, no estado exploração.
5. **Ver as opções.** MANTER, REFINAR, SUBSTITUIR, ADICIONAR, REMOVER ou ADIAR
   (o Eixo B do Bloco II, mais ADIAR). Para cada uma: que incerteza do comprador
   ou do operador ela resolve, quanto custa em horas Founder para fazer e
   manter, que direitos de uso pede e que teste a provaria.
6. **Rodar o gate que couber.** Elemento visual novo: `testar-elemento-visual`
   (PG-GC-09-05). Componente de interface operacional: `testar-interface`
   (PG-GC-09-01 e 03). Peça externa: `testar-peca` (PG-GC-09-02). Proposta
   estrutural mais ampla: `testar-simplicidade`.
7. **Registrar o estado.** Preferência exploratória, hipótese a testar ou
   decisão ratificada pelo Nobel. Mudança normativa de token, cor ou tipografia
   é do Gate B, pela fonte; o canon, quando houver, é do OrisonOS.

Executar uma decisão (mudar o DS, o Motion, os templates) fica fora deste
roteiro. No repositório do DS, o código é a verdade e o documento acompanha
(`DESIGN.md` v4.7 desde 06-11-2026).

## O que a fonte já fechou

- Não importar o Blueprint, as cores, os ícones, os componentes ou o site da
  Palantir como DS Orison; só componente isolado com requisito, teste e direitos
  (DC-GC-09-016).
- Não copiar a persona de CEO, o merch nem o registro civilizacional
  (DC-GC-09-018).
- Não escolher motion a partir de transcrição de vídeo (F-GC-09-08); captura e
  inspeção esperam o gatilho da DC-GC-09-017.
- Não alegar efeito da estética em confiança ou closing (F-GC-09-04).
- Cor de marca não classifica Action, e a semântica de estado e risco é própria
  (DC-GC-09-002); o que fica em aberto é a paleta.
- Até a decisão, o DS, o Motion e os Brand Prompts atuais ficam intactos
  (DC-GC-09-020).

## Papéis

O Nobel decide e grava. O `revisor-design` reúne as fontes, propõe as opções e
os testes e aplica os gates; não decide, não grava no registro e não toca no DS.
O Codex entra como segunda opinião quando a escolha tiver trade-off relevante.

## Retornos

| Situação                            | Volta para                     |
| ----------------------------------- | ------------------------------ |
| A pergunta mistura duas superfícies | passo 2, uma de cada vez       |
| Falta evidência para escolher       | hipótese a testar, no registro |
| O gate devolve ADIAR                | gatilho anotado no bloco       |
| A opção pede direito de uso incerto | ADIAR até confirmar o direito  |

---

## Relacionados

- [Marca revisável](../concepts/marca-revisavel.md) — a baseline e o Gate B
- [Custo de design](../concepts/custo-de-design.md) — PG-GC-09-05
- `artefatos/decisoes-design.md` — o registro aberto
