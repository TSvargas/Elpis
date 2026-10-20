# Teoria da empresa

> **Propósito**: o que a Orison é segundo a DR-01: uma empresa que seleciona
> problemas operacionais em instituições, fecha loops de decisão e ação e
> acumula aprendizado, com software como meio legítimo.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-01.md`, MAP-GA-01-A, DC-GA-015, DC-GA-016,
> MC-01-004 e MC-01-005 (Gate A, fechada em 26-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

A DR-01 amplia a Orison de uma empresa organizada principalmente por segmentos e
verticais de IA para uma que seleciona problemas operacionais dentro de
instituições, constrói mecanismos que fecham decision/action loops, busca se
expandir dentro da instituição e acumula aprendizado reutilizável. O Gate não
substitui a Ground Truth de 09-2026 (organismo, resultado como produto, seleção
por mercado); reorganiza a hierarquia causal.

Linguagem: outcome, product e reuse são CANDIDATO no Léxico; "agent",
"capability" e Admissibility ("mission screen / admissibilidade") são NÃO
TRADUZIDO e aparecem só como texto da fonte.

---

## O conceito

### A mudança de hierarquia (reproduzido da fonte)

```text
ANTES
Segmento / Tier
→ ICP
→ Vertical
→ Oferta / Aquisição

EMERGENTE
Market Prior
→ Account candidato
→ Admissibility
→ Problem Fit
→ Account Viability
→ Account Leverage
→ decisão de alocação
→ primeiro operational loop
```

Segmento continua importante, mas deixa de ser a unidade soberana de seleção.

### MAP-GA-01-A · Theory of the Firm Orison (reproduzido da fonte)

```text
Crenças / Doutrina
→ Critérios de seleção
→ Problem × Account decision
→ Alocação de capacidade
→ Deployment behavior
→ Representation / Logic / Authority / Action
→ Outcome
→ Account Deepening
   +
→ Field Learning
→ Selective Reuse / Productization
→ menor custo ou maior capability no próximo loop
→ feedback sobre a própria doutrina
```

A doutrina não paira acima da empresa: fecha um loop com alocação, execução,
resultado e revisão.

### Software é meio, não produto terminal

Preservar "resultado é o produto", mas abandonar internamente a leitura estreita
de "a Orison não constrói software": software pode representar, executar,
governar, medir e acumular transformação (DC-GA-015 · ADAPTAR/REFINAR;
F-GA-01-02). "Não vendemos software" só contradiz isso se for lido como
arquitetura; como narrativa econômica pode sobreviver (CT-GA-002). Em 09-2026 o
papel interno do software estava subespecificado (GP-GA-006).

### Informação não é transformação

Contexto e dados sem decisão e ação não bastam: transformação exige caminho até
mudança de estado e outcome, mesmo quando a ação final é humana (DC-GA-016 ·
CONVERTER/REFINAR; F-GA-01-08). Como doutrina, IA e software úteis operam sobre
contexto institucional suficientemente representado e alcançam decisão e ação; o
mecanismo técnico é da DR-03 (MC-01-004 · CONVERTER/REFINAR). I/O/C/R da fonte:
input data/context + representation + logic + authority; output mudança de
estado governada; custo integração, modelagem e governance; retorno esperado
transformação operacional em vez de informação isolada.

### Raciocínio não cria autoridade

Capacidade de raciocínio ou execução não cria authority (MC-01-005, "Governed
Agent Autonomy" · CONVERTER/ADICIONAR). A forma mínima do authority envelope é
da DR-03/04; a governança completa, da DR-13.

### IA Vertical

A definição atual de IA Vertical continua útil como forma de oferta ou
implantação possível, mas não representa a teoria emergente da Orison
(F-GA-01-03). A decisão estrutural final é hipótese (HP-GA-005, em
[abertos-na-origem.md](../abertos-na-origem.md)).

---

## Errado vs correto

**Errado:**

```text
Entregar um painel com os dados do cliente e chamar isso de transformação.
```

**Correto:**

```text
Mostrar o caminho do contexto à decisão, à autoridade, à ação e ao resultado,
mesmo que quem age no fim seja uma pessoa.
```

---

## Relacionados

- [Selection Function](selection-function.md)
- [Software e trabalho humano](software-e-trabalho-humano.md)
- `kb/conselho/constituicao/concepts/resultado-como-produto.md`
