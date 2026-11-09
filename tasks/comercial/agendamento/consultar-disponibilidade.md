---
id: consultar-disponibilidade
version: v2
agents:
- operador-agenda
requires_tasks:
- tasks/comercial/agendamento/validar-conexao-agenda.md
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

# Consultar disponibilidade

Binding validado, tipo de evento, intervalo limitado, duração, fuso IANA e
workspace.

## Entradas

Binding validado, tipo de evento, intervalo limitado, duração, fuso IANA e
workspace.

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

1. Reusar validação vigente do binding; confirmar tipo de evento e calendário
   por evidência. Se necessário, `calcom event-types list --json` sob projeção
   segura e paginação limitada; não listar todo o perfil sem necessidade.
2. Conferir fuso IANA e converter instantes com biblioteca de fuso. Horário
   ambíguo exige esclarecimento antes de qualquer promessa.
3. Executar
   `calcom slots available --event-type-id ID --start INICIO --end FIM --timezone FUSO --json`
   com parâmetros do pedido; respeitar rate limit e limite de intervalo. Não
   usar slots reserve, update ou delete.
4. Projetar horários, fuso, duração, tipo e instante da consulta. Distinguir
   lista vazia de erro de autorização/schema. Entregar opções, não reservas.
   Antes de gerir compromisso, consultar novamente a opção escolhida.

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
