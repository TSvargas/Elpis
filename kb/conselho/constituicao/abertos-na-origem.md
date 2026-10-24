# Constituição — abertos na origem

> **Propósito**: o que a DR-00.1 deixou sem decisão — hipóteses, contradição,
> lacunas, um finding que pede decisão posterior e uma decisão adiada — com o
> estado que a fonte declarou. Nada aqui é regra.
>
> **Fonte**: `~/Palantir/conversao/dr-00.1.md` (Gate A, fechada em 19-09-2026;
> versão pós-Closure de 01-10-2026)
>
> **Validado em**: 19-10-2026

O estado de cada item é o declarado na origem em 01-10-2026. Ele só muda quando
uma DR posterior adjudica o item citando o ID; tratar o tema sem citar o ID não
encerra nada e vira observação sobre a origem. Os handoffs da DR e a recepção
nas DRs de destino ficam no mapa de conversão
(`artefatos/conversao/dr-00.1.md`).

Linguagem: outcome e product são CANDIDATO no Léxico, e capability é NÃO
TRADUZIDO; aparecem aqui como texto da fonte.

## Hipóteses

Status epistemológico: não comprovadas. Use só como hipótese marcada.

### HP-GA-001 · IA Vertical como instanciação, não identidade

A definição atual de IA Vertical pode sobreviver como forma de oferta ou
composição, enquanto a teoria da Orison se torna mais ampla.

- **Estado na origem:** aberta; adjudicar em DR-01/02.

### HP-GA-002 · Mudança de workflow pode ser necessária

A regra "sem alterar a ordem de funcionamento prévia" pode ser restritiva demais
para transformação operacional. O workflow em questão é o processo do cliente
(Operational Workflow, no Léxico).

- **Estado na origem:** aberta; adjudicar em DR-04.
- **Observação da conversão:** a DR-04 trata o tema em DC-GA-079 (Minimum
  Necessary Operational Change) e CT-GA-020, sem citar o ID; segue aberta.

### HP-GA-003 · Connections → Intelligence → Visualization pode não ser a arquitetura final

Preservar como baseline histórico e testar.

- **Estado na origem:** aberta; testar em DR-02/03.

### HP-GA-004 · Outcome attribution

"Sem resultado documentado, não há entrega" permanece forte, mas o padrão de
atribuição causal e o momento em que o outcome encerra ou expande um deployment
ficam por definir.

- **Estado na origem:** aberta; definir em DR-04/12.
- **Observação da conversão:** a DR-04 trata o tema em DC-GA-083, DC-GA-084 e
  HP-GA-026, sem citar o ID; segue aberta.

## Contradição

### CT-GA-001 · Workflow invariável?

Em 09-2026, o `Modelo de Negócios` afirmava que a solução melhora o processo
"sem alterar a ordem de funcionamento prévia". Isso pode conflitar com
transformação operacional real quando o processo do cliente precisa mudar. A
DR-00.1 não adjudica.

- **Estado na origem:** aberta; handoff DR-04.
- **Observação da conversão:** a DR-04 trata o tema em DC-GA-079 e CT-GA-020,
  sem citar o ID; segue aberta.

## Lacunas

Requisitos para as conversões seguintes, não decisões. Descrevem a Ground Truth
de Tático na data da DR (09-2026).

### GP-GA-001 · Learning loop ausente

Tático não tinha formulação explícita para transformar outcome e field learning
em "capability reutilizável" (texto da fonte).

- **Estado na origem:** aberta, como requisito das conversões posteriores.

### GP-GA-002 · Granularidade ausente

Tático não tinha unidades explícitas causal × comercial × jurídica.

- **Estado na origem:** aberta, como requisito das conversões posteriores.

## Finding que pede decisão posterior

### F-GA-00.1-02 · Unidade atual é estreita

Em 09-2026, o `Modelo de Negócios` organizava a oferta como IA Vertical /
Infraestrutura de IA acoplada a um processo-alvo: útil como possível forma de
oferta, mais estreita que a teoria causal do programa. A fonte manda decidir
depois.

- **Estado na origem:** decisão posterior; ligado a HP-GA-001.

## Decisão adiada

### DC-GA-007 · Categoria econômica/organizacional da Orison

**Eixo A: ADIAR · Eixo B: N/A.** Não forçar agora a Orison às categorias
produto, serviço ou engenharia operacional.

- **Gatilho de reabertura:** quando (a) Product → Integration → Project tiver
  sido convertido na DR-06 do Gate **e** (b) houver modelo econômico
  suficientemente definido para avaliar estrutura de oferta e precificação.
  Revisão final em DR-12. As duas condições são exigidas juntas.
- **Estado na origem:** adiada; nada implementado.
- **Observação da conversão:** a DR-06 converte o macro (DC-GA-128 a 132),
  o que cumpre a condição (a), sem citar este ID; a (b) segue com a DR-12, e a
  decisão continua adiada.
