# Grandes bancos tradicionais e cooperativas PJ

Mapa técnico de conectividade programática dos seis principais bancos
incumbentes e das duas maiores cooperativas de crédito empresarial do Brasil,
verificado em 08-12-2026.

**Legenda de evidência:** **[D]** documentação oficial publicada · **[E]**
repositório ou pacote público inspecionado · **[I]** inferência analítica ·
**[N]** não localizado em documentação pública aberta.

---

## 1. Visão transversal da categoria

1. **Nenhum incumbente mantém SDK oficial, CLI oficial ou servidor MCP oficial
   em 08-12-2026 [N].** A superfície oficial limita-se a portais REST/OpenAPI
   (ou SOAP legado na Caixa), exigindo adaptadores HTTP determinísticos próprios
   ou bibliotecas comunitárias auditadas **[D][E]**.
2. **Vantagem estrutural para loops de Contas a Pagar (`PROPOSE -> APPROVE`):**
   ao contrário de PSPs onde uma chave de escrita liquida um Pix imediatamente,
   os grandes bancos e cooperativas preservam o **motor nativo de alçadas do
   Internet Banking PJ** (**Itaú Sispag**, **Sicredi Multipag**, **Bradesco
   Multipag/Net Empresa**, **Santander Matriz IBPJ**, **BB Convênio PAG** e
   **Sicoob**) **[D]**. Um agente da Elpis pode injetar pagamentos que nascem
   bloqueados em fila (`pendente_autorizacao` / `AGUARDANDO_APROVACAO`) para
   chancela biométrica/token do sócio do cliente fora da janela do modelo **[I]**.
3. **Barreira de certificados e onboarding:** com exceção do **Itaú** e do
   **Sicredi** (que aceitam certificado gerado via **CSR** no próprio portal),
   os demais exigem **certificado digital ICP-Brasil e-CNPJ A1** (`.pfx`,
   renovação anual e poder jurídico amplo, exigindo isolamento estrito em cofre)
   e ativação comercial de convênios com gerente de conta **[D]**.
