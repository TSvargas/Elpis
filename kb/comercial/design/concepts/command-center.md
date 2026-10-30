# Command Center

> **Propósito**: o loop verificável que um futuro Command Center da Orison
> precisa tornar visível, da baseline ao feedback, e o que ainda não se pode
> alegar sobre ele.
>
> **Confiança**: 0.75
>
> **Fonte**: `~/Palantir/conversao/dr-09.md`, MAP-GC-09-C, DC-GC-09-008 e
> DC-GC-09-009, com HP-GC-09-002 e HP-GC-09-003 (Bloco II, FECHADA em 29-10-2026
> por aprovação Founder após adversarial Opus; captura de 29-10-2026)
>
> **Validado em**: 30-10-2026

---

## Visão geral

A interface da Palantir, nas amostras examinadas, prova controlabilidade: quem
propõe, quem aprova, o que fica registrado. Reconciliação e outcome aparecem
narrados, não demonstrados. Isso é limite da amostra, não prova de incapacidade
do produto deles. A DR-09 tira daí um objetivo para a Orison, não uma vantagem:
o Command Center futuro mostra a cadeia inteira, com proveniência, e a falha
fica aberta até ser tratada. Ele ainda não foi auditado nem implementado; nada
aqui declara a capacidade como existente nem o ganho competitivo como
comprovado.

Linguagem: outcome, adoption, write-back, State e Provenance são CANDIDATO;
Action e authority são TRADUZIDO. "Command Center" é nome da fonte, sem entrada
no Léxico.

---

## O conceito

### MAP-GC-09-C · Command Center futuro: loop verificável (da fonte)

```text
Estado real + Owner + Fonte
→ Baseline (valor, janela, data/proveniência e authority)
→ Proposta / lógica e seus limites
→ Approval (quem pode autorizar, risk tier)
→ Action / Mutação externa / Writeback
→ Reconciliation (resultado técnico, falha, discrepância, retry/owner)
→ State atualizado + adoção observável
→ Outcome vs baseline (método, horizonte, hipótese concorrente)
→ Feedback; SUSTAIN / DEEPEN / LEARN
```

**Diferenciação condicional** (da fonte): a amostra de comunicação da Palantir
não tornou reconciliação e outcome tão visíveis quanto a autorização, mas isso
não prova incapacidade do produto.

### As decisões

- **DC-GC-09-008 · Reconciliation Proof in Future Product** (ADAPTAR ·
  ADICIONAR): requisito candidato de mostrar o status real de writeback,
  reconciliação, divergência e confirmação; a falha pode continuar aberta e não
  vira success por apresentação.
- **DC-GC-09-009 · Outcome with Baseline and Provenance** (CONVERTER · REFINAR):
  o app futuro deve deixar inspecionar o caminho causal do outcome; a
  implementação não está comprovada. A parte de comunicação está em
  [Estágio de evidência](estagio-de-evidencia.md).

### As hipóteses (não executadas)

- **HP-GC-09-002:** estados e risk tiers diferenciados por vários canais reduzem
  erro de ação do operador; simular com cenários de consequência.
- **HP-GC-09-003:** baseline × execução × reconciliação × outcome numa
  superfície verificável aumenta o entendimento do cliente sobre valor, sem
  prometer atribuição causal total.

### Insumo do KIT-09 (não adjudicado)

A hipótese operacional B do KIT: o Command Center pode mostrar baseline, mudança
observada, Action e writeback, reconciliação e resultado com proveniência; o
Gate A dá a arquitetura conceitual, não a interface pronta, e outcome não se
deduz de uma seta num gráfico (`~/Palantir/fontes/kits/dr-09.md`).

---

## Na Elpis

Leitura da conversão, não da fonte. Cada elo do MAP-GC-09-C já tem dono no Gate
A convertido: baseline e threshold no First Loop Contract
(`artefatos/templates/implantacao/first-loop-contract.md`), Action e risk tier
no Action Contract (`artefatos/templates/ontologia/action-contract.md`),
reconciliação na `testar-reconciliacao` (PG-GA-03-06), adoption e outcome na
`testar-adoption` e na `testar-outcome` (DR-04), e os três ramos na
`revisar-conta` (DR-07). O Command Center é a superfície desses contratos, não
um contrato novo. A pesquisa de frontend por REA de 26-10-2026 recomenda estados
distintos para vazio, carregando, dado anterior em atualização, erro, acesso
negado e resultado confirmado, e separa foco, seleção e objeto enviado ao
contexto de IA (`references/atlas-palantir.md`); é insumo de desenho, não
contrato da fonte. O piloto de `~/Palantir/piloto/` é laboratório fora da Elpis.

---

## Referência rápida

| Pergunta                                 | Resposta                       |
| ---------------------------------------- | ------------------------------ |
| A Orison já tem Command Center?          | Não; é objetivo de desenho     |
| Dizer que mostramos mais que a Palantir? | Não sem caso comparável        |
| Writeback aceito é reconciliado?         | Não; é outro fato              |
| Falha pode virar "success" na tela?      | Não (DC-GC-09-008)             |
| A tela prova o outcome?                  | Não; método e horizonte provam |

---

## Relacionados

- [Três camadas](tres-camadas.md) — estado e risco separados da marca
- [Operador móvel](operador-movel.md) — quem usa a tela no campo
- `kb/campo/implantacao/` — baseline, adoption e outcome (DR-04)
- `kb/engenharia/ontologia/` — Action, authority e reconciliação (DR-03)
