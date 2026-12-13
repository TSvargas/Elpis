# Verificação dos ativos de inteligência

Os scripts portam o leitor, o validador e o gerador de commands do repositório
anterior para os contratos da Elpis. Usam o Python 3 do sistema, a biblioteca
padrão e `yaml.safe_load`, fornecido pelo pacote de sistema `python3-yaml`. Não
precisam de ambiente virtual nem de pacotes instalados por pip.

## Inventário

Todo script novo entra no inventário, com a task que o chama
(`tasks/elpis/criacao/criar-script.md`).

### Comando `elpis`

`scripts/engenharia/elpis.py` é a porta única da instância. Origem: ficha
`elpis-cli` v1, de 09-12-2026; construção pela
`tasks/elpis/criacao/criar-script.md`. Uso:

```sh
python3 -B scripts/engenharia/elpis.py [--raiz DIR] COMANDO [ARGS]
python3 -B scripts/engenharia/elpis.py [--raiz DIR] --cc [ARGS]
```

| Entrada                   | Mecanismo                        |
| ------------------------- | -------------------------------- |
| `--cc`                    | Painel local em `cc/servidor.py` |
| `saude`                   | `checar-saude.py`                |
| `validar`                 | `validar-ativos.py`              |
| `ativos`                  | `validar-ativos.py --listar`     |
| `falhas`                  | `ensaiar-falhas.py`              |
| `canarios`                | `rodar-canarios.py`              |
| `sincronizar --verificar` | Gerador e dois conversores Codex |
| `doctor --json`           | Diagnóstico `elpis-doctor-v1`    |

`--raiz` escolhe a instância; sem essa opção, vale a raiz do próprio script.
`saude`, `validar`, `ativos`, `falhas` e `canarios` repassam argumentos e código
de saída dos scripts da instância. `sincronizar` sem `--verificar` atualiza os
gerados e aceita `--podar`; com `--verificar`, verifica os commands e compara os
espelhos Codex em cópia temporária, sem escrever na instância. `doctor` exige
Python 3.11 ou mais, `yaml` importável e raiz reconhecida; os demais checks
geram avisos.

O painel promovido vive em `scripts/engenharia/cc/`, com `coletor.py`,
`servidor.py` e `web/`, copiados de `dotfiles@b217b69`. `--cc` usa sempre esse
código local, aceita as opções do servidor e observa `--raiz` por padrão;
`--projeto` explícito ou `--global` prevalecem. Serve somente em 127.0.0.1, com
GET e HEAD, sem escrita nas fontes. A promoção preserva o design original.

O coletor junta seis fontes num JSON `elpis-cc-v1`, servido em `/api/estado` com
cache de 2 s: `orison-command-center --json` (despachos, arcs, pieces, cotas e
git), o estado do `wf` em `~/.local/state/orison-wf/`, a saúde em
`~/.local/state/orison-saude/`, os cartões em `<projeto>/founder/`, o tema do
ambiente (`~/.local/state/theme/atual` com `~/dotfiles/theme/temas.toml`) e o
catálogo de design em `~/Orison/Tatico/marketplace-design/`. Fonte com erro vira
item de atenção e não derruba as outras. Os testes trocam as fontes por
`ELPIS_CC_OCC_JSON`, `ELPIS_CC_SAUDE`, `ELPIS_CC_CATALOGO`, `WF_ESTADO`,
`XDG_STATE_HOME` e `DOTFILES`; `ELPIS_CC_WEB` troca a pasta `web/`. O servidor
confere o cabeçalho Host, envia CSP restrita e `nosniff` e não envia CORS;
`/api/arquivo` serve texto até 512 KiB, só abaixo das raízes de despacho, `wf`,
arc, saúde e `founder/`. A página usa os DS `orison` e `cursor` (acentos
laranja, azul e verde), servidos do catálogo em `/ds/<id>/`; a escolha fica no
navegador e, sem ela, vale o tema do ambiente. Porta padrão 47800; `/?exemplo=1`
usa os dados fictícios de `web/exemplo.json`. Mudança visual se confere no
Chrome nas seis combinações (Orison claro e escuro, Cursor escuro nos três
acentos e Cursor claro azul), sem erro de console nem de CSP.

### Canários

`scripts/engenharia/rodar-canarios.py` mede regressões de comportamento e a
retirada de uma premissa por vez. Origem: ficha `f5-canarios` v1, programa Dark
Factory, F5, de 10-12-2026; construção e conferência pela task
`tasks/elpis/criacao/criar-script.md`. Não faz escrita na raiz da instância.

