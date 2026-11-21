# GitHub CLI

> **Fonte**: ficha, classificação e inventário da rodada GitHub, 21-11-2026;
> ajuda capturada da CLI 2.105.0 e fontes públicas abaixo. Validação documental.

A sessão de `gh` 2.105.0 fica no chaveiro do sistema, aberta pelo Nobel na conta
orisoncorp, sem token no cofre. O binding `github-conta` ficou DENTRO em
21-11-2026, com o guarda testado; confira o ceiling antes de operar. Nunca ler
credencial nem arquivo de sessão.

## Operações e efeitos

A classificação compreende 176 identidades: 66 de leitura, 52 de escrita e 58
reservadas. Leitura inclui consultas de repositório, revisão, issues, projetos,
Actions e releases, buscas e listas de nomes de segredos, variáveis e chaves.
Escritas incluem revisão e comentários, gestão de issues e labels, projetos,
gists secretos, clone, checkout e cancelamento de run. As regras de alvo da
[referência rápida](../quick-reference.md) prevalecem; cópia de projeto exige
`--target-owner @me`. Mudança de visibilidade de projeto ou vínculo a outro
repositório é reservada.

Operações desconhecidas são reservadas. `--web` e `-w` reservam; `browse` exige
`--no-browser`. `pr create` sem `--head`, gist público e `--delete-last` são
reservados. Merge, revert, publicação de release, exclusões, transferência,
administração de repositório, segredos e identidade, controle de workflows e API
genérica exigem concessão. Push segue com o Nobel.

## Escritas classificadas

`alias delete`, `alias import`, `alias set`, `config clear-cache`,
`discussion comment`, `discussion create`, `discussion edit`, `gist clone`,
`gist create`, `gist edit`, `gist rename`, `issue artifact create`,
`issue artifact edit`, `issue close`, `issue comment`, `issue create`,
`issue develop`, `issue edit`, `issue lock`, `issue pin`, `issue reopen`,
`issue unlock`, `issue unpin`, `label clone`, `label create`, `label edit`,
`pr checkout`, `pr close`, `pr comment`, `pr create`, `pr edit`, `pr lock`,
`pr ready`, `pr reopen`, `pr review`, `pr unlock`, `pr update-branch`,
`project close`, `project copy`, `project create`, `project edit`,
`project field-create`, `project item-add`, `project item-archive`,
`project item-create`, `project item-edit`, `project link`,
`project mark-template`, `project unlink`, `repo clone`, `repo set-default`,
`run cancel`

Estas identidades obedecem aos limites de alvo e às opções reservadas acima.

## Plano e limites

Free é inferido, não comprovado. A matriz anunciada e lacunas estão em
`artefatos/contracts/PLANOS_SERVICOS.yaml#github`. Rever com segundo
colaborador, cliente em repositório da Orison, Actions acima de 1.500 minutos
mensais ou 403/429 recorrentes. Plano efetivo, consumo e limite de gasto estão
pendentes; Pro pessoal e sua proteção de branch privada também não foram
reconfirmados.

A API informa 5.000 requisições por hora por usuário e limites secundários de
cerca de 80 criações por minuto e 500 por hora. Em 403 ou 429, respeitar
`retry-after` ou `x-ratelimit-reset`; não insistir. A task de validação para
em 403.

## Fontes

- [Planos GitHub](https://github.com/pricing).
- [Limites da API](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api).
- [Telemetria da CLI](https://cli.github.com/telemetry).
- Ajuda do `gh` 2.105.0 capturada em 21-11-2026 (210 invocações, agregado
  `4475c9f73b55547a`), com proveniência no registro de ativos. Confirme a
  sintaxe na CLI instalada antes de usar.
