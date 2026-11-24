# Adaptador Notion CRM

> **Propósito**: ligar as operações de CRM à API pública do Notion.
>
> **Fonte**: estrutura do CRM aprovada pelo Nobel em 20-11-2026, documentação
> oficial do Notion e manual de DV da Receita Federal.
>
> **Confiança**: documental e offline. Grants e esquema real pendentes de
> validação autenticada.

`scripts/comercial/crm.py` usa a API pública em `api.notion.com/v1` com
`Notion-Version: 2026-03-11`. O bot Elpis CRM usa `NOTION_CRM_API_TOKEN` via
`secret-run`, com referência no projeto `comercial-campo`. O plano declarado é
Free, com um membro. Consulte `artefatos/contracts/PLANOS_SERVICOS.yaml`.

## Recursos do CRM próprio

Página CRM: `41e78d0d-0859-8111-af69-e62d741dae69`.

| Fonte         | Data source                            | Database pai                           |
| ------------- | -------------------------------------- | -------------------------------------- |
| Contas        | `41e78d0d-0859-8151-9878-000bcff39303` | `41e78d0d-0859-8103-80d2-e8be70eba717` |
| Contatos      | `41e78d0d-0859-8130-a1e9-000b57ee67c2` | `41e78d0d-0859-8120-a8c0-dff07097712c` |
| Oportunidades | `41e78d0d-0859-8135-8df5-000bb062dac8` | `41e78d0d-0859-8115-98c3-caf006cab880` |

## Esquema de operação

| Fonte         | Campos                                                                                                                                                               |
| ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Contas        | Nome, CNPJ, razão social, CNAE principal, município/UF, porte, site, telefone comercial, Google `place_id`, origem, relação, próximo passo e data.                   |
| Contatos      | Nome, email, telefone, cargo, papel, LinkedIn, conta, origem e base legal da LGPD.                                                                                   |
| Oportunidades | Nome, conta, problema, origem, estágio, datas de contato, proposta e caixa, valores inicial e mensal, próxima ação e data, registro no Git e motivo de encerramento. |

O script contém os rótulos, tipos e aliases aceitos em `SCHEMA`. Os campos de
relação de entrada resolvem a conta por CNPJ. As relações Contatos e
Oportunidades existentes nas bases são mantidas pelo esquema do Notion. A
escrita em propriedades de seleção usa somente opções cadastradas. O estágio
inicial é Contato. Use Descoberta, Proposta, Caixa recebido ou Encerrada para
registrar o progresso observado. Uma alteração de estágio não executa o gate de
venda.

## Invocação e recibo

Prefixo na raiz da Elpis:

```sh
secret-run NOTION_CRM_API_TOKEN -- python3 scripts/comercial/crm.py
```

| Subcomando               | Parâmetros mínimos                                         |
| ------------------------ | ---------------------------------------------------------- |
| `validar`                | Consulta bot, busca paginada e uma linha por fonte.        |
| `conta`, `contato`       | `--cnpj CNPJ` ou `--email EMAIL`.                          |
| `pipeline`               | `--estagio ESTAGIO`.                                       |
| `proximas-acoes`         | Opcional `--ate AAAA-MM-DD`, com prazo inclusivo.          |
| `registrar-conta`        | `--nome NOME --cnpj CNPJ`.                                 |
| `anotar-conta`           | `--cnpj CNPJ --titulo TITULO --arquivo ARQUIVO.md`.        |
| `registrar-contato`      | `--nome NOME --email EMAIL --cnpj CNPJ --base-legal BASE`. |
| `registrar-oportunidade` | `--nome NOME --problema PROBLEMA --cnpj CNPJ`.             |
| `atualizar-oportunidade` | `--id ID` e um ou mais campos permitidos.                  |

Use `--help` no subcomando para o contrato completo. Valores monetários são em
reais, com até duas casas decimais. Próximas ações incluem texto operacional e
data. Demais consultas emitem apenas IDs, chave consultada e estado ou estágio.
Ao preencher campos de texto, use dados pertinentes ao CRM.

`anotar-conta` recusa CPF, inclusive mascarado, antes da rede; a revisão do
arquivo retira documento e faixa etária. Nome e qualificação de sócio entram só
nas notas de quadro proprietário e de pesquisa pré-reunião, por decisão do Nobel
de 24-11-2026. O arquivo UTF-8 aceita títulos de nível 1 a 3, itens `- ` e
parágrafos em texto simples. Cada anexo admite até 100 blocos, incluindo o
título da nota, com até 2.000 caracteres por bloco e 500 KB no total. A operação
lista [blocos filhos][list-blocks] e usa [anexo de blocos][append-blocks] na
página de uma conta existente. A chave de reconciliação na página é o título.

## Limites e reconciliação

A versão, o host e as rotas são fixos. Antes de escrever, o adaptador confere a
fonte, o database pai, a página CRM, tipos e relações de entrada. IDs fornecidos
à atualização só viram alvo após prova de pertença à fonte. Alterações de
esquema, lixeira, movimentação, compartilhamento, comentários, upload e
administração de usuários não têm rota. `users/me` é a leitura do próprio bot.

O adaptador normaliza CNPJ e email e consulta a chave antes de gravar. Para
oportunidade nova, usa a combinação do ID da conta e texto do problema. Duas
linhas para a mesma chave interrompem a escrita. Cadastros verificam a
pós-condição por leitura de volta. Após erro ambíguo, o mecanismo relê pela
chave. Se não comprovar o estado, retorna INDETERMINADO e aguarda análise das
evidências antes de nova invocação. O Notion pode ter concorrência fora do
adaptador. O lock local serializa só os processos do mesmo usuário e host.

Há intervalo mínimo de 340 ms por requisição e três tentativas para 429/529. O
adaptador espera o `Retry-After` antes de reconciliação ou repetição, até 30
segundos. Se o servidor pedir mais, encerra a operação sem insistir. Resultados
de busca são evidência observada. O Chief confere compartilhamento, capabilities
e titularidade no painel durante a ativação.

Fontes oficiais: [versões da API][version], [objeto data source][object],
[consulta][query], [busca][search], [limites][limits], [DV do CNPJ][cnpj].

[version]: https://developers.notion.com/reference/changes-by-version
[object]: https://developers.notion.com/reference/data-source
[query]: https://developers.notion.com/reference/query-a-data-source
[search]: https://developers.notion.com/reference/post-search
[limits]: https://developers.notion.com/reference/request-limits
[list-blocks]: https://developers.notion.com/reference/get-block-children
[append-blocks]: https://developers.notion.com/reference/patch-block-children
[cnpj]:
  https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/documentos-tecnicos/cnpj
