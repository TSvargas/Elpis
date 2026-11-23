---
id: atualizar-base-rtc
version: v1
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
Consumo (`B0001` a `V0073+` e `afterMigrate.sql`) a partir do repositório
público oficial da Receita Federal, aplicando as correções de integridade
mapeadas na comunidade.

## Entradas

Diretório de dados local (`$XDG_DATA_HOME/orison/controladoria` ou
`~/.local/share/orison/controladoria`), diretório opcional de migrações SQL
locais (`--sql-dir`) e flag opcional `--forcar`.

## Pré-condições

Execução autorizada pelo Nobel, diretamente ou em rotina local delegada.
Confirme espaço livre no diretório de dados externo à filebase para o banco
`rtc.sqlite` (~6 MB) e o arquivo temporário de compilação.

## Action Contract

- **Natureza:** escrita de engenharia local com leitura externa pública.
- **Alvo e mudança:** arquivo SQLite `rtc.sqlite` no diretório local autorizado,
  substituído de forma atômica após validação de integridade.
- **Execution principal:** conta local da estação Orison, sem credencial remota.
- **Right exigido:** EXECUTE local no diretório de dados e READ da fonte pública.
- **Risk tier:** LOW. Base normativa local derivada e reconstruível a partir dos
  scripts SQL públicos.
- **Writeback externo:** não. Apenas download público somente leitura quando
  `--sql-dir` não é informado.
- **Execução pelo tier:** mecanismo acionado pelo operador no recorte autorizado.
- **Side effects:** uso temporário de CPU, disco e cache local em
  `~/.cache/orison/rtc`.
- **Postcondition:** `PRAGMA foreign_key_check` vazio, `PRAGMA quick_check` igual
  a `ok`, correção da Issue `#19` aplicada em `NBS_APLICAVEL` e versão registrada
  em `ELPIS_METADADOS`.
- **Audit:** registre versão da base (`V0073+`), data da migração, quantidade de
  scripts aplicados, correções de integridade, contagens de tabelas e tamanho em
  bytes.
- **Reconciliação:** preserve o banco anterior até concluir a troca atômica. Se
  a versão alvo já estiver publicada com o mesmo esquema, retorne
  `JA_ATUALIZADA` sem recompilar.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

```sh
python3 scripts/controladoria/rtc.py atualizar
python3 scripts/controladoria/rtc.py atualizar --forcar
```

Use `--sql-dir CAMINHO` quando as migrações já estiverem extraídas localmente.
Após publicar, confira uma consulta de enquadramento do subitem `1.01` da LC 116
pela task [`simular-tributacao-rtc`](simular-tributacao-rtc.md).

## Critérios de aceite

- [ ] Carga reporta `ATUALIZADA` (ou `JA_ATUALIZADA`) com `versao_base`,
      contagens e `correcoes_aplicadas`.
- [ ] Consulta local de enquadramento confirma a vigência e as tabelas de
      serviços.

## Saída

Banco SQLite `rtc.sqlite` externo à filebase e recibo JSON com versão, contagens
e bytes.
