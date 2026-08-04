---
paths: **/*
---

# MCP Server Usage Rules - Elpis

## MCP Governance

O lifecycle de Connections da Orison tem owner funcional `elpisSpencer` e e
conduzido pelo `elpisArk` quando a operacao altera inteligencia ou exige
orquestracao. DevOps governa somente infraestrutura AIOX/Docker aplicavel; nao
e owner automatico de avaliar, inventariar, adicionar, atualizar, validar ou
assimilar uma Connection da Orison.

| Operacao Orison | Owner/Handoff |
|-----------------|---------------|
| Avaliar superficie | `elpisSpencer` / `avaliar-connection` |
| Inventariar estado | `elpisSpencer` / `inventariar-connections` |
| Instalar dependencia ausente | `adicionar-cli` |
| Registrar MCP aprovado | `adicionar-mcp` |
| Validar Connection | `validar-connection` |
| Mudanca de inteligencia | `elpisArk` conduz o meta-workflow aplicavel |
| Infraestrutura AIOX ou Docker | `@devops` |

As regras Orison atuais prevalecem para o lifecycle da Elpis quando houver
orientacao legada divergente em `.aiox-core/`. A engine permanece intocada.

## Tipos de Superficie

| Tipo | Contrato |
|------|----------|
| MCP local por processo | Executavel direto instalado; dynamic runners proibidos |
| MCP remoto | Endpoint fixo aprovado; sem instalacao local |
| Managed bridge | Gerenciado externamente; install/config local `not_applicable`; handoff `operator-ui` |
| Plugin que expoe MCP | Superficie `plugin`, distinta de MCP e bridge |

Um MCP local novo nao usa `npx`, `npm exec`, `pnpm dlx`, `yarn dlx` ou
`bunx`. A dependencia precisa de evidencia sanitizada de executavel, versao
exata, manager/origem, identidade/fingerprint e receipt/evidence ref.
Dependencia ausente segue para `adicionar-cli`; instalacao existente sem prova
exata segue para `decisao-humana`. Evidencia exata valida nao precisa ter sido
produzida necessariamente por `adicionar-cli`.

Somente nomes de referencias `${VAR}` entram em configs e planos. O operador
gerencia o valor; agentes nunca o leem. Referencia presente mantem
`authentication=unverified` e `operation=unverified` ate validacao propria.

---

## MCP Configuration Architecture

No mundo AIOX, Docker MCP Toolkit permanece infraestrutura de responsabilidade
do DevOps. Isso nao redefine o lifecycle de Connections da Orison.

### Direct in Claude Code (global ~/.claude.json)
| MCP | Purpose |
|-----|---------|
| **playwright** | Browser automation, screenshots, web testing |
| **desktop-commander** | Docker container operations via docker-gateway |

### Inside Docker Desktop (via docker-gateway)

| MCP | Purpose |
|-----|---------|
| **EXA** | Web search, research, company/competitor analysis |
| **Context7** | Library documentation lookup |
| **Apify** | Web scraping, Actors, social media data extraction |

## CRITICAL: Tool Selection Priority

ALWAYS prefer native Claude Code tools over MCP servers:

| Task | USE THIS | NOT THIS |
|------|----------|----------|
| Read files | `Read` tool | docker-gateway |
| Write files | `Write` / `Edit` tools | docker-gateway |
| Run commands | `Bash` tool | docker-gateway |
| Search files | `Glob` tool | docker-gateway |
| Search content | `Grep` tool | docker-gateway |
| List directories | `Bash(ls)` or `Glob` | docker-gateway |

## desktop-commander (docker-gateway) Usage

### ONLY use docker-gateway when:
1. User explicitly says "use docker" or "use container"
2. User explicitly mentions "Desktop Commander"
3. Task specifically requires Docker container operations
4. Accessing MCPs running inside Docker (EXA, Context7)
5. User asks to run something inside a Docker container

### NEVER use docker-gateway for:
- Reading local files (use `Read` tool)
- Writing local files (use `Write` or `Edit` tools)
- Running shell commands on host (use `Bash` tool)
- Searching files (use `Glob` or `Grep` tools)
- Listing directories (use `Bash(ls)` or `Glob`)
- Running Node.js or Python scripts on host (use `Bash` tool)

## playwright MCP Usage

### ONLY use playwright when:
1. User explicitly asks for browser automation
2. User wants to take screenshots of web pages
3. User needs to interact with a website
4. Task requires web scraping or testing
5. Filling forms or clicking elements on web pages

### NEVER use playwright for:
- General file operations
- Running commands
- Anything not related to web browsers

## EXA MCP Usage (via Docker)

### Use EXA (mcp__docker-gateway__web_search_exa) for:
1. Web searches for current information
2. Research and documentation lookup
3. Company and competitor research
4. Finding code examples online

### Access pattern:
```
mcp__docker-gateway__web_search_exa
```

## Context7 MCP Usage (via Docker)

### Use Context7 for:
1. Library documentation lookup
2. API reference for packages/frameworks
3. Getting up-to-date docs for dependencies

### Access pattern:
```
mcp__docker-gateway__resolve-library-id
mcp__docker-gateway__get-library-docs
```

## Apify MCP Usage (via Docker)

### Use Apify for:
1. Searching Actors in Apify Store (web scrapers, automation tools)
2. Running web scrapers for social media (Instagram, TikTok, LinkedIn, etc.)
3. Extracting data from e-commerce sites
4. Automated data collection from any website
5. RAG-enabled web browsing for AI context

### Access pattern (7 tools available):

```text
mcp__docker-gateway__apify-slash-rag-web-browser  # RAG-enabled web browsing
mcp__docker-gateway__search-actors                 # Search for Actors
mcp__docker-gateway__call-actor                    # Run an Actor
mcp__docker-gateway__fetch-actor-details           # Get Actor info/schema
mcp__docker-gateway__get-actor-output              # Get results from Actor run
mcp__docker-gateway__search-apify-docs             # Search Apify documentation
mcp__docker-gateway__fetch-apify-docs              # Fetch documentation page
```

### When to use Apify vs other tools:
| Task | Tool |
|------|------|
| General web search | EXA (`web_search_exa`) |
| Scrape specific website | Apify (`call-actor`) |
| Social media data extraction | Apify (use specialized Actors) |
| Library documentation | Context7 |

---

## Rationale

- **Native tools** execute on the LOCAL system (Windows/Mac/Linux)
- **docker-gateway** executes inside Docker containers (Linux)
- Using docker-gateway for local operations causes path mismatches and failures
- Native tools are faster and more reliable for local file operations
- EXA, Context7, and Apify run inside Docker for isolation and consistent environment
- playwright runs directly for better browser integration with host system

---

## Known Issues

### Docker MCP Secrets Bug (Dec 2025)

**Issue:** Docker MCP Toolkit's secrets store and template interpolation do not work properly. Credentials set via `docker mcp secret set` are NOT passed to containers.

**Symptoms:**
- `docker mcp tools ls` shows "(N prompts)" instead of "(N tools)"
- MCP server starts but fails authentication
- Verbose output shows `-e ENV_VAR` without values

**Tratamento governado:** bloquear a ativacao autenticada enquanto o mecanismo
seguro estiver indisponivel. Nao gravar token literal em catalogo, config,
arquivo versionado ou comando, nem mesmo como workaround temporario. O
operador decide uma alternativa segura fora da execucao do agente.

**Affected MCPs:** Any MCP requiring authentication (Apify, Notion, Slack, etc.)

**Working MCPs:** EXA works because its key is in `~/.docker/mcp/config.yaml` under `apiKeys`

Para Connections Orison, seguir `avaliar-connection`, `adicionar-cli` e
`adicionar-mcp`. Para falha estritamente AIOX/Docker, escalar ao `@devops` sem
transferir a ele ownership funcional da Connection.

### Notion (claude_ai_Notion) — title/text properties parse Markdown on write (Jul 2026)

**Issue:** Ao gravar propriedades `title`/`text` via `notion-create-pages`/`notion-update-page`
no bridge `claude_ai_Notion`, o valor é interpretado como Notion-flavored Markdown. Pares
de marcação são consumidos: `__texto__` → **negrito** (os `__` somem); `*texto*` / `_texto_` → itálico.

**Sintoma:** gravar Path `__REACH_TEST__/delete-me` armazena `REACH_TEST/delete-me` — o
upsert-por-Path passa a NÃO bater no valor original (query pelo path bruto retorna vazio).

**Workaround:** escapar caracteres de marcação pareados (`__`, `*`, `` ` ``) ANTES de gravar
E antes de comparar na query, para o upsert-por-Path continuar coerente. Paths reais são em
geral seguros — o risco é só `__` pareado ou `*`; underscore isolado (`kb/_index.yaml`) é preservado.

**Afeta:** `tasks/connections/catalogar-ativo.md` (upsert nas 5 databases de inventário).
Descoberto no reach-test da construção de catalogação automática.