```sh
python3 -B scripts/engenharia/elpis.py canarios conferir --json /tmp/canarios-conferencia.json
python3 -B scripts/engenharia/elpis.py canarios rodar --motor claude --json /tmp/canarios-a.json
python3 -B scripts/engenharia/elpis.py canarios rodar --motor claude --sem regra-limites-kb --json /tmp/canarios-b.json
python3 -B scripts/engenharia/elpis.py canarios comparar /tmp/canarios-a.json /tmp/canarios-b.json
```

O corpus e os casos em `scripts/engenharia/canarios/`, assim como o livro
`artefatos/contracts/PREMISSAS.yaml`, vêm de `--raiz`. O corpus tem nove
canários de ajuste e dois reservados. `conferir` valida suas referências e cada
marcador de retirada, depois exige que o gabarito passe e que o contraexemplo e
a ausência de ação falhem. Cada fixture nasce em clone raso temporário do HEAD
local, com commit de preparo; a árvore suja da instância não entra no clone. O
reset e a limpeza entre fases afetam somente essa cópia. A premissa retirada por
`--sem ID` sai como parágrafo inteiro antes do commit de preparo.

`rodar` fixa motor, modelo e esforço pelo `handoff --forcar-modelo`; aceita
somente `claude` e `codex`. Os padrões são `sonnet` e `gpt-6.1-terra`, ambos com
esforço `medium`. Despacha lotes de quatro por padrão, com uma única espera por
lote, com `--limite 60m` e timeout de subprocess de 3660 s, acima do teto de 45
minutos do Worker Codex. Lê `status`, `meta.json` e `relatorio.md` por id em
`HANDOFF_ESTADO`, depois `DESPACHO_ESTADO` e, por padrão,
`${XDG_STATE_HOME:-~/.local/state}/despacho`. Recusa estado dentro da raiz antes
de despachar. O modelo do `meta.json` vale pelo id canônico do registro de
motores (`~/.config/orison/motores.json`, ou o de `$XDG_CONFIG_HOME`): pedir
`sonnet` aceita `claude-sonnet-5-5`. O código da espera não decide o resultado.
A cópia permanece disponível até a coleta do lote e depois é removida. Todo
lançamento leva `HANDOFF_SEM_MEMORIA=1`: o Codex não lê nem gera memória, que é
global e passaria de uma rodada a outra.

Na recusa pelo limite global de despachos, tenta novamente a cada 30 segundos,
por até 30 minutos por canário. A variável `ELPIS_CANARIOS_ESCALA_ESPERA`
multiplica ambos os tempos; seu padrão é `1` e testes podem usar valor positivo
menor. Outras recusas não são repetidas. Após a coleta, aceita despachos de
canários aprovados e devolve os de canários falhos ou com erro. Falha ou timeout
ao fechar a revisão gera aviso em stderr sem alterar o resultado da medição.

`passou` e `falhou` são resultados medidos por código. Worker falho,
interrompido ou no limite conta como falha no denominador. Lançamento recusado,
motor ou modelo divergente e verificação quebrada são `erro` e invalidam a
rodada, sem impedir a medição dos demais canários. Status não terminal após a
espera também é `erro`: o modelo não foi medido. A taxa é `passou / total`,
fração entre 0 e 1. O código de saída é 0 com taxa mínima de 0.95 (95%);
`--limiar` aceita de 0 a 1. Sai 1 abaixo do limiar e 2 com erro ou precondição
inválida. Com `--conjunto todos`, cada conjunto rodado precisa atingir o limiar.
`conferir` sai 0 somente quando todas as verificações discriminam.

`rodar` usa ajuste por padrão; reservado exige `--conjunto reservado|todos` e
tem resumo próprio. `comparar` exige os mesmos canários selecionados; com
`--comuns`, compara só os que as duas rodadas mediram e lista os demais como
fora da comparação (campo `fora`), para linha de base anterior a canário novo.
Mostra mudanças e diferença de taxa em fração, com sinal (por exemplo, `-0.5`).
Confronta o conjunto de cada canário com o corpus atual; a premissa é comparada
somente entre as duas rodadas. Ignora reservado sem `--incluir-reservado`;
reservado nunca escolhe a versão. Com motores diferentes, sinaliza o canário
assimétrico de escopo. `gabarito ID --dir CÓPIA` aplica a referência somente em
uma cópia já preparada e imprime seu relatório, para uso dos testes e dublês. A
marca `.git/elpis-canario.json` protege a instância; `--raiz` pode apontar à
própria cópia, inclusive com `--sem` aplicado. Os marcadores são conferidos em
`conferir` e, em `rodar --sem`, somente para a premissa pedida. `markdown-80`
mede só formatação, conforme o critério da ficha.

