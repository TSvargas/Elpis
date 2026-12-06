# DEFINE: Operação de inbound

Estado: pronto documentalmente; execução remota bloqueada até binding Orison.
Data: 10-11-2026. Workflow: workflows/comercial/inbound/operacao-inbound.yaml.

| Campo         | Valor |
| ------------- | ----- |
| Clarity Score | 13/15 |

## Problema e destinatário

Nobel precisa distinguir análise, preparação e ativação de mídia paga. Uma
escrita sem plano ou repetida após timeout pode gerar gasto e entidade
duplicada. O operador-inbound conduz cinco tasks; Nobel decide efeitos externos.

## Objetivos e escopo

Cada mudança tem conta, antes/depois, teto e aprovação próprios. Preparação cria
PAUSED e não herda autorização de ativar. Aplicação só termina com readback ou
pendência explícita. BM inexistente bloqueia o primeiro step. Dados e registros
ficam no workspace operacional, fora dos ativos compartilhados.

Não inclui conteúdo/SEO, CRM, públicos de clientes, catálogos, datasets
mutáveis, contas de clientes externos, billing ou instalação de MCP. Não automatiza tempo
de revisão nem promete retorno. Scripts de reconciliação só entram após caso
manual válido; sem mecanismo disponível, delegação de escrita fica bloqueada.

## Critérios de sucesso

- Binding, conta e escopo comprovados antes de leitura remota.
- Plano aprovado antes de preparar; ids e efeitos aprovados antes de aplicar.
- Efeito incerto devolvido para reconciliação, nunca retry automático.
- Fechamento registra estado e revisão futura, sem afirmar entrega comercial.

## Testes de aceite

AT-01: BM ausente ou ceiling PENDENTE bloqueia validação antes da chamada.
AT-02: conta de cliente externo não satisfaz binding Orison; nenhuma ação de fallback.
AT-03: aprovação só do plano/preparação não permite passar o gate de aplicação.
AT-04: estrutura PAUSED não é DRAFT; registro trata a criação como escrita.
AT-05: timeout após create retorna INDETERMINADO; nenhum on_fail é retry. AT-06:
apenas análise encerra com relatório sem entrar em preparação/aplicação. AT-07:
alteração existente pula preparação só com motivo; mantém aval de aplicação.
AT-08: ausência de comparação determinística impede execução delegada de
escrita.

Estes são cenários de contrato; revisão local confere rotas e gates. Não são
prova de comportamento remoto nem enforcement automático. Workflow declarativo,
conduzido na sessão, sem runner instalado.

## Clarity Score

Problema 3; destinatário 3; objetivos 3; critérios 2 (sem teste autenticado);
escopo 2 (quota e paginação pendentes). Total 13/15. A nota não dispensa gates.

## Premissas e perguntas abertas

Conta, moeda, fuso, principal, alcance, quota e configuração segura da
credencial precisam de evidência após criação da BM. Token MCP e token CLI não
se equivalem. O padrão do repositório anterior é inspiração local; segundo contexto ainda
não foi operado.