4. **Pix Automático:** em operação pelo Banco Central desde 16-06-2025
   ([bacen/pix-api](https://github.com/bacen/pix-api), recursos `Rec` e `CobR`)
   **[D][E]**, já consta nos portais de Itaú, BB, Santander, Bradesco, Sicoob e
   Sicredi, com exposição pública restrita em Caixa e Safra **[D][N]**.

---

## 2. Matriz comparativa técnica

| Instituição | Nível Elpis | Portal oficial / OpenAPI | Autenticação e certificado | Escopos `READ` isolados | Fila humana no Cash-Out (`PROPOSE -> APPROVE`) | Onboarding em produção | Fallback legado |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **Banco do Brasil** | **N3+** | [developers.bb.com.br](https://developers.bb.com.br) · Swagger público **[D]** | OAuth2 + `gw-dev-app-key` + mTLS **e-CNPJ A1** **[D]** | **Sim** (`extrato-info`, `pix.read`, `cobrancas.boletos-info` em app separado) **[D]** | **Configurável** no Gerenciador Financeiro / Convênio PAG (ou débito direto no Pag BB) **[D]** | Semi-digital: portal + assinatura no BB Digital PJ + convênio/Gerente Cash **[D]** | CNAB 240/400, VANs, OFX **[D]** |
| **Itaú Empresas** | **N3+** | [devportal.itau.com.br](https://devportal.itau.com.br) · OpenAPI **[D]** | OAuth2 + mTLS **CSR dinâmico** (`sts.itau.com.br`, sem expor e-CNPJ A1) **[D]** | **Sim**, segregação por produto (`Cash Management` vs `BoleCode` vs `Sispag`) **[D]** | **Sim** (`pendente_autorizacao` liberado no App/Web Itaú Empresas com iToken) **[D]** | Gerente PJ / contratação Cash Management + token temporário de CSR **[D]** | Sispag CNAB 240/400, CAMT.053, MT940, VANs, OFX **[D]** |
| **Sicoob** | **N3+** | [developers.sicoob.com.br](https://developers.sicoob.com.br) · Swagger + Postman **[D]** | OAuth2 (TTL ~300s) + mTLS **e-CNPJ A1** **[D]** | **Sim** (`cco_saldo`, `cco_extrato` isolados em aplicativo próprio) **[D][E]** | **Sim**, sob dupla assinatura na cooperativa (fila `PD` no App/IB Sicoob) **[D][I]** | **Quase self-service:** portal + aprovação pelo sócio no App Sicoob + convênio **[D]** | CNAB 240/400, VANs, OFX **[D]** |
| **Sicredi** | **N3** | [developers.sicredi.com.br](https://developers.sicredi.com.br) · Swagger aberto s/ login **[D]** | Pix/Multipag/Extrato: OAuth2 + mTLS **CSR** · Cobrança: `x-api-key` + OAuth2 **s/ mTLS** **[D]** | **Sim** (`contacorrente.extratos.consultar`, `multipag.dda.consultar`) **[D]** | **Sim** (`AGUARDANDO_APROVACAO` explícito na API Multipag -> IB Empresarial) **[D]** | Depende de liberação comercial na **cooperativa singular** (inclusive Sandbox) **[D]** | CNAB 240/400, VANs, OFX **[D]** |
| **Santander Empresas** | **N3** | [developer.santander.com.br](https://developer.santander.com.br) · OpenAPI **[D]** | OAuth2 + mTLS **e-CNPJ A1** (2048 bits) **[D]** | **Sim**, por aplicação e isolamento via `Workspaces` **[D]** | **Sim** (`PENDING_CONFIRMATION` / `READY_TO_PAY` + Matriz de Autorização IBPJ) **[D]** | Usuário Master PJ + upload A1 + aprovação do banco + convênios **[D]** | CNAB 240/400, VANs, OFX **[D]** |
| **Bradesco Empresas** | **N3-** | [developers.bradesco.com.br](https://developers.bradesco.com.br) / [api.bradesco](https://api.bradesco) **[D]** | OAuth2 + mTLS **e-CNPJ A1** + **JWS por request** (`X-Brad-Signature`/Timestamp/Nonce) **[D]** | **Sim**, por aplicativo/claims JWT no portal **[D]** | **Sim** (*Autorizações Pendentes* no Net Empresa com Chave de Segurança até *cut-off*) **[D]** | **Alta fricção:** gerente (mod. 175) + e-mail formal à governança de APIs com gerente em cópia **[D]** | Multipag CNAB 240, CNAB 400, SFTP/H2H, VANs, OFX **[D]** |
| **Caixa Econômica** | **N2** | [desenvolvedores.caixa.gov.br](https://desenvolvedores.caixa.gov.br) (504/WAF) · REST Pix + SOAP SIBAR **[D][E]** | Pix: OAuth2 Keycloak + mTLS **A1** (`:8443`) + `apikey` · Boleto (incl. Híbrido v3.2): **SOAP SIBAR** SHA-256 **[E]** | Escopos Pix (`cob`, `cobv`, `rec`, `solicrec`); extrato/lotes REST PJ inexistentes em código aberto **[E][N]** | Lotes via CNAB 240/SIACC no Gerenciador Financeiro exigem assinatura; sem API REST de cash-out PJ **[D][N]** | **Alta fricção:** agência PJ, convênio SIGCB e homologação **[D]** | CNAB 240/400, SIACC, SIBAR SOAP, VANs, OFX **[D]** |
| **Banco Safra** | **N2** | Sem portal aberto (`[N]`); Cobrança em `api.safranegocios.com.br` **[E]**; adquirência [developers.safrapay.com.br](https://developers.safrapay.com.br) **[D]** | Cobrança v1: OAuth2 `grant_type=password` (s/ mTLS) **[E]** · Pix PJ: OAuth2 + mTLS **e-CNPJ A1** **[D]** | Por convênio contratado via gerente; sem self-service `[N]` | Alçadas existem no Safra Empresas (CNAB); sem endpoint REST público de fila `[N]` | **High-touch fechado:** formalização e entrega manual de manuais/chaves pelo gerente Safra **[D]** | Safra Empresas CNAB 240/400, VANs, OFX **[D]** |

---

## 3. Fichas executivas por instituição

### 3.1. Itaú Empresas (`N3+`)

- **Cobertura PJ:** Extrato e Saldo em tempo real (Cash Management Extrato v2),
  DDA, Pix Recebimentos v2 (`cob`, `cobv`, Pix Automático e webhooks),
  **BoleCode** (boleto híbrido síncrono com webhook de liquidação) e **Sispag
  API** (Pix transferência, TED, boletos, tributos DARF/DAS/GPS/FGTS e lotes,
  usando `x-itau-apikey`, `x-itau-flowID` e `x-itau-correlationID`) **[D]**.
- **Diferencial de segurança (CSR próprio):** não exige expor o e-CNPJ A1 da
  empresa no runtime do agente. Gera-se chave privada local + `.csr`
  (`CN=<CLIENT_ID>`) submetido a
  `POST https://sts.itau.com.br/seguranca/v1/certificado/solicitacao` com token
  temporário, recebendo `.crt` anual renovável via API **[D]**.
- **Governança de saída:** em contas com alçada configurada, `POST` no Sispag
  retém o pagamento em `pendente_autorizacao` até aprovação com iToken no App ou
  Web Itaú Empresas **[D]**.
- **Atrito e caminhos:** sandbox é self-service, mas produção exige contratação
  comercial de Cash Management com gerente PJ **[D]**. Sem API contratada, usar
  **Pluggy/Belvo (Open Finance PJ)** para leitura ou geração determinística de
  remessa **CNAB 240 Sispag** ([SispagToolKit](https://pypi.org/project/SispagToolKit/),
  [starkbank/febraban-python](https://github.com/starkbank/febraban-python))
  **[E][I]**.

### 3.2. Banco do Brasil (`N3+`)

- **Cobertura PJ:** **API Extratos v2** (única ativa após desligamento da V1 em
  20-11-2026; histórico retroativo de **até 5 anos** e ID único por lançamento),
  **API DDA**, **API Pix v2** (`cob`, `cobv`, Pix Automático FAPI, webhooks),
  **API Cobranças v2** (boleto registrado/híbrido com webhook de baixa) e **API
  Pagamentos em Lote / Pag BB** (fornecedores, folha, TED, boletos, tributos
  com/sem código de barras e lotes Pix 24/7) **[D]**.
- **Granularidade exemplar (`DC-GA-098`):** permite registrar aplicações
  distintas no portal com escopos estritos — um binding de conciliação usa
  apenas `extrato-info` + `cobrancas.boletos-info` + `pix.read`, fisicamente
  separado de `pagamentos-lote` **[D]**.
- **Governança inclusive em sócio único (SLU):** exige mTLS com **e-CNPJ A1
  ICP-Brasil** **[D]**. No Convênio PAG padrão, todo lote entra como
  *"Requisição pendente de ação pelo Conveniado"* até assinatura eletrônica com
  BB Token / Chave J no BB Digital PJ ou app *Autorização BB* (expirando em ~15
  dias sem assinatura); evitar contratar a rotina de liberação automática de
  lotes da *API Pag BB* quando se deseja trava humana obrigatória **[D][I]**.
- **Onboarding:** gratuito no portal (Pix PJ recebido avulso em tabela pública:
  0,99% com teto de R$ 140,00; isento para MEI/EI), exigindo assinatura do
  representante legal no BB Digital PJ e convênios ativos na agência **[D]**.

### 3.3. Sicoob (`N3+`) e Sicredi (`N3`)

As duas maiores cooperativas superam vários bancos privados em transparência de
documentação e ausência de taxa de licenciamento de API **[D][I]**:

- **Sicoob ([developers.sicoob.com.br](https://developers.sicoob.com.br)):**
  fluxo de ativação mais próximo de self-service entre incumbentes — o cooperado
  cadastra o app com a chave pública do e-CNPJ A1 no portal e o sócio aprova
  diretamente no **App Sicoob** (*Transações Pendentes > Autorização para
  utilização de APIs*) **[D]**. Escopos finos (`cco_saldo`, `cco_extrato`,
  `cobranca_boletos_consultar`) e TTL curto de token (300s). Atenção: histórico
  de extrato via API costuma ter janela retroativa curta (~3 meses), exigindo
  persistência incremental local **[D][E]**. Wrapper Python comunitário ativo:
  [sicoob-sdk](https://pypi.org/project/sicoob-sdk/) **[E]**.
- **Sicredi ([developers.sicredi.com.br](https://developers.sicredi.com.br)):**
  OpenAPI pública sem login, Cobrança simplificada (`x-api-key` + OAuth2 sem
  mTLS) e **API Multipag** + Extrato/Saldo via CSR do portal **[D]**. A Multipag
  documenta explicitamente o estado `AGUARDANDO_APROVACAO` integrado à fila de
  pendências do Internet Banking Empresarial **[D]**. O gargalo é organizacional:
  até credenciais de Sandbox dependem de liberação pela **cooperativa singular**
  local **[D]**.

### 3.4. Santander Empresas (`N3`)

- **Cobertura PJ:** *Statements & Balances* (saldo disponível, bloqueios,
  investimentos automáticos e lançamentos), **API DDA com webhooks em tempo
  real** (excelente gatilho para agentes de Contas a Pagar), Cobrança/Boleto
  Híbrido organizada em **Workspaces**, Pix + Pix Automático e **Payments API**
  (`pix_payments`, `bank_slip_payments`, `barcode_payments` para tributos DARF/
  GPS/FGTS e TED) **[D]**.
- **Governança:** máquina de estados em duas etapas (`POST` ->
  `PENDING_CONFIRMATION` -> `PATCH` -> `READY_TO_PAY`/`AUTHORIZED`), subordinada
  à **Matriz de Autorização do IBPJ** **[D]**. Exige mTLS com **e-CNPJ A1** e
  aprovação do aplicativo via Usuário Master PJ **[D]**. SDK comunitário Python
  em produção: [buserbrasil/santander-python-sdk](https://github.com/buserbrasil/santander-python-sdk)
  **[E]**.

### 3.5. Bradesco Empresas (`N3-`)

- **Cobertura PJ:** Saldo/Extrato, DDA, Pix (`/pix/v2` + Pix Automático), Boleto
  Híbrido/Split e Pagamento de Contas/Multipag **[D]**. Pagamentos sob alçada
  caem em *Autorizações Pendentes* no **Bradesco Net Empresa** (liberação com
  Chave de Segurança antes do *cut-off*) **[D]**.
- **Por que `N3-`:** acumula a maior sobrecarga criptográfica e burocrática do
  grupo — mTLS com **e-CNPJ A1** + OAuth2 JWT + **assinatura JWS RS256 por
  requisição** (`X-Brad-Signature`, `X-Brad-Timestamp`, `X-Brad-Nonce`) e
  onboarding dependente de liberação de carteira webservice (mod. 175) e troca
  de e-mails formais com `suporte.api@bradesco.com.br` /
  `governancaapis@bradesco.com.br` copiando o gerente **[D]**. Para lotes
  grandes em clientes Bradesco, **Pluggy/Belvo** (leitura) + **CNAB 240
  Multipag** ou **PlugBank/Finnet** costumam ter custo-benefício superior à API
  direta **[I]**.

### 3.6. Caixa Econômica Federal (`N2`) e Banco Safra (`N2`)

A inspeção direta das units em produção do Projeto ACBr (`rev. 49445`,
novembro/2026) esclareceu a arquitetura técnica real de ambos os bancos **[E]**:

- **Caixa (`ACBrBoletoW_Caixa.pas` e `ACBrPIXPSPCaixa.pas`):** confirma-se que
  **toda a emissão online de boletos — inclusive o Boleto Híbrido v3.2
  (`C_TIPO_HIBRIDO = 'HIBRIDO'`) — continua obrigatoriamente sobre SOAP/XML no
  barramento `SIBAR`** (`barramento.caixa.gov.br/sibar/ManutencaoCobrancaBancaria/Boleto/Externo`,
  autenticado por hash SHA-256 Base64 `AUTENTICACAO` + `SIGCB`/`SGCBS02P`, sem
  OAuth2) **[E]**. Apenas **Pix e Pix Automático** operam em REST JSON
  (`https://api.caixa.gov.br:8443/servicos-bancarios/requisicoes/pix-automatico`,
  OAuth2 Keycloak em `loginservicos.caixa.gov.br`, mTLS A1 na porta `8443` +
  header `apikey`) **[E]**. Extrato e pagamentos em lote PJ seguem restritos a
  **CNAB 240 / SIACC** e **Open Finance (Pluggy/Belvo)** **[D][I]**.
- **Banco Safra (`ACBrBoletoW_Safra.pas`):** embora sem portal público aberto,
  possui API REST JSON de Cobrança/Boleto Rápido ativa em
  `https://api.safranegocios.com.br/gateway/cobrancas/v1/boletos` (homologação
  `api-hml.safranegocios.com.br`), autenticada via `POST /gateway/v1/oauth2/token`
  com **`grant_type=password`** (`client_id`, `username`/`KeyUser`,
  `password`/`ClientSecret`) + header `Safra-Correlation-ID` (sem mTLS na
  cobrança v1) **[E]**. O Pix corporativo (`pix.safra.com.br`, OAuth2 + mTLS
  e-CNPJ A1) e integrações de extrato exigem solicitação formal ao gerente Safra
  Empresas; fora disso, usar **Open Finance** e **CNAB 240 Safra Empresas** **[D][E][I]**.

---

## 4. Ecossistema open-source e alertas sobre MCPs comunitários

- **Servidores MCP comunitários (`@codespar/mcp-*`):** o monorepo
  [codespar/mcp-dev-latam](https://github.com/codespar/mcp-dev-latam) publica
  pacotes npm `@alpha` para Itaú, BB, Santander, Bradesco, Sicoob e Caixa
  **[E]**. A inspeção do repositório mostra que as rotas corporativas fora do
  Pix padrão Bacen estão marcadas como `TODO(verify)` por dependerem de
  contratos fechados — **inadequados para produção sem reescrita e auditoria**
  **[E][I]**.
- **Leitura agêntica via Open Finance:** o projeto comunitário
  [douglac/banco-mcp](https://github.com/douglac/banco-mcp) expõe 13 tools
  estritamente *read-only* sobre os 8 bancos usando a API da Pluggy como
  substrato **[E]**.
- **Bibliotecas determinísticas consolidadas:** em implantações Python/ERP, o
  caminho confiável para os incumbentes é construir um adaptador `python3`
  próprio sobre `httpx`/`requests` (mTLS) para as rotas REST auditadas, ou usar
  geradores posicionais CNAB 240 ([starkbank/febraban-python](https://github.com/starkbank/febraban-python),
  [SispagToolKit](https://pypi.org/project/SispagToolKit/)) e a DLL/.so do
  [Projeto ACBr](https://www.projetoacbr.com.br) (`ACBrBoleto`, `ACBrPIXCD`)
  **[E][I]**.
