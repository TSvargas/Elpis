---
id: atualizar-base-rtc
version: v2
executor: mecanismo
mecanismo: scripts/controladoria/rtc.py
agents: [operador-controladoria]
requires_tasks: []
kb_domains: [fiscal]
effect: write
integrations: [receita-rtc-publico]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Atualizar base normativa da Reforma Tributária (RTC)

Compila e publica localmente o banco SQLite normativo da Reforma Tributária do
Consumo (`B0001`, `V0002` a `V0073` e os callbacks `beforeMigrate.sql` e
`afterMigrate.sql`) a partir da revisão oficial 1.7.2 da Receita Federal.
Preserva os anexos de origem, com ressalva da Issue #19; não aplica remendo.

Commit fixado: `39363aa84103c6d58f7e8e76acb2f592691ec382`. SHA-256 do tarball:
`4d7cc4c5c81c747adefd35d13f2c158f629ec757030da84f6e2870938c9f6954`. Manifesto
SQL SHA-256: `01a71e8c95d4ab4e9f41603d61e3fa48c9bdfe2025c2240d6e4d735c6b4e13e9`.

## Entradas

Diretório de dados local (`$XDG_DATA_HOME/orison/controladoria` ou
`~/.local/share/orison/controladoria`), diretório opcional de migrações SQL
locais (`--sql-dir`, com `--proveniencia` obrigatório) e flag opcional
`--forcar`. A entrada local é SQL executável previamente autorizado; a
declaração de origem não prova equivalência à revisão oficial. Não há `--url`.

## Pré-condições

Execução autorizada pelo Nobel, diretamente ou em rotina local delegada.
Confirme espaço livre no diretório de dados externo à filebase para o banco
`rtc.sqlite` (~6 MB) e o arquivo temporário de compilação.

## Action Contract

- **Natureza:** escrita de engenharia local com leitura externa pública.
- **Alvo e mudança:** arquivo SQLite `rtc.sqlite` no diretório local autorizado,
  substituído de forma atômica após validação de integridade.
- **Execution principal:** conta local da estação Orison, sem credencial remota.
- **Right exigido:** EXECUTE local no diretório de dados e READ da fonte
  pública.
- **Risk tier:** LOW. Base normativa local derivada e reconstruível a partir dos
  scripts SQL públicos.
- **Writeback externo:** não. Apenas download público somente leitura quando
  `--sql-dir` não é informado.
- **Execução pelo tier:** mecanismo acionado pelo operador no recorte
  autorizado.
- **Side effects:** uso temporário de CPU e disco no diretório de dados.
  Download com limite de 8 MiB comprimidos; SQL com limite de 4 MiB por arquivo
  e 8 MiB expandidos no conjunto.
- **Postcondition:** `PRAGMA foreign_key_check` vazio, `PRAGMA quick_check`
  igual a `ok`, revisão e digest do download conferidos antes de executar SQL,
  conjunto oficial de 75 arquivos íntegro, sequência contínua e callbacks
  presentes. Versão, digest SQL e proveniência em `ELPIS_METADADOS` (esquema 2).
- **Audit:** registre versão da base (`V0073`), data da migração, scripts
  aplicados, proveniência, digest SQL, ressalva de anexos, contagens e tamanho
  em bytes. `correcoes_aplicadas` permanece vazio; FK válida não prova vínculo
  fiscal correto.
- **Reconciliação:** preserve o banco anterior até concluir a troca atômica. Se
  a versão alvo já estiver publicada com o mesmo esquema, digest SQL e
  proveniência, retorne `JA_ATUALIZADA` sem recompilar.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

```sh
python3 scripts/controladoria/rtc.py atualizar
python3 scripts/controladoria/rtc.py atualizar --forcar
```

Use `--sql-dir CAMINHO --proveniencia "ORIGEM REVISAO"` quando as migrações já
estiverem extraídas e autorizadas localmente. O mecanismo copia a árvore antes
de compilar, exige sequência contínua e ambos os callbacks, e registra o digest
dessa entrada. Bases do esquema 1 exigem reconstrução, inclusive para retirar o
remendo anterior. A revisão fixada não acompanha `main`. Após publicar, confira
uma consulta de enquadramento do subitem `1.01` da LC 116 pela task
[`simular-tributacao-rtc`](simular-tributacao-rtc.md).

## Critérios de aceite

- [ ] Carga reporta `ATUALIZADA` (ou `JA_ATUALIZADA`) com `versao_base`,
      `digest_sql` e `proveniencia`; carga nova também informa contagens e
      `correcoes_aplicadas` vazio.
- [ ] Consulta local de enquadramento confirma a vigência e as tabelas de
      serviços.

## Saída

Banco SQLite `rtc.sqlite` externo à filebase e recibo JSON com versão, contagens
e bytes. A publicação local não remove o veto fiscal de 23-11-2026.
