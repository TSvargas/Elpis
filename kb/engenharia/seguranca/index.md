# Segurança

> **Propósito**: orientar injeção de segredos, guarda e validação da credencial
> no processo consumidor, além da verificação de aplicações entregues.
>
> **Fonte**: decisão do Nobel de 20-11-2026 e documentação do adaptador
> Bitwarden na revisão bws-v2.1.0; ficha TestSprite 0.16.0 aprovada pelo Nobel
> em 01-12-2026.

## Navegação

- [Referência rápida](quick-reference.md)
- [Adaptador Bitwarden](references/bitwarden.md)
- [Adaptador TestSprite](references/testsprite.md)
- [Verificar aplicação própria](patterns/verificar-aplicacao-orison.md)

A capacidade confere a cadeia entre a credencial delegada e o consumidor
autorizado. O contrato de integrações guarda identidade, alcance e estado do
binding. O repositório dotfiles mantém a configuração e a operação da estação.

Por decisão do Nobel de 01-12-2026, TestSprite é a rota primária de testes de
aplicações. Playwright ou equivalente local é rota secundária planejada em
rodada própria. A V1 só lê metadados de workspace e projeto sintético atestados;
não executa testes nem demonstra resultado de aplicação. Aplicação de cliente
exige DPA antes, além de contrato e delegação próprios. O binding nasce
PENDENTE.
