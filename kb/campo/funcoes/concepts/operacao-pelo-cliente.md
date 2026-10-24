# Operação pelo cliente

> **Propósito**: o que significa o cliente operar o loop (Client Operational
> Ownership), os estados de Operating Maturity, o Customer Enablement Gate e a
> decisão do Founder de manter com a Orison o stewardship técnico da
> representação customer-specific.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-05.md`, F-GA-05-21, F-GA-05-22,
> F-GA-05-25, DC-GA-105, DC-GA-106, DC-GA-112, MC-05-007, MAP-GA-05-G e
> PG-GA-05-05 (Gate A, fechada em 30-09-2026)
>
> **Validado em**: 21-10-2026

---

## Visão geral

Self-sufficiency significa client operational ownership, não ausência da
Orison. O cliente opera a rotina e as decisões dentro da própria authority; a
Orison pode continuar fornecendo tooling, support, capabilities novas e o
stewardship técnico da representação específica do cliente. A boundary formal
de lifecycle ownership fica para a DR-06.

Linguagem: self-sufficiency é TRADUZIDO como Client Operational Ownership;
lifecycle ownership e operator são CANDIDATO; capability é NÃO TRADUZIDO;
"platform" é REJEITADO no Léxico como camada e aparece aqui só entre aspas,
como texto da fonte, e no nome do estado `ORISON-PLATFORM-SUPPORTED`, sem
indicar camada.

---

## O conceito

### Ownership operacional não é manutenção técnica

O target pode evoluir para o cliente operar a rotina enquanto a Orison fornece
"platform/tooling/support/novas capabilities", na formulação da fonte
(F-GA-05-21). Exit do field
team testa a arquitetura: dependência permanente de uma pessoa específica
para explicar, operar ou consertar o loop indica knowledge, automation ou
handoff incompleto, exceto onde o trabalho tácito ou de relacionamento é
legitimamente contínuo (F-GA-05-22).

Client operational ownership ≠ client technical maintenance ownership
(F-GA-05-25). Decisão Founder já tomada: o cliente retém semantic authority e
opera o Operational Workflow dentro da sua authority; a Orison preserva a capacidade
técnica de manter a representação específica do cliente (schema, Functions,
Actions e artifacts correlatos), porque transferir essa responsabilidade para
uma empresa média tenderia a recriar uma função especializada e reduzir o
valor agregado. A boundary formal de lifecycle ownership será fechada na
DR-06.

- **DC-GA-105 · Self-Sufficiency = Client Operational Ownership** (ADAPTAR ·
  ADICIONAR): target é o cliente operar rotina e decisões dentro da authority
  própria; "shared platform/support" da Orison, na formulação da fonte, pode
  permanecer.
- **DC-GA-106 · Operating Maturity v0** (ADAPTAR · ADICIONAR): estados
  possíveis `ORISON-LED → JOINT → CLIENT-OPERATED →
  ORISON-PLATFORM-SUPPORTED`; não são cronograma obrigatório nem promessa
  universal. `CLIENT-OPERATED` significa operação do Operational Workflow e das decisões
  pelo cliente, não transferência automática da manutenção técnica da
  representação.
- **DC-GA-112 · Founder Decision · Technical Maintenance Boundary** (ADAPTAR ·
  REFINAR): carregar para a DR-06 como premissa decidida: semantic authority
  permanece com o cliente; a Orison retém capacidade e responsabilidade
  técnica de manter a representação customer-specific (schema, Functions,
  Actions e artifacts técnicos associados), salvo exceção deliberada. A DR-06
  transforma a decisão em lifecycle ownership explícito, sem reabrir a
  premissa econômica.

Observação da conversão: a DR-06 formaliza a decisão do Founder na DC-GA-119 e
no Customer-Specific Stewardship Gate (PG-GA-06-03), sem citar a DC-GA-112
(`kb/engenharia/ciclo-de-vida/concepts/ownership-e-stewardship.md`).

### MC-05-007 · Customer Enablement

CONVERTER · ADICIONAR. O target é aumentar client operational ownership
conforme a capability amadurece. Não exigir independência total de shared
infrastructure e support.

### MAP-GA-05-G · Client Operational Ownership (reproduzido da fonte)

```text
ORISON-LED
Orison drives most technical/operational execution
        ↓
JOINT
shared operation + client capability growth
        ↓
CLIENT-OPERATED
client runs routine / decisions within own authority
Orison retains technical stewardship of customer-specific representation
        ↓
ORISON-PLATFORM-SUPPORTED
client operates the business loop
Orison maintains shared capabilities + customer-specific technical representation / support / evolution
```

Não é caminho obrigatório nem promessa universal; é maturity model possível.

### PG-GA-05-05 · Customer Enablement Gate

Para reduzir Orison-led operation:

1. Client owner/operator entende o Operational Workflow?
2. Authority permanece claramente no cliente?
3. Runbook/observability/escalation são suficientes?
4. Routine operations funcionam sem intervenção contínua de pessoa Orison
   específica?
5. Semantic revalidation e change path estão conhecidos?
6. Quais responsabilidades técnicas customer-specific continuam sob
   stewardship da Orison conforme a boundary Founder já decidida e a
   formalização da DR-06?

Self-sufficiency = ownership suficiente para operar; não zero support e não
transferência automática de schema, Functions e Actions. Execução em
`tasks/campo/funcoes/testar-operacao-cliente.md`.

---

## Referência rápida

I/O/C/R da fonte, Customer Enablement: input live/adopted loop + client roles;
output client operational ownership; custo training, runbook, support e
change; retorno esperado menos dependency por rotina e maior scalable
capacity.

Tensão, hipótese e lacuna (CT-GA-027, HP-GA-031, GP-GA-035) em
[abertos-na-origem](../abertos-na-origem.md).

---

## Relacionados

- `kb/campo/implantacao/concepts/adoption.md` — adoption, que vem antes
- `kb/engenharia/ontologia/concepts/estado-e-fonte.md` — a revalidação
  semântica da pergunta 5
- [Cliente, humano e sistema](cliente-humano-sistema.md) — authority no
  cliente
