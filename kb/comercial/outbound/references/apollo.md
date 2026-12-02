# Apollo — adaptador de outbound

> **Propósito**: selecionar comandos, efeitos e custos sem organizar ativos pela
> marca.
>
> **Confiança**: 0.85 para sintaxe local da 2.1.0; acesso validado em 19-11-2026
> e busca de pessoas testada em 01-12-2026.
>
> **Fonte**: Apollo CLI 2.1.0, 101 ajudas locais em 09-11-2026; [CLI
> oficial][cli], [créditos][credits], [rate limits][rates] e [acesso][access].
> Skill existente `apollo-cli` v4.0.0, baseada na tag oficial v2.1.0; nenhuma
> nova instalação.
>
> **Validado em**: 09-11-2026 (documental), 19-11-2026 (identidade e créditos) e
> 01-12-2026 (busca no Free).

## Caminho mínimo

Binding `apollo-outbound`, DENTRO desde 19-11-2026. CLI usa OAuth gerenciado;
pode renovar o token e escrever em configuração local. Não ler arquivos de
credenciais, debug, environment ou valores de tokens. Login permanece ação do
Nobel. Esse transporte é documentado explicitamente, sem inventar variável de
API ou converter OAuth em segredo de argumento. Mudança de política de
credenciais pede decisão.

Após ceiling DENTRO e autorização, `apollo auth whoami` confere identidade.
`Not logged in.` pode sair com código 0: conteúdo, não exit code, decide.
`apollo users profile --credits`, `apollo usage credits` e `apollo usage api`
ajudam a reconciliar quota; projetar somente identidade e métricas autorizadas.
Não assumir que estatística acumulada é saldo disponível.

Busca:
`apollo people search --title <cargo> --employees <min,max> --per-page <n> --page <n>`.
Filtros de empresa permitem evitar uma consulta paga a companies. `--industry`
espera tag IDs; `--keyword-tags` aceita texto. A busca parcial não entrega todos
os campos de enriquecimento. `people employees` é alternativa por domínio.

Enriquecimento: `apollo people enrich --linkedin <url>` ou identidade confiável
aceita pela ajuda. Não inventar flag para desligar waterfall ou telefone: 2.1.0
não expõe essas opções no help de enrich. Confirmar configuração e teto por
evidência antes do lote; sem isso, bloquear execução. `--reveal-personal-emails`
não faz parte do caminho padrão. Bulk aceita arquivo, mas não reduz custo por
pessoa nem dispensa deduplicação e orçamento.

## Acesso no Free

No Free, `people search` devolve 403 `API_INACCESSIBLE`: o endpoint
`mixed_people/api_search` fica fora do plano e todo plano pago tem API completa
(teste de 01-12-2026, que confirma o registro de 06-10-2026 em
`~/dotfiles/docs/services.md`). Enriquecimento não foi testado no Free porque
gasta crédito. Por decisão do Nobel em 01-12-2026, o Apollo fica fora da cadeia
de prospecção, que roda completa sem ele, e entra por necessidade ou upgrade de
plano. 403 interrompe, sem fallback por MCP/API.

[Planos][plans], preços provisórios, créditos e rate limits ficam no catálogo
`artefatos/contracts/PLANOS_SERVICOS.yaml`. Algumas tabelas públicas são
dinâmicas; saldo, reset e direitos efetivos da conta têm precedência
operacional.

## Superfície descoberta e destino

Uma raiz, 20 famílias, 80 folhas na 2.1.0. `help` é utilitário de navegação. A
estação tem a 2.2.0 desde 23-11-2026 (instalador pinado); a família nova `agent`
e as opções novas ficam barradas pelo guarda até o reinventário no upgrade. Não
se presume completude de comandos ocultos. Consultar ajuda da versão antes do
uso.

- Prospecção: people (search, employees, enrich, bulk-enrich, email, get),
  companies (search, enrich, bulk-enrich, get, jobs), news search.
- CRM/venda, operação adiada: accounts (create, update, bulk-create, search,
  show, bulk-update, update-owners, stages); contacts (create, update, search,
  bulk-create, show, bulk-update, update-stages, update-owners, stages); deals
  (create, search, show, update, stages); notes list.
- Relacionamento/venda, adiado: calls (log, search, update), tasks (create,
  bulk-create, search, show, update, complete, skip), labels (list, create,
  update, add, remove), fields (list, create, custom), analytics report.
- Engajamento, sem envio autorizado: email-accounts list; emails (draft, send,
  status, search); sequences (search, add-contacts, remove-contacts, create,
  update, approve, abort, archive, schedules).
- Gravações/venda, adiado: conversations (search, show, export, export-status).
- Suporte do binding: auth (login, logout, whoami); usage (credits, api); users
  (profile, search); webhooks result.

Create/update/delete/complete alteram estado mesmo se custam zero créditos.
Envio, add-contacts, approve e ativação podem disparar email real. Gravação com
AI insights pode consumir créditos até na leitura/exportação. Não liberar toda
família porque um comando foi validado; classificar o comando concreto.

## Uso eficiente no Free

Filtrar e deduplicar antes de enriquecer. Planejar apenas email profissional
necessário, sem celular, waterfall ou email pessoal por default. Nunca usar
`people get` como leitura gratuita: é cobrado. Consultar crédito antes/depois e
parar se custo, identidade, resultado ou reset divergirem. Não buscar dados só
para consumir a cota; o resultado é candidato qualificado, não quota zerada.

[cli]: https://docs.apollo.io/docs/apollo-cli-overview
[credits]: https://docs.apollo.io/docs/api-pricing
[rates]: https://docs.apollo.io/reference/rate-limits
[access]: https://docs.apollo.io/docs/developer-faqs
[plans]: https://www.apollo.io/pricing
