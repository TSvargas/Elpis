# Receita CNPJ

Inteligência comercial B2B e quadro proprietário de contas-alvo. O cadastro
alimenta a descoberta e a qualificação antes de gastar crédito de outbound. O
quadro de sócios é consultado por CNPJ da shortlist, com a finalidade registrada
no workspace comercial autorizado.

## Operações

Na raiz da Elpis, em Linux com Python 3 e SQLite com FTS5/trigram:

```sh
python3 scripts/comercial/cnpj.py atualizar
python3 scripts/comercial/cnpj.py buscar --nome 'COMPANHIA' --cnae 6201-5/01 --municipio 'São Paulo' --uf SP --porte 03 --simples n --capital-min 100000 --somente-matriz --incluir-cnae-secundario
python3 scripts/comercial/cnpj.py consultar --cnpj CNPJ
python3 scripts/comercial/cnpj.py consultar --cnpj CNPJ --fresco
```

Use `--diretorio` antes do subcomando para escolher o armazenamento. O padrão é
`$XDG_DATA_HOME/orison/cnpj` ou `~/.local/share/orison/cnpj`. A busca usa CNAE
fiscal principal (ou também secundário com `--incluir-cnae-secundario`), código
de município da Receita ou nome, código de porte `00`, `01`, `03` ou `05`,
opção pelo Simples Nacional (`--simples s` ou `n`), capital social mínimo em BRL
(`--capital-min`), natureza jurídica (`--natureza-juridica`) e filtro de matriz
(`--somente-matriz`). A busca por trecho de nome ignora acentos e caixa. Trechos
de um ou dois caracteres podem custar mais. A resposta inclui a competência e
indica truncamento quando houver mais resultados que `--limite`. A ordem é por
CNPJ; `--depois CNPJ` continua a busca após o último recebido.

Por padrão, a carga inclui estabelecimentos ativos (`02`) e exclui MEI pela
opção `S` em `Simples.zip`. `--incluir-inativas` e `--incluir-mei` mudam o
recorte de forma independente. Natureza jurídica não substitui a opção MEI. A
partir da versão 3 do esquema (23-11-2026), a carga decodifica os CSVs com
`cp1252` e remove caracteres de controle C0/C1 (como o byte `0x8F` presente em
arquivos brutos da RFB), converte `capital_social` para número (`REAL`), guarda
a tabela `simples` (`opcao_simples`, `data_opcao_simples`,
`data_exclusao_simples`) além de `mei`, e grava `faixa_etaria` em `socio`.
`buscar` e `consultar` devolvem `capital_social` numérico, `opcao_pelo_simples`,
datas de opção/exclusão do Simples, `natureza_juridica_descricao`,
`matriz_filial` e `estabelecimentos_ativos` (total de estabelecimentos no recorte
com o mesmo `cnpj_basico`). `consultar` devolve ainda
`motivo_situacao_descricao`, `pais_descricao`, `cnaes_secundarios_detalhados` e
`faixa_etaria` por sócio. A atualização lê o índice WebDAV, exige as famílias e
domínios esperados, confere bytes e lê cada ZIP até o CRC. A base nova e os
índices são construídos em diretório temporário. A publicação ocorre após
conferência do índice, integridade e contagem dos estabelecimentos e do FTS. Uma
carga concorrente para com `operacao_em_andamento`. Corrija a causa antes de
repetir a carga. O banco anterior segue consultável até a publicação. A
competência 2026-11 somou 7,87 GB de ZIPs (medição de 20-11-2026). Reserve
espaço para o maior ZIP incompleto ou em leitura, a cópia SQLite nova, a
anterior e os arquivos temporários do SQLite. A tabela `metadados` guarda a
versão do esquema; versão nova recarrega a mesma competência na próxima
`atualizar`, sem novo download quando o cache existe.

## Telefones

Desde a versão 2 do esquema (21-11-2026), cada estabelecimento guarda até dois
telefones do cadastro em E.164. O DDD precisa constar da lista da Anatel. A
Receita grava celular com 8 dígitos: número iniciado por 6 a 9 ganha o nono
dígito, e fixo começa por 2 a 5. Número fora dessas regras fica de fora.
`buscar` e `consultar` devolvem `telefones_receita[]` com `numero`,
`empresas_no_numero` (CNPJs básicos distintos que declaram o mesmo número) e
`compartilhado`, verdadeiro a partir de 5 empresas. Número compartilhado costuma
ser de contador ou escritório, não da empresa; não serve de prova de casamento
nem vai ao CRM. O CNPJ básico agrupa matriz e filiais, que não contam como
empresas distintas. Grupo com várias empresas no mesmo número também passa de 5;
por isso a lista de ligação mostra o compartilhado, com a contagem, quando a
conta não tem outro número. Na competência 2026-11, 13.493.567 dos 14.722.110
estabelecimentos (92%) têm telefone válido e 175.187 números aparecem em 5 ou
mais empresas. Com os ZIPs em cache, a recarga de 21-11-2026 levou 31 minutos.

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
