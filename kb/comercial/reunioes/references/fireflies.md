# Adaptador Fireflies

> **Fonte**: documentação [GraphQL do Fireflies][lista] e decisões do Nobel de
> 19-11-2026 e 20-11-2026.

## Conta e cadastro

O Chief configura o endereço completo do titular em
`${XDG_CONFIG_HOME:-$HOME/.config}/orison/reunioes/conta.toml`. O adaptador usa
esse endereço como filtro de organizador. Confere também o organizador e a conta
em nome da qual o Fireflies gravou cada resultado. O painel da conta comprova a
titularidade e o alcance efetivo da chave.

```toml
titular = "titular@example.com"
```

O cadastro local fica fora de repositórios Git, em
`${XDG_DATA_HOME:-$HOME/.local/share}/orison/reunioes/clientes.toml`. Cada
tabela usa um domínio ou endereço completo. O adaptador compara essas chaves sem
distinção entre maiúsculas e minúsculas. O campo `contrato` contém a referência
ao documento assinado no Autentique. O Nobel atualiza o cadastro após
assinatura.

```toml
["cliente.example"]
clausula_ia = false
contrato = "ID_DO_DOCUMENTO_AUTENTIQUE"

["contato@outra-conta.example"]
clausula_ia = true
contrato = "OUTRO_ID_DO_DOCUMENTO_AUTENTIQUE"
```

Ausência do arquivo equivale a cadastro vazio e aparece em `validar`. Cadastro
inválido interrompe a consulta. O adaptador ignora o titular e, se houver
correspondências conflitantes entre domínio, endereço ou convidados, a recusa
prevalece. A classificação usa `participants`, que inclui convidados sem conta
no Fireflies. Lista vazia equivale a nenhuma correspondência. Lista ausente ou
inválida interrompe a classificação. Cobertura depende de convites completos e
cadastro atualizado.

## Operações e projeção

Rode `python3 scripts/comercial/reunioes.py` com uma destas operações:

- `validar` lê uma página e confirma o titular com `user`. Emite estado,
  contagens, `minutes_consumed`, `num_transcripts` e o teto de 400 minutos de
  armazenamento do Free. Confira o armazenamento atual no painel.
- `listar` retorna `recording_id` como texto, título, data de criação e
  classificação. Os demais horários da saída são nulos.
- `transcricao ID` retorna falante, trecho e timestamp por segmento.
- `resumo ID` retorna o texto de `summary.overview` dentro do JSON.

Listagem e detalhe aceitam `--desde` e `--ate` em `AAAA-MM-DD`. O recorte usa
datas de criação em UTC, inclui as duas datas, cobre sete dias por padrão e tem
teto de 31 dias. `--paginas` aceita de 1 a 10, com padrão 3, e cada página traz
até 50 itens. Uma última página cheia sinaliza possível truncamento. O detalhe
exige localizar primeiro o ID no recorte.

A API recebe POST em `https://api.fireflies.ai/graphql` com
`Authorization: Bearer`. O `secret-run` injeta `FIREFLIES_API_KEY` após o
guarda. A listagem usa `transcripts` com `organizers`, `fromDate`, `toDate`,
`limit` e `skip`. Os documentos fixos de detalhe pedem `sentences` ou `summary`
em `transcript(id)`. E-mails de convidados ficam fora da projeção, inclusive em
campos de texto. O detalhe sai no stdout do consumidor. Retenção e exclusão
acontecem no painel.

401, 403 e `errors` GraphQL encerram a execução com falhas fixas. O Free permite
30 chamadas por minuto e 500 por dia. O fornecedor aplica essas cotas à conta.
Em 429, o adaptador espera o `Retry-After` uma vez por query, quando a espera
informada for de até 60 segundos. Outro 429, ausência de espera ou espera acima
desse teto encerram a execução. Consulte o
[catálogo de planos](../../../../artefatos/contracts/PLANOS_SERVICOS.yaml#fireflies).

[lista]: https://docs.fireflies.ai/graphql-api/query/transcripts
