---
id: testar-interface
version: v2
agents: [revisor-design]
requires_tasks: []
kb_domains: [design, ontologia, implantacao]
effect: read
integrations: []
argument-hint: "[componente ou tela de interface operacional, com a Action, o usuário e o registro de teste com operador, se houver]"
---

# Testar interface

Aplica a uma interface operacional três verificações, com resultados
independentes: a norma do Orison Design System v4.7, que diz se a tela segue os
tokens e os padrões aprovados; o gate de semântica operacional, que diz se o
componente pode ir para a UI operacional; e o gate do operador móvel, que diz se
o operador de PME consegue usá-lo no celular. Sem registro de teste com
operador, aparelho ou percepção de cores, declara a falta de evidência.

Origem: `kb/comercial/design/references/design-system.md` (`DESIGN.md` v4.7.0) e
os gates de `kb/comercial/design/concepts/tres-camadas.md` e
`kb/comercial/design/concepts/operador-movel.md`.

## Entradas

| Entrada                                         | Origem          | Obrigatória      |
| ----------------------------------------------- | --------------- | ---------------- |
| O componente ou a tela (arquivo, protótipo)     | Nobel ou agente | sim              |
| A decisão ou Action representada e o usuário    | Nobel           | sim              |
| Action Contract com risk tier e authority       | registros       | se houver        |
| Registro de teste com operador e aparelho       | Nobel           | para o operador  |
| Teste de leitura com percepção de cores variada | Nobel           | para a semântica |

## Pré-condições

- Quem conduz rodou `python3 scripts/comercial/sincronizar-design-system.py` e a
  cópia está igual à origem; divergente, o veredito avisa e cita a versão da
  origem.
- `kb/comercial/design/quick-reference.md`, `concepts/tres-camadas.md` e
  `concepts/operador-movel.md` lidos nesta sessão; a seção do componente em
  `references/design-system.md`, quando houver.
- O risk tier vem do Action Contract (`kb/engenharia/ontologia/`, PG-GA-03-04);
  esta task o mostra, não o define. Contrato e authority são do `ontologista`;
  adoption e outcome do loop, do `revisor-implantacao`.
- Inspecionar a tela não substitui o teste: os itens que pedem usuário, aparelho
  ou percepção de cores só passam com registro.

## Execução

### Resultado 1 · Norma do DS

1. Cor: azul só em ação, link, foco, aba ativa e seleção; verde, laranja e
   vermelho só em resultado; crimson ausente; cor só por token?
2. Tipo: Montserrat, números tabulares, nada abaixo de 12 px, corpo de 16 px no
   celular, sem peso 300?
3. Forma: superfície reta, controle com 4 px, tag com 3 px, sombra só no que
   flutua, controle de 36 px e 44 px no toque?
4. Estado e risco nas assinaturas do DS: oito estados com ícone e texto, em
   andamento neutro; risco por forma, "Não classificado" sem contrato?
5. O padrão usado existe no DS (bancada, página do objeto, quadro, gaveta,
   diálogo com impacto…)? Elemento fora do catálogo vai à
   `testar-elemento-visual`.
6. Movimento só para estado, continuidade ou progresso, e instantâneo com
   movimento reduzido?

### Resultado 2 · Semântica operacional

1. Qual decisão ou Action e qual usuário e authority estão representados?
2. O risk tier está separado do status de execução e da identidade visual?
3. Proposta, aprovação, writeback, reconciliação, falha e outcome se distinguem
   por texto, ícone ou estrutura, sem depender só de vermelho e verde? Nada se
   funde num "success".
4. A irreversibilidade tem destaque e confirmação conforme a authority, sem
   limiar inventado?
5. Proveniência e owner do erro ou da ação aparecem, e a reversão quando existe?
6. A leitura de risco foi testada com usuário sem instrução e com percepção de
   cores variada?

Falha: o componente não vai à UI operacional.

### Resultado 3 · Operador móvel

1. Qual aparelho, viewport e contexto real de uso do operador de PME brasileira?
2. Ele lê corpo, rótulo e a consequência da Action sem zoom forçado?
3. Encontra o estado, o risco e o botão correto sem explicação longa?
4. Completa a tarefa, reconhece falha, revisa e interrompe ação de risco?
5. Alvos de toque e foco claros, contraste, redundância não cromática e resposta
   a movimento reduzido adequados?
6. Erros, tempo, tentativas e atrito estão registrados, sem benchmark universal
   inventado?

Falha: revisar tipo, hierarquia, contraste e interação para o contexto e levar a
mudança como rodada no DS (`patterns/mudar-o-design-system.md`).

Julgue pelo custo de adoption e de erro, não por gosto: estética não compensa
erro de operador.

Regras:

- Sem registro de teste, o item 6 da semântica e os itens 1 a 6 do operador saem
  FALTA EVIDÊNCIA, e o resultado correspondente não é PASSA.
- Os três resultados não se compensam: passar num não supre o outro.
- Tela com dado de cliente não vai a Worker restrito (agy).

## Critérios de aceite

- [ ] Os três resultados existem e são independentes.
- [ ] Cada desvio da norma cita a seção do `design-system.md`.
- [ ] O risk tier citado vem de um Action Contract ou está marcado ausente.
- [ ] Nenhum item de teste com usuário passou por inspeção visual.

## Saída

Na resposta, neste formato:

```text
Interface: ... · Action: ... · Usuário: ... · DS: v{versão da cópia}
Norma do DS
1–6: CONFORME | DESVIO ({item}: {o quê}, seção {…})
Resultado norma: CONFORME | AJUSTAR ({itens})
Semântica operacional
1 Decisão, Action, authority: ...
2 Risk tier ≠ status ≠ marca: SEPARADOS | ACOPLADOS ({onde})
3 Estados distinguíveis sem cor: SIM | NÃO ({quais se fundem})
4 Irreversível destacado e confirmado: SIM | NÃO | SEM ACTION CONTRACT
5 Proveniência, owner, reversão: VISÍVEIS | FALTAM ({o quê})
6 Teste de leitura de risco: FEITO ({registro}) | FALTA EVIDÊNCIA
Resultado semântica: PODE IR À UI OPERACIONAL | NÃO PODE ({itens})
Operador móvel
1 Aparelho e contexto: ...
2–5: ... | FALTA EVIDÊNCIA
6 Registro de erros, tempo, tentativas: ... | FALTA EVIDÊNCIA
Resultado operador: PASSA | REVISAR POR CONTEXTO ({o quê}) | FALTA EVIDÊNCIA
```

## Falhas conhecidas

| Falha                                     | Resposta                           |
| ----------------------------------------- | ---------------------------------- |
| Botão de ação crítica em crimson          | Norma 1 e semântica 2              |
| "Concluído" logo após aprovar             | Semântica 3; execução ≠ aprovação  |
| Falha de writeback some da tela           | Semântica 3 e 5; falha fica aberta |
| Risco "baixo" sem Action Contract         | Norma 4; "Não classificado"        |
| Aprovação de tela por print, sem operador | Operador; FALTA EVIDÊNCIA          |
| Tabela a 14 px no celular                 | Norma 2; volta a 16 px             |
