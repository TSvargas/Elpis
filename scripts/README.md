# Verificação dos ativos de inteligência

Os scripts portam o leitor, o validador e o gerador de commands da Bluesmart
para os contratos da Elpis. Usam o Python 3 do sistema, a biblioteca padrão e
`yaml.safe_load`, fornecido pelo pacote de sistema `python3-yaml`. Não precisam
de ambiente virtual nem de pacotes instalados por pip.

## Inventário

Todo script novo entra nesta tabela, com a task que o chama
(`tasks/criar-script.md`).

| Script                           | Faz                                         | Chamado por            |
| -------------------------------- | ------------------------------------------- | ---------------------- |
| `validar-ativos.py`              | Confere contratos e referências dos ativos  | fechamento e `criar-*` |
| `sincronizar-commands.py`        | Gera os commands de agente, workflow e task | fechamento e `criar-*` |
| `ativos.py`                      | Módulo comum dos dois anteriores            | —                      |
| `testes/validar-ativos-teste.py` | Regressões do validador e do gerador        | manutenção dos scripts |

## Leitor comum

`ativos.py` lê agentes, tasks, workflows e os registros de KB, integrações e
contratos de handoff. Aceita um comentário HTML antes do frontmatter e YAML
completo. Cada inventário tem uma raiz explícita; referências de arquivos não
podem escapar dela.

O inventário lê somente arquivos no nível principal de `.claude/agents/`,
`tasks/` e `workflows/`. Ignora `aiox-*`, `README.md`, nomes iniciados por `_`
ou `.`, subpastas de moldes e os espelhos AIOX e Codex. Commands são
inspecionados somente nos namespaces `agente/`, `task/` e `wf/`.

## Validação e inventário

```sh
python3 scripts/validar-ativos.py
python3 scripts/validar-ativos.py --listar
python3 scripts/validar-ativos.py --raiz /tmp/fixture
```

`validar-ativos.py` confere campos obrigatórios, tipos, referências, seções de
tasks, gates, recuperação de falhas, DEFINE, handoffs, estado de retomada, KBs e
commands. O dono de cada task (primeiro de `agents`) e o condutor de cada
workflow precisam listar o ativo nas próprias `dependencies`. Sai com código 1
quando encontra erros. Avisos de ferramentas citadas sem integração declarada ou
registrada não tornam a validação reprovada.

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
cabível. `command` assume `false` quando omitido. Workflows exigem `resume` com
`state_file` sob `workflows/.estado/`; o arquivo de estado ainda não precisa
existir. Dependências de agente e handoffs são opcionais.

## Geração de commands

```sh
python3 scripts/sincronizar-commands.py --verificar
python3 scripts/sincronizar-commands.py
python3 scripts/sincronizar-commands.py --podar
python3 scripts/sincronizar-commands.py --raiz /tmp/fixture --verificar
```

`sincronizar-commands.py` cria ou atualiza commands para agentes Orison,
workflows e tasks com `command: true`. Mantém os corpos da Bluesmart e a marca
de geração abaixo. Arquivos sem essa marca são manuais e são preservados,
inclusive quando ocupam o destino de um command esperado.

```html
<!-- gerado por scripts/sincronizar-commands.py; edite o ativo de origem -->
```

`--verificar` não escreve e sai com código 1 se houver diferenças ou gerados
órfãos. `--podar` remove somente commands gerados sem alvo elegível, incluindo
os de tasks que passaram a `command: false`. Juntas, as opções apenas relatam a
poda pendente. O README do repositório não é alterado.

Uma falha de leitura ou `command` de tipo incorreto interrompe a geração antes
das escritas. O gerador não substitui a validação dos contratos: valide depois
de sincronizar. O validador exige a existência dos commands e denuncia gerados
órfãos; `--verificar` detecta conteúdo gerado desatualizado.

## Testes isolados

```sh
python3 scripts/testes/validar-ativos-teste.py
```

As fixtures nascem em diretórios temporários. A suíte cobre ativos válidos,
capacidade somente de KB, referências entre papéis e tasks, erros de contrato,
integrações, limites, commands manuais e gerados, verificação sem escrita e
poda. Também executa uma cópia temporária do conversor Codex para conferir os
quatro indicadores de bloco YAML: `>`, `>-`, `|` e `|-`. Esse teste usa Node.js,
já necessário ao conversor, e não grava em `.codex/agents/` do repositório.

## Conversor alternativo nos testes

Para validar uma cópia modificada do conversor Codex sem alterar o original,
aponte a suíte para ela:

```sh
python3 scripts/testes/validar-ativos-teste.py --conversor /tmp/conversor.cjs
```
