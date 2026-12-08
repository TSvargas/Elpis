# Mapa de Conectividade Bancária Empresarial no Brasil para Agentes e Harnesses

Pesquisa técnica conduzida em 08-12-2026 para mapear quais bancos PJ, bancos
digitais corporativos, gateways/PSPs e infraestruturas financeiras usados por
empresas brasileiras são *developer-friendly* e oferecem integração documentada
ou auditável via **API, CLI, SDK ou MCP (Model Context Protocol)** para conexão
com a **Elpis** — tanto na evolução futura da conta própria da **Orison**
(`controladoria/financeiro`) quanto em implantações de **loops financeiros de
clientes** (`campo`).

Material de pesquisa da camada Chief; não constitui capacidade promovida,
binding ativo em `INTEGRATION_CONTRACTS.yaml` nem autorização de abertura de
conta ou execução externa.

---

## 1. Escala Elpis de Conectividade Bancária (`N5` a `N0`)

A qualificação cruza **experiência de desenvolvedor (DX)** com os requisitos não
negociáveis da arquitetura Orison/Elpis: **Credential Ceiling (`DC-GA-098`)**
(credencial de leitura fisicamente incapaz de mover caixa), **Authority humana
fora do LLM (`DC-GA-097`)** (fila nativa `PROPOSE -> APPROVE` no app/painel para
saídas) e **Script/Executável Determinístico** (sem runners dinâmicos `npx` nem
engenharia reversa).

| Nível | Classificação | Critérios Técnicos Objetivos |
| :---: | :--- | :--- |
| **N5** | **Nativo Agêntico / Harness-Ready** | Servidor **MCP Oficial Operacional** e/ou **CLI Oficial** + API REST/GraphQL moderna + `llms.txt`/OpenAPI + **chaves com escopos granulares por recurso** (`READ` isolado de `WRITE`) + Sandbox self-service + trava humana/confirmação fora do contexto do LLM. *(Nota: `N5-` indica presença de MCP/CLI oficial operacional e escopos granulares, mas ausência de uma peça complementar como NFS-e nativa ou CLI dedicada).* |
| **N4** | **API-First Self-Service / Elpis-Ready** | API moderna 100% **self-service** no painel PJ (sem depender de gerente de agência nem e-CNPJ A1 ICP-Brasil), escopos granulares (ou fila obrigatória `PROPOSE -> APPROVE` no app), SDKs/OpenAPI públicos, trivialmente abstraível em adaptador `python3` determinístico no molde de `scripts/controladoria/asaas.py`. |
| **N3** | **API Corporativa com Fricção Bancária** | Portal dev público com OpenAPI e cobertura completa (Extrato, DDA, Pix, Boleto, Cash-Out com fila de alçada no Internet Banking), mas produção exige **e-CNPJ A1 ICP-Brasil** (ou CSR corporativo), ativação de convênios via **gerente de conta**, homologação assistida ou assinaturas extras como JWS por requisição. |
| **N2** | **API Parcial (Só Checkout / Sem Tesouraria PJ)** | Possui API pública apenas para **receber pagamentos** (e-commerce/checkout/Pix In), sem expor conta corrente PJ completa (extrato bancário geral, DDA, pagamento de contas/tributos ou Pix Out com alçada), ou divide REST moderno e legado SOAP fragmentado. |
| **N1** | **Jardim Fechado PJ (Ponte Obrigatória)** | Não oferece API pública self-service de conta corrente PJ para o próprio correntista (ou restringe o BaaS exclusivamente a parceiros institucionais sob contrato fechado). Exige **ponte obrigatória** via Open Finance Brasil (Pluggy/Belvo), ERP intermediário, VAN ou OFX/CNAB. |
| **N0** | **Proibido / Inseguro** | Automação via scraping de navegador, controle de tela, wrappers de engenharia reversa (`pynubank`) ou MCPs comunitários não auditados rodando via `npx` com chaves amplas de escrita. Viola Termos de Uso, `AGENTS.md` e `DC-GA-098`. |

---

## 2. Mapa Mestre Consolidado (30 Instituições + 8 Pontes)

### Categoria 1 — Grandes Bancos Tradicionais e Cooperativas PJ
Detalhamento completo em [grandes-bancos-e-cooperativas.md](grandes-bancos-e-cooperativas.md).

