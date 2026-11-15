# Cartões da venda

Cartões preenchíveis do percurso comercial da DR-07 (Bloco II). O Paid Handoff
registra uma oportunidade, da proposta ao checkpoint de viabilidade; o Account
Economics registra uma conta, com uma linha por loop, ao longo da relação.

Fonte: `~/Palantir/conversao/dr-07.md` (Bloco II, fechada após revisão Founder +
Opus). Canon na Ontology em código: pendente. Destilação em `kb/comercial/venda/`;
condução em `kb/comercial/venda/patterns/conduzir-venda.md`.

## Os cartões

| Cartão                 | Base na fonte                                  | Task que confere                          |
| ---------------------- | ---------------------------------------------- | ----------------------------------------- |
| `paid-handoff.md`      | PG-GC-07-03, PG-GC-07-04, DC-GC-07-011/012/023 | `testar-fechamento`, `testar-viabilidade` |
| `account-economics.md` | DC-GC-07-016/017/024, MC-GC-07-09, MAP-GC-07-D | `revisar-conta`                           |

Depois do checkpoint VIÁVEL, o loop passa aos cartões da implantação
(`artefatos/templates/implantacao/`): o threshold ratificado vai ao First Loop
Contract, e a baseline ao Outcome Evidence. A forma dos dois cartões é regra
local, ancorada na fonte.

## Regras de uso

Regras locais da Elpis, não da fonte:

1. Os campos vêm definidos; os valores vêm da negociação com o cliente e dos
   registros da Orison. Nunca preencha por analogia com outra conta.
2. Campo sem evidência fica `SEM EVIDÊNCIA`, nunca em branco nem presumido.
3. CAIXA RECEBIDO registra o recebimento confirmado; contrato assinado e fatura
   emitida são fatos auxiliares (F-GC-07-06).
4. Toda decisão do cliente registra quem a deu e em que função (sponsor,
   economic buyer, operador, autoridade semântica, de dados ou operacional).
   Ninguém da Orison, nem a Elpis, ocupa uma função do cliente.
5. Dois tipos de número, separados. O threshold de sucesso do First Loop é
   obrigatório no checkpoint, relativo à baseline e ratificado pelo cliente;
   nunca fica em branco à espera da DR-12. Os parâmetros econômicos da DR-12
   (tarifa interna, percentual do upfront, capacidade-limite) ficam com a marca
   DR-12; até lá, a tarifa é um valor que o Nobel declara como provisório, com
   data, e nunca aparece como número da DR-12.
6. Cartão preenchido pertence à conta, não à KB nem a esta pasta; o lugar físico
   das instâncias está adiado (DC-GA-145). Contrato, valores e dados de cliente
   não vão a Worker restrito (agy).
7. Preencher um cartão não prova viabilidade nem contribuição: separa o
   declarado do observado e o realizado do projetado.

Linguagem: paid-first e Account são TRADUZIDO no Léxico; outcome, adoption e
operator são CANDIDATO; "contrato" aqui é o Contract jurídico das três unidades.
