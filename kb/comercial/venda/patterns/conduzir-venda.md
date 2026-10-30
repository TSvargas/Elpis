# Conduzir uma venda

> **Propósito**: conduzir à mão o percurso comercial da DR-07, da demanda ao
> checkpoint de viabilidade e à revisão da conta, com a task de cada etapa,
> enquanto não existe Execution Workflow para isso.
>
> **Confiança**: 0.65 (ainda não rodou num ciclo comercial real)
>
> **Fonte**: `~/Palantir/conversao/dr-07.md`, adjudicação executiva,
> MAP-GC-07-A, MAP-GC-07-C e PG-GC-07-01 a 07; seleção de
> `~/Palantir/conversao/dr-01.md`, PG-GA-01-01; condução manual pela regra do
> Gate A (Execution Workflow só depois do primeiro loop real)
>
> **Validado em**: 29-10-2026

---

## Quando usar

Em toda oportunidade comercial de cliente, do primeiro contato à proposta, ao
caixa e ao checkpoint; e periodicamente em toda conta com loop adotado. A ordem
das etapas é a da fonte (arquitetura final e MAP-GC-07-A); os checkpoints, as
saídas e quem faz o quê são regra local da Elpis.

Linguagem: paid-first é TRADUZIDO; mock demo, adoption, outcome e operator são
CANDIDATO; workflow vai qualificado.

---

## Quem faz o quê

- **Condutor:** o Nobel. Prospecção, discovery, proposta, negociação e closing
  são dele; neste percurso, a Elpis não fala com o prospect.
- **Revisor:** o `revisor-comercial` aplica os gates da DR-07 e o Selection
  Gate; só propõe veredito.
- **Cliente:** sponsor, economic buyer, operador e, depois do acesso, as
  autoridades semântica, de dados e operacional. Pagar não lhe tira nenhuma
  dessas funções, e a Orison não as ocupa (F-GC-07-07).
- **Registro:** o cartão `artefatos/templates/venda/paid-handoff.md` por
  oportunidade e o `account-economics.md` por conta e loop. Pertencem à conta,
  não à KB.

---

## Sequência

1. **Demanda.** Experimento de canal, quando houver: `/task:testar-canal` antes
   de gastar horas num método externo.
2. **Seleção.** `/task:avaliar-problema-conta`. Saída: ELEGÍVEL com o primeiro
   loop candidato. FORA encerra; PENDENTE volta à discovery.
3. **Contato e pré-venda.** `/task:testar-pre-venda`. Checkpoint: operador
   ouvido, ou motivo, risco e plano registrados; próximo passo com owner,
   timebox e horas Founder. Se o próximo passo proposto for trabalho subsidiado,
   a seção do PG-GC-07-06 decide; se pedir dados reais, é trabalho pago ou
   exceção pela `/task:tratar-excecao`. Marco: CONTATO.
4. **Mock (opcional, só depois do Gate B).** Decisão do Nobel em 29-10-2026:
   nenhum mock vai a prospect antes do Gate B. Depois dele, `/task:testar-mock`
   antes de cada mock ir ao prospect.
5. **Proposta e closing.** `/task:testar-fechamento`, com o PG-GC-07-04 e a
   parte "antes de assinar" do PG-GC-07-03. Checkpoint: fórmula de sucesso,
   método da baseline e fallback no instrumento antes de cobrar. Marcos:
   PROPOSTA, depois CAIXA RECEBIDO, só com o recebimento confirmado. Cada
   execução da task termina num veredito; a mesma task volta depois do
   recebimento.
6. **Acesso e checkpoint.** `/task:testar-viabilidade`, depois do caixa e do
   acesso legítimo e antes de qualquer build. VIÁVEL: o threshold relativo à
   baseline entra no First Loop Contract, ratificado pela autoridade do cliente,
   e o percurso segue pelo pattern
   `kb/campo/implantacao/patterns/conduzir-implantacao.md` desde o First Loop
   Gate (`/task:testar-first-loop`), que confere o loop vigente reaproveitando a
   evidência válida; a viabilidade comercial não o substitui. INVIÁVEL: parar e
   aplicar o fallback pactuado (redirecionar o First Loop ou converter em
   crédito), sem decisão unilateral sobre o valor recebido. PENDENTE: a saída
   diz o que falta; a fonte não fixa prazo para a pendência virar inviabilidade.
7. **Revisão da conta.** `/task:revisar-conta` em ritmo definido pelo Nobel, em
   toda conta com loop adotado. DEEPEN volta ao passo 2 com um par novo; LEARN
   segue pela `/task:testar-aprendizado`.

---

## Retornos

| De         | Para | Quando                                       |
| ---------- | ---- | -------------------------------------------- |
| Pré-venda  | 2    | o problema muda ao ouvir o operador          |
| Closing    | 3    | o economic buyer ou o scope mudam            |
| Checkpoint | 5    | redirecionar o First Loop pede nova proposta |
| Revisão    | 2    | DEEPEN com problema novo                     |

---

## O que não fazer

- Começar trabalho customer-specific antes do CAIXA RECEBIDO, fora de exceção
  aprovada (DC-GC-07-006).
- Tratar contrato assinado ou fatura emitida como caixa (F-GC-07-06).
- Construir porque recebeu, com o checkpoint INVIÁVEL (DC-GC-07-023).
- Confirmar no pós-acesso a semântica do mock por familiaridade (DC-GC-07-025).
- Vender o próximo loop como upsell, sem nova seleção (DC-GC-07-014).

A fonte não diz se o marco Start da DR-04 vem antes ou depois do checkpoint;
este pattern não o fixa. Execution Workflow do percurso: ADIAR até o primeiro
ciclo comercial real conduzido por este pattern, com dono `revisor-comercial`.

---

## Relacionados

- `../concepts/percurso-comercial.md` — a arquitetura e os relógios
- `../concepts/paid-first.md` — o checkpoint
- `kb/campo/implantacao/patterns/conduzir-implantacao.md` — depois do VIÁVEL
