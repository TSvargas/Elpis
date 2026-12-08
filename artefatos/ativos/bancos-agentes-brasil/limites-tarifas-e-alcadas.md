# Alçadas em contas de sócio único, limites técnicos (rate-limits/webhooks) e tarifas públicas PJ

Consolidação da segunda rodada de pesquisa (08-12-2026), cobrindo três dimensões
operacionais indispensáveis antes de construir um adaptador ou implantar um loop
financeiro: (1) como impedir liquidação autônoma em **empresas de sócio único
(SLU)**; (2) **rate-limits, janelas de extrato, retries de webhook e armadilhas
HTTP**; e (3) **comparativo econômico público** entre bancos, PSPs e pontes.

**Legenda de evidência:** **[D]** documentação ou tabela oficial publicada ·
**[E]** código-fonte ou resposta HTTP verificada · **[I]** inferência analítica ·
**[N]** sob sigilo comercial / área logada.

---

## 1. Fila `PROPOSE -> APPROVE` em contas PJ de sócio único (SLU / 1 administrador)

Na Orison e em grande parte das PMEs B2B brasileiras, há **apenas um sócio
administrador** no contrato social. A tabela abaixo responde se o banco permite
reter pagamentos iniciados via API para aprovação manual desse único sócio no
celular/token — sem exigir um segundo sócio:

| Instituição | Funciona com **1 sócio humano**? | Trava existe na própria credencial da API? | Como configurar com segurança para SLU |
| :--- | :---: | :--- | :--- |
| **BTG Pactual Empresas** | **Sim (nativo por padrão)** **[D]** | **Sim (no protocolo):** toda escrita em `banking:payments` cria apenas *iniciação* (`STARTED` / `PENDING_APPROVAL`) **[D]** | Padrão de fábrica mesmo com assinatura isolada: pagamentos em `STARTED` não podem nem ser cancelados por API (`cannot-cancel-started-payment`) e exigem aprovação no App/IB BTG **[D]**. |
| **Cora (Cora Pro)** | **Sim (nativo por padrão)** **[D]** | **Sim (no protocolo):** toda saída (boleto, DARF, GPS, TED) nasce `INITIATED` **[D]** | Padrão de fábrica: exige aprovação no app Cora (lembrando que não há Pix Out via API) **[D]**. |
| **Stark Bank** | **Sim (nativo via `CostCenter`)** **[D]** | **Não no `Project` ECDSA:** `Project` só tem perfis `Administrador` (liquida direto) ou `Financeiro` (só leitura/cobrança) **[D][N]** | Criar `CostCenter` com **1 controlador** e regra a partir de `R$ 0,01` (como o `PaymentRequest` entra com `'type': 'project'`, não bate em bloqueio de auto-aprovação) **[D]**. **Obrigatório:** isolar a chave ECDSA `Administrador` em script/guarda que só chame `POST /v2/payment-request`, nunca `/v2/transfer` **[I]**. |
| **Woovi / OpenPix** | **Sim (2 rotas separadas)** **[D]** | Parcial (depende de segregar quem chama `/approve`) **[D][I]** | Agente chama apenas `POST /api/v1/payment` com `autoApprove: false`; aprovação fica no painel ou rota separada `/payment/approve` sob concessão **[D][I]**. |
| **Asaas** | **Sim (Webhook + OTP)** **[D]** | **Sim:** chaves de API sem escopo `TRANSFER` não sacam **[D]** | Se habilitar `TRANSFER`, ativar **Validação de Saque via Webhook** (`APPROVED`/`REFUSED` fora do LLM) e Token OTP de Ações Críticas **[D][I]**. |
| **Banco do Brasil** | **Sim (Convênio PAG padrão)** **[D]** | **Sim no PAG padrão** (cuidado com *Pag BB* com liberação via API) **[D]** | Contratar Convênio PAG **sem** liberação automática de API: todo lote entra como *"Requisição pendente de ação pelo Conveniado"* até assinatura com BB Token / Chave J (expira em ~15 dias) **[D]**. |
| **Itaú (Sispag API)** | **Sim (perfil de inclusão)** **[D]** | **Sim**, vinculando credencial a perfil técnico sem alçada (`900 - OPERADOR SEM ALCADA`) **[D]** | Parametrizar operador técnico apenas para *inclusão/digitação*; o único sócio Master autoriza com iToken no App/Web Itaú Empresas **[D][I]**. |
| **Santander / Bradesco / Sicredi** | **Sim (via Matriz / AAA / Multipag)** **[D]** | Depende da parametrização do convênio na abertura **[D]** | Configurar convênio sem débito direto e perfil de operador restrito a inclusão, retendo na Matriz IBPJ (ID Santander), AAA Net Empresa (Token) ou Multipag Sicredi (`AGUARDANDO_APROVACAO`) **[D][I]**. |
| **Banco Inter PJ** | **Não confirmado em doc pública p/ 1 usuário** **[N]** | Escopos separam `.read` de `.write`, mas não "propor" de "liquidar" **[D]** | A *Gestão de Aprovações* retorna `tipoRetorno: APROVACAO`, mas a doc aberta não confirma se retém API emitida pelo próprio *Master* sem 2º usuário **[N]**. **Exige teste real de R$ 0,01 antes de liberar `.write`** **[I]**. |
| **Sicoob** | **Variável por cooperativa singular** **[D]** | Inconsistente na API REST; **garantido via CNAB 240 (`PD`)** **[D]** | Confirmar na cooperativa singular se a API Pix/Pagamentos retém em *Transações Pendentes*; caso liquide direto, usar remessa CNAB 240 **[D][I]**. |

