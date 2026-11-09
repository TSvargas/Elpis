# Cal.com — adaptador de agendamento

Propósito: agendamento individual, sem transformar fornecedor em domínio.
Confiança: 0.85 para ajuda e origem; consultas autenticadas parciais, sem teste
de escrita. Fonte e revisão: ajuda local @calcom/cli 0.0.1, 09-11-2026;
[guia oficial](https://cal.com/docs/agents),
[código oficial](https://github.com/calcom/companion/tree/main/packages/cli),
[planos](https://cal.com/pricing) e
[API v2](https://cal.com/docs/api-reference/v2/introduction).

## Instalação e evidência

Nobel aprovou 1A (capacidade/subtópico) e 2A (troca da CLI) em 09-11-2026.
Pacote oficial @calcom/cli 0.0.1 fixado substitui calcom-cli 0.1.0 de
bcharleson/calcom-cli. Ambos expõem calcom. Instalação sem lifecycle scripts;
versão e origem conferidas, 191 arquivos JS iguais ao pacote inspecionado.
Credenciais preservadas, sem login ou acesso à conta. SHA512 do tarball:

```
sha512-tb8IbaWC8mh/zZMdHtMm5boKHO5+sJUBiSiltNp93LH7LRAHgl1kXyYZZXmPauGyVMQZ0b3rxZm7rd5RlJ8big==
```

Inventário recursivo: 282 ajudas, incluindo raiz e 46 entradas de topo; alias
whoami equivale a me. Todos os filhos anunciados foram cobertos, exceto help
genérico. Dossiê bruto é temporário; não duplicar manual de comandos. Consultar
ajuda local da versão fixada quando um parâmetro for necessário.

Fixture sem rede: versão anterior fez três POST após dois 500; oficial fez um
POST e terminou com erro diante de 500. Teste da criação, não certificação de
todos os caminhos. A anterior também usa slots/available e versão global
2024-08-13; oficial usa /slots, versão 2024-09-04, e bookings 2024-08-13.

## Mapa funcional completo por família

me (show), event-types (leitura), schedules (leitura), timezones e slots
(available) apoiam identidade e disponibilidade. bookings (get/list/create/
reschedule/cancel) apoia gestão delimitada. agenda é atalho de leitura sujeito
aos mesmos gates. Outros subcomandos dessas famílias não são autorizados por
proximidade: me update, confirmação, convidados, gravações, transcripts,
reassign e reserva/alteração/remoção de slots ficam fora desta capacidade.

calendars, conferencing, destination-calendars, selected-calendars, ooo,
private-links, verified-resources, webhooks e event-type-webhooks são
configuração/integrabilidade da agenda; adiar operação até necessidade concreta.

teams, team-conferencing, team-event-type-private-links,
team-event-type-webhooks, team-event-types, team-roles, team-routing-forms,
team-schedules, team-stripe, team-verified-resources e team-workflows são
colaboração/administração de equipe; fora do caso individual.

managed-orgs, org-attributes, org-bookings, org-memberships, org-overview,
org-roles, org-routing-forms, org-team-verified-resources, org-user-ooo,
org-user-schedules, org-users e org-webhooks são administração organizacional;
fora do escopo. routing-forms pertence à triagem, sem ativo até necessidade.
stripe é pagamento, fora de agendamento autorizado. login, logout, oauth,
api-key-refresh e delegation-credentials são identidade/administração, não
operações do agente. Não contratar plano para habilitar famílias sem demanda.

## Sintaxe mínima

Somente depois dos gates e com saída sanitizada antes de chegar ao agente:

```sh
calcom me show --json
calcom event-types list --json
calcom slots available --event-type-id ID --start INICIO --end FIM --timezone FUSO --json
calcom bookings get UID --json
calcom bookings list --help
calcom bookings create --help
calcom bookings reschedule UID --start UTC --reason MOTIVO --json
calcom bookings cancel UID --reason MOTIVO --json
```

Criação exige --start em UTC, --event-type-id, --attendee-name,
--attendee-timezone e --attendee-email; conferir exigências do evento antes de
executar. Projetar campos necessários; --json não anonimiza e esta CLI não
oferece o --fields da anterior. Se schema/projeção segura não estiver conhecido,
usar evidência sanitizada fornecida pelo responsável, sem despejar payload.

## Binding e limites

calcom-agendamento mantém ceiling PENDENTE apesar da conexão confirmada.
CAL_API_KEY, quando usada, entra somente via secret-run; nunca valor em
argumento, leitura de environment ou credential store. CLI pode ler
.calcom/config.json antes da variável e criar diretório de configuração; OAuth
armazenado pode renovar cache. Aprovar esse efeito incidental antes da execução;
não usar login, refresh ou debug para descobrir alcance. Verificar endpoint por
configuração declarada: CAL_API_URL/CAL_APP_URL podem redirecionar chamadas, sem
imprimir environment. Não usar ambiente de destino desconhecido.

Plano Free individual declarado, não observado. Catálogo de planos guarda
quotas, preços e lacunas. API key tem limite default documentado de 120 req/min;
respeitar 429 e Retry-After, sem retries automáticos de escrita. 401/403
interrompem. Nenhum hook específico instalado: contrato não é enforcement.

## Validação autenticada e limites do adaptador

Em 09-11-2026, Nobel informou login e autorizou testes de leitura. A CLI
consumiu a sessão nativa; o agente não leu credential store nem valor de
segredo. Essa autorização pontual prevaleceu sobre o bloqueio documental apenas
para os testes pedidos. Não converte ceiling desconhecido em DENTRO. Evidência
de conta e resultado ficam no binding, não nesta KB como telemetria.

calendars list --json projeta diretamente connectedCalendars como lista; não
buscar novamente essa chave no resultado. Event-types e calendars podem ignorar
erro do SDK: exit code 0 ou lista vazia não comprovam sucesso. Na validação,
conferir HTTP e schema sem expor headers, credenciais ou corpo bruto. Um guard
GET temporário protegeu o teste; não foi instalado como barreira permanente.

Sem tipo de evento não se testa disponibilidade válida. Criar um evento altera a
configuração e não faz parte da validação por leitura. Conexão de calendário não
prova sincronização efetiva, plano, notificações ou entrega de convites.