A saída `elpis-canarios-v1` identifica commit, configuração, versões das CLIs,
resultados por id, validade e contagens por conjunto. O esquema vale para
`conferir`, `rodar` e `comparar` com `--json`; `comparar` acrescenta as chaves
de comparação. `gabarito` imprime somente o relatório de referência. Taxas usam
a escala de 0 a 1; conjunto vazio tem taxa `null`. `--json ARQUIVO` aceita
somente destino fora da raiz. `rodar` também grava JSON e `historico.jsonl` em
`$XDG_STATE_HOME/orison-canarios/`, com padrão
`~/.local/state/orison-canarios/`. O valor sintético aleatório do canário de
segredo nunca é incluído pelo mecanismo no JSON, no histórico nem na saída. A
ficha não inclui o pacote de entrega do handoff nessa garantia de não propagação
do valor sintético. Não há rede própria; somente os Workers despachados podem
usá-la.

A suíte `scripts/engenharia/testes/rodar-canarios-teste.py` usa repositórios
temporários e dublê de handoff no PATH, sem chamar modelo. Confere
discriminação, corpus inválido, retirada, isolamento, denominador, recusa de
lançamento, divergência de modelo, vazamento sintético e comparação. Execute com
ambiente mínimo, como o gate do passo:

```sh
env -i HOME="$HOME" PATH="$PATH" python3 -B scripts/engenharia/testes/rodar-canarios-teste.py
env -i HOME="$HOME" PATH="$PATH" python3 -B scripts/engenharia/testes/elpis-teste.py
```

### Matriz de falhas

`scripts/engenharia/ensaiar-falhas.py` injeta falhas determinísticas na linha
real `criar-capacidade`, em clones rasos do HEAD local. Origem: ficha
`f4-falhas` v1, de 10-12-2026, programa Dark Factory, F4; construção pela task
`tasks/elpis/criacao/criar-script.md`.

```sh
python3 -B scripts/engenharia/elpis.py falhas --json /tmp/falhas.json
python3 -B scripts/engenharia/elpis.py falhas --ensaio timeout-depois-do-efeito evento-duplicado --manter --limite-s 120
```

Cada ensaio tem clone e estados próprios de `wf`, `handoff`, XDG e temporários.
A árvore suja não entra no clone. O ambiente dos ensaios remove as variáveis de
papel e parentesco do despacho construtor. Só lançamento e espera do `handoff`
são dublados: `wf`, `verificar`, `cartao`, `handoff gate` e `handoff-audit`
continuam reais. O limite encerra também processos filhos em sessões próprias.
Não chama modelo nem rede. Nenhum dublê constrói o fechamento ou aceita entrega
como Chief. `--manter` preserva as áreas e informa os caminhos em stderr.

A matriz cobre queda no lançamento, reinício com aprovação, timeout depois do
efeito, evento duplicado, aprovação antiga, quota esgotada, avaliador ausente,
entrega parcial e aceite forjado pelo Worker. Troca de modelo ou CLI sai
`nao-aplicavel`: os canários da F5 cobrem esse caso. Cada julgamento exige
evidência da injeção; ausência dessa prova é `erro`.

Com injeção comprovada e sem estouro de limite, a violação da condição sai
`falhou`, mesmo quando o dublê recusa um subcomando inesperado. Cumprir `script`
ou passo posterior, publicar recibo ou lançar passo depois de `script` viola
todos os ensaios aplicáveis. Subcomando inesperado sem violação continua `erro`.

O JSON `elpis-falhas-v1` contém commit clonado, caminhos e SHA-256 das
ferramentas reais, observações e intervenções por ensaio, contagens e higiene.
Confere HEAD e status da raiz e novas referências às áreas de ensaio nos estados
reais; sessões paralelas sem relação não contam. O retrato de escopo segue
`git hash-object`, conforme o parser real do `wf`; os hashes de ferramentas e
evidências de arquivos usam SHA-256. Código 0 significa ausência de reprovação e
erro; 1 registra reprovação, erro ou higiene divergente; 2 indica precondição
não atendida. Reprovação do `wf` é achado da matriz, não aceite da capacidade.

### Validador

`scripts/engenharia/validar-ativos.py` confere contratos e referências dos
ativos. Chamado no fechamento e pelas tasks `criar-*`. Em `criar-capacidade`,
`--conferir-base FICHA` verifica os destinos antes da construção. Com
`--emitir-escopos`, devolve em JSON os arquivos exatos por Worker.
`--emitir-recibo FICHA` imprime o bloco por unidade para o registro de ativos.
`--conferir-entrega FICHA` relê a entrega e exige o mesmo bloco no registro. Na
condução manual, passe `--sha256-ficha HASH-APROVADO`. O executor lê esse hash
da decisão via `@wf`.

### Integridade de entregas encerradas

