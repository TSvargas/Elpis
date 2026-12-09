---
id: classificar-ativo
version: v11
executor: chief
perfil: padrao
mecanismo: scripts/engenharia/validar-ativos.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: [constituicao]
effect: read
integrations: []
---

# Classificar ativo

Decide o que uma necessidade precisa virar (KB, script, task, workflow, agente,
integração) antes de qualquer arquivo ser criado, e devolve a ficha que as tasks
`criar-*` executam.

## Entradas

| Entrada                           | Origem          | Obrigatória |
| --------------------------------- | --------------- | ----------- |
| Necessidade, em palavras do uso   | Nobel ou agente | sim         |
| Fonte a promover (filebase, path) | Nobel           | não         |
| Ativos existentes                 | Elpis           | sim         |

## Pré-condições

- `artefatos/diretriz-de-criacao.md` lido nesta sessão. A diretriz decide; esta
  task só a aplica.

## Execução

1. Procure o que já existe antes de propor algo novo:
   `python3 scripts/engenharia/validar-ativos.py --listar`, `kb/_index.yaml`,
   `artefatos/contracts/INTEGRATION_CONTRACTS.yaml` e busca por palavra-chave em
   `tasks/`, `workflows/`, `.claude/agents/` e `.claude/skills/`. Ativo que já
   cobre a necessidade vira atualização, não duplicata.
2. Com fonte de outra filebase, leia-a e anote a origem de cada unidade (caminho
   e data ou revisão). Separe o que é geral do que é aplicação num cliente:
   regra de cliente só vira regra geral com segunda ocorrência ou decisão do
   Nobel. Contradição entre fontes vai anotada, não arbitrada.
3. Para CLI, classifique pela função natural do trabalho (deployment, gestão de
   projetos, dados, comercial), nunca pelo fornecedor. Reutilize primeiro
   domínio e papel existentes; a ferramenta é adaptador. Conhecimento do
   fornecedor fica em referência sob demanda da capacidade, separado de conta e
   cliente. Dossiê de abstração usa `artefatos/temporarios/<id>/` e sai após
   incorporação e aceite, por `encerrar-abstracao-cli`. Incluir matriz de
   planos, acesso por família, custos e parecer de `avaliar-plano-servico`;
   plano anunciado não comprova saldo nem entitlement da conta. Registrar
   destino da atualização caso o plano mude.
4. Decomponha a necessidade em unidades e classifique cada uma pela "Decisão
   rápida" da diretriz. Uma capacidade costuma render conhecimento (KB), ações
   (tasks) e, às vezes, uma sequência (workflow).
5. Para cada task e workflow, indique o agente dono: primeiro um existente;
   agente novo só pelo critério da diretriz. Agente, Execution Workflow, script
   ou integração externa nova passa antes pelo Simplicity Gate (PG-GA-00.1-02,
   `tasks/conselho/constituicao/testar-simplicidade.md`); o veredito entra no
   critério da linha. Camada ou módulo de topo novo passa também por
   `tasks/engenharia/arquitetura/testar-camada.md`, nome de arquitetura novo ou
   reaproveitado por `tasks/engenharia/arquitetura/testar-nome.md`, e material
   promovido de outra filebase por
   `tasks/engenharia/ciclo-de-vida/testar-promocao.md`.
6. Para cada task, o efeito (`read` ou `write`) e as integrações que chama. Para
   cada task e passo de workflow, declare `executor`, `perfil` quando
   worker/chief e `mecanismo` quando houver script da unidade ou do gate. Use a
   diretriz e a seção global "Chain of command por ativo de codebase";
   aprovação, gasto, publicação e envio reservados usam `human`, sem perfil.
   Integração que não está no registro vira unidade própria, com as sete peças
   da diretriz; permissões e hooks entram como proposta ao Nobel. Passo
   determinístico já feito à mão vira script; o que ainda não rodou fica na task
   até o primeiro uso conferido (diretriz, "Script primeiro"). O risk tier do
   Action Contract de cada task `criar-*` vale para o caso estreito: unidade que
   mexe em gate, contrato compartilhado, authority ou ativo com vários
   consumidores traz o tier reavaliado no critério da linha.
7. Nomeie em kebab-case: task como verbo no infinitivo mais objeto específico,
   workflow como processo, agente como papel, domínio de KB como assunto. O id é
   único na Elpis inteira.
8. Escolha o tópico de cada KB, task, workflow e script em
   `artefatos/topicos.yaml` pela função do ativo no loop, não pelo dono nem por
   departamento. Ativo que não cabe em nenhum tópico vira pergunta ao Nobel, não
   tópico novo.
9. Dentro do tópico, escolha o subtópico registrado que cobre a função; ele é a
   pasta do ativo (`kb/`, `tasks/` e `workflows/{topico}/{subtopico}/`).
   Subtópico nasce com a unidade que fixa a fronteira dele: sem um que caiba, o
   ativo fica na pasta do tópico, e subtópico novo vai como proposta ao Nobel na
   ficha.
10. Diga em que grupo de `artefatos/ativos/classificacao-tres-eixos.md` cada
    unidade entra (papel × escopo × lifecycle, DR-06). Unidade que não cabe em
    nenhum grupo, ou difere do seu, é NOVO: aciona o campo por ativo da diretriz
    ("Ciclo de vida") e vai ao Nobel. Lugar não é evidência de escopo.

## Critérios de aceite

