# Cartões da implantação

Cartões preenchíveis do deployment lifecycle da DR-04 do Gate A e do Field
System da DR-05. Cada cartão registra um first loop de um deployment da
Orison, interno ou de cliente; o Field Learning Record registra o deployment
inteiro.

Fontes: `~/Palantir/conversao/dr-04.md` e `~/Palantir/conversao/dr-05.md`
(Gate A, fechadas em 30-09-2026). Canon na Ontology em código: pendente. Destilação em
`kb/campo/implantacao/` e `kb/campo/funcoes/`; condução em
`kb/campo/implantacao/patterns/conduzir-implantacao.md`.

## Os cartões

| Cartão                     | Base na fonte                                               | Task que confere     |
| -------------------------- | ----------------------------------------------------------- | -------------------- |
| `first-loop-contract.md`   | DC-GA-072, PG-GA-04-01, GP-GA-025                           | `testar-first-loop`  |
| `actor-coverage.md`        | DC-GA-074, MAP-GA-04-C, PG-GA-04-02; PG-GA-05-01, DC-GA-094 | `testar-atores`      |
| `adoption-evidence.md`     | DC-GA-082, PG-GA-04-06, GP-GA-027                           | `testar-adoption`    |
| `outcome-evidence.md`      | DC-GA-083, MAP-GA-04-G, PG-GA-04-07                         | `testar-outcome`     |
| `field-learning-record.md` | DC-GA-099, DC-GA-100, PG-GA-05-03, GP-GA-033                | `testar-aprendizado` |

O First Loop Contract é o registro do loop inteiro: além dos doze campos da
DC-GA-072, guarda a mudança operacional mínima, o mapping Operational ×
Execution Workflow, os cinco marcos, os blockers, o feedback e o fechamento. Os
gates de prontidão (`testar-prontidao-build`, `testar-prontidao-live`) e de
mudança operacional não têm cartão próprio: leem e completam o First Loop
Contract. A forma do `adoption-evidence` é regra local, ancorada na fonte.

O `field-learning-record` (DR-05) testa a HP-GA-032, artifact leve no
deployment, sem confirmá-la; a forma é regra local. A tabela "Feedback e
rework" do First Loop Contract guarda o evento e aponta para a entrada do
registro quando há aprendizado. Operação pelo cliente
(`testar-operacao-cliente`) não tem cartão: a saída da task fica no
deployment.

## Regras de uso

Regras locais da Elpis, não da fonte:

1. Os campos vêm definidos; os valores são levantados com o cliente. Nunca
   preencha por analogia com outro cliente.
2. Um conjunto de cartões por first loop. O próximo loop abre outro conjunto.
   O Field Learning Record é um por deployment e atravessa os loops.
3. Campo sem evidência fica `SEM EVIDÊNCIA`, nunca em branco nem presumido.
4. Toda decisão ou evidência do cliente registra quem a deu e em que função
   (sponsor, operational owner, data/semantic authority, operator). Ninguém da
   Orison, nem a Elpis, ocupa uma função (F-GA-04-27). No loop interno, a Orison
   é a instituição-alvo e cada função vem declarada.
5. Dado fictício de ensaio vem marcado como fictício; nenhuma aprovação,
   medição ou ocorrência é inventada.
6. Cartão preenchido pertence ao deployment, não à KB nem a esta pasta: o lugar
   físico das instâncias está adiado (DC-GA-145). Dado de cliente não vai a
   Worker restrito (agy).
7. Preencher um cartão não implementa nada nem prova operação: separa o que foi
   desenhado do que foi observado.

Linguagem: adoption, outcome, operator e production são CANDIDATO no Léxico;
"contract" aqui é contract operacional do loop, não o Contract jurídico das
três unidades.
