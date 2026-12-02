---
id: validar-conexao-testes-aplicacoes
version: v1
executor: worker
perfil: padrao
mecanismo: scripts/engenharia/testes-aplicacoes.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: [seguranca]
effect: read
integrations: [testsprite-orison]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Validar conexão de testes de aplicações

Confere identidade, workspace, projeto sintético e metadados TestSprite e
entrega recibo sanitizado. O efeito é read: só lê e grava seu próprio artefato
de saída. Não executa testes, muda permissões ou ativa binding automaticamente.

Fonte: ficha TestSprite 0.16.0 aprovada pelo Nobel em 01-12-2026, rodada
`abstrair-cli-testsprite-261123`, e molde `tasks/_template/_TEMPLATE-task.md`
v3.

## Entradas

Rodada; binding `testsprite-orison`; runtime `claude`; principal; titularidade e
delegação; concessão do Nobel para identidade; atestado protegido com host,
usuário, chave, workspace e projeto; evidência dos escopos; destino autorizado
do recibo. Credencial somente pelo nome `TESTSPRITE_API_KEY`, entregue por
`secret-run` ao consumidor controlado. Nunca pedir ou inspecionar o valor.

## Pré-condições

Consultar o contrato e a
[referência TestSprite](../../../kb/engenharia/seguranca/references/testsprite.md).
O binding nasce PENDENTE, com `validated: null`. Com esse estado, conferir só
evidência fornecida e devolver pendência. A primeira leitura real pertence ao
passo ativar, após credenciar, com Nobel e Chief: exige concessão específica,
credencial mínima atestada e guarda, atestado e consumidor protegidos já
testados. Fora dessa ativação controlada, exigir ceiling DENTRO. Não consultar a
conta para descobrir o alcance da própria chave.

O projeto deve ser próprio e sintético, sem conteúdo de cliente. Aplicação de
cliente exige DPA antes, contrato e delegação próprios, em rodada posterior.
Plano e entitlement da fachada precisam de confirmação; leitura não autoriza
teste pago, geração, upload, túnel, CI ou billing. Chave mais ampla que os três
escopos mantém PENDENTE até decisão explícita do Nobel.

## Execução

1. Conferir a versão V1, o principal e o atestado segundo o
   [pattern próprio](../../../kb/engenharia/seguranca/patterns/verificar-aplicacao-orison.md).
   Sem atestado ou guarda efetivo, parar antes de injetar. Não usar CLI
   original, MCP ou REST genérico como alternativa.
2. No consumidor protegido autorizado, executar
   `python3 scripts/engenharia/testes-aplicacoes.py identificar-workspace`. O
   guarda deve reconhecer operação reservada e exigir concessão por uso. O
   mecanismo compara `keyId`, `userId`, `org.id` e o conjunto exato `read:me`,
   `read:projects`, `read:tests` com o atestado.
3. Executar `python3 scripts/engenharia/testes-aplicacoes.py listar-projetos`. O
   mecanismo pagina com limite e projeta somente `id` e `orgId` do projeto
   aprovado. Nenhum projeto fora do atestado vai ao recibo.
4. Executar `python3 scripts/engenharia/testes-aplicacoes.py listar-testes`. O
   mecanismo fixa `projectId` na query e compara o `projectId` observado em cada
   item. Lista vazia ou campo ausente não prova vínculo e retorna PENDENTE; não
   criar teste como diagnóstico. Só projeta IDs de metadados.
5. Interromper no primeiro erro tipado. 3xx não segue `Location`; 401, 403, 404
   e 429 não disparam retry. Preservar `Retry-After` seguro; excesso de corpo,
   timeout, cursor repetido ou limite de páginas também bloqueiam conclusão.
   Nunca anexar corpo bruto ou detalhes de segredo.
6. Reconciliar os resultados com os IDs do atestado por meio do próprio
   mecanismo, sem comparação manual substitutiva. Registrar recibo por leitura
   com `binding`, `runtime`, `principal`, `alvo`, `operacao`, `data` e
   `resultado`, ligado à rodada e à evidência sanitizada. Manter aliases
   estáveis atestados, sem incluir valores, nomes pessoais, títulos, URLs,
   plano, saldo ou conteúdo. Preservar o resultado PENDENTE quando houver
   lacuna. O Chief confere o recibo no gate de ativação.

`OK` do mecanismo significa apenas que a projeção e os vínculos daquela consulta
passaram. Não prova isolamento, entitlement, titularidade, ausência de conteúdo
remoto nem autoridade institucional. Não alterar o contrato por essa saída;
atualização e aceite pertencem ao condutor.

## Critérios de aceite

- [ ] Concessão, principal, alcance mínimo e consumidor controlado comprovados
      antes das leituras reais; nenhuma chamada na construção.
- [ ] Identidade e alvos coincidem com o atestado por campos observados;
      ausência de vínculo ou lista vazia é PENDENTE.
- [ ] Recibo sanitizado das três leituras entregue ao Chief, com resultado e
      limite por leitura, sem execução, gasto ou mudança remota.
- [ ] Falhas interrompem a sequência sem redespacho ou troca de transporte.

## Saída

Recibo sanitizado no destino operacional autorizado, com rodada e três leituras,
ou pendências e erro tipado. Vale só para principal, versão e alvos examinados.
Construção, credenciar, ativar e aceite do Chief são gates distintos.
