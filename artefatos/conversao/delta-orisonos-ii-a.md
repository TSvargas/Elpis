# Delta do Bootstrap II-A frente ao Gate A

Data da comparação: 21-10-2026.

Estado: rascunho para revisão do Nobel; documento intermediário da conversão.

Objeto: Ontology Language + Foundation Rebase do OrisonOS, versão 0.1.0, datado
de 05-09-2026, comparado à DR-03 fechada em 29-09-2026 e ao Closure Check
fechado em 01-10-2026.

Autoridade da decisão: Nobel. Os tipos de delta abaixo são pareceres de
comparação documental; não são adjudicações, novos IDs ou ratificação do II-A.
Toda alteração proposta está sob o campo **Sugestão para a revisão**.

## Fontes e critério de leitura

As referências `arquivo:linha` usam os arquivos locais lidos nesta comparação.
Intervalos indicam o trecho probatório; a numeração pode mudar após edição. As
raízes abaixo são relativas à raiz da Elpis.

- `ONTOLOGY_CONSTITUTION.md`, `ONTOLOGY_LANGUAGE.md`, `ONTOLOGY_STACK.md`,
  `ontology-language-registry.yaml`, `ontology-version.json` e
  `ONTOLOGY_CHANGELOG.md`: `../OrisonOS/_system/ontology/`.
- `BOOTSTRAP_II_STATUS.md` e `II-A-ONTOLOGY-LANGUAGE-FOUNDATION-REPORT.md`:
  `../OrisonOS/_system/bootstrap/`.
- `OrisonOS/AGENTS.md`: `../OrisonOS/AGENTS.md`.
- `dr-03.md` e `closure-check.md`: `../../Palantir/conversao/`.
- `entradas-2026-10-19.json`: `../../Palantir/fontes/lexico/`. O JSON tem uma
  única linha; a referência inclui a chave `Termo` para localizar a entrada.
- Parecer anterior: despacho `261020-225728-codex`, `relatorio.md`, no estado
  local do despacho. Seus achados sobre o II-A foram reconferidos nas fontes;
  seu parecer não substitui evidência nem decisão do Nobel.

**Marcações do Léxico:** `[C]` significa **CANDIDATO**; `[NT]` significa **NÃO
TRADUZIDO**. A marca acompanha o termo, inclusive em títulos compostos. Ela
descreve o estado lexical da captura de 19-10-2026, não revoga decisões
arquiteturais fechadas no Gate. Nomes de arquivos, chaves de máquina e IDs são
preservados literalmente.

Object [C], Object Type [C], Property [C], Link [C], State [C], Permission [C],
Policy [C], Audit [C], Provenance [C], Lineage [C] e writeback [C] conservam
esse estado. Function, Action, Authority e Ontology estão TRADUZIDOS. O termo
primitive [NT] também permanece sem tradução. Fonte:
`entradas-2026-10-19.json:1`, entradas homônimas; State [C] corresponde à
entrada `State / operational state` [C] e writeback [C] à entrada
`write-back / webhook writeback` [C].

Neste documento, **contrato técnico** e **contract técnico** qualificam os
artefatos operacionais da DR-03. Não são o Contract jurídico da entrada
`contrato` do Léxico (`entradas-2026-10-19.json:1`). Operational Workflow e
Execution Workflow são sempre distintos; uso sem qualificador no original é
observado, sem reescrever a fonte.

**Tipos de delta:**

- **alinhado**: o II-A já contém a distinção ou o invariante comparado;
- **ausente no II-A**: o requisito específico não foi localizado no corpus
  indicado, mesmo quando há conceitos vizinhos;
- **divergente**: há diferença de formulação, estatuto ou proveniência a
  revisar;
- **formalização pendente**: a ideia está presente, mas falta o contract técnico
  ou o critério operacional fechado pelo Gate.

Ausência documental não prova ausência em todo o vault ou em runtime. Menção de
capacidade futura não prova implementação. Os 38 itens comparados são os
subtítulos de temas e gates abaixo; o mapeamento II-B a II-G conta como um item,
com seis destinos indicativos. Referências cruzadas não acrescentam itens.

## Definição, proveniência e vocabulário

### Definição de Ontology e expressão Digital Twin

**II-A diz:** a Language acrescenta “Digital Twin” à definição de Ontology
(`ONTOLOGY_LANGUAGE.md:12`); a Constitution e o registry apresentam a mesma
função ampla sem esse parêntese (`ONTOLOGY_CONSTITUTION.md:9–21`;
`ontology-language-registry.yaml:7–10`). As três fontes incluem representação,
lógica, mudança governada e controle da execução.

**Gate A diz:** DC-GA-046 define o protocolo operacional (`dr-03.md:335–338`);
F-GA-03-22 exige representação suficiente para os loops escolhidos, sem twin
completo (`dr-03.md:209–214`). DC-GA-066 descarta modelar a empresa inteira
antecipadamente (`dr-03.md:411–414`).

**Tipo de delta:** divergente.

**Sugestão para a revisão:** harmonizar as três definições, submetendo ao Nobel
a retirada do parêntese ou sua qualificação explícita como representação parcial
suficiente ao loop. A expressão isolada não demonstra exigência de cópia
exaustiva; a divergência textual e a ambiguidade precisam ser resolvidas.

Observação lexical, acrescentada na revisão do Claude Code: as três definições
começam por "sistema operacional que representa a realidade organizacional".
O Léxico mantém "sistema operacional da empresa / Enterprise OS" NÃO TRADUZIDO,
com a armadilha de usá-lo sem decompor planos e boundaries
(`entradas-2026-10-19.json:1`, entrada correspondente). A entrada `Ontology`
(TRADUZIDO) define o termo como representação + lógica + mutação governada +
authority + reconciliação, sem a expressão. Submeter ao Nobel se a redação
mantém a imagem ou passa à decomposição da entrada do Léxico.

### Proveniência temporal e base declarada