| Instituição | Nível | Superfície Oficial | Auth / Certificado | Ceiling `READ` | Fila `PROPOSE -> APPROVE` | Rota Recomendada na Elpis |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- |
| **Banco do Brasil** | **N3+** | REST OpenAPI (Extrato, Pix, Boleto, Lotes, DDA) | OAuth2 + mTLS **e-CNPJ A1** | **Sim** (`extrato-info`) | Configurável (Convênio PAG / Gerenciador) | Adaptador `python3` REST (se convênio ativo) ou **Open Finance + CNAB 240** |
| **Itaú Empresas** | **N3+** | REST OpenAPI (Extrato, BoleCode, Pix, Sispag) | OAuth2 + mTLS **CSR próprio** (`sts.itau`) | **Sim** (por produto) | **Sim** (`pendente_autorizacao` -> iToken) | Adaptador `python3` REST (CSR sem expor A1) ou **Open Finance + Sispag CNAB** |
| **Sicoob** | **N3+** | REST OpenAPI (Conta, Pix, Boleto, Pagamentos) | OAuth2 (300s) + mTLS **e-CNPJ A1** | **Sim** (`cco_extrato`) | **Sim** (sob dupla assinatura no App) | Adaptador `python3` REST (ativação rápida no App Sicoob) |
| **Sicredi** | **N3** | REST OpenAPI pública (Extrato, Cobrança, Multipag) | mTLS **CSR** (Multipag/Extrato); s/ mTLS (Boleto) | **Sim** (escopos finos) | **Sim** (`AGUARDANDO_APROVACAO` explícito) | Adaptador `python3` REST após liberação na cooperativa singular |
| **Santander Empresas** | **N3** | REST OpenAPI (Extrato, DDA webhook, Workspaces) | OAuth2 + mTLS **e-CNPJ A1** | **Sim** (app + Workspace) | **Sim** (`PENDING_CONFIRMATION` + Matriz IBPJ) | Adaptador `python3` REST ou **Open Finance + VAN/CNAB** |
| **Bradesco Empresas** | **N3-** | REST OpenAPI (Extrato, DDA, Pix, Multipag) | OAuth2 + mTLS **A1** + **JWS `X-Brad-Signature`** | **Sim** (claims JWT) | **Sim** (*Autorizações Pendentes* Net Empresa) | Preferir **Pluggy/Belvo (leitura) + Multipag CNAB 240 / PlugBank** (evita atrito JWS/gerente) |
| **Caixa Econômica** | **N2** | REST Pix (`:8443`) + **SOAP SIBAR** (Boleto Híbrido v3.2) | Keycloak mTLS **A1** (Pix) + SHA-256 (SIBAR) | Sem extrato REST PJ | Só via Gerenciador Financeiro (CNAB/SIACC) | **Ponte Open Finance** (leitura) + **CNAB 240** (pagamentos) |
| **Banco Safra** | **N2** | Cobrança `api.safranegocios.com.br` + Safrapay | OAuth2 `password` (Boleto) / mTLS **A1** (Pix PJ) | Sem self-service `[N]` | Alçada no Safra Empresas (CNAB) | REST Cobrança via gerente ou **Open Finance + CNAB 240 / ERP** |

### Categoria 2 — Bancos Digitais PJ, Challengers Corporativos e Cartões B2B
Detalhamento completo em [bancos-digitais-e-corporate.md](bancos-digitais-e-corporate.md).

| Instituição | Nível | Superfície Oficial | Auth / Certificado | Ceiling `READ` | Fila `PROPOSE -> APPROVE` | Rota Recomendada na Elpis |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- |
| **Stark Bank** | **N4+** | REST + `llms.txt` + OpenAPI 3.1 + **9 SDKs oficiais** | **ECDSA `secp256k1`** (sem segredo compartilhado) | Parcial (`Financial` vs `Admin` + IP fixo) | **Sim (nativo):** `PaymentRequest` por `CostCenter` | **Candidato #1 Tesouraria B2B:** script `python3` sobre SDK oficial `starkbank` |
| **BTG Pactual Empresas** | **N4+** | REST OpenAPI + **MCP Oficial Operacional** | OAuth2 **BTG Id** (`Authorization Code`) | **Sim** (`.readonly`) | **Sim (obrigatório):** toda API cria *iniciação* p/ app/IB | **MCP Oficial** (sessão com humano) + adaptador REST `.readonly` (jobs) |
| **Banco Inter PJ** | **N4** | REST Swagger + 4 SDKs + **MCP Oficial Sandbox** | OAuth2 + **mTLS self-service** no IBPJ | **Sim** (20+ escopos `.read`/`.write`) | **Sim** (alçada IBPJ `tipoRetorno: APROVACAO`) | **Candidato #1 Custo Zero:** script `python3` mTLS ou estudo do binário Rust `inter-pj-cli` |
| **Conta Simples** | **N4** *(Despesas)* | REST + `llms.txt` + **2 MCPs Oficiais (Docs + Ops)** | OAuth2 + **RFC 9421** (HTTP Message Signatures) | **Sim** (1 escopo imutável/rota) | Sem Cash-Out na API/MCP (cartões VCN + conciliação) | **MCP Oficial OAuth 2.1** ou script `python3` para cartões virtuais e despesas |
| **Clara (Brasil)** | **N4** *(Despesas)* | REST + `llms-full.txt` + OpenAPI 3.1 + **2 MCPs Oficiais** | **mTLS (Clara CA)** + OAuth2 Auth0 | **Sim** (`read:*` vs `write:*`) | Pix/Boleto out v3/v2 (fila explícita `[N]`; MCP s/ out) | **MCP Oficial Beta** (grátis); API REST contínua exige plano Pro (R$ 999/mês) |
| **Cora** | **N3+** | REST + `llms.txt` + `.md` (inclui NFS-e beta e DARF) | OAuth2 + **mTLS self-service** (plano Cora Pro) | Só no modo Parceria (Direta = token único) | **Sim (obrigatório no app)**; **sem Pix Out via API** | Script `python3` mTLS quando o cliente já usa Cora Pro e não precisa de Pix Out API |
| **C6 Bank PJ** | **N3+** | REST (`baas-api.c6bank.info`: `/v1/auth`, `/v2/bank_slips`, `/v2/pix`) | OAuth2 + **mTLS self-service gerado no Web Banking C6** | Seleção por produto no IB | Lotes sujeitos a alçada PJ | Script `python3` mTLS (chave/cert s/ e-CNPJ A1 no IB) ou **Open Finance** |
| **BS2 Empresas** | **N3-** | REST + `llms.txt` (76 KB) | OAuth2 + **IP fixo obrigatório** | Escopos por aplicação | Confirmação API 2 passos; fila no app `[N]` | Apenas se cliente já tiver contrato comercial BS2 API + IP fixo; senão **Open Finance** |
| **Nubank PJ** *(Nu Empresas)* | **N1** *(NuPay: N2)* | **Zero API de conta PJ** (NuPay é só checkout lojista) | N/A (`pynubank` morto desde ago/2023 = `N0`) | N/A | Via ITP Open Finance no app Nubank | **Ponte obrigatória:** **Pluggy/Belvo (Open Finance PJ)**, **Conta Azul MCP** ou **OFX/CSV** |

### Categoria 3 — Gateways, PSPs e Plataformas de Billing
Detalhamento completo em [gateways-psps-e-billing.md](gateways-psps-e-billing.md).

| Plataforma | Nível | `llms.txt` | Superfície Agêntica Oficial | NFS-e Nativa | Ceiling Granular | Trava de Saída / Cash-Out | Papel Ideal |
| :--- | :---: | :---: | :--- | :---: | :---: | :--- | :--- |
| **Asaas** *(Atual Orison)* | **N4+** | ✅ | REST v3 + **MCP Docs** (`docs.asaas.com/mcp`) | **Sim** | **Sim** (`READ`/`READ_WRITE` por recurso) | OTP + **Webhook Validação de Saque** (`APPROVED`/`REFUSED`) | **Baseline imbatível p/ B2B doméstico** (Cobrança + Recorrência + NFS-e) |
| **Efí Bank** | **N5-** | ❌ | REST + 10 SDKs + **MCP Operacional** (`mcp-server-efi`) | Não | **Sim** (mTLS + escopos por app) | Escopos segregados + limites (inclui **Pag. Contas**) | Conta/PSP programável c/ Pix Out e liquidação de boletos via API |
| **Woovi / OpenPix** | **N5-** | ✅ | REST + GraphQL + **MCP Operacional** (`mcp.woovi.com`) | Não | **Sim** (AppID + OAuth scopes) | **2 etapas nativo:** `/payment` + `/payment/approve` | Operações Pix-first, subcontas, split e Pix Automático |
| **AbacatePay** | **N5-** | ✅ | REST + **CLI Go Oficial** + **MCP Operacional** + Docs MCP | Não | **Sim** (chaves v2 imutáveis) | Saque padrão restrito ao mesmo CNPJ + 2FA | Cobrança enxuta Pix/Cartão 12x para SaaS e produtos digitais |
| **Stripe Brasil** | **N5** *(Global)* / **N3** *(BR)* | ✅ | **MCP Remoto** (`mcp.stripe.com`) + **Stripe CLI** | Não | **Altíssima** (`rk_live_` por recurso) | Repasse diário p/ banco titular (s/ parcelamento BR, s/ Pix Auto, s/ Treasury BR) | Recebimento internacional (USD/EUR) ou SaaS global pareado com banco local |
| **Iugu** | **N4+** | ✅ | REST + **MCP Console** + **CLI Oficial (`@iugu/cli`)** | Parceiros | Tokens `master`/`user`/`live` (90d) | Circuitos de aprovação humana na CLI/Console | Recorrência B2B robusta, Pix Automático e marketplaces/subcontas |
| **Mercado Pago** | **N4** | ✅ | REST + **MCP Dev/Sandbox** + **CLI (`mpcli`)** | Não | Bearer/OAuth + **Ed25519 em Payouts** | `POST /v1/payouts` (até 1.000 Pix) exige registro Ed25519 c/ Integrações | E-commerce, checkout, split 1:1 e payouts em lote sob ativação |
| **Vindi** | **N4-** | ✅ | REST + **MCP V0 Piloto (15 tools *read-only*)** + Docs MCP | Integração | Baixa na REST; **Alta no MCP V0** | N/A (puro billing, sem cash-out) | Agentes de atendimento/conciliação sobre assinaturas B2B |
| **Pagar.me (v5)** | **N3+** | ✅ | REST v5 + **MCP Docs** (`docs.pagar.me/mcp`) | Não | Baixa (`sk_live_` ampla) | Saque p/ conta do `recipient` | Gateway puro e split complexo c/ regras de chargeback/MDR |
| **PagBank** | **N3** | ✅ | REST + EDI D-1 + **MCP Docs** | Não | OAuth Connect + mTLS Pix | API Payout exige aprovação comercial | Varejo/adquirência e conciliação EDI |
| **PayPal Brasil** | **N3-** | ✅ | **MCP Operacional** (`mcp.paypal.com`) + **Agent Toolkit** | Não | OAuth2 scopes | Retenções rígidas; sem boleto/tesouraria BR | Exclusivamente vendas cross-border onde PayPal é exigido |
| **PicPay Empresas** | **N2** | ❌ | REST Checkout/Pix In (`developers-business.picpay.com`) | Não | OAuth2 `client_credentials` | Sem API de extrato PJ ou Pix Out | Apenas checkout consumidor PicPay |
| **Stone Conciliação V2** | **N2** | ✅ | `conciliacao.stone.com.br` (`llms.txt` + `agent-skills`) | Não | Basic Auth self-service lojista (`x-user-type: client`) | **Só leitura D+1** (Agenda XML 05h + Pix CSV 03h; sem Cash-Out/Sandbox) | Chave self-service p/ conciliação D+1 + **Pagar.me v5** + **Open Finance** |

### Categoria 4 — Pontes, Agregadores Open Finance, BaaS, VANs e ERPs
Detalhamento completo e catálogo de MCPs/CLIs em [pontes-mcps-e-arquitetura.md](pontes-mcps-e-arquitetura.md).

| Ponte / Infraestrutura | Papel na Arquitetura Agêntica | Cobertura Principal | Superfície Dev / MCP |
| :--- | :--- | :--- | :--- |
| **Pluggy** *(Open Finance / ITP)* | **Ponte universal #1** para ler bancos fechados (Nubank PJ, Caixa, Safra, Itaú, Bradesco, BB) e iniciar Pix ITP / Pix Automático / Smart Transfers | 30+ conectores PF e **PJ** no Brasil (Bacen ITP) | REST + SDKs + `llms.txt` + `pluggyai/agent-skills` + **MCP Docs** (`mcp.pluggy.ai/mcp`) |
| **Belvo** *(Open Finance / ITP)* | Alternativa enterprise LatAm para agregação Open Finance PJ e iniciação Pix / Pix Automático / JSR | Bancos brasileiros via Open Finance Bacen | REST + `llms.txt` + **Developer MCP** (`developers.belvo.com/mcp`) + *Belvo Financial MCP* |
| **Conta Azul** *(ERP Ponte)* | **Atalho #1 em PMEs:** lê extratos já sincronizados dos bancões/Nubank (via Pluggy embutida) e opera AP/AR/NFS-e | Itaú, BB, Bradesco, Santander, Caixa, Nubank, Inter, C6, Cora, BTG, Sicoob, Sicredi | REST v2 + `llms.txt` + **MCP Oficial Operacional OAuth2 por CNPJ** (nativo no Claude) |
| **Omie / Bling / Granatum** *(ERPs)* | Hubs financeiros onde PMEs/BPOs já conciliam CNAB/OFX/Open Finance | Principais bancos PJ brasileiros | APIs REST / JSON-RPC (encapsular em script `python3`; evitar MCP comunitário c/ `app_secret`) |
| **Transfeera** *(Orquestrador Cash-Out)* | **Conta bolsão de Contas a Pagar:** lotes Pix/TED (`/batch`) + validação de CPF/CNPJ da chave (**ContaCerta**) + fila humana de alçada | Liquidação para qualquer banco brasileiro | REST + mTLS + `llms.txt` + **MCP Docs** (`docs.transfeera.dev/mcp`) |
| **Celcoin** *(BaaS / Pag. Contas)* | Varredura automática de **DDA do CNPJ** + pagamento programático de **boletos, concessionárias e tributos** | Rede bancária / CIP / Arrecadação nacional | REST + OAuth2 + mTLS + IP fixo + `llms.txt` + **MCP Docs** |
| **PlugBank / Finnet / Nexxera** *(VANs)* | API única ou switch EDI sobre múltiplos bancões mantendo o dinheiro na conta tradicional do cliente | >40 a >120 bancos brasileiros (Boleto, Pix, Extrato, Pagamentos) | APIs REST unificadas + VAN CNAB 240/400 com aprovação no Internet Banking do cliente |
| **CNAB 240 / OFX Local** *(Script Python)* | **Fallback universal zero-credencial:** agente concilia `.OFX` e gera `.REM` CNAB 240 para upload e assinatura humana no banco | Todos os bancos corporativos e cooperativas FEBRABAN | `python3` puro / `starkbank/febraban-python` / `SispagToolKit` |

---

## 3. Recomendações Práticas: Orison vs Clientes em Campo

### A. Para a Conta Própria da Orison (`controladoria/financeiro`)

1. **Manter o Asaas (`asaas-controladoria`) como motor de Recebíveis, Recorrência
   e NFS-e:** nenhum banco tradicional, banco digital (Stark, Inter, BTG) ou
   gateway global (Stripe) entrega simultaneamente cobrança Pix/Boleto/Cartão,
   emissão nativa de NFS-e municipal e chaves segregadas por capacidade com a
   simplicidade já operacional na Elpis.
