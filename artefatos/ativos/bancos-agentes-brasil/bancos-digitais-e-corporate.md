# Bancos digitais PJ, corporate challengers e gestão de despesas B2B

Mapa técnico de conectividade programática dos bancos digitais empresariais,
challengers corporativos e plataformas de cartões/despesas B2B usados no Brasil,
verificado em 08-12-2026.

**Legenda de evidência:** **[D]** documentação oficial publicada · **[E]**
repositório ou pacote público inspecionado · **[I]** inferência analítica ·
**[N]** não localizado em documentação pública aberta.

---

## 1. Visão transversal da categoria

Esta categoria concentra tanto os **melhores candidatos a conta bancária PJ
programável do Brasil** (superando os bancões em DX, self-service e ausência de
e-CNPJ ICP-Brasil) quanto a **maior armadilha do mercado PME** (o **Nubank PJ**,
amplamente usado por empresas brasileiras, porém completamente fechado para
automação direta de conta corrente) **[D][I]**:

1. **A tríade principal de Banking PJ programável:**
   - **Stark Bank (`N4+`):** melhor engenharia de API e SDKs do país (ECDSA
     `secp256k1` sem segredo compartilhado, OpenAPI 3.1, `llms.txt`, 9 SDKs
     oficiais, `PaymentRequest` por centro de custo e pagamento de DARF sem
     código de barras a R$ 0), sob modelo *pay-as-you-go* por transação **[D][E]**.
   - **Banco Inter PJ (`N4`):** melhor opção **custo zero e 100% self-service**
     para PMEs (mTLS gerado no painel, 20+ escopos OAuth2 `.read`/`.write`,
     alçadas de aprovação no IBPJ, BolePix V3, DARF e ótimo ecossistema
     comunitário com `inter-pj-cli` em Rust e `inter-mcp-server`) **[D][E]**.
   - **BTG Pactual Empresas (`N4+`):** único banco corporativo brasileiro com
     **Servidor MCP Oficial Operacional** (`mcp.empresas.btgpactual.com/mcp`)
     sobre OAuth2 BTG Id, escopos `.readonly` e arquitetura onde **toda saída de
     caixa via API/MCP nasce obrigatoriamente como iniciação pendente de
     aprovação humana** no app/IB **[D]**.
2. **Especialistas em cartões corporativos virtuais e despesas (`N4`):**
   **Conta Simples** e **Clara Brasil** lideram na camada agêntica de despesas,
   ambas com **dois servidores MCP oficiais** (Docs + Operacional OAuth) e
   emissão/controle de cartões virtuais (VCN), servindo como complemento
   cirúrgico de cartões para SaaS/cloud/mídia paga **[D]**.

---

## 2. Matriz comparativa técnica

