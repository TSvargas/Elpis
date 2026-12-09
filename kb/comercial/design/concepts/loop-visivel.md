# Loop visível

> **Propósito**: como o DS, conforme o catálogo de design, torna visível o loop
> de decisão, da baseline ao feedback, e o que ainda não se pode alegar sobre
> isso.
>
> **Confiança**: 0.8
>
> **Fonte**: `references/design-system.md` (`DESIGN.md` v4.9.0), seções Layout,
> Feedback, Bulk Selection, Object View, Proposal Diff, Execution Trace,
> Lineage, Timeline, Assistant, Set Views e Operational State; regra própria da
> Orison mantida pelo Nobel em 07-11-2026
>
> **Validado em**: 28-11-2026

---

## Visão geral

Mostrar quem propõe e quem aprova é fácil; o difícil é mostrar o que aconteceu
depois. A interface da Orison mostra a cadeia inteira, com proveniência, e a
falha fica aberta até ser tratada. O DS desenha essa superfície. Ela ainda não
foi implementada nem auditada num loop de cliente: nada aqui declara a
capacidade como existente nem o ganho como comprovado.

---

## O conceito

### A cadeia que a tela precisa mostrar

```text
estado real, owner e fonte
→ baseline (valor, janela, data, proveniência, authority)
→ proposta e os seus limites
→ aprovação (quem pode autorizar, risk tier)
→ Action e writeback
→ reconciliação (resultado técnico, falha, divergência, owner)
→ estado atualizado e adoção observável
→ outcome contra a baseline (método, horizonte, hipótese concorrente)
→ feedback: SUSTAIN, DEEPEN ou LEARN
```

### Onde cada elo aparece no DS

| Elo                | Padrão do DS                                    |
| ------------------ | ----------------------------------------------- |
| Fila e objeto      | Bancada: navegação, fila e inspetor de 360 px   |
| Proposta           | Página do objeto e comparação atual × proposto  |
| Aprovação e Action | Formulário de action no diálogo, com impacto    |
| Execução           | Cadeia de estado e trace, etapa com hora e ator |
| Reconciliação      | Reconciliando, Reconciliada, Divergente, Falhou |
| Origem do dado     | Linhagem em grafo e frescor visível do dado     |
| Contexto           | Histórico com janela e reprodução               |
| Apoio              | Assistente fixo, com resposta em andamento      |
| Outcome            | KPI com baseline, janela, critério e selo       |

### Regras

- Writeback aceito não é reconciliado; reconciliado não é outcome.
- A falha continua aberta, com motivo, owner e remediação, e não vira "success"
  por apresentação.
- Carregamento é honesto: o dado anterior fica visível e marcado enquanto
  atualiza; vazio, erro e sem permissão são estados distintos.
- Lote só no mesmo risco; irreversível nunca entra em lote.
- Mudar um objeto de estado só pela Action, nunca arrastando no quadro.
- A tela não prova o outcome: método e horizonte provam.

---

## Na Elpis

Cada elo já tem dono no Gate A convertido: baseline e threshold no First Loop
Contract (`artefatos/templates/implantacao/first-loop-contract.md`), Action e
risk tier no Action Contract
(`artefatos/templates/ontologia/action-contract.md`), reconciliação na
`testar-reconciliacao`, adoption e outcome na `testar-adoption` e na
`testar-outcome`, e os três ramos na `revisar-conta`. A interface é a superfície
desses contratos, não um contrato novo.

---

## Referência rápida

| Pergunta                             | Resposta                       |
| ------------------------------------ | ------------------------------ |
| A Orison já tem essa interface viva? | Não; é desenho do DS           |
| Writeback aceito é reconciliado?     | Não; é outro fato              |
| Falha pode sumir da tela?            | Não; fica aberta com owner     |
| Arrastar o card muda o estado?       | Não; só a Action muda          |
| A tela prova o outcome?              | Não; método e horizonte provam |

---

## Relacionados

- [Três camadas](tres-camadas.md) — estado e risco separados da marca
- [Operador móvel](operador-movel.md) — quem usa a tela no campo
- `kb/campo/implantacao/` — baseline, adoption e outcome
- `kb/engenharia/ontologia/` — Action, authority e reconciliação
