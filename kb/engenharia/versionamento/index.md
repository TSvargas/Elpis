# Versionamento de código

> **Fonte**: decisões do Nobel em 21-11-2026 e GitHub CLI 2.105.0.
>
> **Validação**: 21-11-2026, guarda testado e leitura da conta pelo binding
> `github-conta`.

## Navegação

- [Referência rápida](quick-reference.md): gates, limites e operações.
- [Revisão e CI](concepts/revisao-e-ci.md): fluxo e fronteiras.
- [GitHub](references/github.md): adaptador, fontes e lacunas.

## Uso por agente

`operador-deploy` consulta este domínio; `arquiteto-ativos` o mantém. GitHub é
adaptador, não domínio. A versão dos ativos da Elpis pertence à criação; deploy
técnico fica em `engenharia/deployment` e implantação operacional em
`campo/implantacao`.
