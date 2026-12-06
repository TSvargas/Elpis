# Implantação — referência rápida

> **Atualizado**: 21-10-2026
>
> **Fonte**: `~/Palantir/conversao/dr-04.md` (Gate A, fechada em 30-09-2026)

---

## Decisões da DR-04

- **DC-GA-071** (CONVERTER/ADICIONAR) Deployment = loop operacional legitimado.
- **DC-GA-072** (CONVERTER/ADICIONAR) First Loop Contract v0.
- **DC-GA-073** (CONVERTER/ADICIONAR) A Ontology cresce por loop.
- **DC-GA-074** (ADAPTAR/ADICIONAR) Actor Coverage v0; funções do cliente.
- **DC-GA-075** (ADAPTAR/REFINAR) Prontidão do loop ≠ da conta inteira.
- **DC-GA-076** (ADAPTAR/REFINAR) PRD/Blueprint como living contract.
- **DC-GA-077** (CONVERTER/REFINAR) Bootstrap Capability.
- **DC-GA-078** (CONVERTER/ADICIONAR) Operational action path obrigatório.
- **DC-GA-079** (ADAPTAR/SUBSTITUIR) Minimum Necessary Operational Change.
- **DC-GA-080** (CONVERTER/ADICIONAR) Mapping Operational × Execution Workflow.
- **DC-GA-081** (ADAPTAR/ADICIONAR) Production Readiness v0.
- **DC-GA-082** (CONVERTER/ADICIONAR) Production ≠ Adoption.
- **DC-GA-083** (ADAPTAR/ADICIONAR) Outcome Evidence v0.
- **DC-GA-084** (ADAPTAR/SUBSTITUIR) Deployment completion.
- **DC-GA-085** (ADAPTAR/ADICIONAR) Time Model v0, cinco marcos.
- **DC-GA-086** (CONVERTER/REFINAR) Promessa de prazo nomeia o relógio.
- **DC-GA-087** (CONVERTER/ADICIONAR) Three-System Diagnostic.
- **DC-GA-088** (CONVERTER/ADICIONAR) Semantic Revalidation no deployment.
- **DC-GA-089** (CONVERTER/REFINAR) Outcome antes de testimonial.
- **DC-GA-090** (TESTAR/REFINAR) Macro Product → Integration → Project.

Linguagem: adoption, outcome, operator, production e installation são CANDIDATO;
capability é NÃO TRADUZIDO; deployment é TRADUZIDO (implantação). "Contract"
aqui é contract técnico ou operacional, não o Contract jurídico.

---

## Decisões frequentes

[Nível de uso](concepts/nivel-de-uso.md): Campo registra evidência por ator;
authority não determina nível. Seleção de telas: **NOT IMPLEMENTED**.

| Situação                              | Faça                               |
| ------------------------------------- | ---------------------------------- |
| Delimitar o primeiro loop             | `/task:testar-first-loop`          |
| Conferir as quatro funções do cliente | `/task:testar-atores`              |
| O loop pode entrar em build?          | `/task:testar-prontidao-build`     |
| O Operational Workflow precisa mudar? | `/task:testar-mudanca-operacional` |
| O loop pode entrar em live?           | `/task:testar-prontidao-live`      |
| O uso já é rotina?                    | `/task:testar-adoption`            |
| Dá para declarar resultado?           | `/task:testar-outcome`             |
| O significado precisa ser revalidado? | `/task:testar-revalidacao`         |

Cartões: `artefatos/templates/implantacao/`. Condução manual:
`patterns/conduzir-implantacao.md`.

---

## Simplicity Gate da DR-04

DESCARTAR: deployment definido por installation ou configuration; "sistema
rodando" como sinônimo de transformação completa; prontidão da conta inteira
antes do primeiro loop; quatro cargos obrigatórios; conservação do Operational
Workflow como regra absoluta; training ou checklist como prova de adoption;
testimonial como prova de outcome; promessa genérica de "X dias" sem milestone.

ADIAR: os T-\* detalhados desde o primeiro deployment; attribution estatística
sofisticada para todo caso; change management da organização inteira; processo
universal de production e release; staffing model por deployment (DR-05).

CONVERTER ou ADAPTAR agora: deployment como loop; first loop; cobertura por
função; acesso técnico ≠ direito institucional; validação semântica conjunta;
bootstrap separado do tempo de deployment; ação operacional sem exigir Action
técnica; production ≠ adoption; evidência de adoption e de outcome; feedback e
rework; revalidação semântica; diagnóstico em três sistemas; relógios separados.

---

## Não faça

- ❌ Ocupar sponsor, operational owner, semantic authority ou operator do
  cliente, mesmo quando ele pede.
- ❌ Definir o success threshold depois do build ou depois do resultado.
- ❌ Entrar em live sem baseline registrada, salvo decisão no First Loop
  Contract.
- ❌ Tratar training, checklist ou capability disponível como adoption.
- ❌ Declarar outcome com testimonial, sem a cadeia de atribuição.
- ❌ Prometer prazo sem dizer qual relógio.
- ❌ Exigir a conta inteira pronta para o primeiro loop.
- ❌ Guardar cartão preenchido de cliente na KB.

---

## Links rápidos

- [Loop operacional](concepts/loop-operacional.md) — MAP-GA-04-A
- [Adoption](concepts/adoption.md) e [Outcome](concepts/outcome.md) — os dois
  gates que fecham o loop
- [Abertos na origem](abertos-na-origem.md) — hipóteses, tensões e lacunas
- `~/Palantir/conversao/dr-04.md` — texto aprovado no Gate A
