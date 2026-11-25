---
id: estimar-valor-problema
version: v1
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
python3 scripts/comercial/calcular-valor-problema.py hipoteses --cnae CODIGO --cnae CODIGO [--area AREA] [--sintoma TEXTO]

umask 077
mkdir -p ~/.local/share/orison/valor/CNPJ
python3 scripts/comercial/calcular-valor-problema.py esqueleto --cadeia ID --conta NOME --momento pos-reuniao --data AAAA-MM-DD > ~/.local/share/orison/valor/CNPJ/AAAA-MM-DD-pos-reuniao.yaml

python3 scripts/comercial/calcular-valor-problema.py calcular ~/.local/share/orison/valor/CNPJ/AAAA-MM-DD-pos-reuniao.yaml
```

Se o arquivo do snapshot já existe, edite-o: o `>` apagaria o que foi
preenchido.

**Pré-reunião.** Rode `hipoteses` pelos CNAEs e escolha as cadeias plausíveis
com o que a pesquisa sabe. Monte o roteiro:

- Os sintomas a confirmar.
- Uma pergunta por variável, pedindo faixa ("entre quanto e quanto").
- Nenhum valor em reais.

**Pós-reunião.**

1. Leia o registro da reunião em memória.
2. Para cada variável, registre faixa ou valor, procedência e `fonte` no formato
   `{plataforma}:{id da gravação}@{minuto} · {função de quem disse}`, sem trecho
   da transcrição. Antes do contrato e do caixa, o máximo é `declarada`.
3. Pergunte antes de sugerir número.
4. Sintoma sem cadeia vai a `hipoteses --sintoma`. Cadeia revelada vira pergunta
   de follow-up, não valor.
5. Rode `esqueleto`, preencha, grave em 0600 e rode `calcular`.

**Leitura.** A maior sensibilidade é a primeira pergunta do follow-up e a
primeira medição da baseline. Linhas SEM EVIDÊNCIA são lacunas.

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

## Saída

Na resposta: a saída do script, o caminho do snapshot e as perguntas de
follow-up. Na pré-reunião, a saída de `hipoteses` e o roteiro, sem snapshot.

## Falhas conhecidas

| Falha                                       | Resposta                               |
| ------------------------------------------- | -------------------------------------- |
| "Uns 20 mil"                                | Peça faixa: "entre quanto e quanto"    |
| Número sugerido pela Orison e só confirmado | Mantém a procedência de origem         |
| Número do setor como se fosse da conta      | HIPÓTESE                               |
| Só o máximo na proposta                     | Base e faixa juntas, nunca só o máximo |
| Estimativa usada como baseline              | Baseline só no checkpoint              |
