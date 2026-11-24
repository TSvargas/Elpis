---
id: atualizar-base-cnpj
version: v3
executor: mecanismo
mecanismo: scripts/comercial/cnpj.py
agents: [operador-outbound]
requires_tasks: []
kb_domains: [outbound]
effect: write
integrations: [receita-cnpj-publico]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Atualizar base CNPJ

Publica a competência mais recente dos dados abertos da Receita para
inteligência cadastral B2B e consulta unitária do quadro proprietário.

## Entradas

Diretório de dados local, espaço livre e recorte de situação e MEI. Defaults:
somente ativos e sem MEI. A competência vem do índice oficial.

## Pré-condições

Execução autorizada pelo Nobel, diretamente ou em rotina já delegada. Registre
diretório, recorte e intenção antes da carga. Confirme espaço para a nova base,
a anterior, os temporários de ordenação e o maior ZIP.

## Action Contract

- **Natureza:** escrita de engenharia local com leitura externa pública.
- **Alvo e mudança:** SQLite local no diretório autorizado, versão mensal
  substituída de forma atômica.
- **Execution principal:** conta local Orison que executa a carga autorizada.
- **Right exigido:** EXECUTE local no diretório e READ da fonte pública.
- **Risk tier:** LOW. Uma cópia local derivada e reconstruível.
- **Writeback externo:** não. O WebDAV recebe listagem e download públicos.
- **Execução pelo tier:** mecanismo após delegação da carga pelo Nobel.
- **Side effects:** uso de rede, CPU, disco e material temporário local.
- **Postcondition:** competência disponível, contagens coerentes e FTS íntegro.
- **Audit:** registre competência, recorte, contagens, bytes, duração e
  resultado.
- **Reconciliação:** exponha a divergência e preserve a cópia anterior até
  concluir a nova carga. Após interrupção, confira o recibo e a competência
  publicada antes de repetir.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

A rotina `orison-cnpj.timer` do dotfiles roda a atualização toda segunda de
madrugada. Ela retorna `JA_ATUALIZADA` quando competência, recorte e versão do
esquema conferem com a base publicada. A mudança de qualquer um deles dispara a
reconstrução. O resultado fica no fim de `~/.local/state/orison/cnpj-carga.log`.

Para rodar fora da rotina, execute
`python3 scripts/comercial/cnpj.py atualizar`, com `--forcar` para recarregar a
mesma competência. Escolha `--incluir-mei` ou `--incluir-inativas` apenas quando
o recorte pedir. No esquema v3, a carga decodifica os CSVs em `cp1252` com
remoção de caracteres de controle C0/C1, grava Simples e MEI em lotes de até
10.000 linhas na mesma transação do ZIP, converte `capital_social` para número e
armazena `faixa_etaria` em `socio`. Uma base v2 segue consultável até a
publicação atômica da v3. Confira competência e cadastro em uma busca por CNAE e
município da amostra de uso.

## Critérios de aceite

- [ ] Carga reporta `ATUALIZADA` com competência, contagens e tamanho.
- [ ] Busca local confirma competência e cadastro esperado da amostra.

## Saída

Banco SQLite externo à filebase e recibo JSON com dados da carga.