**II-A diz:** o relatório é datado de 05-09-2026 e declara DR-03 ratificada como
fonte (`II-A-ONTOLOGY-LANGUAGE-FOUNDATION-REPORT.md:3–5`). A versão registra a
mesma data efetiva e base, mantendo revisão pendente
(`ontology-version.json:2–10`); o changelog repete essa proveniência
(`ONTOLOGY_CHANGELOG.md:3–8`).

**Gate A diz:** a DR-03 informa fechamento em 29-09-2026 (`dr-03.md:5–6,22–23`);
DC-GA-069 já incorpora a correção posterior de DC-GA-144/145
(`dr-03.md:422–427`). O Closure informa 01-10-2026 e fecha essas decisões
(`closure-check.md:6,21–22,392–400`).

**Tipo de delta:** divergente.

**Sugestão para a revisão:** esclarecer qual versão da DR-03 fundamentou o II-A
e como ocorreu a ratificação mencionada. Preservar as datas e o histórico até
haver evidência; não corrigir retroativamente 05-09-2026 por inferência. O delta
compara os textos atuais, sem reconstruir uma cronologia não provada.

### Estatuto dos termos e Léxico posterior

**II-A diz:** classifica 15 termos como “Palantir-derived / ratified core terms”
(`ONTOLOGY_LANGUAGE.md:8–26`;
`II-A-ONTOLOGY-LANGUAGE-FOUNDATION-REPORT.md:163–168`). Object Type [C], Object
[C], Property [C], Link [C], State [C], Permission [C] e Policy [C] recebem
`origin: palantir-derived-ratified` e `status: adopted`
(`ontology-language-registry.yaml:30–94`). A Language explica que essa
classificação corresponde à adoção da task (`ONTOLOGY_LANGUAGE.md:133–137`).

**Gate A diz:** DC-GA-049 adota a linguagem mínima (`dr-03.md:346–348`), mas a
consolidação lexical posterior permanece obrigação própria
(`closure-check.md:222–226`). A captura mantém esses sete termos CANDIDATO
(`entradas-2026-10-19.json:1`, entradas correspondentes). Adotar o mecanismo não
encerra automaticamente a tradução lexical.

**Tipo de delta:** divergente.

**Sugestão para a revisão:** distinguir adoção arquitetural, tradução lexical e
ratificação documental do II-A. Não transformar `adopted` em prova de tradução
concluída nem apagar a adoção por causa de CANDIDATO. Submeter ao Nobel como
representar os dois estatutos na Language e no registry, sem reclassificá-los
neste documento.

### Cobertura da Primitive Language v0 (primitive [NT])

**II-A diz:** define os termos de representação, Function, Action, Permission
[C], Policy [C] e State [C] (`ONTOLOGY_LANGUAGE.md:12–26`). Decision Authority é
analítica (`ONTOLOGY_LANGUAGE.md:45–50`); Audit [C] e Action Log são candidatos
do II-A (`ONTOLOGY_LANGUAGE.md:69–77`). A lista não apresenta History/Feedback,
Lifecycle e Authority Contract técnico como o conjunto mínimo da DR-03; mutação
aparece na definição de Action, sem contract técnico de writeback [C].

