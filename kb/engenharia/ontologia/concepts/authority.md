# Authority

> **Propósito**: o que dá a uma Action o direito de acontecer: authority como
> contract composto de legitimidade, principal, right, scope e condições, com
> aprovação humana proporcional ao risco.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-03.md`, DC-GA-054 a 057, MAP-GA-03-D,
> MC-03-002, MC-03-008, F-GA-03-09 a 11 e PG-GA-03-05 (Gate A, fechada em
> 29-09-2026); credential ceiling em `~/Palantir/conversao/dr-05.md`,
> F-GA-05-17 e DC-GA-098
>
> **Validado em**: 21-10-2026

---

## Visão geral

Authority não é permission. Ela emerge de legitimidade + principal ou
identidade + scope + right + condições + estado + Action Contract; permission
técnica é só uma parte (F-GA-03-09).

Linguagem: authority é TRADUZIDO (Authority Stack); Permission e Policy são
CANDIDATO, e Permission ≠ authority; agent é NÃO TRADUZIDO e não é o agente da
Elpis; "environment" é NÃO TRADUZIDO e aparece só no MAP reproduzido. "Authority
Contract" é contract técnico. SME é CANDIDATO.

---

## O conceito

### Legitimidade semântica é humana

O sistema pode formalizar definições e direitos de decisão; não pode sozinho
legitimar o significado de um conceito interno da empresa-alvo (F-GA-03-10).
Quem valida significado, definições concorrentes e exceções em cada deployment
fica para as DR-04/05 (GP-GA-018).

### AI reasoning ≠ AI authority

Agent ou model pode escolher uma Function ou propor uma Action; a execução usa
authority delegada por um principal ou contract explícito (F-GA-03-11). Models
e agents nunca ganham authority só por terem acesso a tools (DC-GA-057 ·
CONVERTER/REFINAR). Agents recebem contexto, tools e Actions delimitados, e a
execução ocorre sob principal e Authority Contract (MC-03-008 ·
CONVERTER/REFINAR).

### Authority como contract composto

Authority não vira primitiva mágica: é legitimidade/owner + principal + right +
scope + condições/estado + Action (DC-GA-054 · ADAPTAR/REFINAR). A separação
Decisor/Produtor da Elpis e seus limites de write viram um modelo explícito em
que a permission técnica fica subordinada a rights, scope, condições e
legitimidade (MC-03-002 · ADAPTAR/REFINAR).

### MAP-GA-03-D · Authority Stack v0 (reproduzido da fonte)

```text
SEMANTIC / INSTITUTIONAL LEGITIMACY
quem pode definir/validar o significado e a regra
        +
EXECUTION PRINCIPAL
human · service identity · automation/agent identity
        +
RIGHT
READ · PROPOSE · EXECUTE · APPROVE · ADMIN
        +
SCOPE
objects · properties · action type · environment
        +
CONDITIONS / CURRENT STATE
preconditions · thresholds · risk tier
        ↓
EFFECTIVE AUTHORITY FOR THIS ACTION
```

### Rights v0 e aprovação por risco

`READ · PROPOSE · EXECUTE · APPROVE · ADMIN` é o vocabulário inicial de rights,
sem construir IAM próprio; refinar só por falha real (DC-GA-055 ·
ADAPTAR/ADICIONAR; HP-GA-019 em [abertos-na-origem.md](../abertos-na-origem.md)).
Baixo risco: execução delegada + audit; médio: agent propõe, humano aprova;
alto: agent analisa e recomenda, humano decide e executa, salvo delegação
explícita posterior (DC-GA-056 · ADAPTAR/ADICIONAR).

### PG-GA-03-05 · Authority Gate

Quem legitima significado e regra? Quem pode READ? PROPOSE? EXECUTE? Quem deve
APPROVE? Em que scope e estado? Que risco permite delegar a agent ou sistema?
Permission técnica sem as respostas 1 e 4 a 7 não é authority suficiente.
Execução em `tasks/engenharia/ontologia/testar-authority.md`, cartão em
`artefatos/templates/ontologia/authority-contract.md`.

### Credential ceiling

Handoff da DR-03 para a DR-05: testar se a credencial técnica usada no sistema
do cliente tem scope menor ou igual à authority concedida pelo contract, para
que o engine não seja a única barreira contra overreach. A DR-05 converteu o
teste em decisão: tool ou runtime não pode ter credential scope maior que a
authority institucional delegada, ou o contract vira só barreira lógica
(F-GA-05-17); **DC-GA-098 · Credential Ceiling** (CONVERTER · ADICIONAR):
scope da credencial técnica usada por Umbrella/automation ≤ scope
efetivamente delegado no Authority Contract. Enforcement além do contract
lógico é handoff da DR-05 à DR-13, e o Closure Check o vigia como watch item
(WI-GA-05); receber o handoff não comprova a validação prática. Leitura local,
não da fonte: vale para todo uso da credencial, inclusive READ.

### Na Elpis

Em 09-2026 a separação Decisor/Produtor da Elpis era boa, mas parte do scope de
write era contract em prosa e permission de tooling, sem representar a
legitimidade institucional (CT-GA-013). Não havia modelo geral de
read/propose/execute/approve/admin (GP-GA-017). Desde 21-10-2026 (moldes v3),
cada agente da Elpis declara o envelope de authority: legitimidade, principal,
rights, scope, credencial e ceiling. Todos declaram ceiling VIOLADO: a
credencial é a da sessão, que alcança o filesystem do usuário; `tools` só de
leitura é barreira de interface, não reduz a credencial. Integração externa
declara o ceiling no registro de integrações, e o validador recusa task que
use integração com ceiling VIOLADO (decisão do Nobel em 21-10-2026).

---

## Referência rápida

| Peça         | Pergunta                                      |
| ------------ | --------------------------------------------- |
| Legitimidade | Quem define e valida o significado e a regra? |
| Principal    | Sob cuja identidade a Action executa?         |
| Right        | READ, PROPOSE, EXECUTE, APPROVE ou ADMIN?     |
| Scope        | Que Objects, Properties e Action type?        |
| Condições    | Que preconditions, thresholds e risk tier?    |

I/O/C/R da fonte, Authority Contract: input legitimidade + principal + risco +
estado; output direito de decisão executável; custo elicitação e manutenção;
retorno esperado agents e humanos atuam sem authority paralela.

---

## Relacionados

- [Function e Action](function-e-action.md) — risk tier no Action Contract
- `kb/engenharia/arquitetura/concepts/logica-e-ia.md` — IA não cria authority
  (DR-02)
