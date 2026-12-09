# DEFINE: Manter saúde

> Detecta e corrige por regra o apodrecimento de documentação e contexto da
> Elpis (doc rot e context rot) para o Nobel e para os agentes que carregam a
> instrução da Elpis.

| Campo         | Valor                                     |
| ------------- | ----------------------------------------- |
| Workflow      | `workflows/elpis/saude/manter-saude.yaml` |
| Estado        | Pronto para execução                      |
| Clarity Score | 14/15                                     |
| Data          | 09-12-2026                                |

## Problema

O diagnóstico de 08-12-2026 (`artefatos/ativos/dark-factory/saude-e-entropia.md`)
achou 28 referências apodrecidas em 14 arquivos versionados, sete estados de
integração que contradizem o registro, versões fora do catálogo de design,
memória com caminhos mortos e dossiês esquecidos. Nada disso tinha alarme, nem
na instrução canônica. Agente que segue instrução obsoleta erra sem aviso. Sem
este processo a correção é manual, depende da atenção do Founder e não deixa
tendência medida; sem tendência, a promoção da Elpis a Dark Factory não tem
prova.

## Para quem

| Quem                   | Papel na operação                                     | Dor atual                                          |
| ---------------------- | ----------------------------------------------------- | -------------------------------------------------- |
| Nobel                  | Decide limiares, severidades, exceções e normas       | Descobre o apodrecimento por acidente              |
| Agentes da Elpis       | Carregam `AGENTS.md`, KBs, tasks e memória como regra | Seguem referência morta ou estado contraditório    |
| `tecnico-elpis` (dono) | Conduz o workflow e trata a lista do aceite           | Sem relatório estável nem escopo de escrita mínimo |

## Objetivos

| Prioridade | Objetivo                                                                                                                                  |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| MUST       | Medir as seis dimensões (estrutura, referências, frescor, contexto, memória e resíduos) em relatório estável `elpis-saude-v1`.            |
| MUST       | Corrigir só por regra, só os achados elegíveis de `jardinagem.codigos`, só nos arquivos do escopo publicado pelo `checar`.                 |
| MUST       | Nenhum P0 ou P1 novo ou agravado e nenhuma regressão no escopo, com política inalterada (`--gate novos-no-escopo`).                       |
| MUST       | Aceite independente: um Chief em leitura revisa o diff contra os dois relatórios, com evidência por achado.                               |
| SHOULD     | Histórico de tendência: uma linha por medição em `historico.jsonl`, de onde sai a primeira aparição de cada id.                           |
| SHOULD     | Escopo mínimo: a jardinagem recebe só os arquivos com achado elegível; escopo vazio dispensa o passo.                                     |
| COULD      | Resumo curto do aceite para o cartão do Nobel.                                                                                            |

## Critérios de sucesso

- [ ] `antes.json` e `depois.json` gravados em `pasta`, com `formato: elpis-saude-v1`
      e as seis dimensões, e uma linha por medição em `historico`.
- [ ] 100% dos achados elegíveis do escopo corrigidos pela regra ou listados com
      motivo; zero edição fora do trecho do achado e das linhas de versão.
- [ ] `--gate novos-no-escopo` com código 0: nenhum P0 ou P1 novo ou agravado
      e nenhuma regressão no escopo, com a política inalterada.
- [ ] `validar-ativos.py` com 0 erro depois da jardinagem.
- [ ] Veredito ACEITAR com evidência de cada achado dado como corrigido.

## Testes de aceite

| ID     | Cenário                       | Dado que                                                       | Quando                    | Então                                                                                     |
| ------ | ----------------------------- | -------------------------------------------------------------- | ------------------------- | ----------------------------------------------------------------------------------------- |
| AT-001 | Caminho feliz                 | Há `REF-AMBIGUA` com sugestão em arquivo fora de `fora_do_escopo` | O workflow roda inteiro   | O achado some no `rechecar`, o gate passa e o aceite devolve ACEITAR com a lista restante |
| AT-002 | Escopo vazio                  | Nenhum achado elegível                                         | O `checar` publica        | `jardinar` é dispensado, `rechecar` roda e o aceite registra que nada mudou               |
| AT-003 | Regressão na jardinagem       | O Worker troca uma referência por caminho que não existe       | O `rechecar` roda         | `--gate novos-no-escopo` reprova e o passo volta a `jardinar` com a regressão             |
| AT-004 | Achado que muda o sentido     | A `sugestao` altera o sentido da frase                         | O Worker aplica a regra   | O achado fica na lista com motivo; o arquivo não muda                                     |
| AT-005 | Erro do script                | `checar-saude.py` termina com código 2                         | O `checar` roda           | O workflow escala ao Nobel, sem jardinagem                                                |
| AT-006 | P0 no `checar`                | Um comando de estrutura falha                                  | O `checar` roda           | A jardinagem segue; o P0 vai à lista do aceite e ao Nobel em cartão                       |
| AT-007 | Entrada relativa ou com `~`   | `pasta` ou `historico` não é caminho absoluto                  | O condutor monta a rodada | O condutor corrige a entrada antes de rodar; o wf não expande `~`                         |

## Fora do escopo

- Agenda por volume, timers e parada automática de rodadas com P0 (F6).
- Canários e livro de premissas (F5), detecção de troca de versão de modelo e CLI.
- Gate de evento no fechamento da criação (`--desde REV`).
- Sessões longas, frase de precedência, `AGENTS.md` como mapa e política de
  memória (F3).
- Corrigir por julgamento, criar exceção, editar ledger, mudar norma ou política:
  decisões do Nobel, propostas por diff.
- Arquivos de `jardinagem.fora_do_escopo` e qualquer dado ou instância de cliente.

## Restrições

| Tipo      | Restrição                                                                                         | Impacto                                                              |
| --------- | ------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Técnica   | O wf não expande `~` nem tem valor padrão de entrada                                              | `pasta` e `historico` obrigatórias e absolutas, fora do repositório  |
| Técnica   | Detector sem LLM, rede ou segredo; só leitura na raiz e na memória                                | O script grava apenas `--json` e `--historico`                       |
| Segurança | Worker escreve só no escopo publicado e nunca em `fora_do_escopo`                                 | Auditoria de escopo do wf, `--gate novos-no-escopo`, diff e aceite do Chief |
| Processo  | Política (limiares, severidades, exceções) é decisão do Nobel                                     | O condutor propõe por diff em `artefatos/contracts/SAUDE.yaml`       |
| Quota     | Worker de perfil padrão; aceite por Chief de perfil padrão                                        | Falta de quota isola a entrega (`handoff pendentes`)                 |

## Contexto técnico

| Aspecto                      | Valor                                                                                                      |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Onde os outputs são gravados | `{pasta}/antes.json`, `{pasta}/depois.json` e `{historico}`, fora do repositório; correções por Git no escopo |
| KBs relevantes               | Nenhuma; princípios em `artefatos/ativos/dark-factory/saude-e-entropia.md`                                 |
| Política                     | `artefatos/contracts/SAUDE.yaml`                                                                           |
| Task do Worker               | `tasks/elpis/saude/jardinar-saude.md`                                                                      |
| Sistemas externos            | nenhum                                                                                                     |

## Premissas

| ID    | Premissa                                                                                      | Se errada                                          | Validada |
| ----- | --------------------------------------------------------------------------------------------- | -------------------------------------------------- | -------- |
| A-001 | O `wf` interpola `{pasta}` em argumento, dispensa passo com escopo vazio e aceita `return_to:` | Passos precisam de ajuste ou de entradas literais  | [x]      |
| A-002 | Os quatro passos passam no `wf plano` depois da construção                                    | O Chief corrige o YAML antes do aceite             | [x] Execução real de `checar`, `jardinar`, `rechecar` e `aceitar` em 09-12-2026, commit `8c856af` |
| A-003 | O detector produz poucos falsos positivos nas dimensões elegíveis à jardinagem                | A jardinagem corrige texto sadio; o aceite devolve | [ ]      |

## Clarity Score

Cada elemento de 0 a 3 (0 ausente · 1 vago · 2 claro com uma lacuna · 3
acionável). Mínimo 12/15 para executar.

| Elemento                             | Nota       | Justificativa                                                                                 |
| ------------------------------------ | ---------- | --------------------------------------------------------------------------------------------- |
| Problema                             | 3          | Números do diagnóstico de 08-12-2026 e consequência para agentes e para a promoção.           |
| Para quem                            | 3          | Nobel, agentes e dono, com papel e dor.                                                       |
| Objetivos                            | 3          | MUST, SHOULD e COULD verificáveis por relatório e gate.                                       |
| Critérios de sucesso                 | 3          | Todos com número ou código de saída.                                                          |
| Escopo (fora do escopo + restrições) | 2          | Limiar de falso positivo e prazo do P1 só se medem na primeira execução real e na F7.         |
| **Total**                            | **14/15**  |                                                                                               |

## Perguntas abertas

- Falso positivo nas dimensões elegíveis só se mede na primeira execução real;
  ratificação dos limiares na F7 → Nobel.
