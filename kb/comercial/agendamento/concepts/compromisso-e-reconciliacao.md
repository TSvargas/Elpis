# Compromisso e reconciliação

> **Propósito**: impedir que disponibilidade ou resposta incerta vire promessa.
>
> **Confiança**: 0.80 — decisão operacional e fonte técnica; sem execução real.
>
> **Fonte**: Nobel, 09-11-2026; ajuda @calcom/cli 0.0.1 e
> https://cal.com/docs/agents.
>
> **Validado em**: 09-11-2026, documental e teste sintético de falha.

## Horário é parte do contrato

Registrar data, fuso IANA, duração e instante UTC. Offset fixo não substitui
fuso: horário de verão pode tornar um horário local ambíguo ou inexistente.
Conversão e comparação de instantes devem usar biblioteca de fuso, não cálculo
mental. Sem fuso inequívoco não há proposta pronta para executar.

## Disponibilidade não é compromisso

Consulta é um retrato. Outro participante pode ocupar o horário antes da
escrita; reconferir imediatamente antes e respeitar conflito retornado. Reserva
de slot é mutação e fica fora da task de consulta. Resposta de criação pode
indicar confirmação pendente; não anunciar reunião confirmada nesse estado.

## Efeito e autoridade

Criar, reagendar e cancelar podem gerar convites e notificações. Uma aprovação
de capacidade não autoriza esses efeitos. O aval concreto delimita pessoas, tipo
de evento, horário, operação e comunicação; delegação existente suficiente não
se pede novamente. HIGH exige decisão e execução humana, salvo delegação
explícita daquela unidade. Não usar booking como teste de autenticação.

## Resultado incerto

Em timeout, 429 ou 5xx após escrita, registrar INDETERMINADO. Consultar pelo UID
se conhecido, ou buscar no intervalo e alvo aprovados. Só evidência inequívoca
permite nova tentativa; lista vazia com atraso não comprova ausência. Se o novo
UID de reagendamento divergir, seguir a relação retornada e reconciliar ambos.

A CLI oficial testada fez uma tentativa diante de 500. Isso reduz o risco
observado da versão anterior, mas não comprova idempotência, entrega de convite
nem estado do calendário. Cancelar para compensar requer autorização própria.
