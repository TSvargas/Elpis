# Databases de Inventário do Notion

> **Propósito**: A tabela de resolução tipo-de-ativo → data source id → colunas das 5 databases de inventário da Elpis no Notion. O mapa que a task `catalogar-ativo` consulta para resolver ONDE escrever cada linha de espelho.
> **Confiança**: 0.90 — Agentes validado por `notion-fetch` nesta rodada (schema confirmado); os outros 4 IDs são fixos fornecidos por Nobel, ainda não fetchados individualmente.
> **Validado em**: 2026-07-02

---

## Quando usar

- A task `catalogar-ativo` precisa resolver o `data_source_id` da DB certa a partir do `tipo_ativo`
- Um workflow developer materializou um ativo e vai espelhá-lo no Notion (upsert-por-Path)
- Antes de qualquer `notion-create-pages`/`notion-update-page`/`notion-query-data-sources` sobre uma DB de inventário

> **Distinção de [mapa-de-ids](mapa-de-ids.md):** aquele mapeia **páginas** de conteúdo (fonte de verdade — leitura). Este mapeia **databases** de inventário (espelho do repo — escrita). São eixos opostos da assimetria leitura/escrita.

---

## Implementação

### A tabela de data sources (5 DBs de inventário)

| tipo_ativo | Database | data_source_id | Coluna-chave (upsert) |
|------------|----------|----------------|------------------------|
| `agente`   | Agentes   | `aa0a6c32-255b-465d-983c-2b7cc9f8c869` | Path |
| `kb`       | KBs       | `e944d338-c3c1-4e66-bf93-623979f4cb4d` | Path |
| `task`     | Tasks     | `7546bd70-efea-4052-a009-20cd269e9fb7` | Path |
| `workflow` | Workflows | `115867a0-ca3f-4a68-8f55-f520ea261455` | Path |
| `command`  | Commands  | `e9b610b6-7b28-45c7-adfb-7d35748a59c6` | Path |

> URL de query = `collection://{data_source_id}`. Path é a chave estável de upsert em todas as 5.

### As colunas por database

| Database | Colunas | Selects (opções fixas) |
|----------|---------|------------------------|
| **Agentes**   | Nome(title) · Camada · Tier · Departamento · Versão · Status · Path | Camada∈{Orquestração,Execução} · Tier∈{T1,T2,T3} · Depto∈{connections,tatico,aquisicao,projetos,controladoria} · Status∈{Ativo,Planejado,Depreciado} |
| **KBs**       | Nome(title) · Departamento · Versão · Status · Path | Depto (mesmo set) · Status |
| **Tasks**     | Nome(title) · Departamento · Distrito · Versão · Status · Path | Distrito∈{Ponto-de-entrada,Interno} · Depto · Status |
| **Workflows** | Nome(title) · Eixo · Departamento · Distrito · Versão · Status · Path | Eixo∈{Criação,Atualização,Roteamento} · Distrito · Depto · Status |
| **Commands**  | Nome(title) · Variante · Ativa · Departamento · Status · Path | Variante∈{A,B,C} · Ativa(checkbox) · Depto · Status |

> Nomes exatos e opções de select devem ser confirmados por `notion-fetch collection://{id}` antes do primeiro upsert em cada DB (Agentes já confirmado — ver Confiança). O schema é a fonte de verdade dos nomes de propriedade e valores de select.

### Como adicionar / corrigir uma âncora

1. O `data_source_id` é fixo (fornecido por Nobel na criação das DBs) — não muda por si.
2. Se uma coluna ou opção de select mudar no Notion, atualizar a linha correspondente aqui.
3. Rodar `notion-fetch collection://{id}` para reconfirmar o schema e subir a Confiança.
4. **Nunca** varrer o workspace para "descobrir" data sources — os 5 IDs são a lista fechada.

---

## Configuração / Parâmetros

| Parâmetro | Padrão | Descrição |
|-----------|--------|-----------|
| Chave de upsert | `Path` | Única e estável em todas as 5 DBs; evita page-id store local |
| Verbo de escrita | create-pages / update-page | Insert se Path ausente; update se presente |
| Modo de falha | best-effort | Notion é espelho; repo é fonte de verdade — falha registra pendência + escala, sem rollback |

---

## Exemplo de uso

A task `catalogar-ativo` recebe `{ tipo_ativo: "agente", path: ".claude/agents/elpisArk.md", colunas: {...} }`:

```
1. Resolver DB: tipo_ativo "agente" → aa0a6c32-255b-465d-983c-2b7cc9f8c869
2. Query: SELECT url FROM "collection://aa0a6c32-..." WHERE Path = ?
          params: [".claude/agents/elpisArk.md"]
3. Retornou linha → update-page(page_id) com as colunas.
   Vazio → create-pages(parent=data_source_id) com as colunas.
```

Resolução dirigida pelo tipo — sem busca aberta.

---

## Ver também

- [Mapa de IDs](mapa-de-ids.md) — o mapa gêmeo, para páginas de conteúdo (leitura)
- [Consulta Dirigida por ID](../concepts/consulta-dirigida-por-id.md) — a regra de não-varredura

> **Nota de migração (Fase 3):** o ID do DNA-Orison hoje hardcoded em `criar-agente.yaml:104` e o registro genérico do step `registrar-notion` podem migrar para resolução via esta tabela + a `catalogar-ativo`, fechando a assimetria de escrita.
