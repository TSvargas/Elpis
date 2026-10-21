# Template v0 da Ontology

Cartões preenchíveis dos contracts técnicos da DR-03 do Gate A: a parte
documental do Engine + Toolchain Template v0 (DC-GA-067, MAP-GA-03-G). Cada
cartão registra uma peça da Ontology de um loop, de um deployment da Orison ou
de um cliente.

Fonte: `~/Palantir/conversao/dr-03.md` (Gate A, fechada em 29-09-2026). Canon
no OrisonOS: pendente; o II-A do vault ainda não traz esses contracts (delta em
`artefatos/conversao/delta-orisonos-ii-a.md`). Destilação em
`kb/engenharia/ontologia/`.

## Os cartões

| Cartão                  | Contract da fonte          | Task que preenche e valida |
| ----------------------- | -------------------------- | -------------------------- |
| `object-type.md`        | DC-GA-049/050, PG-GA-03-01 | `testar-admissao-object`   |
| `state-contract.md`     | DC-GA-058, PG-GA-03-02     | `testar-state-contract`    |
| `action-contract.md`    | DC-GA-053, PG-GA-03-04     | `testar-action-contract`   |
| `authority-contract.md` | DC-GA-054/055, PG-GA-03-05 | `testar-authority`         |
| `mudanca.md`            | DC-GA-061, PG-GA-03-07     | `testar-mudanca-ontology`  |

A fronteira Function/Action (PG-GA-03-03) e a reconciliação (PG-GA-03-06) não
têm cartão próprio: a primeira decide se um Action Contract é necessário, e a
segunda usa o caminho de falha do Action Contract e os gatilhos do State
Contract.

## Regras de uso

Regras locais da Elpis, não da fonte:

1. Campos, invariantes e critérios vêm definidos; os espaços institucionais
   (entidades, significados, owners, fontes, limites, exceções, delegações)
   começam sem valor e são levantados com quem tem a legitimidade (DC-GA-048).
   Nunca preencha por analogia com outro cliente.
2. Um cartão por peça de um loop: modelar só o que o loop precisa (F-GA-03-21).
3. Campo sem evidência fica `SEM EVIDÊNCIA`, nunca em branco nem presumido.
4. Cartão preenchido pertence ao deployment, não à KB nem a esta pasta: o lugar
   físico das instâncias está adiado (DC-GA-145). Dado de cliente não vai a
   estagiário.
5. Preencher um cartão não implementa nada: não cria Object, Action nem
   authority em sistema algum. Um cartão é design, não execução.

Linguagem: Object, Object Type, Property, Link, State, Audit e Provenance são
CANDIDATO no Léxico; "contract" nestes cartões é contract técnico, não o
Contract jurídico das três unidades.