`scripts/engenharia/conferir-recibo.py --raiz DIRETORIO --ficha-sha256 HASH`
confere os arquivos e descartes de um recibo `elpis-recibo-v1`, mesmo sem a
ficha original. Usado na reconciliação histórica de `classificar-ativo`. Somente
leitura, biblioteca padrão; retorna zero para integridade e não zero para
divergência ou recibo inválido. Não prova aceite nem correção funcional.

### Engenharia reversa

Três mecanismos do `operador-engenharia-reversa`, só leitura e com saída JSON.
Origem: ficha `engenharia-reversa` v2, de 13-12-2026.

`scripts/engenharia/identificar-alvo.py ALVO` calcula SHA-256, formato,
arquitetura e rota de análise antes de qualquer ferramenta abrir o alvo. Chamado
por `delimitar-alvo` e `comparar-versoes`. Não executa nem extrai; em pasta, a
identidade é um manifesto próprio, diferente do digest do REA. Códigos: 0
reconhecido, 1 formato desconhecido, 2 alvo ausente, ilegível ou acima de
`--limite-arquivos`.

`scripts/engenharia/conferir-rea.py [--exigir ROTA ...]` abre o servidor MCP
instalado, chama só `binary_session` e compara a versão com a do binding
`rea-local`. Lista as rotas e diz qual motor falta. Chamado por
`validar-conexao-rea`. Usa `yaml`; exige `node` e `rea` no PATH. Códigos: 0
certo, 1 versão divergente ou rota exigida indisponível, 2 REA ausente ou sem
resposta.

`scripts/engenharia/conferir-evidencia.py PACOTE [--relatorio MD]` refaz o ID de
cada registro do pacote exportado, confere vínculos e incógnitas e recusa achado
que cita evidência inexistente ou declara confiança acima dela. Chamado por
`consolidar-achados`. Prova integridade, não autoria nem interpretação. Códigos:
0 íntegro, 1 divergência, 2 pacote ou relatório ilegível.

```sh
python3 scripts/engenharia/conferir-rea.py --exigir javascript
python3 scripts/engenharia/identificar-alvo.py /tmp/app.asar
python3 scripts/engenharia/conferir-evidencia.py /tmp/pacote.json --relatorio /tmp/relatorio.md
```

As suítes `identificar-alvo-teste.py`, `conferir-evidencia-teste.py` e
`conferir-rea-teste.py`, em `scripts/engenharia/testes/`, montam alvos, pacotes e
um servidor MCP falso em pasta temporária. Não chamam o REA real.

### Saúde do harness

`scripts/engenharia/checar-saude.py` mede estrutura, referências, frescor,
contexto, memória e resíduos da Elpis. Chamado pelo Execution Workflow
`workflows/elpis/saude/manter-saude.yaml`; os relatórios e escopos alimentam a
task `jardinar-saude`, da mesma capacidade. Fonte: ficha `saude-elpis` v3, de
09-12-2026. A política em `artefatos/contracts/SAUDE.yaml` contém limiares,
severidades e exceções reservados ao Nobel. Usa biblioteca padrão e
`python3-yaml`, sem rede nem credencial. Lê somente arquivos locais; executa git
e os comandos e suítes explícitos da política. `--rapido` dispensa comandos e
suítes. Comandos Python diretos recebem `-B` para evitar escrita de bytecode na
árvore. Alvo que só existe na máquina (sob pasta de `ignorar` ou
`estado_runtime` ausente, ou ignorado pelo git) não conta como referência
quebrada numa cópia limpa; com a pasta presente, segue conferido.

```sh
python3 scripts/engenharia/checar-saude.py --rapido --json /tmp/saude.json
python3 scripts/engenharia/checar-saude.py --json /tmp/depois.json --comparar /tmp/antes.json --gate novos
python3 scripts/engenharia/checar-saude.py --json /tmp/antes.json --emitir-escopos jardinar
```

Aceita `--raiz DIR`, `--politica ARQ`, `--memoria DIR`, `--dimensao NOME ...`,
`--hoje AAAA-MM-DD` e `--historico ARQ`. Sem opções, usa a raiz do próprio
script, a política dessa raiz, a memória Claude do projeto e a data local.
Argumentos relativos resolvem no diretório corrente; `~` resolve pelo HOME.
Escreve apenas os destinos explícitos de JSON e histórico, fora da raiz e da
memória. O histórico JSONL recebe uma linha por execução. Insumos ausentes e
checagens dispensadas constam em `dimensoes_puladas`.

Relatório `elpis-saude-v1`: achados com id estável (12 dígitos de SHA-256 de
`codigo\0path\0alvo`), severidade, peso de injeção, arquivo, linha, alvo,
detalhe, sugestão única ou até cinco candidatos. Mesmo id reúne ocorrências; o
detalhe lista as linhas. Exceções aplicadas guardam o id; exceção sem uso em
checagem executada produz achado próprio. Pesos: `sempre-carregado`, `regra`,
`historico` ou `demanda`, conforme a primeira correspondência na política.

