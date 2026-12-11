# Sistema convergente

> **Propósito**: por que a Orison parte de um único sistema de mecanismos
> compartilhados, por que um problema novo não gera camada nova e quando uma
> camada nova pode nascer.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/dr-02.md`, F-GA-02-01, F-GA-02-02,
> F-GA-02-10, DC-GA-026, DC-GA-033, DC-GA-036, DC-GA-040, MC-02-003 e
> PG-GA-02-01 (Gate A, fechada em 28-09-2026)
>
> **Validado em**: 20-10-2026

---

## Visão geral

A Palantir chama quatro unidades de "platforms", o que não prova quatro stacks
equivalentes: a taxonomia comercial não prova peer architecture, e a Orison não
copia quantidade nem taxonomia (F-GA-02-01). A lição transferível é o oposto de
um catálogo: ofertas diferentes compartilham mecanismos convergentes e se
diferenciam por domínio, configuração, integrations, workflows (Operational e
Execution, que a fonte não separa neste trecho) e specificity
legítima.

Linguagem: "platform" / "plataforma" é REJEITADO no Léxico como categoria
arquitetural e aparece aqui só como texto citado da fonte; capability e
"control plane" são NÃO TRADUZIDO, termos da fonte; configuration e use case são
CANDIDATO; integration é TRADUZIDO. A "plataforma" que a Elpis usa para sistema
externo de terceiro é outro sentido ([nomes-e-fronteiras.md](nomes-e-fronteiras.md)).

---

## O conceito

### Uma arquitetura convergente basta até prova contrária

Problemas novos se expressam como composição de mecanismos existentes sempre que
possível; uma nova camada exige necessidade arquitetural própria (F-GA-02-02). A
Orison parte de um único sistema convergente de capabilities; múltiplas
"platforms" só nascem se aparecer uma boundary operacional realmente
independente (DC-GA-026 · CONVERTER/REFINAR).

### Problema novo não é camada nova

Um problema novo não implica nova "platform", camada ou vertical permanente:
primeiro se resolve com as capabilities existentes, e a arquitetura só cresce
quando uma constraint recorrente não cabe nos contracts atuais (F-GA-02-10).
Resolver por composição primeiro; adicionar camada só depois de falha repetida
dos contracts atuais (DC-GA-033 · CONVERTER/ADICIONAR).

### Sem taxonomia de sistemas de topo agora

A DC-GA-040 ("Não criar taxonomia de plataformas Orison agora" · DESCARTAR)
recusa copiar as quatro unidades da Palantir. Razão e premissa de reabertura em
[abertos-na-origem.md](../abertos-na-origem.md).

### PG-GA-02-01 · New Architecture Layer Gate

Antes de criar "platform", camada ou módulo de topo, o gate pergunta: qual
constraint recorrente não cabe nos contracts existentes; se o problema aparece
em mais de um use case ou domínio; se é impossível resolver por composição ou
configuração sem distorcer as boundaries atuais; se a nova camada tem contract,
owner e lifecycle próprios; e se o benefício supera o custo de uma nova
abstraction boundary. Sem respostas fortes, não se cria a camada. Execução em
`tasks/engenharia/arquitetura/testar-camada.md`.

Aplicação na Elpis, decisão do Nobel em 20-10-2026 e não da fonte: camada ou
módulo de topo novo da Elpis passa por esse gate na classificação, inclusive a
`elpis-core` quando for construída.

### Infraestrutura de entrega estilo Apollo: origem e decisão para o piloto

Na DR-02, a ausência de frota heterogênea, ambientes air-gapped e complexidade
de release fundamentou o ADIAR de MC-02-003 e DC-GA-036 ("Apollo-like control
plane" no título da fonte). O estado histórico e seu gatilho permanecem em
[abertos-na-origem.md](../abertos-na-origem.md).

Decisão posterior do Nobel, 1B de 11-12-2026: o motor de atualização é
construído e testado já no repositório do produto,
`~/Orison/Engenharia/piloto`, sem esperar o segundo deployment. Para o piloto,
isso supera o adiamento de MC-02-003 e DC-GA-036: release assinada por digest,
canal por conta, pull, migração com backup, rollback, recall e pacote offline.
Fonte separada: seção "Decisões do Founder · servidor, frota e sensores" do
`AGENTS.md` do piloto; contrato em `docs/servidor-e-frota.md` desse repositório.
Construção decidida não comprova implementação ou aceite. Control plane
próprio na Elpis continua fora do programa por ora, conforme
`artefatos/ativos/dark-factory/programa.md`.

---

## Referência rápida

| Situação                                 | Faça                           |
| ---------------------------------------- | ------------------------------ |
| Problema novo                            | Compor o que existe primeiro   |
| Proposta de camada ou módulo de topo     | `/task:testar-camada`          |
| Contract atual falhou uma vez            | Ainda não é camada (DC-GA-033) |
| Vontade de espelhar a taxonomia Palantir | DESCARTAR (DC-GA-040)          |

I/O/C/R da fonte, Convergent architecture: input problemas e capabilities
operacionais compartilhados; output um sistema com boundaries reutilizáveis;
custo disciplina arquitetural e contracts; retorno esperado menos duplicação e
forks, leverage entre domínios. New Layer Gate: input constraint que não cabe;
output nova boundary ou recusa justificável; custo análise e possível
complexity debt; retorno a arquitetura cresce só quando a necessidade paga o
custo.

---

## Relacionados

- [Composição vertical](composicao-vertical.md) — vertical como composição, não
  fork
- `kb/conselho/constituicao/concepts/gates-constitucionais.md` — o Simplicity
  Gate, que vale para toda complexidade nova