---

## 2. Rate-limits, janelas de extrato, webhooks e armadilhas HTTP

Números oficiais verificados em 08-12-2026 para engenharia de scripts na Elpis:

| Plataforma / Rede | Rate Limit / Cota Documentada | Código HTTP de Estouro & Armadilhas | Janela de Extrato / Paginação | Webhooks (Retries, Timeout e Replay) |
| :--- | :--- | :--- | :--- | :--- |
| **Asaas** | **25.000 req / 12h** por conta · máx. **50 `GET` simultâneas** + limite por rota (`RateLimit-*`) **[D]** | **`HTTP 429` sem header `Retry-After`** (`Retry-After` só vem em `403`!); ler corpo JSON p/ distinguir cota vs concorrência **[D]** | `/v3/financialTransactions`: `limit` máx **100** (`offset`); sem teto fixo de dias documentado **[D]** | **15 tentativas** (0s a 3h); pausa fila na 15ª falha; **retenção máx. 14 dias**; responder sempre **`HTTP 200`** (FAQ nega outros `2xx`) **[D]** |
| **Banco Inter PJ** | **`10 req/min`** em `extrato` e `saldo` · **`120 req/min`** em emissão BolePix/Pix (`cob.write`) **[D]** | `HTTP 429` (SDKs pausam 60s); reutilizar token OAuth (60 min) p/ não estourar auth **[D][E]** | **Máx. 90 dias por chamada** (`/banking/v2/extrato`); histórico total `[N]` **[D][N]** | Endpoint oficial de retry manual: `POST .../callbacks/retry` (até **50 códigos**/req) **[D]** |
| **Stark Bank** | Ajustado por workspace (infra até 1.500 TPS recebíveis); lote `POST` até **100 objetos** **[D]** | Padrão REST; usar `externalId` p/ idempotência estrita **[D]** | Cursor determinístico (`limit` máx **100**), `after`/`before` sem teto fixo de dias **[D]** | Entregas paralelas fora de ordem; só **3 retries (5m, 30m, 2h)**, mas possui **Event Polling** (`GET /v2/event?isDelivered=false`) **[D]** |
| **BTG Empresas** | Por `clientId`/min (`X-RateLimit-*`, exemplo oficial `120/min`, conta erros e sucessos) **[D]** | `HTTP 429` com `reset_in_seconds` no JSON **[D]** | Extrato de conciliação; teto de dias por chamada em área logada `[N]` **[D][N]** | Timeout **10s** (`HTTP 200`), `x-correlation-id` fixo nos retries + replay manual no portal **[D]** |
| **Efí Bank** | **Pix (`POST`/`PUT`): até 500 req/s** · **Cobranças:** cota diária 24h (alerta e-mail em 80%) **[D]** | `HTTP 429` / bloqueio diário na Cobrança; **evitar Pix Out concorrente** (usar fila sequencial) **[D]** | API Extratos e Pix; janela máxima pública `[N]` **[D][N]** | Reenvio automático com validação mTLS (`certificate-chain-prod.crt`) **[D]** |
| **Woovi / OpenPix** | **10 req/s** por AppID (payload máx. 10 MB) **[D]** | `HTTP 429` **[D]** | Paginado; janela máxima `[N]` **[D][N]** | Retry automático em não-`2xx` com `x-webhook-signature` **[D]** |
| **AbacatePay** | **100 req/s por loja** (soma chaves Dev + Prod; `RateLimit-*`) **[D]** | `HTTP 429` **[D]** | Cursor `limit` 1–100 (`America/Sao_Paulo`); oculta `PENDING` se `status` omitido **[D]** | Timeout **30s**; **7 tentativas em ~18h** (5s a 10h); **`410 Gone` desativa permanentemente** o webhook **[D]** |
| **Cora** | RPS não publicado `[N]` | `HTTP 429` **[D]** | `perPage` padrão 50, **máx. 500** (`start`/`end`) **[D]** | **POST vazio (`content-length: 0`)** c/ `webhook-resource-id` -> obriga `GET` de leitura de volta **[D]** |
| **Conta Simples** | **100 req/min por IP** (NAT compartilha cota) **[D]** | `HTTP 429` **[D]** | **Máx. 62 dias por consulta**, cursor `nextPageStartKey` (5–100 itens) **[D]** | **Sem webhooks** na API pública (exige polling paginado) **[D]** |
| **Clara (Brasil)** | Token-bucket por projeto (`X-RateLimit-*`); Trial 500 reqs, Pro 2.000 reqs/mês **[D]** | **ARMADILHA: estouro retorna `HTTP 401` (não `429`!)** — checar `X-RateLimit-Remaining` antes de renovar JWT **[D]** | `page`/`size` (ex. 100); atenção: `checkingAccount` em **centavos** vs `collateral` em **decimal** **[D]** | Conexão **3s** / resp **10s** (`3xx` = falha); **8 tentativas / 48h**; **resend via API p/ até 90 dias** **[D]** |
| **BB / Sicoob / Bancões** | RPS fechado no portal logado (BB aplica bloqueio de ~10 min em abuso OAuth) **[D][E][N]** | `HTTP 429` (`Retry-After` documentado no Itaú) **[D]** | **BB Extratos V2:** até **5 anos** (V1 morreu em 20-11-2026) · **Sicoob:** só **últimos 3 meses** **[D][E]** | Webhooks por produto (Pix, Cobrança, DDA Santander, Lotes BB) **[D]** |
| **Open Finance Brasil** *(Regulação Bacen)* | **Cotas mensais por `(CNPJ + Banco + Recurso)`:** Saldos **420/mês** · Extrato 1–6d **240/mês** · Faturas **30/mês** · Histórico 7–365d **4 a 8/mês** **[D]** | **`HTTP 423 Locked`** até o mês seguinte! Paginação e **ITP Pix são isentos** da cota mensal **[D]** | Sync recorrente olha **6–7 dias**; backfill de **365 dias** só na criação / 1× por semana **[D]** | Pull regulado; **proibido criar múltiplos Items p/ mesmo CNPJ+Banco** (divide e esgota a cota) **[D][I]** |
| **Pluggy / Belvo** | **Pluggy:** `360 req/min` leitura, **`20 req/min`** `PATCH /items` (autosync **24h**) · **Belvo:** autosync `6h`/`12h`/`24h`/`7d` **[D]** | Pluggy: `429` / `BEFORE_ALLOWED_FREQUENCY` (cron de `PATCH` é proibido) · Belvo: `400 operational_limits_reached` **[D]** | Backfill **365 dias** + lookback **7 dias** (Open Finance) **[D]** | **Pluggy:** só **3 tentativas** (0s, 15m, 2h — exige reconciliação!) **[D]** |