| Instituição | Nível Elpis | Portal / `llms.txt` / OpenAPI | Autenticação | Escopos `READ` separados de `WRITE` | Fila `PROPOSE -> APPROVE` via API | Custo de conta / API | SDK / CLI / MCP Oficial |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **Stark Bank** | **N4+** | [docs.starkbank.com](https://docs.starkbank.com) · `llms.txt` ✅ · OpenAPI 3.1 ✅ **[D]** | **ECDSA `secp256k1`** por request + IP allowlist em `Admin` **[D]** | Parcial por `Project` (`Financial` vs `Admin`) + Centros de Custo **[D]** | **Sim (nativo):** `POST /payment-request` por `CostCenter` **[D]** | Conta R$ 0, Workspace R$ 1/mês; tarifa por Pix (R$ 0,50) / Boleto (R$ 2,15); Impostos/Boletos out R$ 0 **[D]** | **9 SDKs oficiais**; sem CLI/MCP oficial (`claude-plugin` vazio) **[D][E]** |
| **BTG Pactual Empresas** | **N4+** | [developers.empresas.btgpactual.com](https://developers.empresas.btgpactual.com) · `llms.txt` ❌ · OpenAPI ✅ **[D]** | OAuth2 / OIDC (**BTG Id** `Authorization Code`) **[D]** | **Sim:** variantes `.readonly` por domínio (`accounts.readonly`, etc.) **[D]** | **Sim (obrigatório):** toda escrita de pagamento cria *iniciação* (`STARTED`) p/ aprovar no app/IB **[D]** | Portal/sandbox R$ 0; tarifas do pacote PJ BTG **[D]** | **MCP Oficial Operacional** (`mcp.empresas.btgpactual.com/mcp`) **[D]** |
| **Banco Inter PJ** | **N4** | [developers.inter.co](https://developers.inter.co) · `llms.txt` ❌ · Swagger ✅ **[D]** | OAuth2 `client_credentials` + **mTLS self-service** no IBPJ **[D]** | **Sim (excelente):** 20+ escopos (`extrato.read` isolado de `.write`) **[D]** | **Sim (configurável):** alçada no IBPJ retém c/ `tipoRetorno: APROVACAO` **[D]** | **R$ 0/mês** (conta, API e Pix padrão gratuitos) **[D]** | 4 SDKs oficiais + **MCP Oficial Dev/Sandbox** (+ `inter-pj-cli` Rust comunitária) **[D][E]** |
| **Conta Simples** | **N4** *(Despesas)* | [developers.contasimples.com](https://developers.contasimples.com) · `llms.txt` ✅ **[D]** | OAuth2 + **Assinatura HTTP RFC 9421** p/ escopos sensíveis **[D]** | **Sim:** 1 escopo imutável por rota **[D]** | API/MCP **sem Cash-Out** (risco zero de transferência; cartões/conciliação) **[D]** | R$ 49,90/mês (isenta c/ fatura ≥ R$ 5.000) **[D]** | **2 MCPs Oficiais:** Docs + Operacional (`mcp.contasimples.com/mcp`, OAuth 2.1 PKCE) **[D]** |
| **Clara (Brasil)** | **N4** *(Despesas)* | [developers.clara.team](https://developers.clara.team) · `llms-full.txt` ✅ · OpenAPI 3.1 ✅ **[D]** | **mTLS (Clara CA)** + OAuth2 Auth0 (validade 360d) **[D]** | **Sim:** `read:*` e `write:*` separados por projeto **[D]** | Pix/Boleto out v3/v2 ativos; fila manual explícita `[N]` (MCP Beta sem Cash-Out) **[D][N]** | Trial 500 reqs; **API contínua exige Pro R$ 999/mês** (2.000 reqs/mês); MCP Beta grátis **[D]** | **2 MCPs Oficiais:** Docs + Operacional Beta (`br.clara.team/mcp`, OAuth) **[D]** |
| **Cora** | **N3+** | [developers.cora.com.br](https://developers.cora.com.br) · `llms.txt` ✅ · `.md` ✅ **[D]** | Direta: OAuth2 + **mTLS self-service** · Parceria: OAuth2 + IP fixo **[D]** | Parceria: 4 escopos · Direta: token único da conta `[N]` **[D]** | **Sim (obrigatório):** boleto/DARF/GPS/TED iniciados (`INITIATED`) exigem app; **sem Pix Out API** **[D]** | Exige **Cora Pro (R$ 44,90/mês)** + Pix API R$ 0,50 / Boleto R$ 1,70 / NFS-e R$ 0,49 **[D]** | Nenhum oficial **[D][N]** |
| **C6 Bank PJ** | **N3+** | [developers.c6bank.com.br](https://developers.c6bank.com.br) (WAF 403) · `baas-api.c6bank.info` **[D][E]** | OAuth2 (`POST /v1/auth`) + **mTLS self-service gerado no Web Banking C6** (s/ e-CNPJ A1) **[D][E]** | Seleção modular por chave no Web Banking PJ (Boleto/BolePix, Pix, Extrato, Checkout) **[D]** | Suporta lotes/agendamentos sujeitos à alçada PJ **[D]** | **Self-service p/ gerar chave/certificado no Web Banking PJ** + tarifas da conta **[D]** | Nenhum oficial (`@codespar/mcp-c6` depreciado/DNS morto) **[E][N]** |
| **BS2 Empresas** | **N3-** | [devs.bs2.com](https://devs.bs2.com) · `llms.txt` ✅ (76 KB) **[D]** | OAuth2 + **IP fixo obrigatório** + `User-Agent` dedicado **[D]** | Seleção de APIs contratadas por aplicação (`Scope`) **[D]** | Confirmação programática em 2 passos; fila humana no app `[N]` **[D][N]** | **Não self-service:** homologação por e-mail e aprovação comercial **[D]** | Nenhum oficial ou comunitário **[N]** |
| **Nubank PJ** *(Nu Empresas)* | **N1** *(NuPay: N2)* | **Conta PJ: sem API** **[D]** · NuPay: [docs.nupaybusiness.com.br](https://docs.nupaybusiness.com.br) **[D]** | Conta PJ: N/A · NuPay: Merchant Key/Token + IP fixo + JWK **[D]** | Conta PJ: N/A · NuPay: 3 perfis via suporte **[D]** | Conta PJ: apenas via ITP Open Finance no app Nubank **[D][I]** | Conta PJ gratuita s/ API; NuPay restrito a e-commerces contratados **[D]** | Nenhum oficial; `pynubank` **bloqueado desde ago/2023** (biometria facial) **[E]** |

---

## 3. Análise detalhada e encaixe na Elpis

### 3.1. Stark Bank — Padrão ouro de engenharia de tesouraria B2B (`N4+`)

- **Por que se destaca:** banco regulado pelo Bacen construído como plataforma
  de API desde a origem. Oferece Sandbox byte-idêntico à produção
  (`sandbox.api.starkbank.com`), OpenAPI 3.1 pública, `llms.txt` técnico e
  comercial, 9 SDKs oficiais atualizados até dezembro de 2026 e webhooks
  assinados via ECDSA com histórico e replay (`EventAttempt`) **[D][E]**.
- **Cobertura completa de tesouraria:** saldo/extrato com cursor, Pix Invoice,
  Pix Automático (`InvoicePullSubscription`), Boleto, Split, Cartão (adquirência
  e **emissão programática de Cartões Corporativos virtuais** com regras de MCC
  e teto via `CorporateCard`/`CorporateRule`), Pix/TED out, boletos, contas de
  consumo e **DARF com ou sem código de barras (`DarfPayment`)** **[D]**. Não
  emite NFS-e municipal na API bancária **[N]**.
- **Padrão Elpis `PROPOSE -> APPROVE` (inclusive em SLU de sócio único):** o
  recurso nativo **`PaymentRequest`** encapsula qualquer pagamento ou imposto
  dentro de um `CostCenter`, que aceita **1 único controlador humano** e regra a
  partir de R$ 0,01 (como a chamada entra com `'type': 'project'`, não colide
  com bloqueio de auto-aprovação) **[D]**. **Ressalva crítica de `DC-GA-098`:**
  um `Project` ECDSA só possui os perfis `Financeiro` (leitura/cobrança) e
  `Administrador` (acesso total, permitindo chamar `/v2/transfer` direto) **[D]**.
  Portanto, a chave ECDSA `Administrador` deve ficar isolada no adaptador
  `python3` via `secret-run`, expondo ao agente exclusivamente a operação de
  criar `PaymentRequest` **[I]**.
- **Atenção de auditoria:** o pacote comunitário `@codespar/mcp-stark-bank`
  (v0.2.2) usa `Authorization: Bearer` em vez de ECDSA `secp256k1` e **não
  funciona contra a API real** **[E]**. Webhooks têm apenas 3 retries (5m, 30m,
  2h), devendo ser complementados por Event Polling (`GET /v2/event?isDelivered=false`) **[D]**.

### 3.2. Banco Inter PJ — Melhor conta PJ gratuita self-service (`N4`)

- **Por que se destaca para a Orison e PMEs em Campo:** qualquer empresa com
  conta Inter Empresas (R$ 0/mês) gera o certificado mTLS (`.crt`/`.key`) e
  credenciais OAuth2 em minutos no painel web, sem gerente e sem comprar e-CNPJ
  A1 **[D]**.
- **Credential Ceiling (`DC-GA-098`):** granularidade de mais de 20 escopos
  independentes — `extrato.read` para leitura pura; `boleto-cobranca.*` e
  `cob.*`/`cobv.*` para recebíveis (BolePix V3; a V2 foi encerrada em
  04-05-2026); `pagamento-pix.write`, `pagamento-boleto.write`,
  `pagamento-darf.write` e `pagamento-lote.write` para saídas **[D]**.
- **Governança de saída e limites:** ativando *Gestão de Aprovações* no IBPJ,
  chamadas de pagamento retornam `tipoRetorno: APROVACAO` (`AGUARDANDOAPROVACAO`)
  e aguardam autorização no Super App / IBPJ com disparo de `webhook-banking`
  **[D]**. *Atenção em SLU (1 sócio):* a documentação aberta não confirma se a
  alçada retém chamadas da chave emitida pelo próprio *Master* quando não há 2º
  usuário — validar com teste controlado de R$ 0,01 antes de ativar escopos
  `.write` **[N][I]**. Rate limit rígido de **10 req/min** em `extrato`/`saldo`
  (janela máx. 90 dias) e **120 req/min** em emissão de cobranças **[D]**.
- **Ecossistema pronto para estudo/uso:** além do MCP oficial de
  documentação/sandbox (`cdpj-sandbox.partners.uatinter.co/mcp/v1/mcp`), destacam-se
  na comunidade a CLI determinística em Rust
  [edusouza/inter-pj-cli](https://github.com/edusouza/inter-pj-cli) (v0.6.2,
  comandos JSON/OFX/PDF, teto por operação) e o servidor
  [gustavomelloweb/inter-mcp-server](https://github.com/gustavomelloweb/inter-mcp-server)
  (somente leitura por padrão, sem tools de Pix Out/TED) **[D][E]**.

### 3.3. BTG Pactual Empresas — MCP operacional oficial e segurança por design (`N4+`)

- **Cobertura PJ:** Saldo/extrato, leitura de cartões PJ, DDA com webhooks,
  Cobranças (boleto híbrido, Pix `DUE_DATE_QRCODE`, Pix Automático jornadas 1–4,
  Link de Pagamento e Split restrito a boleto) e Pagamentos/Transferências
  (Pix, TED, boletos, concessionárias/tributos com barra, Folha e PagFor) **[D]**.
- **Trava estrutural contra liquidação autônoma:** na API e no MCP do BTG
  Empresas, **nenhuma requisição de pagamento move dinheiro instantaneamente** —
  ela sempre cria uma *iniciação de pagamento* (`STARTED`) que exige aprovação
  pelos representantes legais no app BTG Empresas ou Internet Banking **[D]**.
- **Servidor MCP Oficial (`https://mcp.empresas.btgpactual.com/mcp`):** exige
  aplicativo aprovado `MCP-BTG-EMPRESAS-{CNPJ}` e token delegado **BTG Id
  (`Authorization Code`)**, aplicando confirmação dupla contra *prompt
  injection* (resumo explícito no chat + aprovação bancária no app) **[D]**. A
  própria documentação orienta usar o MCP apenas com humano presente e a API
  REST (com escopos `.readonly` segregados) para rotinas automatizadas em
  background **[D]**.

### 3.4. Cora — Boa para recebíveis/impostos com aprovação, mas sem Pix Out (`N3+`)

- **O que resolve bem:** documentação com `llms.txt` e `.md`, mTLS self-service
  no plano **Cora Pro** (R$ 44,90/mês), Boletos v2 híbridos, Pix Cobrança v2,
  **API de NFS-e municipal (beta)** e iniciação de pagamento de boletos, TED,
  **DARF e GPS sem código de barras**, todos retidos obrigatoriamente (`INITIATED`)
  para aprovação humana no celular **[D]**.
- **Limitações decisivas:** (1) na Integração Direta não há segregação de
  escopos por token (apenas na modalidade *Parceria Cora* para ERPs/BPOs, que
  passou a exigir IP fixo em 04-12-2026); (2) **não possui API de transferência
  Pix (Pix Cash-Out)** em dezembro de 2026 **[D]**.

### 3.5. Nubank PJ (Nu Empresas vs NuPay) — A realidade técnica (`N1`)

- **Nu Empresas (conta corrente PJ):** **não possui API pública nem portal de
  desenvolvedores** para correntistas consultarem extrato, emitirem cobranças ou
  enviarem Pix **[D]**.
- **Proibição de wrappers não oficiais (`N0`):** bibliotecas de engenharia
  reversa como [andreroggeri/pynubank](https://github.com/andreroggeri/pynubank)
  e `Astrocoders/nubank-api` estão **mortas e bloqueadas desde agosto de 2023**
  pela exigência de biometria facial no app, violam os Termos de Uso e causam
  bloqueio preventivo da conta PJ por 72h+ **[E]**. Seguindo a mesma diretriz
  aplicada ao WhatsApp na Elpis, rotas não oficiais são descartadas **[I]**.
- **NuPay for Business (`N2`):** é exclusivamente checkout de e-commerce para
  médios/grandes lojistas contratados (com IP fixo obrigatório), sem acesso à
  conta corrente PJ **[D]**.
- **Caminhos válidos para clientes com Nubank PJ:**
  1. **Open Finance Brasil via agregador/ITP regulado (Pluggy ou Belvo):** lê
     saldo, extrato e fatura PJ com consentimento oficial e inicia Pix via ITP
     com aprovação no app Nubank **[D]**.
  2. **ERP Ponte (ex.: Conta Azul):** já importa o Nubank PJ via Open Finance e
     expõe os lançamentos via API/MCP oficial do ERP **[D]**.
  3. **Ingestão local determinística de OFX/CSV** exportados pelo cliente **[D]**.

### 3.6. C6 Bank PJ (`N3+`) e BS2 Empresas (`N3-`)

- **C6 Bank PJ (`baas-api.c6bank.info`):** a inspeção das units `ACBrBoletoW_C6_V2.pas`
  e `ACBrPIXPSPC6Bank.pas` + manuais de integradores confirmou que o onboarding
  no **Web Banking C6 Empresas** é **self-service e não exige e-CNPJ ICP-Brasil**:
  o usuário *Master* acessa *Meu perfil > Integrações via API > Nova chave*,
  marca os escopos (*Boleto/BolePix*, *Pix*, *Extrato*) e faz download único de
  `ClientId`, `ClientSecret` e do **certificado digital mTLS (`.crt`/`.key`)
  gerado pelo próprio C6** **[D][E]**. Endpoints reais verificados: OAuth2 em
  `POST /v1/auth` (`client_credentials`), Boletos/BolePix em `/v1/bank_slips` e
  `/v2/bank_slips`, e Pix em `/v2/pix` (Sandbox em `baas-api-sandbox.c6bank.info`)
  **[E]**. Paths de Extrato, Checkout e DDA permanecem atrás do WAF de
  `developers.c6bank.com.br` **[N]**. O pacote `@codespar/mcp-c6` está depreciado **[E]**.
- **BS2 Empresas:** excelente documentação técnica aberta (`llms.txt` de 76 KB
  em `devs.bs2.com`), cobrindo extrato, BolePix, Pix Cash-Out em 2 etapas, TED e
  contas, mas exige **IP fixo obrigatório**, solicitação manual por e-mail até
  para homologação e não documenta fila humana nativa no app **[D][N]**.

### 3.7. Conta Simples (`N4`) e Clara Brasil (`N4`) — Cartões virtuais e despesas

Para empresas ou agentes que precisam emitir cartões virtuais travados por
fornecedor/orçamento (SaaS, anúncios, viagens) e automatizar prestação de contas
e classificação contábil:

- **Conta Simples:** estado da arte em segurança HTTP (**OAuth2 + assinatura
  assimétrica RFC 9421** em escopos sensíveis e 1 escopo imutável por rota) e
  **MCP Oficial Operacional** (`mcp.contasimples.com/mcp` via OAuth 2.1 + PKCE)
  com 35+ tools cobrindo extrato bancário/cartão, bloqueio de cartões, VCN,
  comprovantes com OCR, categorias/centros de custo e Conta Global USD **[D]**.
  Isenta a mensalidade de R$ 49,90 com R$ 5 mil de gasto mensal. Limites: **sem
  webhooks** (usa polling por cursor) e **sem Cash-Out Pix/TED/Boletos na API**
  **[D]**.
- **Clara Brasil:** documentação exemplar para agentes (`llms-full.txt`, OpenAPI
  3.1, `api-catalog.json`, `agent-instructions.md`, webhooks v3 assinados), VCN
  API, **Accounts Payable Pix v3** e **Boleto/DDA v2** no Brasil, além de **MCP
  Operacional Beta gratuito** (`br.clara.team/mcp`, somente cartões/transações/
  anexos) **[D]**. Gargalo econômico para a API REST contínua: após o trial
  único de 500 chamadas, exige o plano **Clara Pro de R$ 999/mês** (franquia de
  2.000 chamadas/mês) **[D]**.