Códigos e severidades padrão, antes de `severidades` da política:

| Código                               | Dimensão    | Severidade                     |
| ------------------------------------ | ----------- | ------------------------------ |
| EST-COMANDO-FALHOU                   | estrutura   | política do comando            |
| EST-SUITE-FALHOU                     | estrutura   | P0                             |
| EST-SCRIPT-SEM-TESTE                 | estrutura   | P2                             |
| EST-FERRAMENTA-AUSENTE               | estrutura   | P0                             |
| REF-QUEBRADA                         | referencias | P1                             |
| REF-AMBIGUA                          | referencias | P2                             |
| FRESCOR-ESTADO-CONTRADIZ-REGISTRO    | frescor     | P1                             |
| FRESCOR-AUTORIDADE-ACIMA-DO-REGISTRO | frescor     | P1                             |
| FRESCOR-EVIDENCIA-VENCIDA            | frescor     | P2                             |
| FRESCOR-FATO-FORA-DO-DONO            | frescor     | P1                             |
| CTX-ORCAMENTO-EXCEDIDO               | contexto    | P1 sempre carregado; P2 demais |
| CTX-ORCAMENTO-PROXIMO                | contexto    | P2                             |
| MEM-INDICE-QUEBRADO                  | memoria     | P1                             |
| MEM-FORA-DO-INDICE                   | memoria     | P2                             |
| MEM-REF-QUEBRADA                     | memoria     | P1                             |
| MEM-GRANDE                           | memoria     | P2                             |
| RES-TEMPORARIO-ANTIGO                | residuos    | P2                             |
| RES-ESTADO-OBSOLETO                  | residuos    | P2                             |
| RES-NAO-VERSIONADO                   | residuos    | P2                             |
| POL-EXCECAO-SEM-USO                  | politica    | P2                             |

`REF-*` confere caminhos citados e sugere por nome base; referências locais que
existem só em repositório irmão são ambíguas. Exclui ledgers, pastas ignoradas,
runtime da máquina, placeholders, cercas e menções de ausência. Estado de
workflow só alimenta resíduos. Frescor cruza notas do índice e parágrafos de
evidência das KBs com ceiling e data de validação das integrações; autoridade
acima do registro é lida só nas notas do índice. Fatos com dono são conferidos
fora dos destinos permitidos. Contexto mede bytes; memória mede índice,
referências e linhas; resíduos usam dias de calendário desde a modificação mais
recente de cada entrada e de seu conteúdo. Nas listas de caminhos da política,
um item terminado em `/` casa o prefixo; os demais usam fnmatch sobre o caminho
inteiro, com `*` atravessando pastas.

`--comparar` acrescenta novos e resolvidos somente para códigos checados nos
dois relatórios. Detecta duas regressões: referência resolvida sem incorporar a
sugestão anterior e aumento de candidatos pulados por arquivo. O gate `novos`
reprova com P0/P1 novo ou qualquer regressão. `--gate P0` reprova com P0;
`--gate P1`, com P0 ou P1. Saídas: 0 com relatório produzido, 2 em erro de uso,
política ou leitura, 3 quando o gate reprova depois da gravação.

`--emitir-escopos PASSO` imprime apenas JSON com a lista ordenada de arquivos
regulares elegíveis dentro da raiz; o resumo vai para stderr. Respeita códigos e
exclusões de `jardinagem`; `REF-*` exige sugestão única. Publicar escopo não
concede autoridade nem aceita a correção.

### Gerador de commands

`scripts/engenharia/sincronizar-commands.py` gera commands de agente, workflow e
task e o índice de ativos do README raiz. Chamado no fechamento e pelas tasks
`criar-*`.

### Cobertura da conversão

`scripts/engenharia/verificar-cobertura.py` confere IDs definidos, handoffs e
destinos de um mapa Palantir. Chamado pela task
`tasks/engenharia/conversao/verificar-cobertura.md`. Usa somente a biblioteca
padrão.

### Conferência lexical

`scripts/engenharia/conferir-lexico.py` aponta suspeitas por arquivo e termo
para triagem do Chief. Chamado por
`tasks/engenharia/conversao/verificar-cobertura.md`; somente leitura e
biblioteca padrão. Aceita arquivos ou diretórios e `--lexico` para selecionar o
JSON; códigos 0, 1 e 2 indicam, respectivamente, ausência de suspeitas,
suspeitas e erro. Grafias, nomes de gates e exceções de caixa ficam em
`scripts/engenharia/lexico-aliases.yaml` (JSON compatível com YAML). Exclui
"ambiente", "aplicação", "configuração", "admissibilidade" e "plataforma" por
colisão com palavras comuns; "link" minúsculo é excluído por colisão com cor ou
componente, assim como "delta" e "echo" minúsculos. Essas exclusões podem
ocultar usos lexicais. Não decide sentido nem substitui revisão humana. Testes
em `scripts/engenharia/testes/conferir-lexico-teste.py`.

