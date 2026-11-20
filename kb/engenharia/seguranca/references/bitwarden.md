# Bitwarden como adaptador de injeção

> **Propósito**: delimitar as responsabilidades de bw, bws e secret-run.
>
> **Fonte**: decisão do Nobel em 20-11-2026, ajuda local da release bws-v2.1.0 e
> documentação oficial do Bitwarden Secrets Manager CLI.

O Password Manager fornece os itens sem mapeamento e os tokens de partida das
contas de máquina. O Secrets Manager segrega os projetos por área. Para nomes
mapeados, `secret-run` obtém os segredos visíveis ao principal e repassa ao
consumidor apenas a chave pedida, com cache de sessão desativado. O arquivo de
mapeamento contém referências por nome. O procedimento de credenciamento e a
configuração de região ficam em `~/dotfiles/docs/services.md`.

Ajuda, versão e `bws project get|list` são leitura no guarda de agentes.
`bws secret` pode expor valores e alterar estado. `bws run` injeta o conjunto
selecionado. `bws config` altera a configuração local. Essas operações e as
mutações de projeto são reservadas.

[Documentação do Bitwarden Secrets Manager CLI](https://bitwarden.com/help/secrets-manager-cli/)
