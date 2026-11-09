# Decidir: o que mais podar na Elpis

Prazo: 2026-11-12. Sem resposta: a poda do OrisonOS fica no branch
`chore/poda-orisonos`, fora da main.

1. Há trabalho de 08-11 sem commit na main (abstração de CLIs e agente
   `operador-deploy`, 33 arquivos). Faltam commands gerados e o registro.
   - A: eu concluo, valido, commito e integro a poda (recomendado).
   - B: descarto esse trabalho.
   - C: deixo como está; a poda espera.
2. Arquivos sem valor de leitura:
   - A: apagar `.codex/prompts/` (121 shims que o próprio README chama de
     legado) e `artefatos/piloto/qa/` (31 capturas) (recomendado). Risco:
     ajustar os conversores e a auditoria Codex.
   - B: apagar só as capturas.
   - C: manter os dois.

Resposta:
