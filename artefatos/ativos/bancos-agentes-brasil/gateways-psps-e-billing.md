# Gateways, PSPs, subadquirentes e plataformas de billing no Brasil

Mapa técnico de conectividade programática de 13 plataformas de pagamento,
contas de pagamento PJ e faturamento recorrente usadas no Brasil, verificado em
08-12-2026 contra o baseline operacional da Orison (`asaas-controladoria`).

**Legenda de evidência:** **[D]** documentação oficial publicada · **[E]**
repositório ou pacote público inspecionado · **[I]** inferência analítica ·
**[N]** não localizado em documentação pública aberta.

---

## 1. O paradoxo global vs doméstico no Brasil

1. **Maturidade agêntica global ≠ suficiência operacional no Brasil [D][I]:**
   **Stripe** e **PayPal** possuem os ecossistemas MCP/CLI globais mais maduros,
   mas **não substituem uma conta PJ ou PSP brasileiro** — nenhum dos dois emite
   NFS-e municipal brasileira nativamente, nenhum oferece conta corrente PJ no
   Brasil para pagar boletos/DARF/concessionárias (*Stripe Treasury* é exclusivo
   dos EUA) e a **Stripe Brasil não suporta parcelamento local em cartão de
   crédito nem Pix Automático** **[D]**.
2. **Por que o Asaas permanece o benchmark B2B doméstico (`N4+`):** entre as 13
   plataformas avaliadas, o **Asaas** continua sendo o único PSP self-service
   que reúne na mesma API REST v3: **chaves granulares por recurso**
   (`READ`/`READ_WRITE`, como usado pelas três chaves do binding
   `asaas-controladoria`), **Pix/Pix Automático + Boleto + Cartão + Assinaturas
   + Split**, **emissão nativa de NFS-e municipal** e **dupla trava de saída**
   (Token OTP de Ações Críticas + **Webhook síncrono de Validação de Saque**
   `APPROVED`/`REFUSED`) **[D][I]**.
3. **Três destaques nacionais AI-Native / Dev-First em 2026:**
   - **Efí Bank (`N5-`):** cobertura bancária/PSP completa (Pix In/Out,
     Bolix, Cartão, Recorrência, Split, **Pagamento de Contas**, Open Finance
     ITP e Extratos) com mTLS + escopos granulares por app e **Servidor MCP
     Oficial Operacional** (`efipay/mcp-server-efi`) **[D][E]**.
   - **Woovi / OpenPix (`N5-`):** especialista Pix-first (REST + GraphQL +
     `llms.txt` + **MCP Oficial Operacional OAuth** `mcp.woovi.com/mcp`) com
     separação arquitetural nativa em duas etapas para Pix Out
     (`POST /api/v1/payment` separado de `POST /api/v1/payment/approve`) **[D]**.
   - **AbacatePay (`N5-`):** stack dev-first enxuta para SaaS/Pix/Cartão 12x com
     chaves v2 de escopos imutáveis, `llms.txt`, **CLI oficial em Go**
     (`abacatepay-cli`) e **MCP Oficial Operacional** (`abacatepay-mcp`) **[D][E]**.

---

## 2. Matriz comparativa técnica

