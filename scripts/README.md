# Verificação dos ativos de inteligência

Os scripts portam o leitor, o validador e o gerador de commands da Bluesmart
para os contratos da Elpis. Usam o Python 3 do sistema, a biblioteca padrão e
`yaml.safe_load`, fornecido pelo pacote de sistema `python3-yaml`. Não precisam
de ambiente virtual nem de pacotes instalados por pip.

## Inventário

Todo script novo entra no inventário, com a task que o chama
(`tasks/engenharia/criar-script.md`).

### Validador

`scripts/engenharia/validar-ativos.py` confere contratos e referências dos
ativos. Chamado no fechamento e pelas tasks `criar-*`.

### Gerador de commands

`scripts/engenharia/sincronizar-commands.py` gera commands de agente, workflow e
task. Chamado no fechamento e pelas tasks `criar-*`.

### Leitor

`scripts/engenharia/ativos.py` é o módulo comum ao validador e ao gerador.

### Testes

`scripts/engenharia/testes/validar-ativos-teste.py` contém as regressões do
validador e do gerador. Executado na manutenção dos scripts.

## Leitor comum

`scripts/engenharia/ativos.py` lê agentes, tasks, workflows e os registros de
KB, integrações e contratos de handoff. Aceita um comentário HTML antes do
frontmatter e YAML completo. Cada inventário tem uma raiz explícita; referências
de arquivos não podem escapar dela.

O inventário lê agentes flat em `.claude/agents/`, tasks em
`tasks/{topico}/{id}.md` e workflows em `workflows/{topico}/{id}.yaml`,
exatamente um nível, com tópicos registrados em `artefatos/topicos.yaml`.
DEFINEs ficam em `workflows/{topico}/define/{id}.md`, no mesmo tópico e com o
mesmo id do workflow; `.yaml` dentro de `define/` é erro. Ignora `README.md`,
nomes iniciados por `_` ou `.` e `workflows/template/`. Duplicados do mesmo tipo
em tópicos diferentes, paths fora do layout e registro inválido são erros que
impedem geração. Domínios de KB usam path `{topico}/{dominio}/` relativo a
`kb/`. Scripts `.py`/`.sh` na raiz são erro; subpastas precisam ser tópicos ou
reservadas (nomes iniciados por `_` ou `.`, incluindo `__pycache__`). Pastas
direto em `kb/` precisam ser tópicos registrados ou `_template`. Commands
continuam flat nos namespaces `agente/`, `task/` e `wf/`. `resume.state_file`
continua em `workflows/.estado/`.

O registro de tópicos exige o mapa `topicos`, com ids em kebab-case. Cada
entrada contém `nome` e `escopo` não vazios e uma lista `fontes` de strings não
vazias; a lista pode ser vazia. A ausência do arquivo ou uma estrutura inválida
impede a geração antes de qualquer escrita ou poda.

## Validação e inventário

```sh
python3 scripts/engenharia/validar-ativos.py
python3 scripts/engenharia/validar-ativos.py --listar
python3 scripts/engenharia/validar-ativos.py --raiz /tmp/fixture
```

`scripts/engenharia/validar-ativos.py` confere campos obrigatórios, tipos,
referências, seções de tasks, gates, recuperação de falhas, DEFINE, handoffs,
estado de retomada, KBs e commands. O dono de cada task (primeiro de `agents`) e
o condutor de cada workflow precisam listar o ativo nas próprias `dependencies`.
Sai com código 1 quando encontra erros. Avisos de ferramentas citadas sem
integração declarada ou registrada não tornam a validação reprovada.

`--listar` acrescenta o inventário, os commands e as marcas `[integração:id]`;
também executa a validação e mantém seu código de saída. Os registros ficam em
`kb/_index.yaml`, `artefatos/contracts/INTEGRATION_CONTRACTS.yaml` e
`artefatos/contracts/WORKFLOW_CONTRACTS.yaml`.

Os paths de domínios são relativos a `kb/`; os paths de seus arquivos são
relativos ao domínio. Os limites de linhas vêm de `limits.quick_reference`,
`limits.concept` e `limits.pattern` no índice. Index e reference não recebem
limite. A linha `**Fonte**:` deve ter conteúdo e aparecer antes da primeira
seção de nível 2. Domínios pendentes são aceitos tanto em agentes quanto em
tasks, mesmo quando `domains` está vazio.

Agentes exigem `version` e `kb_domains`. Tasks exigem também `agents`,
`requires_tasks`, `effect` e `integrations`, usando listas vazias quando
cabível. Workflows exigem `resume` com `state_file` sob `workflows/.estado/`; o
arquivo de estado ainda não precisa existir. Dependências de agente e handoffs
são opcionais.

## Geração de commands

```sh
python3 scripts/engenharia/sincronizar-commands.py --verificar
python3 scripts/engenharia/sincronizar-commands.py
python3 scripts/engenharia/sincronizar-commands.py --podar
python3 scripts/engenharia/sincronizar-commands.py --raiz /tmp/fixture --verificar
```

`scripts/engenharia/sincronizar-commands.py` cria ou atualiza o command de todo
agente, workflow e task. O corpo aponta para o path de origem, com tópico nas
tasks e nos workflows. Usa a marca de geração abaixo. Arquivos sem marca de
geração são manuais e são preservados, inclusive quando ocupam o destino de um
command esperado.

```html
<!-- gerado por scripts/engenharia/sincronizar-commands.py; edite o ativo de origem -->
```

A marca histórica com `scripts/sincronizar-commands.py` continua reconhecida
para atualização e detecção de órfãos. Ao atualizar um command existente, o
gerador troca a marca antiga pela atual.

`--verificar` não escreve e sai com código 1 se houver diferenças ou gerados
órfãos. `--podar` remove somente commands gerados sem alvo, como os de ativos
depreciados. Juntas, as opções apenas relatam a poda pendente. O README do
repositório não é alterado.

Uma falha de leitura interrompe a geração antes das escritas. O gerador não
substitui a validação dos contratos: valide depois de sincronizar. O validador
exige a existência dos commands e denuncia gerados órfãos; `--verificar` detecta
conteúdo gerado desatualizado.

## Testes isolados

```sh
python3 scripts/engenharia/testes/validar-ativos-teste.py
```

As fixtures nascem em diretórios temporários. A suíte cobre ativos válidos,
capacidade somente de KB, referências entre papéis e tasks, erros de contrato,
integrações, limites, commands manuais e gerados, verificação sem escrita e
poda. Cobre também tópicos inválidos, ids duplicados entre tópicos, níveis de
pasta indevidos, paridade de DEFINE, paths de KB e organização de scripts.
Confere a ausência de mutações quando o inventário contém erros. Também executa
uma cópia temporária do conversor Codex para conferir os quatro indicadores de
bloco YAML: `>`, `>-`, `|` e `|-`. Esse teste usa Node.js, já necessário ao
conversor, e não grava em `.codex/agents/` do repositório.

## Conversor alternativo nos testes

Para validar uma cópia modificada do conversor Codex sem alterar o original,
aponte a suíte para ela:

```sh
python3 scripts/engenharia/testes/validar-ativos-teste.py --conversor /tmp/conversor.cjs
```
