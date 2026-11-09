---
id: validar-conexao-agenda
version: v2
agents:
- operador-agenda
requires_tasks: []
kb_domains:
- agendamento
effect: write
integrations:
- calcom-agendamento
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
argument-hint: '[binding, alvo, fuso, autorização e workspace]'
---

# Validar conexão de agenda

Confere conexão, identidade e condições mínimas de agenda sem criar convite.

## Entradas

Binding, evidências de ownership e delegação, plano declarado e workspace.

## Pré-condições

Binding calcom-agendamento com principal, ownership, steward, delegação e
ceiling DENTRO comprovados antes de chamar o serviço. PENDENTE permite somente
evidência fornecida; não autenticar para descobrir alcance. Plano individual
Free declarado; acesso real por endpoint permanece a conferir. Registrar alvo,
workspace e autorização antes da execução. CAL_API_KEY, quando usada, somente
via secret-run. Login nativo feito pelo Nobel pode ser consumido pela CLI sob
autorização expressa, sem o agente ler valores, environment ou credential store.
Confirmar origem/versão e endpoint autorizado sem exibir dados de configuração.
CLI pode criar diretório e renovar cache OAuth; efeito incidental precisa estar
coberto pela autorização.

## Action Contract

- **Natureza:** escrita de engenharia local incidental e consulta externa.
- **Alvo e mudança:** workspace recebe consulta sanitizada; agenda remota não
  muda.
- **Execution principal:** Nobel pela sessão, ou principal delegado comprovado.
- **Right exigido:** READ e EXECUTE no escopo do binding e do pedido.
- **Risk tier:** MEDIUM: leitura de agenda com dados pessoais e configuração
  local incidental; escopo estreito, sem convite.
- **Writeback externo:** não; apenas consulta remota.
- **Execução pelo tier:** agente propõe, humano aprova escopo; aval existente
  suficiente permanece.
- **Side effects:** configuração/cache local, contadores de API.
- **Postcondition:** resultado sanitizado corresponde a alvo, horário e estado
  observados; incerteza é explícita.
- **Audit:** intenção, aval, versão, horário e resultado no workspace
  autorizado, sem segredos ou payload bruto; nenhum dado pessoal na KB.
- **Reconciliação:** comparar resposta projetada com evidência e parâmetros;
  erro não vira lista vazia.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Conferir binding, referência Cal.com e catálogo de planos. Campos ausentes
   retornam PENDENTE; ficha aprovada não prova conexão ou ceiling.
2. Com gates satisfeitos e projeção de saída segura, executar
   `calcom me show --json`; comparar principal com evidência esperada. Preservar
   apenas identidade mínima; não emitir perfil bruto.
3. Consultar `calcom calendars list --json` e `calcom event-types list --json`
   dentro do escopo. A primeira saída é uma lista de conexões, não o envelope da
   API. Projetar apenas contagem e estado necessários, sem credenciais ou
   endereços. Conferir por evidência sanitizada o plano e tipo pretendido.
   Perfil não prova entitlement nem que o calendário está sincronizado.
   Consultas de disponibilidade ficam na task própria. Lista de eventos vazia
   impede teste de slots: não criar evento por inferência. Exit code 0 não
   basta: alguns comandos da CLI ignoram erro do SDK; exigir status HTTP de
   sucesso e schema esperado, sem registrar headers ou payload.
4. Emitir VALIDADA somente para os campos comprovados. Não criar reunião de
   teste, alterar perfil, autenticar ou renovar chave. Mudança dos contratos
   canônicos passa pela camada de criação com evidência, não por esta task.

## Critérios de aceite

- [ ] Binding, aprovação e alvo comprovados antes da chamada.
- [ ] Saída sanitizada, fuso explícito e estado sem inferência de sucesso.
- [ ] Nenhum efeito fora do contrato nem repetição cega de escrita.
- [ ] Resultado ou impedimento registrado no workspace autorizado.

## Saída

Resultado observado, horário/fuso, origem, lacunas e próxima ação. Estados:
VALIDADA, PENDENTE, FALHOU ou INDETERMINADO, conforme evidência.

## Falhas conhecidas

401/403 interrompe sem contornar plano; 429 respeita servidor e orçamento.
Schema desconhecido exige evidência sanitizada antes de expor resposta bruta.
Timeout de escrita exige reconciliação; consulta sem dados não prova ausência.
