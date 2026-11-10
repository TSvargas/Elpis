# Ciclo de vida — abertos na origem

> **Propósito**: o que a DR-06 deixou sem decisão — hipóteses, contradições,
> lacunas e o que o Simplicity Gate da DR adiou ou descartou — com o estado que
> a fonte declarou, e as pendências de unidades anteriores que ela recebeu.
> Nada aqui é regra.
>
> **Fonte**: `~/Palantir/conversao/dr-06.md` (Gate A, fechada em 01-10-2026)
>
> **Validado em**: 24-10-2026

O estado de cada item é o declarado na origem. Ele só muda quando uma DR
posterior adjudica o item citando o ID; tratar o tema sem citar o ID não encerra
nada e vira observação. Os handoffs da DR e a recepção nas DRs de destino ficam
no mapa de conversão (`artefatos/conversao/dr-06.md`). "Observação da
conversão" marca leitura da Elpis, não da fonte.

Linguagem: product, reuse, packaged reuse, lifecycle ownership, offering e
configuration são CANDIDATO; capability é NÃO TRADUZIDO; "platform" é
REJEITADO e só aparece citado; core é TRADUZIDO como Shared Mechanism · Shared
Capability · Domain Pattern; workflow vai qualificado.

## Hipóteses (itens em quarentena)

Status epistemológico: não comprovadas. Use só como hipótese marcada.

### HP-GA-034 · Product → Integration → Project como navegação simples de Projetos

Vale enquanto a canonização não voltar a tratá-lo como arquitetura total.

### HP-GA-035 · Operation/Evolution não precisa virar quarto stage administrativo

Pode ser lifecycle persistente ou serviço recorrente sobre os artifacts depois
do Project.

### HP-GA-036 · Domain Pattern será uma classe importante de leverage

Os primeiros deployments precisam demonstrar frequência suficiente antes de
uma biblioteca pesada.

### HP-GA-037 · O stewardship customer-specific pode sustentar parte relevante da recorrência

A DR-12 testa economics, support surface e margem.

### HP-GA-038 · Shared Capability e Offering devem ser termos distintos na canonização

Uma offering pode compor assets de vários scopes sem implicar lifecycle único.

### HP-GA-039 · A Forja pode sobreviver como Productization/Offering workflow

Depois de remover segment-first e o Road Paving automático. Pede redesign
posterior; não implementar no Gate. "workflow" é texto da fonte, sem
qualificação.

### HP-GA-040 · Interfaces provavelmente serão mecanismo-chave de Domain Pattern

Validar só quando dois tipos concretos de clientes do mesmo domínio precisarem
compartilhar a shape de uma Function ou de um workflow (sem qualificação na
fonte). Se a interface exigir
apagar diferenças semânticas relevantes, rejeitar a abstração.

## Contradições e tensões

### CT-GA-031 · Product stage × Productization function

A mesma palavra descreve stage comercial do macro e transição de ownership;
precisa desambiguação.

### CT-GA-032 · Vertical/molde × composition

A Forja atual pressupõe molde mais totalizante; o Gate limita as assumptions
shared e domain e preserva a instanciação do cliente.

### CT-GA-033 · Road Paving automático × Promotion Gate

Repetição não transfere lifecycle.

### CT-GA-034 · Project termina × artifacts customer-specific continuam

Encerrar o marco de entrega não encerra o stewardship técnico.

### CT-GA-035 · Client-operated × representação Orison-maintained

Não é contradição: operation e authority são direitos diferentes de technical
stewardship.

### CT-GA-036 · Configuração "leve" × lógica institucional pesada

A superfície de autoria não define a importância semântica.

### CT-GA-037 · Reuse × shared ownership

Um artifact pode ser muito reutilizado sem a Orison assumir compatibility e
support universais.

## Lacunas

Lacunas da Ground Truth que a DR-06 nomeou. O mecanismo que a DR define não as
encerra: o canon segue pendente na Ontology em código.

### GP-GA-038 · Artifact Classification Contract ausente

A Ground Truth não registra role, scope e lifecycle de forma uniforme.

- **Na Elpis:** cartão
  `artefatos/templates/ciclo-de-vida/artifact-classification.md` e
  `tasks/engenharia/ciclo-de-vida/classificar-artifact.md`.

### GP-GA-039 · Lifecycle Ownership Contract ausente

Não há template geral de maintainer, versioning, compatibility, support,
migration e deprecation.

- **Na Elpis:** cartão
  `artefatos/templates/ciclo-de-vida/lifecycle-ownership.md` e
  a fase 3 de `tasks/engenharia/ciclo-de-vida/testar-promocao.md`.

### GP-GA-040 · Customer-specific Technical Stewardship Contract ausente

A decisão do Founder existe; falta formalizar escopo, exceptions e SLA ou
recorrência.

- **Na Elpis:** o PG-GA-06-03 na `classificar-artifact`; escopo, SLA e preço
  seguem com a DR-12.

