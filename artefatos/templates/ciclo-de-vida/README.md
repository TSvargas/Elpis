# Cartões do ciclo de vida

Cartões preenchíveis do Artifact Lifecycle da DR-06 do Gate A: a
classificação de artifacts nos três eixos e o lifecycle ownership de uma
decisão de promoção, recusa ou stop state.

Fonte: `~/Palantir/conversao/dr-06.md` (Gate A, fechada em 01-10-2026).
Canon na Ontology em código: pendente. Destilação em `kb/engenharia/ciclo-de-vida/`.

## Os cartões

| Cartão                       | Base na fonte                                      | Task que preenche      |
| ---------------------------- | -------------------------------------------------- | ---------------------- |
| `artifact-classification.md` | DC-GA-113, DC-GA-115, PG-GA-06-01/03/04, GP-GA-038 | `classificar-artifact` |
| `lifecycle-ownership.md`     | DC-GA-123 a 125, PG-GA-06-02/06, GP-GA-039/042     | `testar-promocao`      |

O de classificação é um por contexto material (deployment ou conjunto de
ativos internos) e é lido pela `testar-encerramento` antes de fechar um
Project. O de lifecycle é um por decisão, inclusive recusa e stop state, e
aponta para a entrada de classificação. A forma dos dois é regra local.

O primeiro caso real preenchido é o dos próprios ativos da Elpis:
`artefatos/ativos/classificacao-tres-eixos.md`.

## Regras de uso

Regras locais da Elpis, não da fonte:

1. Campo sem evidência fica `SEM RESPOSTA` ou `SEM EVIDÊNCIA`, nunca em branco
   nem presumido. Lugar não é evidência.
2. Cartão preenchido de um cliente pertence ao deployment, não a esta pasta; o
   lugar físico das instâncias está adiado (DC-GA-145). Dado de cliente não vai
   a Worker restrito (agy).
3. Stewardship técnico registrado não concede authority sobre o meaning do
   cliente (DC-GA-119).
4. Dado fictício de ensaio vem marcado como fictício.
5. Registry, versão e history dos artifacts são da DR-11 (watch item
   WI-GA-04 do Closure Check); até lá, os cartões e o registro de ativos
   guardam classificação e traces.
6. A completude do cartão de classificação é conferida por
   `scripts/engenharia/conferir-classificacao.py`, que nasceu do primeiro
   cartão real conferido à mão, o dos ativos da Elpis (25-10-2026). O script
   confere forma e presença; a verdade da resposta segue com quem classifica.

Linguagem: lifecycle ownership, reuse, packaged reuse e product são CANDIDATO;
Productization é TRADUZIDO (consolidação de obrigações); capability é NÃO
TRADUZIDO, termo da fonte.
