---
id: testar-interface
version: v3
executor: chief
perfil: padrao
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [revisor-design]
requires_tasks: []
kb_domains: [design, ontologia, implantacao]
effect: read
integrations: []
---

# Testar interface

Aplica a uma interface operacional três verificações, com resultados
independentes: a norma do Design System da superfície selecionado no catálogo,
que diz se a tela segue os tokens e os padrões aprovados; o gate de semântica
operacional, que diz se o componente pode ir para a UI operacional; e o gate do
operador móvel, que diz se o operador de PME consegue usá-lo no celular. Sem
registro de teste com operador, aparelho ou percepção de cores, declara a falta
de evidência.

Origem: `kb/comercial/design/references/systems/{id}.md` (versão do sistema
selecionado) e os gates de `kb/comercial/design/concepts/tres-camadas.md` e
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

- Identificar DS, versão, repositório e `elpis_ref` da superfície em
  `~/Orison/Tatico/marketplace-design/catalog.json`. Sem escolha registrada, vale o
  padrão `orison`; registrar acento quando houver (`cursor`: laranja padrão,
  azul ou verde). Não aplicar norma do Orison ao cursor.
- Quem conduz rodou
  `python3 scripts/comercial/sincronizar-design-system.py --sistema <id>` e a
  cópia está igual à origem. Divergente ou inacessível, informar a pendência e
  as versões conhecidas; não declarar conformidade com a norma vigente.
- `kb/comercial/design/quick-reference.md`, `concepts/tres-camadas.md` e
  `concepts/operador-movel.md` lidos nesta sessão; a seção do componente em
  `references/systems/{id}.md`, quando houver.
- O risk tier vem do Action Contract (`kb/engenharia/ontologia/`, PG-GA-03-04);
  esta task o mostra, não o define. Contrato e authority são do `ontologista`;
  adoption e outcome do loop, do `revisor-implantacao`.
- Inspecionar a tela não substitui o teste: os itens que pedem usuário, aparelho
  ou percepção de cores só passam com registro.

## Execução

### Resultado 1 · Norma do DS

1. Cor por token e semântica do DS escolhido? No Orison, azul em ação e crimson
   fora do produto; no cursor, botão em tinta invertida e sinal no acento
   escolhido. Estado e risco não dependem só de cor.
2. Tipo e números conforme o DS? Orison: Montserrat, Hanken só em títulos de
   marca; cursor: Geist e JetBrains Mono, peso 400 nos papéis tipográficos. Nos
   dois, piso 12 px, números tabulares e corpo móvel legível.
3. Forma, profundidade e alvos conforme aquela norma? Não impor raio Orison ao
   cursor; conferir contraste, foco, controles e alvos de toque de 44 px.
4. Estado e risco nas assinaturas do DS: oito estados com ícone e texto, em
   andamento neutro; risco por forma, "Não classificado" sem contrato?
5. O padrão existe naquele DS? Considerar código, terminal, agente, editor e
   docs (F17 no Orison), sem importar valores do cursor. Marca presente usa logo
   v3 da Orison, Geist 500, O maiúsculo, descritor "AI Engineering" nos usos
   previstos; arquivos em `~/Orison/Tatico/logos/v3/`.
6. Movimento segue os tokens e os papéis do DS, inclusive F17 quando aplicável,
   com colapso sob movimento reduzido no CSS e no JavaScript? Elemento ausente
   vai à `testar-elemento-visual`.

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

- [ ] DS, versão, acento e path da cópia identificados pelo catálogo.
- [ ] Conformidade só declarada após conferência da cópia com a origem.

- [ ] Os três resultados existem e são independentes.
- [ ] Cada desvio da norma cita a seção da norma `references/systems/{id}.md`.
- [ ] O risk tier citado vem de um Action Contract ou está marcado ausente.
- [ ] Nenhum item de teste com usuário passou por inspeção visual.

## Saída

Na resposta, neste formato:

```text
Interface: ... · Action: ... · Usuário: ... · DS: {id} v{versão da cópia} · Acento: {acento ou N/A}
Norma: {elpis_ref} · Sincronização: IGUAL | DIVERGENTE | INACESSÍVEL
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
