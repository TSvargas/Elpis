# Infraestrutura de entrega

> **Propósito**: orientar o ambiente de entrega da Orison na conta própria.
>
> **Fonte**: decisões do Nobel em 21-11-2026 e Hostinger CLI 5.3.0.
>
> **Validado em**: 21-11-2026, guarda testado e leitura da conta pelo binding
> `hostinger-conta`.

## Navegação

- [Referência rápida](quick-reference.md): gates, limites e sequência.
- [Ambiente de entrega](concepts/ambiente-de-entrega.md): fronteira e estágios.
- [Hostinger](references/hostinger.md): adaptação, fontes e lacunas.
- [Cloudflare](references/cloudflare.md): DNS, Tunnel, Access e R2.

## Uso por agente

`operador-deploy` consulta a referência rápida e a referência Hostinger nas
tasks de infraestrutura; `arquiteto-ativos` mantém o domínio. O deploy de
software fica em `engenharia/deployment`; adoption e outcome do cliente ficam em
`campo/implantacao`. A Hostinger é adaptador, não domínio.
