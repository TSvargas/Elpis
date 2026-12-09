# DEFINE: Criar capacidade

> Transforma uma necessidade de trabalho, ou material de outra filebase, em
> ativos de inteligência classificados, criados de baixo para cima e validados,
> sem duplicar o que já existe.

| Campo         | Valor                                        |
| ------------- | -------------------------------------------- |
| Workflow      | `workflows/elpis/criacao/criar-capacidade.yaml` |
| Estado        | Pronto para execução                         |
| Clarity Score | 13/15                                        |
| Data          | 19-10-2026                                   |

## Problema

Sem um processo, cada ativo nasce do jeito de quem o escreve: agentes sem tasks,
tasks que deveriam ser workflows, conhecimento duplicado em prompts, commands
que apontam para nada, regra de um cliente promovida a regra geral. A Elpis vai
ser populada a partir de várias filebases; sem porta única de criação, o Nobel
perde a capacidade de saber o que existe, de onde veio e se segue as regras.

## Para quem

| Quem   | Papel                | Dor atual                                   |
| ------ | -------------------- | ------------------------------------------- |
| Nobel  | Operador e aprovador | Não sabe o que existe, a forma nem a origem |
| Claude | Condutor e autor     | Decide forma caso a caso                    |
| Codex  | Revisor e executor   | Revisa e constrói sem critério comum        |

## Objetivos

| Prioridade | Objetivo                                                        |
| ---------- | --------------------------------------------------------------- |
| MUST       | Toda unidade classificada pela diretriz antes de existir        |
| MUST       | Criação de baixo para cima, pulando camadas que não se aplicam  |
| MUST       | Validador com 0 erro no fechamento, com command para agentes e workflows |
| MUST       | Toda unidade promovida com origem, escopo e teste registrados   |
| SHOULD     | Atualização do existente em vez de duplicata                    |
| COULD      | Revisão do Codex quando a capacidade escreve fora da Elpis      |

## Critérios de sucesso

- [ ] `python3 scripts/engenharia/validar-ativos.py` termina com 0 erro.
- [ ] Toda unidade da ficha tem um ativo criado, atualizado ou descartado com
      motivo.
- [ ] No executor `wf`, os passos de criação recebem o arquivo cuja versão foi
      apresentada no cartão de classificação. Uma troca interrompe o despacho
      antes de o próximo Worker receber a ficha.
- [ ] `conferir-base` verifica o estado anterior. `conferir-entrega` exige
      correspondência entre todas as unidades da ficha, destinos e recibo.
      Uma unidade omitida impede o fechamento mesmo com o inventário válido.
- [ ] Os handoffs recebem os arquivos atribuídos a cada camada pela base
      conferida. Camada vazia não despacha. Alteração observada fora do escopo
      impede o avanço antes do gate ou do aceite do Worker.
- [ ] `materializar` grava, antes dos Workers, só a unidade a criar cujo
      conteúdo integral é um bloco da ficha com o SHA-256 da unidade. O gate de
      cada passo de Worker confere os critérios da ficha nas próprias unidades.
      `script` ainda para para a revisão do Chief depois do gate. `fechar` só se
      cumpre com o recibo da ficha no registro. Os passos `script` e `fechar`
      exigem Worker com shell. Passo de Worker devolvido ou reprovado no gate
      tenta de novo, até duas voltas, com o motivo anterior.
- [ ] Entrada em `artefatos/registro-de-ativos.md` com a origem de cada unidade
      promovida.

## Testes de aceite

| ID     | Cenário          | Dado que                   | Quando                 | Então                                 |
| ------ | ---------------- | -------------------------- | ---------------------- | ------------------------------------- |
| AT-001 | Capacidade nova  | Nada cobre a necessidade   | o workflow roda        | ficha, ativos e validador limpo       |
| AT-002 | Já existe        | Uma task cobre             | a classificação roda   | a ficha propõe atualizar a task       |
| AT-003 | Só conhecimento  | A necessidade é regra      | a classificação roda   | só o step de KB executa               |
| AT-004 | Ficha recusada   | O Nobel discorda           | no checkpoint da ficha | volta à classificação, nada criado    |
| AT-005 | Papel novo       | Três tasks sem dono atual  | a capacidade fecha     | agente e tasks se referenciam, 0 erro |
| AT-006 | Regra de cliente | A fonte é de um só cliente | a classificação roda   | entra como aplicação, não regra geral |

## Fora do escopo

- Executar o trabalho que o ativo descreve. O workflow cria o ativo; o uso é
  outro momento.
- Skills: seguem a spec agentskills.io.
- Permissões, hooks e ativação de integrações: entram como proposta ao Nobel.
- Ontology Actions: o que o workflow escreve é escrita de engenharia, coberta
  pelo Action Contract de cada task `criar-*` e, no fechamento, pela ficha
  aprovada (moldes v3, 21-10-2026).

## Restrições

| Tipo       | Restrição                                         | Impacto                        |
| ---------- | ------------------------------------------------- | ------------------------------ |
| Regra      | `artefatos/diretriz-de-criacao.md` decide a forma | Classificação não improvisa    |
| Dados      | Material de cliente não vai a Worker restrito (agy) | Redação fica com Chief         |
| Plataforma | Agente novo só é detectado na sessão seguinte     | Pode exigir reiniciar a sessão |

## Contexto técnico

| Aspecto                      | Valor                                                                                 |
| ---------------------------- | ------------------------------------------------------------------------------------- |
| Onde os outputs são gravados | `kb/`, `scripts/`, `tasks/`, `workflows/`, `.claude/`, `.codex/agents/`, `artefatos/` |
| KBs relevantes               | `kb/_index.yaml` (registro)                                                           |
| Sistemas externos            | nenhum                                                                                |

## Premissas

| ID    | Premissa                                           | Se errada                    | Validada |
| ----- | -------------------------------------------------- | ---------------------------- | -------- |
| A-001 | O validador cobre referências cruzadas, gates e KB | Ativo quebrado passa         | [x]      |
| A-002 | Agentes e workflows têm command; tasks usam path  | Commands não aparecem        | [x]      |
| A-003 | Validação só no fechamento basta para papel novo   | Ativo intermediário confunde | [ ]      |

A-001 foi coberta pelos testes de `scripts/engenharia/testes/`; A-002, no
repositório anterior em 18-10-2026.

## Clarity Score

Cada elemento de 0 a 3 (0 ausente · 1 vago · 2 claro com uma lacuna · 3
acionável). Mínimo 12/15 para executar.

| Elemento                             | Nota      | Justificativa                                        |
| ------------------------------------ | --------- | ---------------------------------------------------- |
| Problema                             | 3         | Dor concreta, observada no bootstrap do repositório anterior    |
| Para quem                            | 3         | Três papéis claros                                   |
| Objetivos                            | 3         | MUST verificáveis                                    |
| Critérios de sucesso                 | 2         | Falta métrica de qualidade além do validador         |
| Escopo (fora do escopo + restrições) | 2         | Atualização de ativo grande ainda sem regra de corte |
| **Total**                            | **13/15** |                                                      |

## Perguntas abertas

- Como medir a qualidade de um ativo além da consistência? → Nobel, depois de
  usar os primeiros.
