---
id: criar-kb
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/engenharia/validar-ativos.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: []
effect: write
integrations: []
---

# Criar KB

Cria ou atualiza um domínio de KB ou um arquivo dentro dele, a partir de uma
fonte verificada, e o registra em `kb/_index.yaml`.

## Entradas

| Entrada                                              | Origem         | Obrigatória |
| ---------------------------------------------------- | -------------- | ----------- |
| Domínio (existente ou novo)                          | ficha ou Nobel | sim         |
| Tipo: quick-reference, concept, pattern ou reference | ficha          | sim         |
| Fonte (arquivo, URL, sistema), com data ou revisão   | ficha ou Nobel | sim         |

## Pré-condições

- O conteúdo passa no critério de KB da diretriz: condiciona decisão, fica
  estável por semanas e tem fonte. Estado da semana, dado bruto e conclusão com
  número não entram; aponte o destino certo e pare.
- Escrita em ativo governado: dentro de `criar-capacidade`, a ficha aprovada
  autoriza; fora dele, confirme com o Nobel o domínio e o arquivo.

## Action Contract

- **Natureza:** escrita de engenharia (Git, diff, validador)
- **Alvo e mudança:** domínio ou arquivo em `kb/{topico}/{subtopico}/` e a
  entrada em `kb/_index.yaml`, de ausente ou vigente para a versão nova
- **Execution principal:** o Nobel, pela sessão que carrega o
  `arquiteto-ativos`
- **Right exigido:** EXECUTE, sob a ficha aprovada ou a confirmação do Nobel
  (Pré-condições)
- **Risk tier:** LOW no caso estreito: reversível pelo Git × alcance estreito
  (um domínio interno, sem terceiro); mudança em gate, contrato compartilhado ou
  ativo com vários consumidores reavalia o tier na ficha
- **Writeback externo:** não; nada sai do repositório
- **Execução pelo tier:** LOW admite delegada + audit; a Elpis pede mais, a
  ficha aprovada (regra local)
- **Side effects:** navegação do `index.md` do domínio
- **Postcondition:** arquivo registrado em `kb/_index.yaml`, no limite de
  linhas do tipo, com fonte no cabeçalho
- **Audit:** diff e commit no Git; entrada no registro de ativos no fechamento
- **Reconciliação:** `python3 scripts/engenharia/validar-ativos.py` compara o
  registro com os arquivos; erro se corrige antes do commit

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Domínio novo: o domínio é um subtópico registrado em
   `artefatos/topicos.yaml`, e o id do domínio é o do subtópico. Copie
   `kb/_template/` para `kb/{topico}/{subtopico}/`, preencha
   `index.md` e `quick-reference.md`, apague os comentários de instrução e
   registre o domínio em `kb/_index.yaml` com `version: v1`, `validated`
   (AAAA-MM-DD), `source` e `primary_agent`. Se o domínio estava em
   `pending_domains`, retire-o de lá.
2. Arquivo: use o molde do tipo em `kb/_template/`. Reference não tem molde:
   título, propósito, confiança, fonte e data no topo, depois seções.
3. Atualização: leia o arquivo vigente antes da fonte. Cada unidade é nova
   (entra), obsoleta (sai só se a fonte a contradiz) ou permanece. Ausência na
   fonte não é remoção.
4. Atribua a confiança pela `confidence_scale` de `kb/_index.yaml`. Fonte de
   blog ou agência fica abaixo de 0.85.
5. Destile a fonte; não copie trechos longos. O cabeçalho traz a linha
   `**Fonte**:` com a origem e a data ou revisão; datas do texto em DD-MM-AAAA.
6. Conhecimento de plataforma e aplicação num cliente ficam em domínios
   separados; o da plataforma não leva identificadores de conta.
7. Registre o arquivo em `kb/_index.yaml` (concepts, patterns ou references, com
   `confidence` quando houver) e na navegação do `index.md` do domínio.
8. Formate com `md-format --write ARQUIVO.md` e confira no diff que o cabeçalho
   e as tabelas ficaram intactos.

## Critérios de aceite

- [ ] Arquivo dentro do limite de linhas do tipo (`limits` de `kb/_index.yaml`).
- [ ] Cabeçalho com fonte e data; propósito no index, concept e pattern;
      confiança em concept e pattern.
- [ ] Registrado em `kb/_index.yaml` e no `index.md` do domínio.
- [ ] `python3 scripts/engenharia/validar-ativos.py` sem erro de KB.

## Saída

Arquivos em `kb/{topico}/{dominio}/` e `kb/_index.yaml` atualizado. Na resposta:
o que entrou, o que saiu e com qual confiança.

## Falhas conhecidas

| Falha                           | Resposta                                 |
| ------------------------------- | ---------------------------------------- |
| Arquivo estoura o limite        | Divida em dois; não expanda o limite     |
| Fonte não verificável na sessão | Confiança abaixo de 0.70 ou não entra    |
| Conteúdo é estado volátil       | Fica no workspace do trabalho, não na KB |
| Fontes se contradizem           | Anote as duas versões; decisão ao Nobel  |
