# Receita CNPJ

Inteligência comercial B2B e quadro proprietário de contas-alvo. O cadastro
alimenta a descoberta e a qualificação antes de gastar crédito de outbound. O
quadro de sócios é consultado por CNPJ da shortlist, com a finalidade registrada
no workspace comercial autorizado.

## Operações

Na raiz da Elpis, em Linux com Python 3 e SQLite com FTS5/trigram:

```sh
python3 scripts/comercial/cnpj.py atualizar
python3 scripts/comercial/cnpj.py buscar --nome 'COMPANHIA' --cnae 6201-5/01 --municipio 'São Paulo' --uf SP --porte 03
python3 scripts/comercial/cnpj.py consultar --cnpj CNPJ
python3 scripts/comercial/cnpj.py consultar --cnpj CNPJ --fresco
```

Use `--diretorio` antes do subcomando para escolher o armazenamento. O padrão é
`$XDG_DATA_HOME/orison/cnpj` ou `~/.local/share/orison/cnpj`. A busca usa CNAE
fiscal principal, código de município da Receita ou nome e código de porte `00`,
`01`, `03` ou `05`. A busca por trecho de nome ignora acentos e caixa. Trechos
de um ou dois caracteres podem custar mais. A resposta inclui a competência e
indica truncamento quando houver mais resultados que `--limite`.

Por padrão, a carga inclui estabelecimentos ativos (`02`) e exclui MEI pela
opção `S` em `Simples.zip`. `--incluir-inativas` e `--incluir-mei` mudam o
recorte de forma independente. Natureza jurídica não substitui a opção MEI. A
atualização lê o índice WebDAV, exige as famílias e domínios esperados, confere
bytes e lê cada ZIP até o CRC. A base nova e os índices são construídos em
diretório temporário. A publicação ocorre após conferência do índice,
integridade e contagem dos estabelecimentos e do FTS. Uma carga concorrente para
com `operacao_em_andamento`. Corrija a causa antes de repetir a carga. O banco
anterior segue consultável até a publicação. O dossiê de 20-11-2026 mediu 7,87
GB de ZIPs na competência 2026-11. Reserve espaço para o maior ZIP incompleto ou
em leitura, a cópia SQLite nova, a anterior e os arquivos temporários do SQLite.

## Quadro proprietário

`consultar` usa matriz ou filial e resolve o quadro pelo CNPJ básico no banco
local. Aceita CNPJ numérico e alfanumérico com DV validado. `--fresco` escolhe a
BrasilAPI para um único CNPJ, sem chave, com intervalo de pelo menos um segundo
entre chamadas no mesmo diretório. A API usa a Minha Receita e tem cadência
própria. O retorno local e o fresco identificam a fonte. O fresco nunca é
acionado automaticamente.

A carga preserva CPF do sócio pessoa física somente no formato já mascarado pela
fonte. A projeção descarta documentos fora do padrão, representantes legais e
campos fora do recorte. O cadastro pesquisável exclui sócios. Nenhuma operação
exporta pessoas em lote. Não replique o quadro em CRM, KB ou provedor de
enriquecimento. Em uso de conta-alvo, registre CNPJ, fonte, data e finalidade no
workspace autorizado. A relação cadastral indica o quadro da publicação ou do
provedor, sem inferir beneficiário final ou percentuais.

Fontes de 20-11-2026 e decisão do Nobel sobre o recorte e o quadro proprietário.
[Dados públicos do CNPJ](https://www.gov.br/receitafederal/pt-br/assuntos/orientacao-tributaria/cadastros/consultas/dados-publicos-cnpj),
[repositório mensal](https://arquivos.receitafederal.gov.br/index.php/s/YggdBLfdninEJX9),
[layout da Receita](https://www.gov.br/receitafederal/dados/cnpj-metadados.pdf),
[BrasilAPI OpenAPI](https://github.com/BrasilAPI/BrasilAPI/blob/main/pages/docs/doc/cnpj.json).