**Gate A diz:** DC-GA-049 inclui Object Type [C], Object [C], Property [C], Link
[C], State [C], Function, Action–Mutation–Writeback [C], Authority Contract
técnico, History/Feedback e Lifecycle (`dr-03.md:346–348`). MAP-GA-03-G
explicita também reconciliação como parte do protocolo (`dr-03.md:577–595`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** apresentar uma correspondência do conjunto mínimo
com o vocabulário do II-A e indicar suas lacunas. Preservar as distinções
adicionais de Action Type, Execution Principal e Knowledge Relation; não tratar
o conjunto do Gate como lista excludente nem Action e writeback [C] como
sinônimos. Os itens seguintes detalham os contracts técnicos faltantes.

## Estado, semântica e risco

### State [C] Contract técnico v0

**II-A diz:** prevê composição de fontes, alterações governadas e lógica
derivada (`ONTOLOGY_CONSTITUTION.md:148–155`). O Stack reconhece que composição
e resolução ainda não possuem contrato técnico (`ONTOLOGY_STACK.md:62–71`). Não
define os campos obrigatórios por estado material.

**Gate A diz:** DC-GA-058 exige identidade/chave, definição semântica, fontes,
data/source owner, semantic owner, fonte autoritativa quando aplicável,
freshness, caminho de leitura, destino/responsável pela escrita, Provenance [C],
regra de reconciliação técnica e gatilhos de revalidação semântica
(`dr-03.md:379–383`). PG-GA-03-02 torna esses pontos avaliáveis
(`dr-03.md:643–655`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** submeter esse mínimo como contract técnico
normativo referenciado pelo futuro modelo operacional. Não promover campos de
managed notes a esse papel nem preencher owners, fontes e freshness sem
evidência do loop.

### Semantic owner e revalidação semântica

**II-A diz:** diferencia Information Authority de Decision Authority
(`ONTOLOGY_CONSTITUTION.md:137–142`) e admite responsabilidade por fonte
(`ONTOLOGY_CONSTITUTION.md:150–155`). Não explicita o direito de legitimar
significado separado do data/source owner nem gatilhos de revalidação sem
divergência técnica.

**Gate A diz:** F-GA-03-24 separa esses direitos e a detecção de semantic drift
(`dr-03.md:219–223`). DC-GA-058 e PG-GA-03-02 exigem os responsáveis e gatilhos
(`dr-03.md:379–383,643–655`); PG-GA-03-06 B exige reabrir significado por
mudança de processo, regra, owner, Policy [C], definição operacional ou exceção
recorrente, mesmo com valores consistentes (`dr-03.md:703–708`).

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** explicitar os dois direitos e a obrigação de
revalidar significado. Owner de nota, Information Authority e mantenedor técnico
não demonstram por si semantic legitimacy do cliente; a atribuição concreta
depende de evidência institucional.

### Action Contract técnico v0 e Action Type / Action

**II-A diz:** Action Type é schema/contract técnico; Action é ocorrência
(`ONTOLOGY_CONSTITUTION.md:102–112`; `ONTOLOGY_LANGUAGE.md:22–23`). A definição
não enumera os requisitos de admissão de uma Action material.

**Gate A diz:** DC-GA-053 exige alvo/estado, inputs, preconditions, mutação
proposta, execution principal, authority requirement, risk tier de desenho,
efeitos externos, pós-condição esperada, Audit [C] e tratamento de
falha/reconciliação (`dr-03.md:358–364`). PG-GA-03-04 exige esse mínimo antes da
entrada em produção (`dr-03.md:664–677`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** ligar Action Type ao contract técnico mínimo e
Action à sua invocação/versionamento verificável. Preservar schema versus
ocorrência. Aprovar documentação não equivale a implementar executor ou
autorizar uma Action concreta.

### Risk tier no desenho e writeback [C] externo

**II-A diz:** admite aprovação/confirmação quando aplicável
(`ONTOLOGY_CONSTITUTION.md:139–142`), mas o fluxo de avaliação não define risk
tier (`ONTOLOGY_CONSTITUTION.md:107–112`). Não localizei a regra de elevação por
efeito externo no corpus indicado.

**Gate A diz:** DC-GA-053 define risco principalmente por reversibilidade ×
alcance e eleva writeback [C] externo em um nível por padrão, salvo
justificativa explícita (`dr-03.md:358–364`). MAP-GA-03-E e PG-GA-03-04 mantêm
essa regra (`dr-03.md:534–555,664–677`).

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** incorporar o critério no desenho da Action e na
avaliação de authority, incluindo justificativa da exceção ao incremento. Não
inventar score numérico, novos níveis ou uma classificação universal por nome da
ferramenta.

## Authority e delegação

### Authority como contract técnico composto

**II-A diz:** Permission [C] é técnica, Information Authority qualifica o
recurso e Decision Authority resulta de principal, Permission [C], Policy [C],
Action Type, estado e aprovação aplicável (`ONTOLOGY_CONSTITUTION.md:137–146`;
`ONTOLOGY_LANGUAGE.md:45–50`). A composição existe, mas legitimacy/owner, right
e scope não são discriminados como no Gate.

**Gate A diz:** DC-GA-054 exige legitimacy/owner + principal + right + scope +
condições/estado + Action (`dr-03.md:365–367`). MAP-GA-03-D distingue
legitimidade semântica/institucional, principal, direito, escopo e condições
(`dr-03.md:513–531`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** alinhar a composição de Decision Authority ao
Authority Contract técnico, explicitando os componentes faltantes. Não reduzir
legitimidade a Policy [C] nem criar uma entidade mágica de autoridade ou campo
universal obrigatório no frontmatter.

### Rights v0

**II-A diz:** define Permission [C], Policy [C] e Decision Authority
(`ONTOLOGY_LANGUAGE.md:24–25,45–50`). O relatório preserva o teto informacional
`none/read/propose/write` de AgentAccess
(`II-A-ONTOLOGY-LANGUAGE-FOUNDATION-REPORT.md:81–87`), sem vocabulário de cinco
direitos operacionais.

**Gate A diz:** DC-GA-055 adota inicialmente READ, PROPOSE, EXECUTE, APPROVE e
ADMIN, sem IAM próprio e com refinamento apenas por falha real
(`dr-03.md:368–371`). MAP-GA-03-D explicita esses direitos (`dr-03.md:519–529`).

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** referenciar os cinco direitos no contract técnico
de authority. Não mapear automaticamente `AgentAccess: write` para EXECUTE,
APPROVE ou ADMIN; o teto informacional continua tendo escopo distinto.

### Human-in-the-Loop proporcional ao risco

**II-A diz:** inclui aprovação/confirmação quando aplicável
(`ONTOLOGY_CONSTITUTION.md:139–142`); direct writes de engenharia exigem
ratificação humana quando requerida (`ONTOLOGY_CONSTITUTION.md:119–124`). Não
liga essas condições aos três regimes operacionais do Gate.

**Gate A diz:** DC-GA-056 diferencia baixo risco, com delegação e Audit [C];
médio, com proposta automatizada e aprovação humana; alto, com análise ou
recomendação automatizada e decisão/execução humana, salvo delegação explícita
posterior (`dr-03.md:372–375`). MAP-GA-03-E detalha os regimes
(`dr-03.md:534–555`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** tornar o regime uma consequência do risco e da
delegação explícita da Action. Preservar a possibilidade de execução delegada de
baixo risco e não universalizar aprovação humana para toda operação.

### Credential ceiling

**II-A diz:** separa acesso técnico de authority e limita o significado de
AgentAccess (`ONTOLOGY_CONSTITUTION.md:137–146`), mas não enuncia a relação
entre escopo da credencial no sistema-alvo e authority concedida.

**Gate A diz:** DC-GA-054 compõe authority por legitimidade, principal, direito,
escopo, condições/estado e Action (`dr-03.md:365–367`). O handoff DR-05 exige
testar credential scope ≤ authority concedida pelo contract técnico, evitando
que a Engine seja a única barreira contra excesso de poder
(`dr-03.md:852–856,895–896`). O Closure preserva esse mínimo e adia enforcement
granular para DR-13 (`closure-check.md:328–331`).

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** referenciar o constraint nas futuras avaliações de
bindings e execução, com prova técnica do escopo. Esta comparação não acessa
credenciais, não valida autenticação e não antecipa arquitetura de segurança.

## Reconciliation, história e mudança

### Reconciliação no fluxo constitucional

**II-A diz:** reconciliação já integra a responsabilidade futura da Engine
(`ONTOLOGY_CONSTITUTION.md:56–60`; `ONTOLOGY_LANGUAGE.md:14`;
`ontology-language-registry.yaml:19–22`). O fluxo resumido passa de Action a
mutação, novo estado e Audit [C], sem reconciliação explícita
(`ONTOLOGY_CONSTITUTION.md:107–115`).

**Gate A diz:** DC-GA-059 exige observação e reconciliação de representação ×
realidade em Actions externas sujeitas a divergência (`dr-03.md:384–386`).
MAP-GA-03-F compara os dois lados à pós-condição, encaminha pendência,
compensação ou escalonamento e atualiza estado/história (`dr-03.md:558–574`).
DC-GA-146 exige no mapa mestre Action → Mutation/Writeback [C] → Reconciliation
→ Reconciled State [C] (`closure-check.md:401–404`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** explicitar reconciliação no fluxo e o contract
técnico de pós-condição/observação/pendência. Não registrar o conceito como
ausente, presumir atomicidade distribuída ou declarar execução fechada só porque
uma chamada retornou sucesso.

### Decision History / Audit [C]

**II-A diz:** Audit [C] é evidência operacional de contrato técnico futuro,
distinta do histórico Git; Action Log registra ocorrências ainda não
implementadas (`ONTOLOGY_LANGUAGE.md:69–77`). O Stack distingue Git e relatórios
existentes de observabilidade ontológica ausente (`ONTOLOGY_STACK.md:138–147`).

**Gate A diz:** DC-GA-060 exige actor/principal, proposta, autorização,
Action/versão, antes/depois relevante, efeito externo e resultado material,
proporcionalmente ao risco (`dr-03.md:387–390`). F-GA-03-15 exige reconstruir
decisão e efeito (`dr-03.md:188–190`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** distinguir o dever normativo de capturar história
da implementação futura de Action Log. Candidatura do componente não torna
opcional o conteúdo mínimo fechado pelo Gate; Git ou log técnico isolado não
provam cobertura da cadeia. Não exigir ledger monolítico.

### Ontology Change Lifecycle v0

**II-A diz:** mudanças constitucionais exigem revisão de contratos técnicos,
registries, validators, testes e changelog (`ONTOLOGY_CONSTITUTION.md:163–167`).
O Stack registra engenharia implementada e governança de runtime planejada
(`ONTOLOGY_STACK.md:127–136`). Não fixa o lifecycle operacional comum completo.

**Gate A diz:** DC-GA-061 fecha Create → Inspect → Validate → Change → Test →
Approve → Activate/Execute → Observe → Evolve/Deprecate (`dr-03.md:391–394`).
PG-GA-03-07 exige owner semântico, impacto, teste, aprovação por risco,
observação e migração/depreciação necessária (`dr-03.md:710–721`). DC-GA-062
adia maquinaria complexa por gatilho (`dr-03.md:395–399`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** reconhecer o lifecycle como mínimo normativo,
preservando os gates de engenharia existentes e adicionando observação e
evolução de recursos operacionais. Não converter aprovação documental em
ativação de runtime nem tornar branching obrigatório.

## Responsabilidades, fronteiras e continuidade

### Technical Stewardship não concede Authority

**II-A diz:** atribui ao OrisonOS organizational knowledge/control authority e à
Elpis executable asset/runtime authority como hipóteses atuais
(`ONTOLOGY_CONSTITUTION.md:25–48`). A separação entre raciocínio e autoridade
está explícita (`ONTOLOGY_CONSTITUTION.md:126–146`); o teorema sobre manutenção
técnica de semântica de terceiros não está.

**Gate A diz:** DC-GA-143 exige explicitar que manter tecnicamente um artefato
não concede semantic nem operational authority (`closure-check.md:389–391`). O
invariante inclui manter schema, Functions e Actions sem adquirir os direitos
institucionais do cliente (`closure-check.md:150–153`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** acrescentar a distinção expressa junto à matriz de
responsabilidades. A authority técnica da Elpis sobre seus ativos não legitima
significado nem decisão operacional do cliente; essa condição precisa acompanhar
qualquer projeção futura de execução.

### Fronteira funcional fechada versus hipótese de implementação

**II-A diz:** a matriz é “Hipótese atual de responsabilidade”, com divisão por
responsabilidade, sem filesystem rígido (`ONTOLOGY_CONSTITUTION.md:23–52`). Não
enuncia diretamente que representação/estado devem existir independentemente do
runtime que raciocina e executa.

**Gate A diz:** DC-GA-144 fecha essa independência e permite que Umbrella/Elpis
implemente Engine/Toolchain/Execution sob contracts técnicos de authority
(`closure-check.md:392–396`). DC-GA-069 já foi reconciliada para esse estatuto
(`dr-03.md:422–427`); CT-GA-040 separa fechamento funcional de atribuição física
(`closure-check.md:261–288`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** explicitar o invariante fechado, preservando como
hipóteses as atribuições concretas da matriz. Não tratar toda a matriz como
decisão final nem reabrir como hipótese a independência funcional já fechada.

### Future Bridge e atribuição física

**II-A diz:** Future Bridge é hipótese de substrate governado de Action e
federação, NOT IMPLEMENTED; a matriz não fixa filesystem
(`ONTOLOGY_CONSTITUTION.md:35–52`). Engine, Bridge e modelos futuros estão
adiados (`ONTOLOGY_CONSTITUTION.md:163–167`; `BOOTSTRAP_II_STATUS.md:8–18`).

**Gate A diz:** DC-GA-145 adia atribuição física até desenho conjunto
pós-canonização, com protocolo, ownership e contracts técnicos aprovados
mapeáveis a storage/runtime/tooling (`closure-check.md:397–400`). DC-GA-144
fecha apenas o nível funcional (`closure-check.md:392–396`).

**Tipo de delta:** alinhado.

**Sugestão para a revisão:** preservar o estado de hipótese e não implementação
do Bridge, sem elevá-lo a componente obrigatório. O Gate não determina um vault
por cliente nem condiciona literalmente a atribuição física à conversão de todas
as unidades na Elpis. Sequências adicionais precisam ser propostas como
planejamento, não como texto de DC-GA-145.

### ID imutável e identidade operacional

**II-A diz:** preserva ID imutável de recurso gerenciado, rejeita paths e
filenames como identidade semântica primária e adia a definição da chave
operacional; ID de nota não vira automaticamente chave de Object [C]
(`ONTOLOGY_CONSTITUTION.md:70–80`;
`II-A-ONTOLOGY-LANGUAGE-FOUNDATION-REPORT.md:48–54`).

**Gate A diz:** DC-GA-050 exige identidade estável ao longo do lifecycle
(`dr-03.md:349–352`). O handoff Implementação pós-Gate exige ID próprio imutável
para Object [C]/Resource no OrisonOS; título e filename são labels mutáveis
(`dr-03.md:863–867`).

**Tipo de delta:** alinhado.

**Sugestão para a revisão:** preservar a distinção e levar o constraint ao
futuro modelo operacional. Não renomear ID, convertê-lo automaticamente em chave
de negócio nem usar a estabilidade do path como substituto da identidade.

### Information Schema não é Object [C] Model

**II-A diz:** NoteType não é Object Type [C]; InformationAuthority classifica o
recurso informacional; State [C] e demais campos ontológicos ficam reservados
para schemas próprios (`ONTOLOGY_CONSTITUTION.md:78–84`;
`ONTOLOGY_LANGUAGE.md:139–143`; `OrisonOS/AGENTS.md:166–175`). O Stack declara
modelo operacional não implementado (`ONTOLOGY_STACK.md:30–49`).

**Gate A diz:** F-GA-03-04 distingue schema de instância (`dr-03.md:150–151`);
DC-GA-049/050 exigem linguagem e identidade operacionais (`dr-03.md:346–352`).
DC-GA-051 distingue canon documental de estado operacional (`dr-03.md:353–355`).

**Tipo de delta:** alinhado.

**Sugestão para a revisão:** preservar essa defesa já existente. A DR-03 não
impõe essas chaves específicas do Information Schema; tampouco autoriza
interpretar qualquer nota ou seu Lifecycle documental como instância/estado
operacional. A lacuna está nos contracts técnicos futuros.

### Knowledge Relation não é Link [C]

**II-A diz:** Knowledge Relations relacionam recursos de informação; Link [C]
relaciona instâncias operacionais tipadas; Obsidian Graph não é o grafo
operacional (`ONTOLOGY_CONSTITUTION.md:86–98`; `ONTOLOGY_LANGUAGE.md:145–148`).
O Stack explicita que as primeiras existem e as relações operacionais não
(`ONTOLOGY_STACK.md:51–60`).

**Gate A diz:** DC-GA-049 inclui Link [C] no protocolo (`dr-03.md:346–348`);
DC-GA-068 trata Connections·Relações como candidata a relações tipadas, sem
equivalência nominal automática (`dr-03.md:418–421`). F-GA-03-18 preserva essa
cautela (`dr-03.md:198–201`).

**Tipo de delta:** alinhado.

**Sugestão para a revisão:** manter a separação existente. Não converter Parent,
Related ou Sources em relações operacionais nem criar arestas para simular um
modelo ainda não implementado. O Gate não exige essa conversão.

### Function propõe; Action governa a mutação

**II-A diz:** Function não concede mutation authority e Action é a fronteira de
mutação governada (`ONTOLOGY_CONSTITUTION.md:100–115`). Direct writes de
engenharia explicitamente autorizados possuem regime transitório próprio
(`ONTOLOGY_CONSTITUTION.md:117–124`).

**Gate A diz:** DC-GA-052 e MAP-GA-03-C mantêm proposta separada da mutação
autorizada (`dr-03.md:356–357,493–510`). PG-GA-03-03 proíbe escrita implícita
por ferramenta ou executor (`dr-03.md:657–662`).

**Tipo de delta:** alinhado.

**Sugestão para a revisão:** preservar o invariante. A exceção de engenharia do
II-A não é nova decisão do Gate nem autorização geral de integração; não
transformar scripts ou tasks de escrita em Ontology Actions apenas por
submetê-los a revisão documental.

### Identidade do raciocínio e Execution Principal

**II-A diz:** AI reasoning não concede AI authority; identidade do agente
Orison/Elpis identifica o raciocínio, e Execution Principal identifica sob cuja
autoridade ocorre a execução (`ONTOLOGY_CONSTITUTION.md:126–135`). Não presume
usuário interativo universal.

**Gate A diz:** DC-GA-057 exige principal/contract técnico explícito, sem
authority por acesso a ferramentas (`dr-03.md:376–378`). MAP-GA-03-D admite
principal humano, identidade de serviço ou automação (`dr-03.md:513–531`). O
termo Palantir agent/agentic [NT] continua sem tradução
(`entradas-2026-10-19.json:1`, entrada `agent / agentic`).

**Tipo de delta:** alinhado.

**Sugestão para a revisão:** preservar a distinção e a pluralidade de
principals. Não transportar automaticamente o sentido Palantir agent [NT] para a
identidade dos agentes Orison nem deduzir authority do nome/modelo executor.

### Estado operacional composto e fontes especializadas

**II-A diz:** System of Record governa uma responsabilidade de dados, sem ser
necessariamente o estado operacional completo; não requer copiar todos os dados
para Obsidian (`ONTOLOGY_CONSTITUTION.md:148–155`;
`ONTOLOGY_LANGUAGE.md:52–55`).

**Gate A diz:** DC-GA-051 exige ownership/Provenance [C] por estado relevante e
distingue canon documental de representação operacional (`dr-03.md:353–355`).
F-GA-03-06/07 recusam fonte universal monolítica (`dr-03.md:154–162`).

**Tipo de delta:** alinhado.

**Sugestão para a revisão:** preservar essa formulação. A concentração de
representação ou referências não implica centralização de todos os dados
físicos. O alinhamento não dispensa o State [C] Contract técnico detalhado.

### Operational Workflow e Execution Workflow

**II-A diz:** distingue logic/execution plane de representação e não lhes dá
filesystem rígido (`ONTOLOGY_CONSTITUTION.md:25–48`), mas não define os dois
envelopes de processo. O relatório usa o termo de orquestração de execução
apenas na relação de ativos que não foram alterados
(`II-A-ONTOLOGY-LANGUAGE-FOUNDATION-REPORT.md:222–230`), sem formalizar o
mapping.

**Gate A diz:** DC-GA-070 exige distinguir Operational Workflow, institucional,
de Execution Workflow, coordenação digital, com mapping e authority explícitos
(`dr-03.md:428–433`). F-GA-03-25 impede compartilhar automaticamente principal,
contract técnico e lifecycle (`dr-03.md:224–228`). O Léxico conserva a distinção
(`entradas-2026-10-19.json:1`, entrada `workflow`).

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** incluir referência à distinção nos futuros modelos
de execução, sem criar dois runtimes obrigatórios nem inferir que toda ação
institucional terá uma Action técnica. Qualificar os usos na revisão.

### SUSTAIN e os três branches pós-resultado

**II-A diz:** o fluxo termina em novo estado e Audit [C]
(`ONTOLOGY_CONSTITUTION.md:107–112`). O Stack inclui observabilidade
(`ONTOLOGY_STACK.md:138–147`), mas não descreve SUSTAIN, DEEPEN e LEARN ou a
obrigação continuada de manter o loop verdadeiro.

**Gate A diz:** DC-GA-141 fecha os três branches independentes
(`closure-check.md:376–382`); DC-GA-147 liga SUSTAIN a reconciliação técnica,
revalidação semântica, stewardship técnico específico e saúde operacional,
associando recorrência econômica à obrigação real (`closure-check.md:405–409`).
MAP-GA-CC-A mostra o retorno de SUSTAIN ao runtime (`closure-check.md:90–127`).

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** referenciar o canon transversal de continuidade e
explicitar como a Ontology sustenta reconciliação e revalidação recorrentes. Não
exigir que a Language incorpore toda a arquitetura comercial nem fazer expansão
ou Productization substituírem a manutenção do loop.

### Productization e obrigação de manutenção

**II-A diz:** separa autoridade de ativos/runtime e adia componentes futuros
(`ONTOLOGY_CONSTITUTION.md:30–48,163–167`), mas não trata de consolidação de
obrigações de manutenção nem da comparação econômica entre lifecycles.

**Gate A diz:** DC-GA-142 define promoção para lifecycle de
domínio/compartilhado como consolidação de N obrigações específicas já mantidas
pela Orison quando o lifecycle consolidado é superior às obrigações paralelas
(`closure-check.md:383–388`). Não é o primeiro nascimento de obrigação futura.

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** registrar a dependência transversal para futura
avaliação de Engine/Toolchain compartilhados. A omissão não exige inserir a
doutrina econômica inteira no II-A nem promover o Bridge por antecipação;
qualquer incorporação deve respeitar o escopo do canon correspondente.

### Mecânica compartilhada e semântica institucional

**II-A diz:** Language, Engine e Toolchain possuem funções distintas; o OrisonOS
detém o vocabulário e a Elpis o referencia sem duplicar registry
(`ONTOLOGY_CONSTITUTION.md:50–68`). A matriz é interna à Umbrella
(`ONTOLOGY_CONSTITUTION.md:23–48`); não explicita a separação entre mecânica
reutilizável e significado específico de cada instituição.

**Gate A diz:** DC-GA-048 separa Engine/Toolchain compartilháveis de
significados, regras, limites, authority, exceções e bindings institucionais
(`dr-03.md:342–345`). DC-GA-067 e MAP-GA-03-B/G definem o template que recebe
semântica concreta (`dr-03.md:415–417,470–491,577–627`).

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** explicitar o princípio e o vínculo com o template
mínimo. Vocabulário canônico compartilhado não torna as definições de negócio
dos clientes propriedade semântica da Orison, nem fixa packaging ou topologia.

### Crescimento por loop e admissão de representação

**II-A diz:** reserva schemas operacionais e mantém o modelo não implementado
(`ONTOLOGY_LANGUAGE.md:139–148`; `ONTOLOGY_STACK.md:30–71`), mas não fixa o loop
como condição de modelagem ou rejeita expressamente modelagem integral prévia.

**Gate A diz:** F-GA-03-21/22 exigem o mínimo suficiente ao loop escolhido
(`dr-03.md:209–214`); DC-GA-066 descarta whole-company Ontology antecipada
(`dr-03.md:411–414`). PG-GA-03-01 bloqueia modelagem sem loop ou semantic owner
(`dr-03.md:631–641`).

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** incorporar o critério de crescimento ao desenho
futuro. Lacunas do Stack não são backlog automático de componentes; a escolha de
um primeiro loop continua exigindo autorização e evidência próprias.

## Presença dos sete gates da DR-03

Os itens abaixo avaliam o conteúdo dos gates, não a existência de um executor.
Não localizei os sete protocolos como gates próprios no corpus II-A. Um
invariante pode estar alinhado mesmo sem formulário separado; critérios parciais
são formalização pendente. Os PASS técnicos históricos do relatório II-A não
certificam esses gates operacionais.

### PG-GA-03-01 — Object [C] Admission Gate

**II-A diz:** distingue schema/instância e reserva o modelo futuro
(`ONTOLOGY_CONSTITUTION.md:78–84`; `ONTOLOGY_STACK.md:30–38`), sem checklist de
admissão por loop, identidade, significado e semantic owner.

**Gate A diz:** PG-GA-03-01 exige loop, entidade/evento, chave estável,
características e relações necessárias à decisão e quem legitima significado;
sem loop ou semantic owner, não modelar (`dr-03.md:631–641`).

**Tipo de delta:** ausente no II-A.

**Sugestão para a revisão:** referenciar o gate como pré-condição do modelo
futuro. Não usar existência de nota ou de campos válidos como admissão
operacional automática.

### PG-GA-03-02 — State [C] Contract técnico Gate

**II-A diz:** reconhece fontes compostas e responsabilidade por dados
(`ONTOLOGY_CONSTITUTION.md:148–155`), sem requisitos por campo e sem separar
direitos semânticos e factuais.

**Gate A diz:** PG-GA-03-02 contém nove perguntas, incluindo semantic owner,
data/source authority, freshness, escrita, reconciliação e revalidação
(`dr-03.md:643–655`), operacionalizando DC-GA-058 (`dr-03.md:379–383`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** preservar as nove dimensões e distinguir ausência
de evidência de requisito satisfeito. A regra de fontes do II-A é insumo; não
demonstra o contract técnico de cada estado material.

### PG-GA-03-03 — Function/Action Boundary Gate

**II-A diz:** lê/calcula/projeta versus mudança governada, sem autoridade de
mutação implícita para Function (`ONTOLOGY_CONSTITUTION.md:102–112`;
`ONTOLOGY_LANGUAGE.md:21–23`).

**Gate A diz:** PG-GA-03-03 separa leitura/cálculo/inferência de alteração de
estado ou mundo externo; edits propostos seguem proposta até Action autorizada
(`dr-03.md:657–662`).

**Tipo de delta:** alinhado.

**Sugestão para a revisão:** preservar o conteúdo e acrescentar referência ao
gate, se útil. O alinhamento é semântico; não afirma que o protocolo exista como
gate nomeado, que haja enforcement de runtime ou que toda Function atual tenha
sido auditada.

### PG-GA-03-04 — Action Contract técnico Gate

**II-A diz:** define Action Type, Action e avaliação de autoridade, sem o mínimo
de entrada em produção (`ONTOLOGY_CONSTITUTION.md:102–112,137–142`).

**Gate A diz:** PG-GA-03-04 exige alvo/efeito esperado, inputs/preconditions,
principal/direito, risco de desenho, incremento de writeback [C], efeitos
externos, pós-condição, Audit [C] e caminho de falha/reconciliação
(`dr-03.md:664–677`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** vincular esses critérios ao contract técnico e
reter bloqueio de produção quando faltarem. A definição de Action Type não
substitui evidência dos campos exigidos.

### PG-GA-03-05 — Authority Gate

**II-A diz:** Permission [C] não equivale a Decision Authority e AgentAccess não
autoriza toda mutação (`ONTOLOGY_CONSTITUTION.md:137–146`), mas não apresenta o
teste de legitimidade, direitos, escopo/estado e delegação por risco.

**Gate A diz:** PG-GA-03-05 exige quem legitima significado/regra, quem lê,
propõe, executa e aprova, escopo/estado e risco delegável. A permissão técnica
isolada é insuficiente (`dr-03.md:679–688`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** preservar o teste inteiro, com Rights v0 como
vocabulário. Não usar aprovação genérica, teto de acesso ou capacidade técnica
como resposta aos direitos institucionais.

### PG-GA-03-06 — Reconciliation Gate

**II-A diz:** Engine terá reconciliação (`ONTOLOGY_CONSTITUTION.md:56–60`), mas
seu contract técnico permanece adiado
(`II-A-ONTOLOGY-LANGUAGE-FOUNDATION-REPORT.md:318–324`).

**Gate A diz:** PG-GA-03-06 A observa sistema-alvo e representação, compara
pós-condição, marca consistent/pending/failed e reconcilia, compensa ou escala
antes do fechamento técnico (`dr-03.md:690–701`). A parte B reabre significado
por gatilho mesmo com consistência técnica (`dr-03.md:703–708`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** preservar A e B como obrigações distintas. Uma
avaliação documental pode verificar provas e apontar pendências; não executa
compensação nem atribui ao avaliador authority para encerrar a execução.

### PG-GA-03-07 — Ontology Change Gate

**II-A diz:** exige revisão de contratos técnicos, registries, validators,
testes e changelog (`ONTOLOGY_CONSTITUTION.md:163–167`), com engenharia
implementada e governança operacional planejada (`ONTOLOGY_STACK.md:127–136`).

**Gate A diz:** PG-GA-03-07 exige loop, semantic owner, impacto em instâncias,
Functions e Actions existentes, teste, aprovação por risco, observação de
regressão e migração/depreciação necessária (`dr-03.md:710–721`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** completar o gate de engenharia com as dimensões
semânticas e operacionais. Preservar a alternativa de mudança controlada
simples; o Gate não obriga a criar branching nem proposal tooling.

## Insumo às etapas futuras e confirmações

### Mapeamento indicativo II-B a II-G

**II-A diz:** as seis etapas estão bloqueadas e dependem de revisão ou
autorização próprias (`BOOTSTRAP_II_STATUS.md:8–18`). Constitution e relatório
mantêm modelos, Engine e Bridge adiados (`ONTOLOGY_CONSTITUTION.md:163–167`;
`II-A-ONTOLOGY-LANGUAGE-FOUNDATION-REPORT.md:318–326`). Não há rastreio desses
destinos aos IDs da DR-03 fechada.

**Gate A diz:** DC-GA-047 exige protocolo antes do substrate
(`dr-03.md:339–341`); DC-GA-067 e MAP-GA-03-G fornecem template funcional
(`dr-03.md:415–417,577–627`). O handoff pós-Gate exige desenho conjunto
(`dr-03.md:863–867`), preservando DC-GA-144/145 (`closure-check.md:392–400`).

**Tipo de delta:** formalização pendente.

**Sugestão para a revisão:** usar as correspondências abaixo apenas como insumos
documentais. Elas não são roadmap, sequência nova, destravamento das etapas ou
definição de responsável/runtime.

- **II-B — Object [C] Model:** etapa em `BOOTSTRAP_II_STATUS.md:8`; insumos
  DC-GA-049/050/051 (`dr-03.md:346–355`), DC-GA-058 (`dr-03.md:379–383`),
  DC-GA-066 (`dr-03.md:411–414`), PG-GA-03-01/02 (`dr-03.md:631–655`) e handoff
  de ID (`dr-03.md:863–867`). Sugerir identidade, mínimo do loop e contract
  técnico de estado; não equiparar NoteType ao modelo operacional.
- **II-C — Action + Authority Model:** etapa em `BOOTSTRAP_II_STATUS.md:9`;
  insumos DC-GA-052 a 057 (`dr-03.md:356–378`), MAP-GA-03-C/D/E
  (`dr-03.md:493–555`), PG-GA-03-03/04/05 (`dr-03.md:657–688`) e credential
  ceiling no handoff DR-05 (`dr-03.md:852–856`). Sugerir estrutura dos contracts
  técnicos, risco e delegação, sem criar IAM ou autorizações reais.
- **II-D — Ontology Engine Contract técnico:** etapa em
  `BOOTSTRAP_II_STATUS.md:10`; insumos DC-GA-058 a 061 (`dr-03.md:379–394`),
  MAP-GA-03-F/G (`dr-03.md:558–613`), PG-GA-03-06 (`dr-03.md:690–708`) e
  DC-GA-146 (`closure-check.md:401–404`). Sugerir responsabilidades de
  resolução, gating, efeitos, reconciliação técnica, revalidação semântica,
  história e lifecycle; não definir backend.
- **II-E — Ontology Toolchain Architecture:** etapa em
  `BOOTSTRAP_II_STATUS.md:11`; insumos DC-GA-061/062 (`dr-03.md:391–399`),
  DC-GA-067 (`dr-03.md:415–417`), verbos do MAP-GA-03-G (`dr-03.md:615–627`) e
  PG-GA-03-07 (`dr-03.md:710–721`). Sugerir ferramentas necessárias para cumprir
  os contratos técnicos e testar os gates; não inferir autoridade da instalação
  de ferramenta.
- **II-F — Umbrella Semantic Rebase:** etapa em `BOOTSTRAP_II_STATUS.md:12`;
  insumos DC-GA-048 (`dr-03.md:342–345`), DC-GA-069/070 (`dr-03.md:422–433`) e
  DC-GA-143/144 (`closure-check.md:389–396`). Sugerir revisão das fronteiras de
  significado, execução, manutenção técnica, Operational Workflow e Execution
  Workflow, sem converter hipóteses de localização em decisão física.
- **II-G — Elpis/Bridge adaptation:** etapa em `BOOTSTRAP_II_STATUS.md:13`;
  insumos DC-GA-052/053/054/057 (`dr-03.md:356–378`), DC-GA-059/060
  (`dr-03.md:384–390`), DC-GA-067 (`dr-03.md:415–417`), MAP-GA-03-G
  (`dr-03.md:577–627`), handoffs DR-05/pós-Gate (`dr-03.md:852–856,863–867`) e
  DC-GA-145/146 (`closure-check.md:397–404`). Sugerir avaliar a adaptação sob
  contracts técnicos aprovados; não pressupor que um Bridge deva existir para
  toda leitura ou que autoridade de runtime seja autoridade institucional.

O marcador DR04_PENDING do II-A é preservado como estado daquele documento
(`BOOTSTRAP_II_STATUS.md:15–18`). O Closure declara ter consumido DR-04 a 06
(`closure-check.md:31–39`); isso não prova incorporação dessas unidades pelo
II-A. Qualquer atualização desse marcador depende de revisão própria, sem
substituir a leitura das unidades pelo mapeamento acima.

### Limites de implementação e simplicidade já preservados

**II-A diz:** ferramentas não conferem authority e semântica não depende de
plugin (`ONTOLOGY_CONSTITUTION.md:62–68`). Não há Action Engine, event sourcing,
máquina de estados ou transação distribuída universais
(`ONTOLOGY_CONSTITUTION.md:114–115`). Canvas é projeção sem authority ontológica
(`ONTOLOGY_CONSTITUTION.md:157–161`). A versão mantém revisão pendente e
Engine/Action substrate não implementados (`ontology-version.json:3–10`).

**Gate A diz:** DC-GA-047 separa protocolo de ferramenta (`dr-03.md:339–341`);
DC-GA-062/063/064 adiam maquinaria por gatilho e DC-GA-065 descarta framework
universal de transação/rollback (`dr-03.md:395–410`). DC-GA-144/145 separam
fronteira funcional da execução física (`closure-check.md:392–400`); o Closure
confirma separação entre decisões e implementação (`closure-check.md:216–220`).

**Tipo de delta:** alinhado.

**Sugestão para a revisão:** preservar esses limites e o estado de revisão.
Nenhum delta deste documento pede instalação, integração, migração,
implementação de Object [C] Model, Action substrate ou Bridge. Os PASS
históricos do relatório II-A não certificam conformidade atual do vault ou
implementação dos contracts técnicos do Gate.

## Resumo para a revisão do Nobel

Contagem dos 38 itens, incluindo separadamente os sete gates e uma vez o
mapeamento II-B a II-G:

| Tipo                  | Itens |
| --------------------- | ----: |
| alinhado              |     9 |
| ausente no II-A       |    10 |
| divergente            |     3 |
| formalização pendente |    16 |
| Total                 |    38 |

**Sugestão de prioridade 1:** revisar os contracts técnicos de estado, Action e
authority, com owners semântico/factual distintos, risk tier, Rights v0, HITL e
credential ceiling. As definições amplas do II-A não demonstram esses
requisitos.

**Sugestão de prioridade 2:** tornar explícitos o fechamento funcional de
DC-GA-144, Stewardship ≠ Authority e a cadeia constitucional de reconciliação,
incluindo revalidação semântica e SUSTAIN. Preservar o adiamento físico de
DC-GA-145.

**Sugestão de prioridade 3:** harmonizar definição, estatuto lexical e
proveniência antes da ratificação: Digital Twin, termos adotados versus
CANDIDATO e a relação entre 05-09-2026, 29-09-2026 e 01-10-2026. A decisão de
redação e ratificação permanece integralmente com o Nobel.
