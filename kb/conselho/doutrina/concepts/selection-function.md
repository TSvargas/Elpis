# Selection Function

> **Propósito**: como a Orison escolhe onde investir capacidade: Problem ×
> Account, vetos que não se compensam e graduais que só priorizam.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-01.md`, MAP-GA-01-B, DC-GA-011 a 014,
> DC-GA-022, DC-GA-025 e MC-01-001 (Gate A, fechada em 26-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

Uma empresa com capacidade limitada precisa de uma função explícita que diga
quais problemas e contas merecem investimento (MC-01-001 · ADAPTAR/REFINAR). A
função da Orison opera sobre valor operacional, viabilidade institucional,
leverage e admissibility; os critérios políticos e geopolíticos da Palantir não
entram.

Linguagem: "função de seleção", outcome e reuse são CANDIDATO no Léxico;
Admissibility vem do termo "mission screen / admissibilidade", NÃO TRADUZIDO, e
aparece aqui como termo da fonte. Armadilha registrada no Léxico: a função é
multiplicativa; convertida em média ponderada, o mecanismo é destruído.

---

## O conceito

### O objeto de seleção é Problem × Account

Segmento não é a unidade final de seleção; o par problema-conta é (DC-GA-011 ·
ADAPTAR/REFINAR). Um bom segmento pode conter uma conta ruim; uma boa conta pode
conter um problema inadequado; a mesma conta pode ter loops com fit radicalmente
diferente (F-GA-01-05). Em 09-2026 a seleção era market-first: tiers, ICP e
quatro variáveis de mercado são bons priors de sourcing, mas não discriminam
consequência operacional, actionability, acesso, mudança institucional e
leverage da conta (F-GA-01-04). Segmentação continua como prior para concentrar
sourcing e aprendizado, não como autorização automática de deployment (DC-GA-013
· ADAPTAR/REFINAR; CT-GA-003).

### MAP-GA-01-B · Gate + Gradient (reproduzido da fonte)

```text
MARKET PRIOR
onde vale concentrar sourcing?
[VETO] economia do mercado suporta ticket economicamente viável
[GRADUAL] densidade/intensidade de dor
[GRADUAL] crescimento / dinâmica favorável
[GRADUAL] facilidade de segmentação e acesso
        ↓
ADMISSIBILITY
há alguma razão estrutural para não operar?
[VETO] critérios ativos de admissibilidade
ESTADO ATUAL: slot vazio
        ↓
PROBLEM FIT
há um operational loop implantável que vale resolver?
[VETO] consequência operacional suficiente
[VETO] possibilidade real de ação / mudança de estado
[VETO] outcome observável antes/depois em horizonte útil
[VETO] acesso/data feasibility suficiente para o primeiro loop
[VETO] decisão/processo tem importância suficiente por frequência OU consequência
[GRADUAL] grau de fragmentação de dados/sistemas/contexto
[GRADUAL] frequência, quando não for o próprio limiar de importância
        ↓
ACCOUNT VIABILITY
esta instituição consegue sustentar legitimamente a transformação?
[VETO] sponsor / operational ownership suficiente
[VETO] capacidade institucional de mudar e adotar
[VETO] capacidade econômica da conta para sustentar o engagement
        ↓
ACCOUNT LEVERAGE
entre contas viáveis, onde há mais alavancagem?
[GRADUAL] potencial de expansão interna
[GRADUAL] potencial de learning reuse
[GRADUAL] horizonte de relacionamento compatível
        ↓
SELECTION OUTPUT
eligibility + prioridade + primeiro loop candidato
```

### Multiplicativa nos vetos

A função não é soma ponderada: falhou um veto, a candidata sai; os graduais só
ordenam quem passou em todos os vetos aplicáveis (DC-GA-012 · ADAPTAR/REFINAR;
F-GA-01-16). A forma causal é `gate → gate → gate`. Se a DR-07 criar score, ele
opera só sobre os graduais, e só depois de decisões reais suficientes provarem
que pesos e thresholds melhoram a prioridade (HP-GA-007); os vetos ficam fora da
média. A DR-07, recebida em 29-10-2026 (`kb/comercial/venda/`), não criou score.
Cada etapa tem papel próprio: Market Prior orienta onde procurar,
Admissibility guarda o slot de exclusão estrutural, Problem Fit testa se existe
um loop valioso, Account Viability testa se a instituição suporta a mudança e
Account Leverage ordena os sobreviventes (F-GA-01-06). Nota do Founder na fonte:
separar quais critérios dá para analisar antes da primeira reunião.

Potencial de expandir para novos problemas ou departamentos aumenta a prioridade
de uma conta, mas não é veto absoluto e não elimina um primeiro loop
economicamente excelente (DC-GA-014 · ADAPTAR/ADICIONAR; F-GA-01-07).

### O slot de Admissibility

Preservado vazio, sem critérios preventivos (DC-GA-025 · ADAPTAR/ADICIONAR;
F-GA-01-14). Quando houver constraint real (legal, regulatória, soberana, ética
ou institucional), os critérios entram como vetos explícitos, nunca como fatores
de score. O conteúdo geopolítico da Palantir foi descartado (DC-GA-022 ·
DESCARTAR, razão e premissa em [abertos-na-origem.md](../abertos-na-origem.md)).

Em 09-2026 não havia gate explícito antes da alocação, nem separação entre vetos
e graduais (GP-GA-003). A DR-10 mantém o slot aberto: decisões de aceitar ou
recusar cliente se classificam sem preenchê-lo (DC-GC-10-017 · CONVERTER ·
MANTER).

---

## Referência rápida

| Etapa             | Pergunta                                    | Tipo               |
| ----------------- | ------------------------------------------- | ------------------ |
| Market Prior      | Vale concentrar sourcing aqui?              | 1 veto + graduais  |
| Admissibility     | Há razão estrutural para não operar?        | veto (vazio)       |
| Problem Fit       | Há loop consequente, acionável, observável? | 5 vetos + graduais |
| Account Viability | A instituição sustenta a mudança?           | 3 vetos            |
| Account Leverage  | Entre viáveis, onde há mais alavancagem?    | graduais           |

I/O/C/R da fonte: input market prior + problema + contexto da conta; output
prioridade + first-loop candidate; custo discovery, qualificação e falsos
negativos; retorno esperado menos capacidade desperdiçada e maior probabilidade
de outcome e expansão.

---

## Relacionados

- `tasks/comercial/venda/avaliar-problema-conta.md` — aplica o Selection Gate
- [Expansão em dois eixos](expansao-em-dois-eixos.md)
- `kb/conselho/constituicao/concepts/tres-unidades.md` — Account como unidade
  comercial
