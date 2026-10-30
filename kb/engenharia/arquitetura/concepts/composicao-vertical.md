# Composição vertical

> **Propósito**: o que é uma vertical ou offering na arquitetura da Orison:
> uma composição sobre mecanismos compartilhados, não uma mini-plataforma
> com "core" próprio.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-02.md`, MC-02-005, DC-GA-032, DC-GA-042,
> MAP-GA-02-C, F-GA-02-09, F-GA-02-17 e PG-GA-02-03 (Gate A, fechada em
> 28-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

Na Ground Truth de 09-2026, cada vertical era pensada como um "Foundry
temático", o que induz mini-plataformas e forks desnecessários. Foundry é o
substrate generalista da Palantir, e a vertical offering observada é composição
sobre esse substrate; a frase não sobrevive (F-GA-02-17). A vertical tende a
composição, não a fork: combina mecanismos compartilhados, semântica e padrões
de domínio, integrations, applications, Operational e Execution Workflows e a
instanciação no cliente, sem criar um novo "core" por setor (F-GA-02-09).

Linguagem: offering, configuration, customer-specific artifact e product são
CANDIDATO no Léxico; "core" é TRADUZIDO e aposentado como vocabulário Orison (a
tradução por escopo vem da DR-06) e aparece aqui como texto da fonte;
"platform" é REJEITADO e só aparece citado; application é NÃO TRADUZIDO, termo da
fonte. `workflow` vai sempre qualificado; "WORKFLOWS" no MAP reproduzido é texto
da fonte.

---

## O conceito

### Vertical = composição

A ideia `Vertical = Foundry temático / mini-platform` é substituída por
`Vertical/Offering = composition` (MC-02-005 · CONVERTER/SUBSTITUIR). A
vertical pode continuar como unidade comercial ou de domain packaging, mas não
como mini-plataforma independente (DC-GA-032 · CONVERTER/SUBSTITUIR). O
conteúdo exato de shared, domain e customer é da DR-06; a boundary
arquitetural já está decidida: vertical não cria novo "core" por padrão.

### MAP-GA-02-C · Vertical como composição (reproduzido da fonte)

```text
SHARED ORISON MECHANISMS
        +
DOMAIN PATTERN / SEMANTICS
        +
INTEGRATION BINDINGS
        +
DOMAIN LOGIC / ACTION PATTERNS
        +
APPLICATIONS / WORKFLOWS
        +
CUSTOMER INSTANTIATION
        ↓
VERTICAL / OFFERING / OPERATIONAL SYSTEM
```

Nota da fonte: os nomes e a divisão final `shared × domain × customer` serão
fechados na DR-06; aqui se decide apenas composição antes de fork. Os nomes
finais estão no MAP-GA-06-C (DC-GA-126), em
`kb/engenharia/ciclo-de-vida/concepts/escopos.md`.

### O catálogo atual de verticais

O catálogo de verticais deixa de ser mapa arquitetural. Pode sobreviver como
hipótese comercial ou de domain packaging até as DR-07/09, sem definir os
limites internos do sistema Orison (DC-GA-042 · ADAPTAR/REFINAR; HP-GA-012 em
[abertos-na-origem.md](../abertos-na-origem.md)). A DR-07 vende o First Loop,
não a vertical genérica (DC-GC-07-001, `kb/comercial/venda/`).

### PG-GA-02-03 · Vertical Composition Gate

Para qualquer vertical ou offering nova: que mecanismos compartilhados ela
reutiliza; o que é específico de domínio e reutilizável; o que é integration
binding; o que é legitimamente específico do cliente; e se algum componente
exige mesmo arquitetura nova, caso em que se volta ao New Architecture Layer
Gate. Execução em `tasks/engenharia/arquitetura/testar-vertical.md`.

---

## Referência rápida

| Peça da composição          | Pergunta do gate                      |
| --------------------------- | ------------------------------------- |
| Shared Orison mechanisms    | O que já existe e é reutilizado?      |
| Domain pattern / semantics  | O que é de domínio e reutilizável?    |
| Integration bindings        | O que é binding com sistema externo?  |
| Customer instantiation      | O que é legítimo só deste cliente?    |
| Componente sem lugar        | Exige arquitetura nova? → PG-GA-02-01 |

I/O/C/R da fonte, Vertical Composition: input mecanismos compartilhados +
specificity de domínio e cliente; output offering adaptada sem novo "core";
custo trabalho de composição e integração; retorno esperado reuso sem apagar
diferenciação legítima.

---

## Relacionados

- [Sistema convergente](sistema-convergente.md) — o New Architecture Layer Gate
- [Tipo e ciclo de vida](tipo-e-ciclo-de-vida.md) — o eixo de reuso
- `kb/conselho/doutrina/abertos-na-origem.md` — HP-GA-005, IA Vertical como
  forma de oferta, segue aberta
