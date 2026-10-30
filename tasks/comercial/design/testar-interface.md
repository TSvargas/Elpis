---
id: testar-interface
version: v1
agents: [revisor-design]
requires_tasks: []
kb_domains: [design, ontologia, implantacao]
effect: read
integrations: []
argument-hint: "[componente ou tela de interface operacional, com a Action, o usuário e o registro de teste com operador, se houver]"
---

# Testar interface

Aplica a uma interface operacional dois gates, com resultados independentes: o
Operational Semantic Layer Gate (PG-GC-09-01), que diz se o componente pode ir
para a UI operacional, e o Mobile Operator Adoption Gate (PG-GC-09-03), que diz
se o operador de PME consegue usá-lo no celular. Sem registro de teste com
operador, aparelho ou percepção de cores, declara a falta de evidência.

Origem: PG-GC-09-01, PG-GC-09-03, MAP-GC-09-A, DC-GC-09-002, DC-GC-09-003,
DC-GC-09-004, DC-GC-09-010, DC-GC-09-019, F-GC-09-02, F-GC-09-03 e F-GC-09-07,
em `~/Palantir/conversao/dr-09.md`.

Linguagem: operator, adoption, outcome, write-back, State e Provenance são
CANDIDATO; Action e authority são TRADUZIDO, como na DR-03. Operational Workflow
é o do cliente; Execution Workflow, o da execução.

## Entradas

| Entrada                                         | Origem          | Obrigatória  |
| ----------------------------------------------- | --------------- | ------------ |
| O componente ou a tela (arquivo, protótipo)     | Nobel ou agente | sim          |
| A decisão ou Action representada e o usuário    | Nobel           | sim          |
| Action Contract com risk tier e authority       | registros       | se houver    |
| Registro de teste com operador e aparelho       | Nobel           | para o PG-03 |
| Teste de leitura com percepção de cores variada | Nobel           | para o PG-01 |

## Pré-condições

- `kb/comercial/design/concepts/tres-camadas.md` e
  `kb/comercial/design/concepts/operador-movel.md` lidos nesta sessão.
- O risk tier vem do Action Contract (`kb/engenharia/ontologia/`, PG-GA-03-04);
  esta task o mostra, não o define. Contrato e authority são do `ontologista`;
  adoption e outcome do loop, do `revisor-implantacao`.
- Inspecionar a tela não substitui o teste: os itens que pedem usuário, aparelho
  ou percepção de cores só passam com registro.

## Execução

### Resultado 1 · PG-GC-09-01 · Operational Semantic Layer Gate

1. Qual decisão ou Action e qual usuário e authority estão representados?
2. O risk tier está separado do status de execução e da identidade visual? A cor
   de marca não classifica Action (DC-GC-09-002).
3. Proposta, aprovação, execução ou writeback, reconciliação, falha e outcome se
   distinguem por texto, ícone ou estrutura, sem depender só de vermelho e
   verde? Nada se funde num "success" (F-GC-09-03).
4. A irreversibilidade tem destaque e confirmação conforme a authority da DR-03
   e da DR-13, sem limiar inventado?
5. Provenance e owner do erro ou da ação aparecem, e a reversão quando existe?
6. A leitura de risco foi testada com usuário sem instrução e com percepção de
   cores variada?

Falha da fonte: o componente não vai à UI operacional.

### Resultado 2 · PG-GC-09-03 · Mobile Operator Adoption Gate

1. Qual aparelho, viewport e contexto real de uso do operador de PME brasileira?
2. Ele lê body, label, micro e a consequência da Action sem zoom forçado?
3. Encontra o status, o tier e o botão correto sem explicação longa?
4. Completa a tarefa, reconhece falha, revisa e interrompe ação de risco?
5. Touch targets e foco claros, contraste, redundância não cromática e resposta
   a reduced motion adequados?
6. Erros, tempo, tentativas e atrito estão registrados, sem benchmark universal
   inventado?

Falha da fonte: revisar tipo, hierarquia, contraste e interação por contexto;
nenhum tamanho canônico novo é fixado agora (DC-GC-09-010).

Julgue pelo custo de adoption e de erro, não por gosto (DC-GC-09-019): estética
não compensa erro de operador.

Regras locais, não da fonte:

- Sem registro de teste, os itens 6 do PG-01 e 1 a 6 do PG-03 saem FALTA
  EVIDÊNCIA, e o resultado correspondente não é PASSA.
- Os dois resultados não se compensam: passar num não supre o outro.
- Tela com dado de cliente não vai a estagiário.

## Critérios de aceite

- [ ] Os dois resultados existem e são independentes.
- [ ] O risk tier citado vem de um Action Contract ou está marcado ausente.
- [ ] Nenhum item de teste com usuário passou por inspeção visual.

## Saída

Na resposta, neste formato:

```text
Interface: ... · Action: ... · Usuário: ...
PG-GC-09-01
1 Decisão, Action, authority: ...
2 Risk tier ≠ status ≠ marca: SEPARADOS | ACOPLADOS ({onde})
3 Estados distinguíveis sem cor: SIM | NÃO ({quais se fundem})
4 Irreversível destacado e confirmado: SIM | NÃO | SEM ACTION CONTRACT
5 Provenance, owner, reversão: VISÍVEIS | FALTAM ({o quê})
6 Teste de leitura de risco: FEITO ({registro}) | FALTA EVIDÊNCIA
Resultado PG-01: PODE IR À UI OPERACIONAL | NÃO PODE ({itens})
PG-GC-09-03
1 Aparelho e contexto: ...
2–5: ... | FALTA EVIDÊNCIA
6 Registro de erros, tempo, tentativas: ... | FALTA EVIDÊNCIA
Resultado PG-03: PASSA | REVISAR POR CONTEXTO ({o quê}) | FALTA EVIDÊNCIA
```

## Falhas conhecidas

| Falha                                     | Resposta                          |
| ----------------------------------------- | --------------------------------- |
| Botão de ação crítica em crimson de marca | PG-01, 2; risco com canal próprio |
| "Concluído" logo após aprovar             | PG-01, 3; execução ≠ aprovação    |
| Falha de writeback some da tela           | PG-01, 3 e 5; falha fica aberta   |
| Aprovação de tela por print, sem operador | PG-03; FALTA EVIDÊNCIA            |
| Fixar 14 px porque "fica melhor"          | PG-03; flexibilizar por contexto  |