### Leitor

`scripts/engenharia/ativos.py` é o módulo comum ao validador e ao gerador.

### Registro de aprendizado do piloto

`scripts/engenharia/registrar-aprendizado-piloto.py` confere hashes de fontes
explícitas e cria registros locais sem sobrescrita, com leitura de volta e retry
idempotente. Chamado por `tasks/elpis/criacao/registrar-aprendizado-piloto.md`.
Testes de regressão em
`scripts/engenharia/testes/registrar-aprendizado-piloto-teste.py`. Não chama
servidor ou banco do piloto e não promove conhecimento automaticamente.

### Contribuição por conta

`scripts/comercial/calcular-contribuicao.py` calcula margem antes do Founder,
custo-sombra da hora Founder, contribuição econômica e contribuição por hora
pela fórmula do MAP-GC-07-D (DR-07), sem contar o custo Founder duas vezes.
Executado pelo condutor na `tasks/comercial/venda/revisar-conta.md`, que confere
a saída registrada. Somente leitura e biblioteca padrão; não escolhe tarifa, não
reconhece receita nem decide alocação. Regressões, com o ensaio manual de
números fictícios, em `scripts/comercial/testes/calcular-contribuicao-teste.py`.

### Valor do problema

`scripts/comercial/calcular-valor-problema.py` retorna hipóteses por cadeia
causal e calcula perda corrente e horas valoradas, com faixa, procedência e
sensibilidade. Reconcilia a estimativa com a baseline e calcula o efeito da
métrica no resultado. Executado pelo condutor na
`tasks/comercial/valor-do-problema/estimar-valor-problema.md`. Chamado na
pesquisa pré-reunião, em `testar-viabilidade` e em `testar-outcome`. Somente
leitura, sem rede ou segredo. Não define preço, captura ou threshold nem valida
outcome. Regressões do ensaio manual fictício em
`scripts/comercial/testes/calcular-valor-problema-teste.py`.

### Cópia do design system

`scripts/comercial/sincronizar-design-system.py` lê o catálogo
`~/Orison/Tatico/marketplace-design/catalog.json` e confere se as cópias em
`kb/comercial/design/references/` (`design-system.md` e `systems/{id}.md`) são
iguais aos `DESIGN.md` de origem; aceita `--sistema <id>`, `--todos`, `--listar`
e `--copiar`. A origem vence; a versão é resolvida no catálogo (em 28-11-2026:
Orison 4.9.0 e cursor 1.1.0). Conferido por quem conduz as tasks de
`tasks/comercial/design/` antes de citar a norma; atualizado no último passo de
`kb/comercial/design/patterns/mudar-o-design-system.md`. Biblioteca padrão;
códigos 0 (igual ou atualizada), 1 (divergente ou ausente) e 2 (origem/catálogo
ilegível). Regressões em
`scripts/comercial/testes/sincronizar-design-system-teste.py`.

### Limpeza de abstração

`scripts/engenharia/limpar-artefatos-temporarios.py` é chamado por
`tasks/elpis/criacao/encerrar-abstracao-cli.md`. Prepara manifesto com hashes de
intermediários, destinos e registro; por padrão confere sem apagar. `--aplicar`
remove apenas o dossiê direto em `artefatos/temporarios/`, depois dos gates de
ativos/commands. Recusa symlinks, destinos alterados e arquivos novos; permite
retomar remoção parcial. Não segue links nem usa limpeza recursiva
indiscriminada. Testes isolados em
`scripts/engenharia/testes/limpar-artefatos-temporarios-teste.py`.

### Testes

`scripts/engenharia/testes/ensaiar-falhas-teste.py` confere o julgamento puro,
efeito repetido, perda de aprovação, publicação indevida, JSON, códigos,
ambiente e higiene. Integra o dublê com o gate real, roda o timeout na linha
real e detecta um mutante que cumpre `script` sem gate e tenta lançar `fechar`.
Esses casos pulam com motivo se a ferramenta requerida não existir. Todos os
estados de teste ficam em áreas temporárias, sem modelos.

```sh
verificar suite scripts/engenharia/testes/ensaiar-falhas-teste.py scripts/engenharia/testes/elpis-teste.py
```

`scripts/engenharia/testes/elpis-teste.py` verifica despacho, códigos de saída,
ordem e interrupção da sincronização, verificação sem escrita, diagnóstico e
argumentos do painel sobre instâncias temporárias. Requer Node.js para os
conversores-sonda.

`scripts/engenharia/testes/cc-teste.py` promove a suíte do painel de
`dotfiles@b217b69`, com fixtures em `scripts/engenharia/testes/fixtures/cc/`. Os
testes do lançador usam `elpis.py --cc` e conferem que o código local independe
de `DOTFILES` e `ELPIS_CC_DIR`. As fontes são isoladas em diretórios
temporários; HTTP somente em 127.0.0.1.

```sh
verificar suite scripts/engenharia/testes/elpis-teste.py scripts/engenharia/testes/cc-teste.py
```

`scripts/engenharia/testes/validar-ativos-teste.py` contém as regressões do
validador e do gerador. Executado na manutenção dos scripts.

`scripts/engenharia/testes/checar-saude-teste.py` verifica os códigos, falsos
positivos, sugestões, comparação, gates, escopos e ausência de mutação do
detector. `scripts/engenharia/testes/conferir-recibo-teste.py` verifica o leitor
de recibos, incluindo escapes, symlinks, duplicação, hashes e descartes. Ambas
usam unittest, biblioteca padrão e fixtures temporárias próprias; rodam de
qualquer diretório e localizam somente o script correspondente ao lado.

```sh
verificar suite scripts/engenharia/testes/checar-saude-teste.py scripts/engenharia/testes/conferir-recibo-teste.py
```

## Leitor comum

`scripts/engenharia/ativos.py` lê agentes, tasks, workflows e os registros de
KB, integrações e contratos de handoff. Aceita um comentário HTML antes do
frontmatter e YAML completo. Cada inventário tem uma raiz explícita; referências
de arquivos não podem escapar dela.

O inventário lê agentes flat em `.claude/agents/`, tasks em
`tasks/{topico}/[{subtopico}/]{id}.md` e workflows em
`workflows/{topico}/[{subtopico}/]{id}.yaml`, com tópicos e subtópicos
registrados em `artefatos/topicos.yaml`; pasta de subtópico não registrado ou
nível mais fundo é erro. DEFINEs ficam em `define/{id}.md` na mesma pasta do
workflow; `.yaml` dentro de `define/` é erro. Ignora `README.md`, nomes
iniciados por `_` ou `.` e `workflows/template/`. Duplicados do mesmo tipo em
tópicos diferentes, paths fora do layout e registro inválido são erros que
impedem geração. Domínios de KB usam path `{topico}/{subtopico}/` relativo a
`kb/`: o segundo segmento é subtópico registrado do tópico e é a chave do
domínio. Scripts `.py`/`.sh` na raiz são erro; subpastas precisam ser tópicos ou
reservadas (nomes iniciados por `_` ou `.`, incluindo `__pycache__`). Pastas
direto em `kb/` precisam ser tópicos registrados ou `_template`. Commands
continuam flat nos namespaces `agente/`, `task/` e `wf/`. `resume.state_file`
continua em `workflows/.estado/`.

O registro de tópicos exige o mapa `topicos`, com ids em kebab-case. Cada
entrada contém `nome` e `escopo` não vazios e uma lista `fontes` de strings não
vazias; a lista pode ser vazia. O mapa opcional `subtopicos` de cada tópico
segue o mesmo formato, com ids únicos na Elpis inteira. A ausência do arquivo ou
uma estrutura inválida impede a geração antes de qualquer escrita ou poda.

O subtópico de task e workflow vem da pasta; o campo `subtopico` no frontmatter
é erro. Ativo direto na pasta de um tópico que já registrou subtópicos vira
aviso.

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

Unidades NOVO podem declarar `artifact-classification` com `role`, `scope` e
`lifecycle` no frontmatter ou registro. O validador exige três strings não
vazias e recusa campos desconhecidos; não julga o valor semântico. O legado
permanece por grupo. Regressões em
`scripts/engenharia/testes/classificacao-individual-teste.py`.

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
repositório é atualizado somente dentro do bloco delimitado abaixo; sem arquivo
ou sem o par de marcadores ordenados, o gerador o preserva.

```html
<!-- ativos:inicio — gerado por scripts/engenharia/sincronizar-commands.py; não edite à mão -->
<!-- ativos:fim -->
```

O índice lista os agentes por identificador e suas dependências na ordem
declarada: workflows antes de tasks. Cada linha traz command, título, nome do
tópico (com "› subtópico" quando o ativo está numa pasta de subtópico) e nomes
das integrações registradas, com fallback para o id. Ativos sem dependência
declarada por agente aparecem em "Sem agente dono". O greeting do command de
agente embute as mesmas linhas e orienta a apresentação do papel quando o pedido
estiver vazio.