---

## 3. Comparativo público de tarifas PJ, APIs e pontes (08-12-2026)

### 3.1. Contas PJ digitais, PSPs e cartões B2B (preços públicos de autoatendimento)

| Instituição | Mensalidade p/ API | Pix Recebido API (Cash-In) | Pix Enviado API (Cash-Out) | Boleto Pago via API | Cartão / NFS-e / Pagamento de Contas |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Banco Inter PJ** | **R$ 0/mês** **[D]** | **R$ 0** (conta PJ; Cob/CobV alto volume s/ licença, conforme pacote) **[D][N]** | **R$ 0** (ilimitado PJ) **[D]** | **R$ 0** p/ PME c/ termo de gestão (fora: R$ 2,49 barra / R$ 0,99 Pix) **[D]** | Pagto boletos/DARF **R$ 0**; 100 TEDs grátis/mês; sem NFS-e API **[D]** |
| **Stark Bank** | **R$ 1,00/mês** (Workspace) **[D]** | **R$ 0,65** (QR dinâmico/Invoice) · **R$ 0,50** (QR estático) **[D]** | **R$ 0,50** **[D]** | **R$ 2,15** (R$ 0,15 proc. + R$ 2,00 liq.) **[D]** | **Pagto Boletos, Impostos e Concessionárias: R$ 0**; Cartão R$ 0; TED R$ 2,00 **[D]** |
| **Asaas** | **R$ 0/mês** **[D]** | **R$ 1,59 a R$ 1,99** fixo (promo 3m: R$ 0,79–0,99) **[D]** | **30 grátis/mês**, depois **R$ 2,00** **[D]** | **R$ 1,59 a R$ 1,99** fixo **[D]** | **NFS-e: R$ 0,49/nota**; Crédito à vista `2,99% + R$ 0,49` **[D]** |
| **AbacatePay** | **R$ 0/mês** **[D]** | **R$ 0,80 fixo** (D+0) **[D]** | Saque Pix **R$ 0,80** (até 20/mês; 21º+ R$ 2,50) **[D]** | **R$ 2,50** (ou **R$ 0,80** se pago via QR Pix) **[D]** | Crédito à vista `3,50% + R$ 0,60` (D+30); sem NFS-e nativa **[D]** |
| **Woovi / OpenPix** | **R$ 0/mês** **[D]** | **R$ 0,85 fixo** *ou* **0,80%** (mín. R$ 0,50 / teto R$ 5,00) **[D]** | Saque diário ≥ R$ 500 **R$ 0** (< R$ 500: R$ 1,00); Pix Out sob plano **[D][N]** | Foco Pix / BolePix sob plano **[N]** | Regressivo Enterprise em alto volume; sem NFS-e nativa **[D]** |
| **Cora (Cora Pro)** | **R$ 44,90/mês** **[D]** | **1% (teto R$ 0,50)** via API **[D]** | Sem Pix Out via API (TED API R$ 2,00) **[D]** | **~R$ 1,70** via API (cancelamento R$ 0,30) **[D]** | **NFS-e: R$ 0,49** no Cora Pro; pagto impostos/boletos no app R$ 0 **[D]** |
| **Efí Bank** | **R$ 0/mês** **[D]** | **1,19%** via API/webhook (franquia 30 grátis não vale na API) · **Pix Auto: R$ 3,50** **[D]** | **R$ 0** na tabela PJ (alto volume BaaS sob contrato) **[D][N]** | **R$ 3,45** (Boleto / **Bolix**) **[D]** | **Pagto de contas/boletos: R$ 0**; Crédito à vista 3,49% **[D]** |
| **Pagar.me** | **R$ 0/mês** (Essencial) **[D]** | **0,99%** **[D]** | Repasse p/ conta titular **[D]** | **R$ 1,99** **[D]** | Crédito à vista 4,19% (D+2) **[D]** |
| **Mercado Pago** | **R$ 0/mês** **[D]** | **0,99%** (D+0) **[D]** | Payouts API (`/v1/payouts`) sob proposta comercial **[N]** | **R$ 3,99** **[D]** | Crédito à vista 3,98% (D+30) a 4,98% (D+0) **[D]** |
| **Iugu** | Sob plano modular **[D][N]** | **0,99%** (inclui Pix Auto) **[D]** | Conforme plano **[N]** | **R$ 2,19 + ~R$ 0,40** proc. **[D]** | Crédito à vista a partir de 3,34% + R$ 0,40 (D+30) **[D]** |
| **Stripe Brasil** | **R$ 0/mês** **[D]** | **1,19%** (T+2) **[D]** | Repasse diário p/ conta titular **[D]** | **R$ 3,45** (T+2) **[D]** | Cartão BR **`3,99% + R$ 0,39`** (T+30, sem parcelamento) **[D]** |
| **Conta Simples** | **R$ 49,90/mês** (isenta ≥ R$ 5k fatura) **[D]** | **R$ 0** na conta PJ (sem API Cash-In) **[D]** | **R$ 0** no IB (sem API Cash-Out) **[D]** | R$ 2,89 emitido no IB **[D]** | Cartões virtuais ilimitados **R$ 0** **[D]** |
| **Clara Brasil** | Starter R$ 0 (trial) · **Pro R$ 999/mês** **[D]** | N/A (despesas) **[D]** | Pix/Fornecedores API no plano **Enterprise** **[D][N]** | N/A **[D]** | Cartões Business/Virtuais **R$ 0**; Black R$ 799 **[D]** |

