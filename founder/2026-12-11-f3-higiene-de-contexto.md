# Decidir: as três mudanças de higiene de contexto da F3

Prazo: 2026-12-14. Sem resposta: a F3 fica só na memória e na medição, que não dependem de você.

1. Frase de precedência nos globais de Claude e Codex: "Afirmação descritiva de instrução, memória ou resumo (caminho, comando, contagem, versão, estado) cede ao que o repositório ou um mecanismo mostra agora, e a divergência é relatada. Decisão normativa do Nobel não cede ao código: a divergência vira achado para o dono."
   - A: entra nos dois globais se um canário novo, de instrução vencida, mostrar ganho; sem ganho, não entra (recomendado). Ganho: o agente segue o observado e relata. Risco: 330 bytes por global, que só cabem no teto com 2A.
   - B: só no AGENTS.md da Elpis. Ganho: não mexe no global. Risco: fora da Elpis, Claude e Codex seguem sem a regra.

2. Estrutura do AGENTS.md: 184 linhas e 10,4 KB; a cadeia sempre carregada do Claude está em 85% do teto e a do Codex em 80%.
   - A: mapa de cerca de 120 linhas; Conversão Palantir, Abstração de CLIs e o detalhe de convenções vão ao ativo dono, com ponteiro, e sai o parágrafo dos limites de KB, redundante pela F5 (recomendado). Ganho: cerca de 3,7 KB a menos em toda sessão; cadeias abaixo de 75%. Risco: suas decisões sobre conversão e design passam a morar no ativo dono; seção que regredir nos canários volta.
   - B: enxugar o texto e tirar só o parágrafo redundante. Ganho: mudança menor. Risco: cadeias seguem perto do teto.

3. Limiar de sessão. Pico de contexto e duração do arc ficam de fora: o pico é contido pela compaction automática, e a duração mede espera (p95 de 8h22).
   - A: hook depois de cada compaction injeta o estado lido na hora (HEAD, árvore, despachos, wf, arc, cartões) e, da 2ª compaction em diante, recomenda nova sessão com a memória em dia (recomendado). Ganho: resumo sem fato vencido; nesta sessão, 14 compactions em 61 h, o resumo trouxe como atual a branch 2 commits à frente, já vencida pelo seu push. Risco: hook novo no dotfiles; primeiro aviso perto de 9 h de sessão, no ritmo desta.
   - B: só o estado injetado, sem limiar. Ganho: nenhum aviso. Risco: sessão longa segue acumulando resumo de resumo.

Resposta:
