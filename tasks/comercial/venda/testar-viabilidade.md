---
id: testar-viabilidade
version: v4
executor: chief
perfil: padrao
agents: [revisor-comercial]
requires_tasks: [tasks/comercial/venda/testar-fechamento.md]
kb_domains: [venda, implantacao]
effect: read
integrations: []
---

# Testar viabilidade

Aplica a parte "após contrato e caixa recebido, mas antes do build" do Paid
Handoff & Post-Cash Viability Gate (PG-GC-07-03), o checkpoint de viabilidade:
diz se o First Loop pago é VIÁVEL, com baseline medida, dados confirmados,
elicitação fresca e threshold relativo fixado, ou INVIÁVEL, com o fallback que o
contrato pactuou, ou PENDENTE, com o que falta. Nenhum build começa antes do
VIÁVEL.

Origem: PG-GC-07-03 (após o caixa), MC-GC-07-04, DC-GC-07-011, DC-GC-07-023,
DC-GC-07-025, F-GC-07-07, F-GC-07-15, CT-GC-07-07 e MAP-GC-07-A, em
`~/Palantir/conversao/dr-07.md`; item 5 do gate da demo, em
`kb/comercial/design/concepts/estagio-de-evidencia.md`.

Linguagem: paid-first é TRADUZIDO; outcome, adoption e operator são CANDIDATO;
mock demo é CANDIDATO.

## Entradas

| Entrada                                         | Origem            | Obrigatória |
| ----------------------------------------------- | ----------------- | ----------- |
| Saída da `testar-fechamento` com CAIXA RECEBIDO | resposta, cartão  | sim         |
| Contrato: fórmula de sucesso, método e fallback | Nobel             | sim         |
| Baseline medida e a fonte da medição            | delivery, cliente | não         |
| Autoridades do cliente identificadas            | cliente           | não         |
| First Loop Contract do loop                     | cartão            | não         |

## Pré-condições

- `kb/comercial/venda/concepts/paid-first.md` lido nesta sessão.
- Caixa recebido (MAP-GC-07-A). Sem acesso legítimo, a task avalia o estado
  pós-caixa e as lacunas sem buscar acesso indevido: a falta de dados, acesso ou
  evidência bloqueia o VIÁVEL, não o parecer sobre pendência ou fallback (a
  fonte prevê o fallback justamente quando faltam dados).
- Dados do cliente ficam onde estão e não vão a Worker restrito (agy).

## Execução

Responda aos três passos do PG-GC-07-03 depois do caixa:

1. O cliente concedeu access e credentials legitimados e identificou a
   Data/Semantic Authority (a função da DR-04, que cobre dados e semântica) e o
   Operational Owner? O pagamento não concede authority (F-GC-07-07).
2. A baseline foi medida; disponibilidade e qualidade dos dados confirmadas; a
   elicitação foi fresca, não ancorada pelo mock (DC-GC-07-025); o threshold foi
   fixado relativo à baseline e ratificado pela autoridade do cliente?
   - Regra local (25-11-2026): com estimativa do pós-reunião, o condutor grava o
     snapshot `checkpoint`, com os fatores medidos e a janela, e o reconcilia
     contra o `pos-reuniao` (`ANTES` e `DEPOIS`, nessa ordem). Este papel só
     confere:

     ```sh
     python3 scripts/comercial/calcular-valor-problema.py reconciliar ANTES DEPOIS
     ```

   - O desvio entre o declarado e o medido vai ao Field Learning Record como
     OBSERVATION.
   - O threshold ratificado vai ao First Loop Contract, registro canônico, e é
     copiado no snapshot como `limiar`. A saída do script é evidência, sem
     critério novo de veto.
3. Veredito: VIÁVEL segue para foundation, build e live conforme a DR-04.
   INVIÁVEL é STOP e o fallback pactuado (redirecionar o First Loop com escopo e
   authority revisados, ou converter em crédito contratual); nenhuma obrigação
   de construir sistema inviável só porque houve pagamento.

Nem build por obrigação de honrar o caixa, nem decisão unilateral sobre o valor
recebido (DC-GC-07-023). As horas Founder de análise, checkpoint e
redirecionamento entram no cartão `account-economics` (economia do gate na
fonte).

O item 5 do gate da demo cai aqui: o checkpoint mede baseline real, aprova
threshold relativo e dispõe de saída contratual se inviável. Sessão com dado
real do cliente só existe neste checkpoint, com fallback pré-pactuado; nada do
que sai dela se chama live, adoption ou ROI.

Regras locais, não da fonte:

- Cada passo recebe SIM, NÃO ou SEM EVIDÊNCIA; qualquer NÃO ou SEM EVIDÊNCIA nos
  passos 1 e 2 impede o VIÁVEL. A saída diz o que falta, e o caso fica PENDENTE
  até a resposta ou até a decisão de aplicar o fallback. A fonte não fixa prazo
  para PENDENTE virar INVIÁVEL; a task não inventa prazo, retenção nem remédio.
- O threshold fixado e quem o ratificou entram no First Loop Contract
  (`artefatos/templates/implantacao/first-loop-contract.md`); a baseline, no
  Outcome Evidence. A `testar-prontidao-build` exige este veredito VIÁVEL em
  loop do percurso comercial privado da DR-07.
- Depois do VIÁVEL, o percurso segue pela DR-04 desde o First Loop Gate
  (`testar-first-loop`), que confere o loop vigente com a evidência válida; a
  viabilidade comercial não o substitui, e o passo 1 não substitui o Actor
  Coverage (`testar-atores`), que cobre todas as funções institucionais antes do
  build. A task não fixa o marco Start, que a fonte não posiciona.
- Aplicar o fallback é decisão do Nobel com o cliente, nos termos do contrato;
  este papel só propõe.

## Critérios de aceite

- [ ] Os três passos respondidos, com evidência ou SEM EVIDÊNCIA.
- [ ] VIÁVEL só com baseline medida e threshold relativo ratificado.
- [ ] INVIÁVEL nomeia o fallback do contrato e não propõe reembolso nem retenção
      fora dele.

## Saída

Na resposta, neste formato:

```text
Conta: ... · First Loop: ... · Caixa recebido em dd-mm-aaaa
1 Access e autoridades: SIM | NÃO | SEM EVIDÊNCIA — Data/Semantic Authority ... · Operational Owner ...
2 Baseline: ... (fonte, período) · Dados: ... · Elicitação fresca: SIM | NÃO
  Threshold relativo: ... · ratificado por {pessoa · função · dd-mm-aaaa}
3 Veredito: VIÁVEL → testar-first-loop, testar-atores, testar-prontidao-build | INVIÁVEL → fallback {REDIRECIONAR | CRÉDITO} | PENDENTE ({o que falta})
Horas Founder no checkpoint: ...
```

## Falhas conhecidas

| Falha                                 | Resposta                                      |
| ------------------------------------- | --------------------------------------------- |
| "Já pagaram, vamos construir"         | Caixa não prova viabilidade (MC-GC-07-04)     |
| Threshold definido sem baseline       | Passo 2; valor só relativo à baseline real    |
| Cliente confirma os tipos do mock     | Passo 2; elicitação fresca, não familiaridade |
| Dados insuficientes, "damos um jeito" | INVIÁVEL ou PENDENTE; fallback do contrato    |
| Reembolso improvisado                 | Só o que o contrato pactuou                   |