| Plataforma | Nível Elpis | `llms.txt` | Pix In / Out (+Pix Auto) | Boleto / Cartão / Recorrência / Split | NFS-e nativa | Granularidade de credencial | Trava humana / governança de saída | MCP / CLI Oficial |
| :--- | :---: | :---: | :--- | :--- | :---: | :--- | :--- | :--- |
| **Asaas** *(Baseline Elpis)* | **N4+** | ✅ **[D]** | In / Out (+Pix Auto) **[D]** | Sim / Sim / Sim / Sim **[D]** | **Sim** **[D]** | **Alta:** `READ` / `READ_WRITE` por recurso (até 10 chaves) **[D]** | OTP Ações Críticas + **Webhook Validação de Saque** (`APPROVED`/`REFUSED`) **[D]** | MCP Docs (`docs.asaas.com/mcp`); sem CLI oficial **[D][N]** |
| **Efí Bank** *(ex-Gerencianet)* | **N5-** | ❌ **[N]** | In / Out (+Pix Auto/Biom.) **[D]** | Bolix / Sim / Sim / Sim (+**Pag. Contas**) **[D]** | Não **[N]** | **Alta:** OAuth2 + mTLS + escopos finos por app (`pix.send`, `.read`) **[D]** | Escopos segregados + mTLS + limites de conta (sem fila 2 etapas) **[D][N]** | **MCP Operacional** (`efipay/mcp-server-efi`) **[E]** |
| **Woovi / OpenPix** | **N5-** | ✅ **[D]** | **In / Out** (+Pix Auto) **[D]** | Foco Pix / Split + Subcontas **[D]** | Não **[N]** | **Alta:** AppID + OAuth escopado no MCP **[D]** | **Nativo 2 etapas:** `/payment` separado de `/payment/approve` **[D]** | **MCP Operacional** (`mcp.woovi.com/mcp`) **[D]** |
| **AbacatePay** | **N5-** | ✅ **[D]** | In / Out (`/pix/send` + saque) **[D]** | Sim / Sim (12x) / Sim (+Pix Auto) / Sim **[D]** | Não (webhook) **[D]** | **Alta:** chaves v2 (`abc_prod_`) com escopos imutáveis **[D]** | Saque padrão restrito ao mesmo CNPJ + 2FA/KYC **[D]** | **MCP Operacional** (`abacatepay-mcp`) + Docs MCP + **CLI Go** **[D][E]** |
| **Stripe Brasil** | **N5** *(Global)* / **N3** *(Local)* | ✅ **[D]** | In T+2 (s/ Pix Auto) / **Sem Out** **[D]** | Sim / **Sem parcelamento BR** / Sim / Connect **[D]** | Não (apps) **[D]** | **Altíssima:** Restricted Keys **`rk_live_`** R/W/None por recurso **[D]** | Repasse diário automático p/ conta titular; confirmação humana em risco **[D]** | **MCP Operacional** (`mcp.stripe.com`) + **Stripe CLI** (`stripe/ai`) **[D][E]** |
| **Iugu** | **N4+** | ✅ **[D]** | In (+Pix Auto) / Saque titular **[D]** | Sim / Sim / Sim / Sim (Subcontas) **[D]** | Não (parceiros) **[D]** | Média-Alta: tokens `live`/`test`/`master`/`user` (rotação 90d) **[D]** | Circuitos de aprovação humana no Console e `@iugu/cli` **[D]** | **MCP Oficial** (`mcp.console.iugu.com/mcp`) + **CLI** (`@iugu/cli`) **[D][E]** |
| **Mercado Pago** | **N4** | ✅ **[D]** | In / **Out (`POST /v1/payouts` c/ Ed25519)** **[D]** | Sim / Sim / Sim / Sim (1:1 OAuth) **[D]** | Não **[N]** | Média: Bearer + OAuth2 + **Ed25519 em Payouts** **[D]** | Payouts em prod exige envio da chave pública Ed25519 à equipe de Integrações **[D]** | **MCP Oficial Dev/Sandbox** (`mcp.mercadopago.com/mcp`) + **CLI** (`mpcli`) **[D][E]** |
| **Vindi** | **N4-** *(Billing)* | ✅ **[D]** | In (+Pix Recorrente) / **Não** **[D]** | Bolepix / Sim (3DS) / Sim / Sim **[D]** | Integração/Consulta **[D]** | Baixa na REST v1 (Basic Auth); **Alta no MCP V0** (15 tools *read-only*) **[D]** | N/A (puro billing/cobrança, não movimenta caixa) **[I]** | **MCP V0 Read-Only** (piloto) + MCP Docs **[D]** |
| **Pagar.me (v5)** | **N3+** *(Gateway)* | ✅ **[D]** | In / Saque recebedor **[D]** | Sim / Sim / Sim / **Split avançado** **[D]** | Não **[N]** | Baixa: Basic Auth `sk_live_` sem escopos por rota **[D][N]** | Repasse restrito ao domicílio bancário do `recipient` **[D]** | MCP Docs (`docs.pagar.me/mcp`) **[D]** |
| **PagBank (PagSeguro)** | **N3** | ✅ **[D]** | In / Payout sob liberação **[D]** | Sim / Sim (3DS) / Sim / Sim (+EDI D-1) **[D]** | Não **[N]** | Média-Alta: Bearer + OAuth Connect + mTLS Pix **[D]** | API de Transferência/Payout exige aprovação comercial prévia **[D]** | MCP Docs (`developer.pagbank.com.br/mcp`) **[D]** |
| **PayPal Brasil** | **N3-** *(Cross-border)* | ✅ **[D]** | In (Balance Biz) / Limitado **[D]** | Lim. / Sim / Sim / Sim **[D]** | Não **[N]** | Média-Alta: OAuth2 scopes **[D]** | Motores rígidos de retenção/compliance + saque p/ conta titular **[D]** | **MCP Operacional** (`mcp.paypal.com/mcp`) + **Agent Toolkit** **[D][E]** |
| **PicPay Empresas** | **N2** | ❌ **[N]** | In (e-commerce) / **Sem Out API** **[D][N]** | Lim. / Card on File / Recorrência **[D]** | Não **[N]** | Média: OAuth2 `client_credentials` **[D]** | Apenas checkout; conta PJ/Cofrinhos restrita ao app mobile **[D][N]** | Nenhum localizado **[N]** |
| **Stone Conciliação V2** *(ex-OpenBank)* | **N2** *(Read-only D+1)* | ✅ (`conciliacao.stone.com.br`) **[D]** | **Sem Cash-In/Out API** (só CSV Pix D+1 + XML Agenda D+1) **[D]** | Via Pagar.me (gateway) **[D]** | Não **[N]** | **Lojista:** Basic Auth self-service (`x-user-type: client`) · **Parceiro:** OAuth2 + AES **[D]** | Estritamente *read-only* (sem Sandbox e sem movimentação bancária) **[D]** | `llms.txt` + `/.well-known/agent-skills/index.json` **[D][E]** |

