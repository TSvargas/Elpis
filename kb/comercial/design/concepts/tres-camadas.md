# Três camadas

> **Propósito**: por que marca, interface operacional e evidência são camadas
> com autoridades diferentes, e por que estado, risco e cor de marca não podem
> ser o mesmo sinal.
>
> **Confiança**: 0.8
>
> **Fonte**: `~/Palantir/conversao/dr-09.md`, MAP-GC-09-A, F-GC-09-01,
> F-GC-09-02, F-GC-09-03, DC-GC-09-002, DC-GC-09-003, DC-GC-09-004 e PG-GC-09-01
> (Bloco II, FECHADA em 29-10-2026 por aprovação Founder após adversarial Opus;
> captura de 29-10-2026)
>
> **Validado em**: 30-10-2026

---

## Visão geral

A DR-09 separa três camadas, cada uma com a sua autoridade. A marca dá
reconhecimento e personalidade; não confere legitimidade nem classifica risco. A
interface operacional mostra o estado funcional de um decision/action loop e o
risco de cada Action; os direitos de operação e o significado são do cliente, e
a Orison implementa a representação sob delegação. A camada de evidência mostra
a cadeia que vai da baseline ao outcome; a autoridade é a evidência e a
validação legítima do cliente, e o design nunca preenche lacuna de dados.

O mecanismo transferível da Palantir é a separação entre marca e semântica
operacional, não o acromatismo da marca dela (F-GC-09-01). No estágio atual,
tudo isto é protocolo de design, não afirmação sobre produto existente.

Linguagem: outcome, adoption, write-back e State são CANDIDATO no Léxico;
"semantic layer" é NÃO TRADUZIDO, e "operational semantic layer" é termo
candidato que a própria DR-09 indica ao Léxico. Action e authority são
TRADUZIDO, como na DR-03.

---

## O conceito

### MAP-GC-09-A · Três camadas e respectivas autoridades (resumo da fonte)

- **Marca / brand container:** identidade visual, personalidade, vocabulário e
  reconhecimento. Autoridade: a Orison, na própria identidade.
- **Interface operacional / semantic intent:** estado funcional e nível de risco
  por Action. Autoridade: o cliente define direitos de operação e semântica; a
  Orison implementa representação e stewardship sob delegação.
- **Camada de evidência / outcome proof:** a cadeia da baseline ao outcome.
  Autoridade: evidência e validação legítima do cliente.

Na marca, crimson, serif e dark-first não precisam ser descartados, e nenhuma
cor confere legitimidade institucional. Na interface, o estado segue PROPOSTA →
APROVAÇÃO AUTORIZADA → EXECUÇÃO/WRITEBACK → RECONCILIAÇÃO, e FALHA é condição
explícita, com motivo, owner e remediação. O risco vai de baixo a irreversível
pela classificação real da DR-03. Rótulos, ícones, formas, posições e cores
redundam. Na evidência, a cadeia é: baseline real, critérios e janela ex ante;
evento de Action ou writeback; reconciliação técnica, que confirma a mutação;
validação semântica, quando aplicável; adoção observada; outcome mensurado.

**Separação** (da fonte): marca ≠ estado; estado ≠ risco; autorização ≠
execução; reconciliação ≠ outcome; demo ≠ proof.

### Os findings

- **F-GC-09-01:** a identidade corporativa pode ser contêiner enquanto o produto
  tem intents e risco próprios; a monocromia da Palantir não é o mecanismo a
  copiar.
- **F-GC-09-02:** o crimson principal da marca e o negative-hi do DS Orison são
  o mesmo `#8B1A1A`. Em UI decisória, risco alto pode ficar indistinto do CTA do
  dia a dia. A redundância visual é requisito; a paleta não é escolhida agora.
- **F-GC-09-03:** risk tier é propriedade da Action e do direito institucional,
  não estado do botão. Proposta, revisão, aprovação, execução e reconciliação
  não se fundem num "success".

### As decisões

- **DC-GC-09-002 · Brand ≠ Operational Semantics** (CONVERTER · ADICIONAR):
  tokens e estados da marca separados de intents e risk tiers do Command Center.
  Cor de marca não classifica Action. Evitar o crimson de ação primária acoplado
  ao vermelho de perigo como único canal semântico.
- **DC-GC-09-003 · State Taxonomy for Communication and UI** (ADAPTAR ·
  ADICIONAR): Proposal, Approval, Execution/Writeback, Reconciliation e Failure,
  cada um com responsável, origem e direitos; o estado do Operational Workflow
  (o do cliente) não se confunde com risco, outcome ou semantic authority, e o
  Execution Workflow é o da execução (DC-GA-080).
- **DC-GC-09-004 · Risk Tier Visibility** (CONVERTER · ADICIONAR): alto e
  irreversível pedem diferenciação inequívoca e confirmação proporcional, com
  cor, texto, ícone e posição redundantes. A política real continua na DR-03 e
  na DR-13; thresholds e cores não se definem aqui.

### PG-GC-09-01 · Operational Semantic Layer Gate

Seis passos, resumidos: qual decisão ou Action e qual usuário e authority estão
representados; risk tier separado do status de execução e da identidade visual;
proposta, aprovação, execução ou writeback, reconciliação, falha e outcome
distinguidos por texto, ícone ou estrutura, sem depender só de vermelho e verde;
irreversibilidade destacada e confirmada conforme a authority da DR-03 e da
DR-13, sem inventar limiar; proveniência e owner do erro ou da ação, e a
reversão quando existe; leitura de risco testada com usuário sem instrução e com
percepção de cores variada. Falha: o componente não vai à UI operacional.
Execução em `tasks/comercial/design/testar-interface.md`.

---

## Na Elpis

Leitura da conversão, não da fonte. O risk tier vem do Action Contract
(`kb/engenharia/ontologia/`, PG-GA-03-04, reversibilidade × alcance, writeback
externo um nível acima): a interface o mostra e não o decide. A Elpis não tem
Command Center nem UI operacional; o gate existe para o primeiro componente
operacional que a Orison desenhar, inclusive num loop de cliente. A coincidência
de F-GC-09-02 continua verdadeira no DS v3.0 e na variante grafite
(`references/baseline-orison.md`); a escolha de cor é do Nobel, no registro
`artefatos/decisoes-design.md`.

---

## Referência rápida

| Pergunta                                   | Resposta                       |
| ------------------------------------------ | ------------------------------ |
| A cor da marca pode marcar risco?          | Não (DC-GC-09-002)             |
| "Aprovado" e "executado" são um estado só? | Não (F-GC-09-03)               |
| Quem define o risk tier?                   | O Action Contract (DR-03, 13)  |
| Vermelho e verde bastam?                   | Não; redundância não cromática |
| Reconciliado é outcome?                    | Não; são fatos separados       |

---

## Relacionados

- [Command Center](command-center.md) — o loop verificável, MAP-GC-09-C
- [Estágio de evidência](estagio-de-evidencia.md) — demo ≠ proof
- `kb/engenharia/ontologia/` — Action Contract e risk tier (DR-03)
