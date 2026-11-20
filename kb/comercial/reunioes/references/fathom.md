# Adaptador Fathom

> **Fonte**: documentação [REST do Fathom][lista] e decisões do Nobel de
> 19-11-2026 e 20-11-2026.

## Conta e cadastro

O Chief configura o endereço completo do titular em
`${XDG_CONFIG_HOME:-$HOME/.config}/orison/reunioes/conta.toml`. O adaptador usa
esse endereço como filtro do gravador e confere o gravador de cada resultado. O
painel da conta comprova a titularidade e o alcance efetivo da chave.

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
prevalece. Cobertura depende de convites completos e cadastro atualizado.

## Operações e projeção

Rode `python3 scripts/comercial/reunioes.py` com uma destas operações:

- `validar` lê uma página e emite apenas estado e contagens.
- `listar` retorna ID inteiro, título, horários e classificação, com indicador
  de truncamento.
- `transcricao ID` retorna falante, trecho e timestamp por segmento.
- `resumo ID` retorna o resumo em Markdown dentro do JSON.

Listagem e detalhe aceitam `--desde` e `--ate` em `AAAA-MM-DD`. O recorte usa
datas de criação em UTC, inclui as duas datas, cobre sete dias por padrão e tem
teto de 31 dias. `--paginas` aceita de 1 a 10, com padrão 3. O cursor fica em
memória. O detalhe exige localizar primeiro o ID no recorte.

A API usa `X-Api-Key` injetado pelo `secret-run` após o guarda. As três rotas
são síncronas, com flags de conteúdo desligadas na lista. E-mails de convidados
ficam fora da projeção, inclusive em campos de texto. Detalhe sai no stdout do
consumidor. Retenção e exclusão acontecem no painel.

401 e 403 encerram a execução. Em 429, o adaptador espera o `Retry-After` uma
vez, quando a espera informada for de até 60 segundos. Se voltar a receber 429
ou a espera estiver indisponível ou acima do teto, a execução termina com falha
fixa. Para comparar plano e quotas publicados, consulte o
[catálogo de planos](../../../../artefatos/contracts/PLANOS_SERVICOS.yaml#fathom).

[lista]: https://developers.fathom.ai/api-reference/meetings/list-meetings