2. **Evolução futura de Tesouraria / Conta Bancária PJ / Pagamento de Tributos e
   Cartões da Orison (atenção especial a SLU de sócio único):**
   - **Estágio atual / custo fixo zero:** **Banco Inter PJ (`N4`)** — conta PJ e
     API 100% gratuitas, mTLS self-service, escopo `extrato.read` (10 req/min,
     janela 90d) isolado para conciliação e CLI comunitária Rust `inter-pj-cli`.
     *Regra SLU:* antes de habilitar escopos `.write` de pagamento, rodar teste
     controlado de R$ 0,01 para confirmar retenção `AGUARDANDOAPROVACAO` em
     conta com apenas 1 usuário *Master*.
   - **Escala B2B / engenharia de ponta:** **Stark Bank (`N4+`)** (R$ 1/mês +
     Pix R$ 0,65 in / R$ 0,50 out + **impostos/boletos out a R$ 0**, ECDSA sem
     segredos estáticos e `CostCenter` funcional com **1 único controlador**;
     exige isolar a chave ECDSA `Admin` no script `python3` para expor apenas
     `POST /v2/payment-request` e bloquear `/v2/transfer`) ou **BTG Pactual
     Empresas (`N4+`)** (MCP oficial operacional + garantia arquitetural em SLU:
     toda chamada `banking:payments` nasce obrigatoriamente em `STARTED` para
     aprovação no app).
   - **Se houver necessidade dedicada de múltiplos cartões virtuais para stack de
     SaaS/cloud com conciliação MCP:** **Conta Simples (`N4`)** (isenta a partir
     de R$ 5 mil/mês em fatura, OAuth 2.1 + RFC 9421, 100 req/min, sem webhooks).
   - **Se a Orison abrir faturamento internacional (USD/EUR):** adicionar
     **Stripe (`N5`)** via Restricted Key `rk_` estritamente para *foreign
     billing*, mantendo o doméstico no Asaas.

### B. Playbook Rápido para Loops Financeiros de Clientes (`campo`)

Em implantações de Campo, **não peça ao cliente para trocar o banco principal**.
Escolha o padrão pelo banco, porte e ERP que a conta já opera:

- **Cliente usa Nubank PJ, Stone Conta PJ, Caixa ou Safra:**
  - *Se é PME isolada e já usa Conta Azul (ou Omie/Granatum) conectado ao banco:*
    integrar pelo **ERP-como-Ponte** (Planos Conta Azul R$ 179–799/mês já trazem
    sincronização Pluggy e API v2 sem taxa extra; na Stone, complementar com a
    chave self-service de **Conciliação V2 D+1** em `conciliacao.stone.com.br`).
  - *Em carteira multi-cliente da Orison ou cliente mid-market sem ERP ponte:*
    conectar via **Pluggy** (a partir de R$ 2.500/mês Dados até 500 conexões +
    R$ 500/mês ITP) ou **Belvo** (~US$ 1.000/mês), respeitando as **cotas
    mensais regulatórias do Open Finance por CNPJ+Banco** (`420` saldos, `240`
    extrato 6d, `4–8` histórico 365d -> `HTTP 423 Locked`).
- **Cliente usa Itaú, Banco do Brasil, Sicoob, Sicredi ou Santander:**
  - *Apenas leitura/conciliação rápida:* **Pluggy/Belvo** (evita depender do
    gerente de agência e do e-CNPJ A1 da diretoria no primeiro ciclo).
  - *Loop profundo de cobrança + contas a pagar na própria conta:* homologar a
    API nativa do banco (`N3`/`N3+`) com **duas aplicações separadas** (uma só
    de leitura `extrato` para o agente conciliador; outra de submissão `Sispag` /
    `Multipag` / `Convênio PAG` **obrigatoriamente parametrizada com retenção em
    fila de aprovação humana** no Internet Banking do cliente).
- **Cliente usa Bradesco ou opera 3+ bancões simultaneamente:**
  - Evitar manter múltiplos clientes mTLS + JWS individuais no início: usar
    **Pluggy** (leitura) + **CNAB 240 gerado por script Python** (ou **PlugBank /
    Finnet** em software/tesouraria contínua) ou criar **conta bolsão** na
    **Transfeera / Celcoin / Stark Bank** para o contas a pagar operacional.
- **Cliente usa Stark Bank, Inter PJ ou BTG Empresas:**
  - Integração direta `N4`/`N4+` por adaptador `python3` determinístico com
    credencial `READ` isolada e saídas via fila nativa de aprovação humana.

---

## 4. Ordem de leitura do dossiê

1. **Este índice (`README.md`)**: escala `N5`–`N0`, mapa mestre e árvore de
   decisão Orison vs Campo.
2. [Grandes bancos tradicionais e cooperativas PJ](grandes-bancos-e-cooperativas.md):
   Itaú, Banco do Brasil, Santander, Bradesco, Sicoob, Sicredi, Caixa e Safra.
3. [Bancos digitais PJ, corporate challengers e gestão de despesas B2B](bancos-digitais-e-corporate.md):
   Stark Bank, Banco Inter PJ, BTG Pactual Empresas, Cora, Nubank PJ / NuPay, C6
   Bank PJ, BS2 Empresas, Conta Simples e Clara Brasil.
