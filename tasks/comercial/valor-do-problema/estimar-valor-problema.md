---
id: estimar-valor-problema
version: v3
executor: chief
perfil: padrao
mecanismo: scripts/comercial/calcular-valor-problema.py
agents: [revisor-comercial]
requires_tasks: []
kb_domains: [valor-do-problema, venda]
effect: read
integrations: []
---

# Estimar valor do problema

Estima o valor do problema de uma conta por cadeia causal. Na pré-reunião,
entrega hipóteses e perguntas; no pós-reunião, um snapshot com a estimativa
rotulada, com faixa, procedência e sensibilidade, e as perguntas de follow-up.

Origem: cartão 1A de 25-11-2026; MC-GC-07-02, MC-GC-07-05 e PG-GC-07-01, em
`~/Palantir/conversao/dr-07.md`; F-GA-04-26 e DC-GA-089, em
`~/Palantir/conversao/dr-04.md`.

Linguagem: outcome e operator são CANDIDATO no Léxico; baseline e threshold são
termos da fonte.

## Entradas

| Entrada                                   | Origem                                           | Obrigatória    |
| ----------------------------------------- | ------------------------------------------------ | -------------- |
| Conta e CNPJ                              | Nobel, CRM                                       | sim            |
| Momento: `pre-reuniao` ou `pos-reuniao`   | Nobel                                            | sim            |
| CNAE principal e secundários              | dossiê pré-reunião ou `cnpj.py consultar`        | sim            |
| Registro da reunião, consumido em memória | `tasks/comercial/reunioes/consultar-reunioes.md` | no pós-reunião |
| Snapshot anterior                         | `~/.local/share/orison/valor/`                   | não            |

A consulta por `cnpj.py consultar` segue a finalidade e a auditoria de
`tasks/comercial/outbound/consultar-quadro-proprietario.md`.

## Pré-condições

- `kb/comercial/valor-do-problema/concepts/cadeia-causal-de-valor.md` lido nesta
  sessão.
- Snapshot em `~/.local/share/orison/valor/{cnpj}/{AAAA-MM-DD}-{momento}.yaml`,
  criado com `umask 077` (0600), fora do git.
- Material do prospect fica onde está e não vai a Worker restrito (agy).

## Execução

O condutor (o Nobel ou a sessão que ele designa) roda o script e grava o
snapshot. O revisor-comercial só lê e confere que a saída corresponde às
entradas e ao comando do script, como em `revisar-conta`. Erro do script (código
1 ou 2) se corrige na entrada; a conta não se refaz à mão.

Troque os marcadores em maiúsculas:

```sh
python3 scripts/comercial/calcular-valor-problema.py hipoteses --cnae CODIGO --cnae CODIGO [--area AREA] [--sintoma TEXTO] [--todas]

umask 077
mkdir -p ~/.local/share/orison/valor/CNPJ
python3 scripts/comercial/calcular-valor-problema.py esqueleto --cadeia ID --conta NOME --momento pos-reuniao --data AAAA-MM-DD > ~/.local/share/orison/valor/CNPJ/AAAA-MM-DD-pos-reuniao.yaml

python3 scripts/comercial/calcular-valor-problema.py calcular ~/.local/share/orison/valor/CNPJ/AAAA-MM-DD-pos-reuniao.yaml
```

Se o arquivo do snapshot já existe, edite-o: o `>` apagaria o que foi
preenchido.

**Pré-reunião.** Rode `hipoteses` com o CNAE principal primeiro e os secundários
depois. O dossiê leva a saída com `--todas`; o roteiro e a nota, o modo padrão.
Monte o roteiro na ordem: abertura aberta (a conta nomeia a dor), triagem por
área seguindo o que a conta nomeou, perguntas de valor só das cadeias
confirmadas, e os itens de "Para a reunião". Nenhum valor em reais. Pergunta
aberta vizinha cabe para o que o catálogo não cobre.

**Pós-reunião.**

1. Leia o registro da reunião em memória. Confira a função de cada falante pelo
   contexto antes de usá-la na `fonte`; se a diarização trocou falantes ou a
   função não se confirma, escreva "função não confirmada".
2. Para cada variável, registre faixa ou valor, procedência e `fonte` no formato
   `{plataforma}:{id da gravação}@{minuto} · {função de quem disse}`, sem trecho
   da transcrição. Minuto é a parte inteira dos segundos ÷ 60. Antes do contrato
   e do caixa, o máximo é `declarada`, mesmo quando a conta lê de documento;
   nesse caso a `fonte` acrescenta `· documento {tipo}`.
