# Pontes de conexão, catálogo auditado de MCPs/CLIs e arquitetura de loops financeiros

Guia prático de caminhos alternativos para bancos fechados ou burocráticos,
catálogo auditado de servidores MCP e CLIs financeiras disponíveis em 08-12-2026
e padrões arquiteturais para a conta própria da Orison (`controladoria`) e para
implantações em clientes (`campo`).

**Legenda de evidência:** **[D]** documentação oficial publicada · **[E]**
repositório ou pacote público inspecionado · **[I]** inferência analítica ·
**[N]** não localizado em documentação pública aberta.

---

## 1. As quatro pontes para bancos fechados ou tradicionais

Quando o cliente da Orison opera em um banco **sem API PJ aberta** (**Nubank PJ**,
**Stone Conta PJ comum**, **PicPay PJ**) ou em um incumbente onde contratar API
direta com e-CNPJ A1/gerente não compensa para o escopo do projeto (**Bradesco**,
**Caixa**, **Safra**, **Itaú**, **BB**, **Santander**), quatro pontes resolvem a
conexão sem exigir troca de banco:

```mermaid
flowchart LR
    Agente["Elpis / Agente do Cliente"]
    subgraph Pontes["4 Caminhos Alternativos"]
        OF["1. Open Finance / ITP<br/>(Pluggy, Belvo, Klavi, Lina)"]
        ERP["2. ERP-como-Ponte<br/>(Conta Azul MCP/API, Omie, Bling)"]
        BAAS["3. Conta Bolsão / Cash-Out<br/>(Transfeera, Celcoin, Stark, Asaas)"]
        VAN["4. Hub Multibanco / CNAB 240<br/>(PlugBank, Finnet, Nexxera, Python CNAB)"]
    end
    Banco["Banco PJ do Cliente<br/>(Nubank, Itaú, Bradesco, BB, Caixa, Safra...)"]
    Humano["Aprovação Humana do Cliente<br/>(App do Banco / Painel de Alçada)"]

    Agente --> OF --> Banco
    Agente --> ERP --> Banco
    Agente --> BAAS --> Humano
    Agente --> VAN --> Humano
    Humano --> Banco
```

### Ponte 1 — Agregadores de Open Finance Brasil e ITP (Regulados pelo Bacen)

Obrigatório por regulação do Banco Central para os grandes participantes, o Open
Finance Brasil cobre **leitura normalizada** (consentimento renovável de até 12
meses para saldos, extratos e faturas PJ) e **Iniciação de Transação de
Pagamento (ITP)** — acrescido em 2025/2026 do **Pix Automático** e da **JSR
(Jornada Sem Redirecionamento)** **[D]**.