---

## 3. Notas críticas por plataforma

### 3.1. Asaas (`N4+` — Referência atual da Elpis)

- **Novidades verificadas em 08-12-2026:** o portal publica `llms.txt` modular
  ([docs.asaas.com/llms.txt](https://docs.asaas.com/llms.txt)), páginas `.md`
  limpas e **MCP oficial de documentação** em `https://docs.asaas.com/mcp` **[D]**.
  Chaves de API sem uso agora desativam em 3 meses e expiram em 6 meses (limite
  de 10 chaves ativas; omissão de `permissions` na criação gera `READ_WRITE`
  total — validar sempre escopos explícitos) **[D]**.
- **Evolução possível para a Elpis:** caso a Orison venha a automatizar contas a
  pagar ou transferências no Asaas no futuro, o **Webhook de Validação de Saque**
  (POST síncrono ~5s após a intenção, exigindo `APPROVED`/`REFUSED` ou cancelando
  em 3 falhas) casa diretamente com o mecanismo de concessão por digest já usado
  em `scripts/controladoria/asaas.py` **[D][I]**. Evitar os MCPs comunitários
  (`@codespar/mcp-asaas`, `theYahia/asaas-mcp`): o adaptador determinístico da
  Elpis já oferece isolamento de chaves e reconciliação superiores **[E][I]**.

### 3.2. Efí Bank (`N5-` — Principal candidato nacional com Pagamento de Contas + MCP oficial)

- **Diferenciais:** além de Pix (`Cob`, `CobV`, `pix.send` idempotente via
  `PUT /v3/gn/pix/:idEnvio`, Pix Automático e Pix Biometria) e Bolix/Cartão/Split,
  oferece **API de Pagamento de Contas** (liquidação de boletos/consumo), **API
  Extratos** e **Open Finance ITP** **[D]**.
- **MCP Oficial (`efipay/mcp-server-efi` v1.0.2):** único banco/IP brasileiro
  com servidor MCP `stdio` oficial cobrindo Pix, Cobranças, Pagamento de Contas
  e Extratos sobre mTLS (`.p12`) **[E]**. *Adequação à Elpis:* a documentação
  sugere `npx -y mcp-server-efi`, proibido pelo `AGENTS.md`; na Elpis, deve ser
  instalado com versão fixada localmente ou substituído por script `python3`
  sobre o SDK oficial Python (`efipay`), segregando uma aplicação *read-only* e
  sem jamais habilitar `pix.send` sem barreira de concessão **[D][E][I]**.

### 3.3. Woovi / OpenPix (`N5-`) e AbacatePay (`N5-`)

- **Woovi:** arquitetada para operações intensivas em Pix, subcontas e split. O
  par `POST /api/v1/payment` (cria rascunho) + `POST /api/v1/payment/approve`
  (liquida por `correlationID`, desde que `autoApprove` permaneça `false`) é um
  dos desenhos mais limpos do mercado para separar o agente propositor do
  autorizador **[D][I]**. Conta com MCP operacional remoto OAuth
  (`https://mcp.woovi.com/mcp`) e repositório oficial `woovibr/woovi-prompts`
  **[D][E]**.
- **AbacatePay:** excelente para produtos SaaS/micro-SaaS que buscam integração
  rápida de cobrança Pix (taxa fixa baixa, ex.: R$ 0,80), Pix Automático, Boleto
  e Cartão até 12x **[D]**. Oferece chaves v2 (`abc_prod_`, `abc_dev_`) com
  permissões granulares imutáveis (`CHECKOUT:READ` vs `CHECKOUT:CREATE`), CLI
  oficial em Go (`AbacatePay/abacatepay-cli` com keyring do SO e *webhook
  forwarding*) e MCP operacional oficial (`AbacatePay/abacatepay-mcp`) **[D][E]**.
  Saque padrão fica travado para chave Pix do mesmo CNPJ **[D]**.

### 3.4. Stripe Brasil (`N5` global / `N3` local) e PayPal Brasil (`N3-`)

- **Stripe:** depreciou oficialmente os pacotes locais `@stripe/agent-toolkit`,
  `@stripe/mcp` e `stripe-agent-toolkit` em novembro de 2026, consolidando tudo
  no **Stripe MCP Server remoto (`https://mcp.stripe.com`)** e na **Stripe CLI**
  (`stripe agent setup`), governados por **Restricted API Keys (`rk_live_` /
  `rk_test_`)** **[D][E]**. Excelente quando a Orison ou um cliente faturar
  internacionalmente (USD/EUR) ou cartão à vista, mas exige complemento local
  para **parcelamento brasileiro**, **Pix Automático**, **NFS-e municipal** e
  **tesouraria/contas a pagar PJ** (além de impor liquidação T+2 no Pix/Boleto e
  T+30 no cartão nacional com repasse exclusivamente diário) **[D]**.
- **PayPal:** mantém MCP remoto oficial (`https://mcp.paypal.com/mcp`) e
  `@paypal/agent-toolkit` (`v1.11.0`) ativos **[D][E]**, mas só se justifica em
  recebimentos cross-border específicos, devido à falta de boleto/tesouraria PJ
  local e risco de travas automáticas de compliance em fluxos automatizados **[D][I]**.

### 3.5. Stone vs Pagar.me (`N3+` gateway / `N2` conciliação D+1 self-service)

- **Separação obrigatória em Campo:** o **Pagar.me API v5** (`docs.pagar.me`,
  com `llms.txt` e MCP de docs) é maduro e aberto para gateway, recorrência e
  split complexo (atenção: chave `sk_live_` Basic Auth não tem escopos granulares
  — encapsular em script somente leitura para conciliação) **[D][I]**.
- **Descoberta da Rodada 2 — Portal `conciliacao.stone.com.br`:** enquanto
  `docs.openbank.stone.com.br` e `developers.stone.com.br` saíram do ar e
  `docs.stone.com.br` virou site institucional de RI, a Stone mantém ativa a
  **API de Conciliação V2** em [conciliacao.stone.com.br](https://conciliacao.stone.com.br)
  (com `llms.txt` e `/.well-known/agent-skills/index.json`) sobre o host
  `https://conciliation.stone.com.br` **[D][E]**. Ela é **self-service para o
  próprio lojista** (*Portal Stone > Perfil > Chaves de Autenticação > API de
  Conciliação Stone*, Basic Auth + `x-user-type: client`) e expõe **apenas
  leitura D+1**: Extrato da Agenda em XML (após 05:00) e conciliação Pix V2 por
  CPF/CNPJ em CSV assíncrono via webhook (após 03:00; V1 encerrada em
  23-03-2026), sem Sandbox e sem qualquer API pública de Pix Out ou pagamento de
  contas (para extrato de conta corrente em tempo real, seguir via **Open
  Finance**) **[D][I]**.

### 3.6. Mercado Pago (`N4`), Iugu (`N4+`), Vindi (`N4-`), PagBank (`N3`) e PicPay (`N2`)

- **Iugu:** modernizou fortemente sua superfície para agentes com o **MCP
  oficial `https://mcp.console.iugu.com/mcp`** e a CLI open-source **`@iugu/cli`**
  (`iugu agent setup`, saída `--json`, circuitos de aprovação humana e rotação de
  tokens a cada 90 dias), sendo forte em billing B2B, Pix Automático e subcontas
  **[D][E]**.
- **Vindi:** referência em faturamento recorrente B2B; lançou em outubro de 2026
  o piloto **MCP Vindi V0** com **15 tools estritamente somente leitura**
  (`list_*`/`get_*`), ideal para agentes de suporte/conciliação sem risco de
  mutação **[D]**.
- **Mercado Pago (incluindo `Payouts API`):** oferece `llms.txt`, CLI oficial
  **`mpcli`** e **MCP oficial `https://mcp.mercadopago.com/mcp`** (+ plugin
  Claude Code) **[D][E]**. A segunda rodada confirmou a existência da **API
  oficial de Payouts no Brasil** (`POST https://api.mercadopago.com/v1/payouts`,
  lotes de até 1.000 transferências Pix em `BRL` com `X-Idempotency-Key` e
  cancelamento com ≥ 12h): testes são self-service (`X-test-token: true`), mas a
  **ativação em produção exige assinatura Ed25519 por requisição (`X-signature`)
  com registro manual da chave pública junto à equipe de Integrações** **[D]**.
- **PagBank:** boa cobertura de adquirirência, Pix, Split e conciliação **EDI
  D-1** (`llms.txt` + MCP de docs), mas a API de Transferência/Payout exige
  liberação comercial especial **[D]**.
- **PicPay Empresas:** restrito a checkout/Pix Cash-In de e-commerce
  (`developers-business.picpay.com`), sem API pública de extrato PJ, Pix Out,
  pagamento de contas ou MCP/CLI **[D][N]**.
