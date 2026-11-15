---
id: testar-first-loop
version: v1
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [implantacao]
effect: read
integrations: []
argument-hint: "[loop candidato: decisão, operator e resultado esperado]"
---

# Testar first loop

Aplica o First Loop Gate (PG-GA-04-01) a um loop candidato e diz se ele entra
em deployment, precisa reduzir escopo ou deve ser recusado, conferindo o First
Loop Contract.

Origem: PG-GA-04-01, DC-GA-072, DC-GA-073, MC-04-001, F-GA-04-03, F-GA-04-04 e
F-GA-04-25, em `~/Palantir/conversao/dr-04.md`.

Linguagem: operator e outcome são CANDIDATO no Léxico; First Loop é o termo
Orison de deployment (TRADUZIDO).

## Entradas

| Entrada                            | Origem                                                    | Obrigatória |
| ---------------------------------- | --------------------------------------------------------- | ----------- |
| Loop candidato                     | Nobel, ou a Selection Function (`avaliar-problema-conta`) | sim         |
| First Loop Contract, mesmo parcial | deployment                                                | não         |

## Pré-condições

- `kb/campo/implantacao/concepts/first-loop.md` e o cartão
  `artefatos/templates/implantacao/first-loop-contract.md` lidos nesta sessão.
- Material de cliente fica onde está e não vai a Worker restrito (agy).
- Em loop do percurso comercial privado da DR-07, o gate roda depois do
  checkpoint de viabilidade da DR-07
  (`tasks/comercial/venda/testar-viabilidade.md`) e reaproveita a evidência
  válida dele; o threshold vem fixado ali, relativo à baseline (PG-GC-07-03). A
  viabilidade comercial não substitui este gate, e a execução dele não fixa o
  marco Start, que a DR-07 não posiciona.

## Execução

Responda às oito perguntas do gate, com a evidência de cada resposta:

1. Qual decisão ou problema concreto?
2. Quem é o operator?
3. Qual before state observável?
4. Qual mudança de estado desejada?
5. Quais dados mínimos são acessíveis no horizonte?
6. Existe operational action plausível?
7. Qual outcome será observado e em que horizonte?
8. **Qual threshold mínimo conta como sucesso e foi acordado com sponsor ou
   operational owner?**

Sem respostas suficientes, reduzir escopo ou recusar o loop (regra do gate).
Modelar só a representação que o loop exige (DC-GA-073); escopo de empresa,
departamento ou dataset inteiro é sinal de loop grande demais (F-GA-04-03).

Regras locais, não da fonte:

- REDUZIR ESCOPO quando um loop menor dentro do candidato responderia às oito;
  diga qual. RECUSAR é o candidato como apresentado não entrar: sem
  operational action plausível (6) nem outcome observável (7) em escopo algum,
  ou com falta que diminuir o loop não resolve, como o threshold sem acordo. O
  veredito lista o que falta para reapresentar.
- O threshold vale só se o acordo com sponsor ou operational owner estiver
  registrado, com pessoa, função e data antes do build. Proposta do executor não
  é acordo. A anterioridade se confere contra a referência de início do build
  no First Loop Contract; no mesmo dia, com hora.
- Separe o que está desenhado do que foi verificado com o cliente.
- Candidato a script, depois da primeira execução manual conferida: presença dos
  doze campos do contract e data do acordo do threshold anterior ao build.

## Critérios de aceite

- [ ] As oito perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] O threshold tem acordo registrado, ou o veredito não é ENTRA.
- [ ] O veredito é exatamente um: ENTRA, REDUZIR ESCOPO ou RECUSAR.

## Saída

Na resposta, neste formato:

```text
Loop: ...
Respostas: 1 ... 8, com evidência (verificado com o cliente | desenho)
Threshold: valor ... · acordado por ... (função) em ... | SEM ACORDO
Veredito: ENTRA | REDUZIR ESCOPO (loop menor: ...) | RECUSAR (motivo)
Para o First Loop Contract: campos preenchidos e faltantes
```

## Falhas conhecidas

| Falha                                  | Resposta                                    |
| -------------------------------------- | ------------------------------------------- |
| "Vamos melhorar a operação inteira"    | REDUZIR ESCOPO até uma decisão concreta     |
| Threshold "a definir depois do build"  | Não é ENTRA; o critério é ex ante           |
| Operator da Orison num cliente externo | Função do cliente; volte ao `testar-atores` |
| Só há dashboard, sem quem mude estado  | Pergunta 6 sem resposta                     |
