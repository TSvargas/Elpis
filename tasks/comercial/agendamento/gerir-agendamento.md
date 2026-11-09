---
id: gerir-agendamento
version: v2
agents:
- operador-agenda
requires_tasks:
- tasks/comercial/agendamento/validar-conexao-agenda.md
- tasks/comercial/agendamento/consultar-disponibilidade.md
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

# Gerir agendamento

Operação criar/reagendar/cancelar; UID quando existente; evento, participantes,
horário local/UTC, duração, motivo, workspace e aprovação dos efeitos.

## Entradas

Operação criar/reagendar/cancelar; UID quando existente; evento, participantes,
horário local/UTC, duração, motivo, workspace e aprovação dos efeitos.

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

Aprovação específica cobre operação, participantes, horário e notificações. HIGH
exige delegação explícita para o agente executar.

## Action Contract

- **Natureza:** escrita externa de compromisso por integração.
- **Alvo e mudança:** compromisso delimitado passa ao estado aprovado.
- **Execution principal:** Nobel pela sessão, ou principal delegado comprovado.
- **Right exigido:** READ e EXECUTE no escopo do binding e do pedido.
- **Risk tier:** HIGH: mudança afeta participantes e notificações não são
  reversíveis; escrita externa eleva o tier.
- **Writeback externo:** sim, +1 tier incorporado; pode notificar participantes.
- **Execução pelo tier:** humano decide e executa, salvo delegação explícita da
  unidade.
- **Side effects:** configuração/cache local, contadores de API e
  convites/notificações.
- **Postcondition:** resultado sanitizado corresponde a alvo, horário e estado
  observados; incerteza é explícita.
- **Audit:** intenção, aval, versão, horário e resultado no workspace
  autorizado, sem segredos ou payload bruto; nenhum dado pessoal na KB.
- **Reconciliação:** ler booking e comparar com intenção; incerteza bloqueia
  retry.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Conferir aprovação específica e delegação HIGH antes de iniciar; sem elas,
   devolver proposta pronta para decisão. Aval da capacidade não autoriza
   convite. Registrar intenção, alvo e referência da aprovação no workspace.
2. Ler compromisso existente com `calcom bookings get UID --json`, quando
   aplicável; comparar titular, participantes, estado e horário. Para criação ou
   reagendamento, reconsultar disponibilidade imediatamente antes da escrita.
3. Criar com
   `calcom bookings create --start UTC --event-type-id ID --attendee-name NOME --attendee-timezone FUSO --attendee-email EMAIL --json`;
   usar dados aprovados e conferir requisitos adicionais do evento pela ajuda.
   Reagendar com
   `calcom bookings reschedule UID --start UTC --reason MOTIVO --json`; cancelar
   com `calcom bookings cancel UID --reason MOTIVO --json`. Executar uma
   operação, sem loop ou retry automático; não alterar convidados, confirmar
   pendências ou acessar gravações como efeito implícito.
4. Ler de volta pelo UID retornado; comparar operação, estado, participantes,
   início, duração e relação com UID anterior se houver. Saída pendente não é
   confirmação. Sucesso de API não comprova entrega de email.
5. Em timeout, 429 ou 5xx, marcar INDETERMINADO e reconciliar por get ou list
   delimitado por intervalo/alvo autorizado (consultar ajuda para filtros). Não
   repetir criação enquanto ausência não for inequívoca. Resultado ambíguo volta
   ao Nobel. Não cancelar como compensação automática.
6. Entregar UID, estado observado, horário/fuso e efeitos conhecidos no
   workspace autorizado; registrar falhas e lacunas. Não guardar dados pessoais
   na KB.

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