*(Nos grandes bancos, a Tabela Geral PJ avulsa para Pix recebido gira entre **0,89%** na Caixa, **0,99% teto R$ 140** no BB e **1,30%–1,45% teto ~R$ 9,60** em Santander/Bradesco/Itaú, com isenção regulatória para MEI/EI e forte redução em pacotes Cash Management ou cooperativas Sicoob/Sicredi **[D]**).*

### 3.2. Simulação de custo por ticket em Pix recebido via API (B2B vs Micro-ticket)

| Provedor | Ticket R$ 50 | Ticket R$ 500 | Ticket R$ 5.000 (Típico B2B) | Conclusão Econômica |
| :--- | :---: | :---: | :---: | :--- |
| **Cora Pro** (`1%` teto R$ 0,50 + R$ 44,90/mês) | R$ 0,50 | R$ 0,50 | **R$ 0,50** | Teto excelente em B2B se diluir os R$ 44,90 fixos (mas sem Pix Out API) **[D][I]** |
| **Stark Bank** (R$ 0,65 fixo + R$ 1/mês) | R$ 0,65 | R$ 0,65 | **R$ 0,65** | Melhor custo unitário puro B2B + impostos/boletos out a R$ 0 **[D][I]** |
| **AbacatePay** (R$ 0,80 fixo) | R$ 0,80 | R$ 0,80 | **R$ 0,80** | Ótimo p/ SaaS sem mensalidade **[D]** |
| **Woovi** (Plano Fixo R$ 0,85) | R$ 0,85 (ou R$ 0,50 no `0,80%`) | R$ 0,85 | **R$ 0,85** (ou R$ 5,00 no teto `0,80%`) | Plano Fixo vence acima de R$ 106,25 **[D][I]** |
| **Asaas** (R$ 1,59–R$ 1,99 fixo) | R$ 1,59–1,99 | R$ 1,59–1,99 | **R$ 1,59–1,99** (+ R$ 0,49 NFS-e) | **Custo irrisório (< 0,05%) em ticket B2B** já com NFS-e acoplada **[D][I]** |
| **Pagar.me / Mercado Pago / Iugu** (`0,99%` s/ teto) | R$ 0,50 | R$ 4,95 | **R$ 49,50** | Proibitivo em ticket B2B alto sem negociar teto fixo **[D][I]** |
| **Efí Bank / Stripe Brasil** (`1,19%` s/ teto) | R$ 0,60 | R$ 5,95 | **R$ 59,50** *(Bolix Efí: R$ 3,45)* | Na Efí, acima de R$ 290 compensa emitir **Bolix (R$ 3,45 fixo)** em vez de API Pix pura **[D][I]** |