### GP-GA-041 · Domain Pattern boundary ausente

A Forja tem camadas, mas não um gate causal que distinga invariant de domínio
de assumption do cliente.

- **Na Elpis:** o PG-GA-06-05 na fase 2 da `testar-promocao`.

### GP-GA-042 · Productization liability ledger ausente

A promoção hoje não contabiliza a obrigação futura explicitamente.

- **Na Elpis:** o cartão `lifecycle-ownership`, com o custo estimado e as N
  obrigações atuais.

### GP-GA-043 · Project→Operation handoff ausente

O macro atual termina em sistema rodando; não define stewardship nem evolution
depois do deployment.

- **Na Elpis:** `tasks/campo/implantacao/testar-encerramento.md`.

### GP-GA-044 · Product vocabulary overloaded

A canonização precisa separar Offering, Shared Capability e Productization
Function.

### GP-GA-045 · Interface mechanism ainda não implementado

O princípio está definido, mas não há protocolo nem tooling Orison para
declarar uma shape comum e testar implementações concretas sem contaminar
semantics.

## Adiados e descartados pelo Simplicity Gate da DR

Com ID:

- **DC-GA-135 · whole-customer fork**: DESCARTAR, premissa de reabertura em
  `concepts/especificidade.md`.
- **DC-GA-136 · Ontology mantida pelo cliente por default**: DESCARTAR,
  premissa de reabertura em `concepts/ownership-e-stewardship.md`.
- **DC-GA-137 · Product Council/RFC universal agora**: ADIAR. Gatilho: volume
  ou contestação de decisões de promoção superar a decisão simples registrada.
- **DC-GA-138 · "Platform" completa de packaging/versioning agora**: ADIAR.
  Gatilho: reuse, install ou update de artifacts começar a gerar custo manual
  de distribuição ou compatibility drift material.
- **DC-GA-140 · Interface Tooling**: ADIAR, gatilho em `concepts/escopos.md`.

Sem ID. DESCARTAR: uma hierarquia única "Platform→Product→Module→Capability";
`customer-specific = debt`; `reuse = productization`; Road Paving automático;
Vertical como "mini-platform" ou fork; whole-customer fork por default;
transferir a manutenção técnica da Ontology e da representação ao cliente
médio por default; configuration como classe de ownership; o stage Project como
prova de lifecycle owner.

ADIAR: Product Council/RFC formal; "platform" própria de packaging e
versioning; framework genérico de compatibility; catálogo definitivo de
domínios; SLA e preço final do stewardship customer-specific (DR-12);
organização formal de Productization (DR-10); naming final de Product,
Offering e Shared Capability na canonização. Observação da conversão: a DR-10
não criou organização de Productization; manteve a promoção explícita com
lifecycle owner (DC-GC-10-013 · CONVERTER · MANTER) e não nomeou owners
organizacionais, que seguem pendentes.

## Recebidas de unidades anteriores

A DR-06 cita só o PG-GA-05-04. Os itens abaixo apontavam para ela; a DR trata
os temas sem citar os IDs, e nenhum muda de estado: pendência segue aberta,
decisão segue como a origem a declarou.

- DC-GA-007 (DR-00.1, `kb/conselho/constituicao/`), categoria econômica: a
  condição (a) do gatilho (conversão do macro) é cumprida por DC-GA-128; a
  (b), modelo econômico, segue com a DR-12. Segue ADIAR.
- CT-GA-005 (DR-01, `kb/conselho/doutrina/`), Road Paving automático ×
  Productization seletiva → DC-GA-127 e CT-GA-033.
- HP-GA-005 (DR-01, `kb/conselho/doutrina/`), IA Vertical como forma de oferta
  → DC-GA-126 e MAP-GA-06-C.
- DR-02 (`kb/engenharia/arquitetura/`): MAP-GA-02-C → MAP-GA-06-C; MAP-GA-02-D
  e DC-GA-034 → MAP-GA-06-A e DC-GA-113; GP-GA-009 → GP-GA-038; HP-GA-014 →
  DC-GA-116, DC-GA-117 e HP-GA-036; HP-GA-015 → DC-GA-124; CT-GA-008 →
  DC-GA-126; CT-GA-011 → DC-GA-127.
- GP-GA-021 (DR-03, `kb/engenharia/ontologia/`), packaging e ownership da
  semântica do cliente → DC-GA-116 a 119 e MC-06-004.
- DC-GA-090, HP-GA-022, HP-GA-023 e HP-GA-027 (DR-04,
  `kb/campo/implantacao/`), o macro → DC-GA-128 a 132 e HP-GA-034/035.
- DR-05 (`kb/campo/funcoes/`): GP-GA-037 → DC-GA-124 e MC-06-008; HP-GA-033
  → DC-GA-127 e HP-GA-039. A DC-GA-112 é decisão, não pendência: input
  vinculante que a DC-GA-119 formaliza.