- [ ] Cada unidade cita o critério da diretriz que a classificou.
- [ ] Nenhuma unidade duplica ativo existente sem dizer por quê.
- [ ] Toda task e todo workflow têm agente dono; toda task tem efeito.
- [ ] Toda unidade promovida tem origem anotada.
- [ ] A ordem segue a diretriz (KB, script, task, workflow, agente).
- [ ] Toda unidade diz o grupo nos três eixos, ou NOVO.

## Saída

Ficha na resposta, consumida pelo workflow `criar-capacidade`. Uma linha por
unidade, na ordem de criação:

```text
{criar|atualizar} {tipo} {path} — dono: {agente} — efeito: {read|write|—} — integrações: {ids|—} — origem: {fonte|—} — três eixos: {grupo|NOVO} — {critério}
```

Depois das linhas: dependências entre unidades, premissas assumidas e o que
ficou de fora, com o motivo.

No workflow `criar-capacidade`, o Chief grava a ficha em Markdown no workspace
autorizado e passa `--entrada caminho-ficha=ARQUIVO`. Antes da decisão, inclua
na mesma ficha um bloco `elpis-entrega-v1` com a lista completa dos arquivos das
unidades acima. Expanda diretórios em arquivos concretos. Inclua os gerados
exigidos pela mudança. O registro de ativos é conferido separadamente.

Ao criar script Python diretamente em `scripts/{topico}/`, declare também
`atualizar README.md`, com hash anterior e critério para a entrada do script no
índice gerado. A publicação de escopos recusa essa omissão antes de despachar
Workers. Esse gate cobre o caso observado; outras mudanças ainda exigem enumerar
suas projeções na ficha. Nunca acrescente permissão implícita para corrigir uma
ficha já aprovada.

```elpis-entrega-v1
[
  {"acao":"criar","path":"kb/elpis/criacao/concepts/exemplo.md","contem":["Condição de aceite observável"]},
  {"acao":"descartar","path":"scripts/engenharia/exemplo.py","antes":null,"motivo":"O mecanismo existente atende."}
]
```

Para `atualizar`, informe também `antes` com o SHA-256 dos bytes atuais. Para
`descartar`, informe o motivo e a versão a preservar em `antes`, ou `null` para
um arquivo ausente. Para criação e atualização, escolha trechos literais em
`contem` ou o hash final exato em `sha256`. Uma atualização precisa de ao menos
um critério que a versão anterior ainda não cumpra. Use caminhos relativos à
raiz da Elpis. Para comportamento executável, declare também na ficha o cenário
e o resultado esperado e registre seu teste no fechamento. A presença de texto
demonstra apenas o critério de conteúdo.

O cartão identifica a versão apresentada. Antes de construir, execute
`validar-ativos.py --conferir-base FICHA --sha256-ficha HASH-APROVADO`. O `wf`
faz isso no primeiro passo após a decisão. Script novo declara o teste
`scripts/<area>/testes/<nome>-teste.py` na mesma ficha; sem ele, a base é
recusada. Se outra entrega mudou um arquivo a atualizar depois da ficha,
`--rebasear-base FICHA` recalcula o `antes` (recusa entrega parcial) e imprime o
novo SHA-256, que passa a ser o aprovado. Os construtores recebem
`{steps.classificar.outputs.ficha}`. Uma revisão dos requisitos exige apresentar
a nova versão. Uma ficha histórica em prosa conserva a decisão original. Na
reconciliação retroativa, identifique a fonte, sua revisão e a evidência por
unidade no registro. Ausência de base, critério ou aceite fica expressa como
lacuna.

Quando a ficha de uma entrega encerrada não estiver disponível, execute
`python3 scripts/engenharia/conferir-recibo.py --raiz DIRETORIO --ficha-sha256 HASH`
com o digest registrado. O mecanismo confere a integridade presente das unidades
do recibo, inclusive descartes. Arquivo divergente pode refletir atualização
posterior legítima; confira o histórico antes de classificá-lo como falha. Esse
resultado não reconstitui aprovação nem comprova comportamento. Mudança no
leitor roda antes
`verificar suite scripts/engenharia/testes/conferir-recibo-teste.py`.

No executor, `--conferir-base FICHA --emitir-escopos` imprime em JSON os
destinos de cada etapa. KB, scripts, tasks, workflows e agentes recebem apenas
os arquivos aprovados da respectiva camada. O fechamento recebe o registro e os
destinos de suporte ou projeção explicitamente pedidos na ficha. Descartes não
concedem escrita. Uma camada vazia é dispensada. Destinos sem camada reconhecida
voltam ao condutor. Cartões e configurações do runtime ficam fora do escopo de
construção. No Codex, o sandbox se aplica ao workspace. Para isolar o trabalho,
execute a rodada em checkout próprio, confira as mudanças da coleta e integre
apenas os arquivos aprovados após o ensaio funcional.

Se o fechamento parar depois de uma escrita, o Chief consulta o erro por path no
log da execução, preserva os ativos entregues e corrige a unidade no escopo
original. Para reconciliação manual, confira de novo a ficha pelo hash do
cartão, atualize o recibo e rode
`--conferir-entrega FICHA --sha256-ficha HASH-APROVADO`. Registre a falha
original, a correção e o resultado datado. A saída do mecanismo só verifica os
critérios codificados no bloco.

## Falhas conhecidas

| Falha                                 | Resposta                                         |
| ------------------------------------- | ------------------------------------------------ |
| Tudo parece pedir um agente novo      | Reaplique o critério; prefira dono atual         |
| Necessidade vaga demais para decompor | Pergunte o caso concreto ao Nobel                |
| Unidade é ação única ou exploratória  | Não crie ativo; execute e registre               |
| Fonte traz regra de um só cliente     | Aplicação no domínio do cliente, não regra geral |
