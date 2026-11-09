# Agendamento — referência rápida

> **Fonte**: decisões 1A/2A do Nobel e adaptador Cal.com, 09-11-2026.

1. Comprovar principal, ownership, steward, delegação e ceiling antes de chamar
   o serviço. PENDENTE permite somente análise de evidência fornecida.
2. Validar conexão e plano no escopo aprovado, sem criar reunião de teste.
3. Consultar intervalo limitado, tipo de evento e fuso IANA explícitos.
4. Preparar proposta com participantes, horário local e UTC, duração e efeitos.
5. Executar gestão somente com aprovação e delegação específicas já obtidas.
6. Reconsultar disponibilidade antes de criar/reagendar; ler resultado de volta.

Disponível não significa reservado. Criado não significa confirmado: preservar
estado pendente. Timeout não prova falha; reconciliar antes de repetir escrita.
Cancelamento e reagendamento podem notificar terceiros; não são undo silencioso.
Free individual é a opção vigente. Reuniões ilimitadas não tornam API, SMS ou AI
ilimitados. Usar janela e paginação pequenas, sem polling contínuo.

`/task:validar-conexao-agenda`, `/task:consultar-disponibilidade` e
`/task:gerir-agendamento` pertencem ao operador-agenda. Mudança de plano passa
por `/task:avaliar-plano-servico` e delta da camada de criação.