### 3.3. Custo público das Pontes (Decisão crítica para implantações em Campo)

| Ponte | Preço Público Verificado (`08-12-2026`) | Implicação Arquitetural para Campo (`DC-GA-113`) |
| :--- | :--- | :--- |
| **Pluggy** | **Dados:** a partir de **R$ 2.500/mês** (até 500 conexões) · **Pagamentos (ITP):** a partir de **R$ 500/mês** · Sandbox + 15d prod grátis (`Meu Pluggy` grátis é vedado p/ uso comercial/terceiros) **[D]** | **Viável como infraestrutura compartilhada multi-cliente da Orison** (R$ 5/conexão diluído em carteira) ou em conta enterprise, mas inviável se contratada isoladamente por 1 única PME pequena **[D][I]**. |
| **Belvo** | **Launch:** referência pública **~US$ 1.000/mês** · Sandbox grátis · Enterprise sob consulta **[D]** | Mesma conclusão da Pluggy: contrato institucional de plataforma/escala **[D][I]**. |
| **Conta Azul** *(ERP Ponte)* | Planos PME de **R$ 179,90 a R$ 799,90/mês** com **API REST v2 inclusa sem taxa extra** (600 req/min) e sincronização Open Finance (Pluggy) já embutida **[D]** | **Melhor relação custo-benefício para 1 cliente PME isolado com banco fechado (Nubank PJ / Caixa / Bradesco)** que já usa ou adota o ERP **[D][I]**. |
| **Transfeera / PlugBank** | **Sob consulta comercial** por faixa de volume mensal (Transfeera: até R$ 50k a > R$ 1M/mês) ou contrato de Software House (PlugBank) **[D][N]** | Indicados quando a operação de Contas a Pagar em lote ou multibanco do cliente justifica contrato B2B dedicado **[I]**. |