3. Pergunte antes de sugerir número. Problema levantado pela Orison e só aceito
   pela conta leva `nomeado_por: orison` na cadeia.
4. Derive pelo mínimo e registre a derivação em comentário ao lado da variável:
   semana para mês × 52 ÷ 12; só faixa declarada, provável no ponto médio, com a
   nota "provável no ponto médio"; expressão vaga ("mil e pouco") vira pergunta
   de follow-up, e o extremo fica no número dito ("mil"). A contagem declarada
   entra em `contagem` na linha, com faixa ou valor, procedência e fonte.
   Contagem física com custo unitário vira `contagem` × custo. O script mostra
   as ocorrências conhecidas mesmo quando falta evidência do impacto. Referência
   setorial com base incompatível com a variável fica só como contexto, como
   glosa sobre receita para uma taxa sobre guias. Use referência na fórmula
   apenas quando a base for compatível.
5. Total declarado sem os fatores (R$ por mês, horas por mês) entra em
   `declarado` na linha; os fatores que faltam viram follow-up. Com os fatores
   completos, o cálculo vale e o declarado sai ao lado, para conferência.
6. Declarações em conflito: provável de quem observa o evento de perto, a outra
   declaração como extremo, as duas fontes registradas.
7. Sintoma sem cadeia vai a `hipoteses --sintoma`; confira, pelo "Casou em" e
   pela triagem, se a decisão da cadeia é a do relato. Cadeia revelada com
   fatores declarados entra no snapshot com `nome`, `decisao`, linhas e
   variáveis escritas à mão; sai com o aviso "fora do catálogo". Segunda
   ocorrência da mesma cadeia fora do catálogo, ou decisão do Nobel, é o que a
   leva ao catálogo.
8. Duas instâncias da mesma cadeia (duas filas, por exemplo) usam ids diferentes
   no snapshot com `catalogo: {id da cadeia}`. No checkpoint, `limiar.cadeia`
   identifica a instância quando a métrica é compartilhada.
9. Hora extra paga é caixa: linha `perda` acrescentada à cadeia, com os fatores
   da linha de horas mais a fração paga como extra e o custo da hora extra; as
   horas continuam na linha `horas`. O aviso de divergência que essa linha gera
   é esperado e nomeia a linha.
10. Rode `esqueleto`, preencha, grave em 0600 e rode `calcular`.

**Leitura.** Ordem do follow-up: primeiro as lacunas das cadeias que a conta
nomeou como problema; depois a maior sensibilidade das linhas calculadas; por
último as cadeias levantadas pela Orison. A maior sensibilidade é a primeira
medição da baseline. Linhas SEM EVIDÊNCIA são lacunas. Horas e reais são duas
vias da mesma cadeia: cite as duas, nunca somadas.

Regras locais, não da fonte:

- A proposta cita base e faixa juntas, com rótulo e data, nunca só o máximo.
- Valor em peça externa passa pela `testar-peca`.
- A estimativa não é baseline (F-GA-04-26) nem outcome (DC-GA-089).
- Classes não se somam. Benefício é projeção.
- O cliente nomeia e valida o problema (MC-GC-07-02).
- Preço e captura ficam fora.

## Critérios de aceite

- [ ] No pós-reunião, toda variável tem faixa ou valor, procedência e fonte sem
      transcrição; a que faltar fica como lacuna SEM EVIDÊNCIA.
- [ ] Saída do script rotulada.
- [ ] Snapshot 0600 fora do git.
- [ ] Nenhuma soma entre classes.
- [ ] HIPÓTESE nunca apresentada como número da conta.
- [ ] Linha de horas citada em horas; valoração em reais, quando houver, como
      "não é caixa".
- [ ] Cadeia fora do catálogo calculada traz nome e decisão e não entra no
      catálogo nesta execução.

## Saída

Na resposta: a saída do script, o caminho do snapshot e as perguntas de
follow-up. Na pré-reunião, a saída de `hipoteses` e o roteiro, sem snapshot.

## Falhas conhecidas

| Falha                                       | Resposta                                            |
| ------------------------------------------- | --------------------------------------------------- |
| "Uns 20 mil"                                | Peça faixa: "entre quanto e quanto"                 |
| Número sugerido pela Orison e só confirmado | Mantém a procedência de origem                      |
| Número do setor como se fosse da conta      | HIPÓTESE                                            |
| Só o máximo na proposta                     | Base e faixa juntas, nunca só o máximo              |
| Estimativa usada como baseline              | Baseline só no checkpoint                           |
| Taxa inventada para caber na forma canônica | `contagem` para eventos ou `declarado` para o total |
| Horas somadas à perda                       | Duas vias, sem total                                |