- **Pluggy ([docs.pluggy.ai](https://docs.pluggy.ai)):** ITP autorizada pelo
  Bacen com `llms.txt`, SDKs oficiais (Node, Python, Java, .NET), repositório
  `pluggyai/agent-skills` e **MCP oficial de docs** (`https://mcp.pluggy.ai/mcp`)
  **[D][E]**. Possui conectores PJ explícitos para **Nubank PJ** (via Open
  Finance), **Itaú PJ**, **Bradesco PJ**, **BB PJ**, **Santander PJ**, **Caixa
  PJ**, **Inter**, **BTG**, **C6**, **Sicoob**, **Sicredi** e **Safra**, além de
  Pix ITP, Pix Automático e *Smart Transfers* **[D]**.
- **Belvo ([developers.belvo.com](https://developers.belvo.com)):** ITP
  regulada pelo Bacen com `llms.txt`, agregação PJ, iniciação Pix/Pix Agendado/
  Pix Automático com retentativas inteligentes, **Developer MCP** público
  (`developers.belvo.com/mcp`) e camada corporativa *Belvo Financial MCP* **[D]**.
- **Outras ITPs B2B relevantes:** **Klavi** (ITP Pix/Pix Automático +
  categorização/score de fluxo de caixa), **Lina Open X** (infraestrutura JSR e
  Pix Biometria) e **Quanto** (ativa como IP/ITP focada em grandes empresas)
  **[D]**.
- **Detalhe operacional e econômico crítico em PJ (verificado na Rodada 2):**
  1. **Múltipla alçada:** contas empresariais com 2+ sócios assinantes disparam
     aprovação assíncrona no app do banco detentor tanto para ativar o
     consentimento quanto para liquidar cada iniciação Pix ITP **[D]**.
  2. **Cotas mensais regulatórias por `(CNPJ + Banco + Recurso)` (`HTTP 423 Locked`):**
     o Open Finance limita consultas sem usuário presente a pisos de **420/mês**
     para saldo, **240/mês** para extrato recente (1–6 dias), **30/mês** para
     faturas e apenas **4 a 8/mês** para histórico de 7–365 dias (paginação e
     ITP Pix são isentos) **[D]**. Nunca criar múltiplos `Items` para o mesmo
     CNPJ+banco nem rodar cron próprio de `PATCH /items/{id}` — escutar o
     autosync diário (24h na Pluggy) e persistir em SQLite local **[D][I]**.
  3. **Piso de preço comercial:** a **Pluggy** parte de **R$ 2.500/mês** em
     Dados (até 500 conexões) e **R$ 500/mês** em Pagamentos (`Meu Pluggy`
     grátis é proibido para uso comercial/terceiros); a **Belvo** parte de
     **~US$ 1.000/mês** (Launch) **[D]**. Fazem total sentido como contrato
     multi-cliente da Orison ou em clientes mid-market, mas para 1 PME isolada
     o **ERP-como-Ponte** é muito mais econômico **[I]**.

### Ponte 2 — ERP Financeiro como Hub Intermediário (Atalho de menor atrito em PMEs)

Grande parte das PMEs e empresas mid-market brasileiras **já conectou seus
bancos** (via Open Finance ou convênio nativo de boleto/CNAB) ao seu ERP
financeiro. Conectar o loop da Elpis ao ERP evita reintegrar o banco:

- **Conta Azul ([developers.contaazul.com](https://developers.contaazul.com)) —
  Destaque 2026:** sincroniza extratos automaticamente via parceria Pluggy/Open
  Finance (Nubank, Itaú, Bradesco, BB, Santander, Caixa, Inter, C6, Sicoob,
  Sicredi) e integração direta (Cora, BTG, BS2), já embutida nos planos PME de
  R$ 179,90 a R$ 799,90/mês (API REST v2 inclusa sem taxa extra, 600 req/min)
  **[D]**. Publica `llms.txt`, API REST v2 (OAuth2 PKCE) e guia oficial de MCP
  (`guide_what_is_mcp.md` / `guide_mcp.md`) **[D]**. *Atenção de segurança:*
  distinguir o conector oficial OAuth2 da Conta Azul de proxies terceiros como
  `api.mcp.ai/contaazul` — em conta de cliente, nunca rotear dados financeiros
  por proxy terceiro não contratado; preferir conector oficial direto da Conta
  Azul com guarda `escrita-externa` ou adaptador `python3` sobre a API REST v2 **[E][I]**.
- **Omie ([developer.omie.com.br](https://developer.omie.com.br)):** muito
  presente em BPO financeiro e mid-market; API JSON-RPC (`financas/contaspagar`,
  `contasreceber`, `movimentoscf`) integrada nativamente a boletos/CNAB/Open
  Finance dos principais bancos **[D]**. *Atenção:* `app_key` + `app_secret` não
  têm escopos granulares — nunca expor a MCP comunitário; construir script
  determinístico com guarda de operações permitidas **[D][I]**.
- **Bling** (REST v3 OAuth2) e **Granatum** (REST token + sincronização Pluggy)
  seguem a mesma lógica de leitura/conciliação centralizada **[D]**.
- **Limite da Ponte ERP:** o ERP consolida leitura, conciliação, categorização e
  fiscal, mas **não debita a conta corrente sozinho** na maioria dos bancos; a
  liquidação continua exigindo aprovação bancária, ITP ou conta bolsão **[I]**.

### Ponte 3 — BaaS e Orquestradores de Contas a Pagar ("Padrão Conta Bolsão")

Quando um loop financeiro do cliente exige **varrer DDA e pagar dezenas de
boletos, concessionárias, tributos e lotes Pix** sem lidar com mTLS/CNAB do
bancão principal, cria-se uma **conta operacional/bolsão dedicada**, abastecida
pelo financeiro do cliente conforme o orçamento da semana:

- **Transfeera ([docs.transfeera.dev](https://docs.transfeera.dev)):** `llms.txt`
  + MCP de docs; API especializada em **lotes de pagamento Pix/TED (`/batch`)**,
  validação prévia de titularidade CPF/CNPJ da chave Pix (**ContaCerta** — trava
  essencial contra erro/alucinação de destinatário) e **fluxo nativo de alçada e
  aprovação humana de lotes no painel** **[D][I]**.
- **Celcoin ([developers.celcoin.com.br](https://developers.celcoin.com.br)):**
  `llms.txt` + MCP de docs; BaaS regulado com OAuth2 + mTLS + IP fixo que
  oferece **captura automática de DDA do CNPJ** e **liquidação via API de
  boletos, água, luz, telecom e tributos** (`cel_payments`) **[D]**.
- **QI Tech ([docs.qitech.com.br](https://docs.qitech.com.br)):** BaaS/SCD
  robusto para operações mid-market/enterprise que embutem subcontas, escrow,
  crédito, Pix e pagamento de boletos/contas **[D]**.

### Ponte 4 — Hubs Multibanco, VANs e CNAB 240 Determinístico ("Zero Credencial")

Para empresas que exigem manter 100% do caixa nos bancões tradicionais:

- **PlugBank TecnoSpeed** ([docs.pagamentobancario.com.br](https://docs.pagamentobancario.com.br) /
  [docs.pix.tecnospeed.com.br](https://docs.pix.tecnospeed.com.br)): API REST
  única para software houses cobrindo Boleto (>40 bancos), Pix, Contas a Pagar e
  Extrato Open Finance JSON **[D]**.
- **Finnet** e **Nexxera (Nix Empresas)**: switches EDI/VAN corporativos (>120
  bancos) que abstraem SFTP/H2H, CNAB 240/400 e APIs universais de extrato, DDA,
  cobrança e pagamentos **[D]**.
- **Geração local de remessa CNAB 240 sem credencial ativa:** um script Python da
  Elpis ([starkbank/febraban-python](https://github.com/starkbank/febraban-python)
  ou [SispagToolKit](https://pypi.org/project/SispagToolKit/)) gera o arquivo
  `.REM` validado a partir dos títulos aprovados, e o operador humano do cliente
  apenas faz o upload e assina com token no Internet Banking — **eliminando 100%
  da superfície de credencial bancária de escrita no runtime agêntico** **[E][I]**.

---

## 2. Catálogo auditado de MCP Servers e CLIs financeiras (08-12-2026)

A pesquisa identificou uma distinção obrigatória entre **MCPs Operacionais**
(tocam dados/dinheiro da conta), **MCPs de Documentação/Copiloto** (leem apenas
manuais/schemas) e **MCPs Comunitários** (onde a auditoria de código revelou
pacotes quebrados ou riscos de supply-chain).

### 2.1. MCPs Oficiais Operacionais (Mantidos pela própria instituição)

| Instituição | Endpoint / Repositório Oficial | Auth / Segurança | Escopo operacional real | Adequação às regras da Elpis (`AGENTS.md`) |
| :--- | :--- | :--- | :--- | :--- |
| **BTG Pactual Empresas** | `https://mcp.empresas.btgpactual.com/mcp` **[D]** | OAuth2 **BTG Id** (`Authorization Code`) | Contas, cartões, cobranças, DDA, links, Pix In e iniciação de pagamentos | **Alta (interativo):** dupla confirmação humana (no MCP + no App/IB BTG); para jobs sem humano, usar API REST `.readonly` **[D][I]**. |
| **Conta Simples** | `https://mcp.contasimples.com/mcp` **[D]** | OAuth 2.1 + PKCE | 35+ tools: extrato conta/cartão, faturas, bloqueio cartões, OCR recibos, categorias/centros de custo, USD | **Alta:** sem Cash-Out na API/MCP; exclusão exige 2 etapas (`confirmDelete: true`) **[D]**. |
| **Clara (Brasil)** | `https://br.clara.team/mcp` (Beta) **[D]** | OAuth delegado | Cartões, transações, lock/unlock, anexo de recibos e troca multi-CNPJ (sem Cash-Out no MCP) | **Média-Alta:** gratuito no Beta, mas revogação de sessão OAuth ainda depende do suporte **[D]**. |
| **Efí Bank** | [efipay/mcp-server-efi](https://github.com/efipay/mcp-server-efi) (`v1.0.2`) **[E]** | Local `stdio` + mTLS `.p12` + OAuth2 | Centenas de rotas: Pix In/Out, Cobranças, Pagamento de Contas, Open Finance e Extratos | **Exige ajuste:** instalar versão pinada (proibido `npx` dinâmico) e restringir a app com escopos `read` (ou usar script `python3`) **[E][I]**. |
| **Woovi / OpenPix** | `https://mcp.woovi.com/mcp` **[D]** | OAuth com escopos | Consulta e criação de cobranças Pix e operação escopada da conta | **Alta:** remoto sem token literal; manter Pix Out com aprovação separada (`/payment/approve`) **[D][I]**. |
| **AbacatePay** | [AbacatePay/abacatepay-mcp](https://github.com/AbacatePay/abacatepay-mcp) (`v1.0.8`) **[E]** | Local (`ABACATEPAY_API_KEY` v2) | >50 tools: cobranças, clientes, Pix, assinaturas | **Exige ajuste:** proibido `bunx`/`npx`; fixar binário/versão + injetar chave v2 escopada via `secret-run` **[E][I]**. |
| **Stripe** | `https://mcp.stripe.com` **[D]** | OAuth ou Restricted Key `rk_` | Leitura e escrita completa na API Stripe conforme permissões da `rk_` | **Alta:** deprecou `@stripe/mcp` local; usar exclusivamente `rk_` com ceiling estrito **[D][E]**. |
| **Iugu** | `https://mcp.console.iugu.com/mcp` **[D]** | Sessão autenticada Console | Gestão de recursos e faturamento recorrente com circuitos de aprovação | **Média-Alta:** pareado com `@iugu/cli` **[D]**. |
| **Vindi** | [MCP Vindi V0](https://developers.vindi.com.br/docs/mcp-vindi.md) (Piloto) **[D]** | Sob aprovação | **15 tools estritamente `list_*` / `get_*` (somente leitura)** | **Altíssima em ceiling:** impossível mutar, cancelar ou estornar por construção **[D]**. |
| **Conta Azul** *(ERP Ponte)* | [Conector Oficial Conta Azul](https://developers.contaazul.com/guide_what_is_mcp.md) **[D]** | Remoto OAuth 2.0 por CNPJ | Leitura e escrita de AP/AR, saldos bancários sincronizados, baixas, vendas e NFS-e/NF-e | **Alta em Campo PME:** exige guarda `escrita-externa` por tool para mutações no ERP **[D][I]**. |
| **Mercado Pago** | `https://mcp.mercadopago.com/mcp` **[D]** | Remoto OAuth | Foco DevOps/Sandbox: apps, webhooks, usuários de teste, Orders sandbox e auditoria de qualidade | **Alta para engenharia/implantação**, não para operação contábil diária **[D][I]**. |
| **PayPal** | `https://mcp.paypal.com/mcp` + `@paypal/agent-toolkit` (`v1.11.0`) **[D][E]** | Remoto OAuth / OAuth scopes | Invoices, Orders, Subscriptions, Disputes, Reporting | Uso restrito a clientes com operação cross-border PayPal **[D][I]**. |

### 2.2. MCPs Oficiais de Documentação / Copiloto (Seguros, sem acesso a conta)

Úteis para o `arquiteto-ativos` durante a construção ou atualização de adaptadores:
- **Asaas:** `https://docs.asaas.com/mcp` **[D]**
- **Banco Inter:** `https://cdpj-sandbox.partners.uatinter.co/mcp/v1/mcp` (OAuth Portal Dev + Sandbox) **[D]**
- **Conta Simples Docs:** `https://developers.contasimples.com/_mcp` **[D]**
- **Clara Docs:** `https://developers.clara.team/mcp` **[D]**
- **AbacatePay Docs:** `https://docs.abacatepay.com/mcp` **[D]**
- **Pagar.me:** `https://docs.pagar.me/mcp` **[D]**
- **PagBank:** `https://developer.pagbank.com.br/mcp` **[D]**
- **Vindi Docs:** `https://developers.vindi.com.br/mcp` **[D]**
- **Pluggy:** `https://mcp.pluggy.ai/mcp` (+ `pluggyai/agent-skills`) **[D][E]**
- **Belvo Developer MCP:** `https://developers.belvo.com/mcp` **[D]**
- **Transfeera:** `https://docs.transfeera.dev/mcp` **[D]**
- **Celcoin:** `https://developers.celcoin.com.br/mcp` **[D]**

### 2.3. CLIs Financeiras Verificadas

- **Oficiais:**
  - **Stripe CLI** ([stripe/stripe-cli](https://github.com/stripe/stripe-cli) — binário Go, `stripe agent setup`, webhooks e recursos REST) **[E]**.
  - **Mercado Pago CLI (`mpcli`)** ([mercadopago-cli](https://www.npmjs.com/package/mercadopago-cli) `v1.0.10` / Homebrew — webhooks e sandbox) **[E]**.
  - **AbacatePay CLI** ([AbacatePay/abacatepay-cli](https://github.com/AbacatePay/abacatepay-cli) — binário Go, keyring do SO, `listen` e `simulate`) **[E]**.
  - **Iugu CLI** ([iugu/cli](https://github.com/iugu/cli) / `@iugu/cli` `v0.1.1` — `--json`, `iugu agent setup` e aprovação humana) **[E]**.
- **Comunitárias auditadas de destaque:**
  - **`inter-pj-cli`** ([edusouza/inter-pj-cli](https://github.com/edusouza/inter-pj-cli) `v0.6.2`, Rust, MIT/Apache-2.0): CLI determinística sobre OAuth2+mTLS do Banco Inter PJ com `--json`, exportação OFX 1.02, BolePix, Pix e DARF com trava de valor máximo **[E]**.
  - **`inter-mcp-server`** ([gustavomelloweb/inter-mcp-server](https://github.com/gustavomelloweb/inter-mcp-server), TS): *read-only* por padrão, exclui Pix Out/TED por decisão de segurança **[E]**.

### 2.4. Armadilhas Comunitárias e Pacotes Descartados (Auditoria `08-12-2026`)

1. **`@codespar/mcp-stark-bank` (`v0.2.2`):** **QUEBRADO** — envia header
   `Authorization: Bearer` em vez de assinatura ECDSA `secp256k1`; só funciona
   em modo `--demo` mockado **[E]**.
2. **`@codespar/mcp-c6` (`v0.1.0-alpha.4`):** **DEPRECIADO** — aponta para
   `baas.c6bank.com.br` (sem resolução DNS) **[E]**.
3. **`@codespar/mcp-{itau,banco-do-brasil,santander,bradesco,sicoob,caixa,btg}`:**
   estágio `@alpha` com rotas corporativas marcadas como `TODO(verify)` **[E]**.
4. **`maxwellmezadre/btgpactual-mcp`:** faz leitura de **conta PF** via sessão
   de navegador Chrome (`app.btgpactual.com`), não usa a API oficial BTG
   Empresas PJ **[E]**.
5. **`andreroggeri/pynubank` / `Astrocoders/nubank-api`:** **MORTOS** desde
   agosto de 2023 (bloqueio por biometria facial), violam Termos de Uso e causam
   bloqueio preventivo da conta PJ **[E]**.
6. **Qualquer MCP comunitário via `npx` com chave ampla (`sk_live_`, `app_secret`):**
   viola a proibição de runners dinâmicos do `AGENTS.md` e cria risco direto de
   exfiltração de segredo financeiro **[I]**.

---

## 3. Arquitetura recomendada para Loops Financeiros na Elpis

Seguindo a doutrina da Elpis (`AGENTS.md` e `ARCHITECTURE.md` §2):
- **Script primeiro:** conciliação, batimento de valores (`ROUND_HALF_EVEN` /
  `Decimal`), leitura de volta, validação de chave/CNPJ e geração de manifesto
  rodam em `python3` determinístico, nunca no raciocínio livre do LLM.
- **Credential Ceiling (`DC-GA-098`) e segregação de chaves:**
  - *Agentes de Conciliação / Leitura (`READ`):* recebem exclusivamente chave
    `.readonly` / `extrato.read` / `extrato-info` / Open Finance leitura,
    tecnicamente incapaz de mover centavos.
  - *Agentes de Cobrança / Fiscal (`BILLING` / `FISCAL`):* chave restrita a
    recebíveis/NFS-e, sem escopo de transferência ou estorno (exatamente como
    `asaas-controladoria`).
  - *Agentes de Contas a Pagar (`PROPOSE`):* **nunca** deter autoridade de
    liquidação autônoma em conta principal. Agentes que processam PDFs de
    boletos, notas fiscais ou e-mails de fornecedores sofrem exposição direta a
    *indirect prompt injection* (troca maliciosa de chave Pix ou linha
    digitável).
- **Dupla barreira obrigatória para qualquer saída (`Cash-Out`) fora do contexto
  do LLM:**
  1. **Validação determinística do favorecido:** cruzar CNPJ/CPF do titular da
     chave Pix ou beneficiário do boleto (via DDA, `BoletoHolmes` Stark,
     `ContaCerta` Transfeera ou cadastro homologado de fornecedores) em código
     antes de aceitar a proposta.
  2. **Aprovação humana fora de banda (`APPROVE` pertencente ao Nobel na conta
     própria ou ao cliente em Campo, `DC-GA-097`):** usar fila nativa do banco
     (`PaymentRequest` Stark Bank, iniciação `STARTED` BTG Empresas, alçada IBPJ
     Inter/Itaú/BB/Sicredi/Santander/Bradesco, aprovação `/payment/approve`
     Woovi, Webhook `APPROVED`/`REFUSED` Asaas, lote Transfeera ou upload humano
     de CNAB 240).
