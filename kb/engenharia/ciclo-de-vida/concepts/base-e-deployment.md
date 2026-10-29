# Base experimental e deployment

> **Propósito**: separar mecânica candidata ao reuso, configuração específica e
> ligação externa durante a construção do piloto.
>
> **Confiança**: 0.70; aplicação de princípios existentes, ainda sem validação
> em um segundo contexto operacional.
>
> **Fonte**: decisão de Nobel na sessão de 27-10-2026; DR-06 em
> `~/Palantir/conversao/dr-06.md`; contratos F01–F08 e H01–H10 em
> `~/Palantir/pesquisas/base-teorica-piloto-2026-10-26.md` (26-10-2026).
>
> **Validado em**: 27-10-2026, leitura e consistência documental.

## Visão geral

A base experimental implementa uma cadeia causal testável. Seu código pode ser
organizado para reuso sem que já possua lifecycle shared aprovado. Um deployment
instancia contratos com significado, autoridade e condições operacionais
específicas. Essas diferenças legítimas não devem virar forks silenciosos nem
defaults universais.

## O conceito

Mecânicas candidatas incluem identidade de operação, validação de schema,
isolamento de consulta, versionamento, estado de execução, idempotência,
reconciliação, proveniência e componentes de interface. Cada contrato precisa de
teste próprio, versão e limite conhecido. Um fixture não prova um conector real;
um teste de SDK não valida a implementação independente.

Variam por deployment: fontes e seus owners; Object Types e meanings;
propriedades e relações; Functions e regras; Actions permitidas; política de
aprovação; Execution Principals e rights; thresholds; instruções e avaliação de
agentes; rotinas humanas; critérios de outcome e retenção. O schema torna a
variação explícita, mas não legitima o significado escolhido.

External Bindings variam separadamente: endpoint, autenticação por referência,
versão de API, tradução de payload, contrato de idempotência e consulta do
resultado. O binding não recebe authority por conseguir conectar. A engine
revalida o principal; o modelo pode propor, mas não ampliar seus rights.

A cadeia preserva Source Systems, Representation, Functions/Agents,
Proposal/Actions, Authority, Mutation/Writeback, Reconciliation e History.
Authority também governa leitura e recuperação de contexto; não existe apenas na
etapa final de mutação. Confirmação de escrita, frescor da interface e
confirmação externa são estados diferentes.

## Código próprio e conhecimento governado

Nobel direcionou a ontologia operacional do piloto para código próprio em
27-10-2026. O Obsidian deixa de ser a hipótese de implementação desse runtime.
Isso não move automaticamente a autoridade institucional do OrisonOS para a
Elpis, nem altera os originais aprovados do Gate A. O registry canônico e sua
eventual migração exigem uma decisão e um delta próprios.

CLI ou API podem ligar a Elpis ao piloto. Só existe integração operacional após
contrato, principal, scope, barreira, ceiling e validação registrados. Uma lista
de comandos planejados não prova conexão instalada; acesso direto ao banco não
substitui o boundary de Actions.

## Referência rápida

| Elemento     | Estado inicial  | Critério para avançar         |
| ------------ | --------------- | ----------------------------- |
| Mecânica     | Candidata local | Teste e gate de lifecycle     |
| Configuração | Específica      | Meaning e authority válidos   |
| Binding      | Planejado       | Contrato e conexão conferidos |
| Aprendizado  | Registro local  | Evidência e revisão           |

## Errado vs correto

**Errado:** o cenário sintético passou; a base está pronta para todos os
clientes.

**Correto:** o contrato passou no cenário e na versão registrados. O segundo
contexto, a integração real e o lifecycle permanecem com seus próprios gates.

## Relacionados

- [Três eixos](tres-eixos.md).
- [Especificidade](especificidade.md).
- [Produtização](produtizacao.md).
- [Binding externo](binding-externo.md).