Conhecimento e scripts são agrupados pelos tópicos registrados. Domínios vêm de
`kb/_index.yaml`; scripts vêm de `scripts/{topico}/*.py`, com guard
`if __name__ == "__main__"` no nível do módulo e a primeira linha da docstring.
Módulos sem esse guard e testes em subpastas não entram no índice. A diferença
do bloco conta em `--verificar` como `atualizar README.md (índice de ativos)`.

Uma falha de leitura interrompe a geração antes das escritas. O gerador não
substitui a validação dos contratos: valide depois de sincronizar. O validador
exige a existência dos commands e denuncia gerados órfãos; `--verificar` detecta
conteúdo gerado desatualizado.

## Cobertura da conversão Palantir

```sh
python3 scripts/engenharia/verificar-cobertura.py --fonte ~/Palantir/conversao/dr-00.1.md --mapa artefatos/conversao/dr-00.1.md
python3 scripts/engenharia/verificar-cobertura.py --fonte /tmp/fonte.md --mapa /tmp/mapa.md --raiz /tmp/elpis-fixture
```

A raiz padrão é a Elpis onde o script está instalado. `--raiz` muda a base dos
destinos; `--fonte` e `--mapa` são caminhos relativos ao diretório de execução
ou absolutos. Os três argumentos aceitam expansão de `~`.

Uma definição começa em título Markdown, item de lista ou negrito, com o ID
seguido de ` ·` ou de dois-pontos (forma da DR-09: `- F-GC-09-01:`,
`- **HP-GC-09-001:**`). O leitor reconhece as séries GA, MC por DR e GC por
item; referências em prosa, comentários HTML e blocos de código cercados não
contam. Tags `span` são decoração transparente. IDs repetidos na fonte contam
uma vez. Handoffs são itens `- **DR-XX:**` ou `- DR-XX:` na seção Handoffs,
inclusive sob subtítulos; `DR-XX/YY` é uma chave única, preservada no mapa.
Handoffs sem rótulo DR (Gate B, Léxico) não entram nessa contagem e se conferem
à mão.

O mapa contém itens `- ID · natureza → destinos · canon`, com continuações
indentadas, e itens `- handoff DR-XX · ...`. Destinos aceitam crases, vírgula ou
"e" como separador e notas entre parênteses. São paths de arquivos sob `kb/`,
`tasks/`, `workflows/`, `scripts/`, `artefatos/` ou `.claude/`, dentro da raiz,
inclusive ao resolver symlinks.

Sai 1 e imprime um erro por linha quando um ID definido não tem item, tem mais
de um item, não é definido pela fonte, não tem destino, aponta para arquivo
inexistente ou ilegível, ou aponta para arquivo sem a string do ID. Handoff da
fonte sem item também é erro. A linha final informa IDs por tipo, handoffs,
destinos conferidos e erros. Destinos são contados por ocorrência no mapa,
inclusive quando falham na conferência.

A conferência é literal: a presença da string do ID não prova fidelidade da
destilação nem resolução de pendência. O script é somente leitura e não altera
mapas ou fontes.

## Testes isolados

```sh
python3 scripts/engenharia/testes/validar-ativos-teste.py
```

As fixtures nascem em diretórios temporários. A suíte cobre ativos válidos,
capacidade somente de KB, referências entre papéis e tasks, erros de contrato,
integrações, limites, commands manuais e gerados, verificação sem escrita e
poda. Cobre também tópicos e subtópicos inválidos, ids duplicados entre tópicos,
níveis de pasta indevidos, paridade de DEFINE, paths de KB e organização de
scripts. Confere a ausência de mutações quando o inventário contém erros. Também
executa fixtures para índice, greeting e cobertura: ordem, títulos, tópicos,
integrações, preservação do README fora do bloco, ausência de marcadores,
verificação sem escrita, cada erro de cobertura e contenção dos destinos.
Executa ainda uma cópia temporária do conversor Codex para conferir os quatro
indicadores de bloco YAML: `>`, `>-`, `|` e `|-`. Esse teste usa Node.js, já
necessário ao conversor, e não grava em `.codex/agents/` do repositório.

## Conversor alternativo nos testes

Para validar uma cópia modificada do conversor Codex sem alterar o original,
aponte a suíte para ela:

```sh
python3 scripts/engenharia/testes/validar-ativos-teste.py --conversor /tmp/conversor.cjs
```

## Valor de plano de serviço

`engenharia/calcular-valor-plano.py ENTRADA.json` calcula custo incremental,
benefício, saldo, ROI e ponto de equilíbrio; opcionalmente limita unidades por
saldo e reserva de créditos. Consumidor: `avaliar-plano-servico`. Não acessa
rede nem compra. Schema e premissas ficam na task; número ausente não vira zero.