4. [Gateways, PSPs, subadquirentes e plataformas de billing](gateways-psps-e-billing.md):
   Asaas, Stripe Brasil, Mercado Pago, Efí Bank, Pagar.me, Stone Conta PJ,
   PagBank, PicPay Empresas, PayPal Brasil, AbacatePay, Woovi/OpenPix, Iugu e
   Vindi.
5. [Pontes de conexão, catálogo auditado de MCPs/CLIs e arquitetura](pontes-mcps-e-arquitetura.md):
   Open Finance/ITP (Pluggy, Belvo, Klavi, Lina, Quanto), ERPs ponte (Conta Azul,
   Omie, Bling, Granatum), BaaS/Cash-Out (Transfeera, Celcoin, QI Tech),
   VANs/CNAB, catálogo completo de MCPs/CLIs oficiais vs comunitários e defesa
   contra *prompt injection* financeiro.
6. [Alçadas em contas de sócio único, limites técnicos e tarifas públicas PJ](limites-tarifas-e-alcadas.md):
   fechamento da Rodada 2 — segurança `PROPOSE -> APPROVE` em SLUs, tabela de
   rate-limits/quotas/webhooks/armadilhas HTTP (`429`, `423`, `401`), preços
   públicos de APIs/pontes e simulação econômica por ticket (R$ 50 a R$ 5.000).

---

## 5. Proveniência, evidência e lacunas remanescentes

- **Classificação de evidência nos capítulos:** **[D]** documentação oficial ou
  tabela de preços pública verificada em 08-12-2026; **[E]** inspeção estática
  de código-fonte open-source (incluindo trunk2 do Projeto ACBr rev. 49445,
  repositórios GitHub, npm/PyPI e testes HTTP/DNS); **[I]** inferência
  arquitetural; **[N]** restrito a contrato comercial fechado ou área logada.
- **Lacunas fechadas na Rodada 2:** regras de retenção em conta unipessoal (SLU);
  cotas mensais do Open Finance PJ (`HTTP 423`), rate-limits do Asaas (`25k/12h`,
  `50 GET`), Inter (`10/min` extrato), AbacatePay, Woovi, Conta Simples e Clara
  (`HTTP 401` no burst); endpoints e mTLS self-service do C6 (`baas-api.c6bank.info`);
  permanência do `SIBAR` SOAP para Boleto Híbrido v3.2 na Caixa; API REST de
  Cobrança do Safra (`api.safranegocios.com.br`); portal ativo de Conciliação D+1
  da Stone (`conciliacao.stone.com.br`); `POST /v1/payouts` com Ed25519 no
  Mercado Pago; e tabelas públicas de tarifas PJ/API e preços da Pluggy/Belvo.
- **Núcleo residual genuinamente sob contrato/área logada (`[N]`):**
  1. Paths REST literais de Saldo/Extrato e Agendamento/DDA do C6 Bank atrás do
     WAF de `developers.c6bank.com.br` (não implementados no ACBr);
  2. Especificação fechada de Pix/Extrato corporativo do Safra e tabelas
     unitárias negociadas sob proposta comercial (Safra PJ, Mercado Pago Payouts,
     Transfeera, PlugBank TecnoSpeed e pacotes Cash Management dos grandes bancos);
  3. Confirmação empírica de retenção `AGUARDANDOAPROVACAO` no Banco Inter PJ
     quando a chamada `.write` parte da credencial do único usuário *Master* sem
     segundo aprovador (exige teste real de R$ 0,01 na conta).
- **Notas brutas e relatórios de Workers (fora do git, preservados para
  auditoria):**
  - Notas de pesquisa (Rodadas 1 e 2):
    `/home/nobelhenrique/.local/state/deep-research/bancos-agentes-brasil/notas/`
    (`01` a `05`).
  - Cinco handoffs AGY revisados e aceitos: `261208-161118-agy` (*incumbent banks
    br*), `261208-161125-agy` (*digital banks br*), `261208-161130-agy` (*gateways
    mcp baas*), `261208-164120-agy` (*solo approval rules*) e
    `261208-164127-agy` (*closed bank specs*).
