<!--
  MOLDE DE DEFINE — v2

  Destino: workflows/{topico}/{subtopico}/define/{processo}.md — par do
  workflows/{topico}/{subtopico}/{processo}.yaml, que o
  referencia em `define_ref`. O DEFINE é a fonte única de problema, escopo e testes;
  o workflow não copia nada daqui.
  Gate: o workflow só executa com Clarity Score ≥ 12/15.
  Princípios: artefatos/README.md. Remova este comentário e as seções opcionais que não se aplicam.
-->

# DEFINE: {Nome do processo}

> {Uma frase: o que este processo resolve e para quem.}

| Campo         | Valor                                                      |
| ------------- | ---------------------------------------------------------- |
| Workflow      | `workflows/{topico}/{subtopico}/{processo}.yaml`           |
| Estado        | {Rascunho \| Precisa clarificação \| Pronto para execução} |
| Clarity Score | {X}/15                                                     |
| Data          | {DD-MM-AAAA}                                               |

## Problema

{Quem tem o problema e qual o impacto quando o processo falha ou não existe.}

## Para quem

| Quem                             | Papel na operação | Dor atual |
| -------------------------------- | ----------------- | --------- |
| {Nobel, agente ou parte externa} | {papel}           | {dor}     |

## Objetivos

| Prioridade | Objetivo                                     |
| ---------- | -------------------------------------------- |
| MUST       | {sem isso o processo não serve ao propósito} |
| SHOULD     | {agrega valor, tem workaround}               |
| COULD      | {primeiro a cortar}                          |

## Critérios de sucesso

- [ ] {Métrica com número — "melhora a eficiência" não é critério}

## Testes de aceite

| ID     | Cenário         | Dado que         | Quando   | Então                   |
| ------ | --------------- | ---------------- | -------- | ----------------------- |
| AT-001 | {caminho feliz} | {estado inicial} | {evento} | {resultado verificável} |
| AT-002 | {falha}         | {estado}         | {evento} | {como o processo lida}  |

## Fora do escopo

- {O que o processo explicitamente não faz}

## Restrições

| Tipo                      | Restrição   | Impacto                  |
| ------------------------- | ----------- | ------------------------ |
| {técnica, tempo, recurso} | {restrição} | {o que muda na execução} |

## Contexto técnico

| Aspecto                      | Valor                                            |
| ---------------------------- | ------------------------------------------------ |
| Onde os outputs são gravados | {path ou sistema}                                |
| KBs relevantes               | {kb/{topico}/{dominio}/}                         |
| Sistemas externos            | {nenhum \| leitura \| leitura e escrita — quais} |

<!-- Opcional — processos com integrações ou dependências de outros processos.
## Integrações e dependências

| Sistema ou processo | Operação ou o que fornece | Impacto se indisponível |
|---|---|---|
| {sistema/processo} | {operação} | {impacto} |
-->

<!-- Opcional — só em processos que ATUALIZAM um ativo existente.
## Atualização

- Estado atual: {onde ler a versão vigente do ativo, antes de consultar a fonte}.
- Delta: cada unidade é NOVA (entra), OBSOLETA (sai só se contradita pela fonte) ou PERMANECE. Ausência na fonte não é remoção.
-->

## Premissas

| ID    | Premissa   | Se errada | Validada |
| ----- | ---------- | --------- | -------- |
| A-001 | {premissa} | {impacto} | [ ]      |

## Clarity Score

Cada elemento de 0 a 3 (0 ausente · 1 vago · 2 claro com uma lacuna · 3
acionável). Mínimo 12/15 para executar; abaixo disso, registrar as perguntas
abertas e clarificar com o Nobel.

| Elemento                             | Nota       | Justificativa |
| ------------------------------------ | ---------- | ------------- |
| Problema                             | {0–3}      | {por quê}     |
| Para quem                            | {0–3}      | {por quê}     |
| Objetivos                            | {0–3}      | {por quê}     |
| Critérios de sucesso                 | {0–3}      | {por quê}     |
| Escopo (fora do escopo + restrições) | {0–3}      | {por quê}     |
| **Total**                            | **{X}/15** |               |

## Perguntas abertas

- {Pergunta que impede o score de chegar a 12} → {responsável}
