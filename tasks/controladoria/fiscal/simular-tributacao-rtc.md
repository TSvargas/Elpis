---
id: simular-tributacao-rtc
version: v2
executor: mecanismo
mecanismo: scripts/controladoria/rtc.py
agents: [operador-controladoria]
requires_tasks: []
kb_domains: [fiscal, financeiro]
effect: read
integrations: [receita-rtc-publico]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Consultar enquadramento e simular tributação RTC na NFS-e

Valida o enquadramento de serviços (`cTribNac` da LC 116, NBS 2.0, CST,
`cClassTrib`, `cIndOp` e local de incidência) e simula a Base de Cálculo
Unificada da NFS-e, a CBS e o IBS no Regime Regular e no Simples Nacional
conforme a política numérica `ADR003`.

## Entradas

- Para `enquadrar`: subitem da LC 116 (`--item-lc116`, ex.: `1.01` ou `010101`),
  código NBS opcional (`--nbs`), classificação tributária opcional
  (`--cclasstrib`), indicador de operação opcional (`--cindop`) e data de
  vigência (`--data`, formato `AAAA-MM-DD`).
- Para `calcular-nfse`: regime (`--regime regular` ou `simples`), data do fato
  gerador (obrigatória em `--data`), valor de um único serviço
  (`--valor-servico` ou `--itens-json` com um item), desconto incondicional,
  retenções/tributos dedutíveis (`--iss`, `--pis`, `--cofins`), classificação
  (`--cclasstrib`) e parâmetros do Simples Nacional quando aplicável
  (`--op-simp-nac`, `--reg-ap-sn`, `--reg-ap-trib-sn`, `--cativ-sn`,
  `--fator-r`, `--p-cbs-sn`, `--p-ibs-sn`, `--trib-issqn`, `--tp-ret-issqn`,
  `--tp-bm`).

## Pré-condições

Base local `rtc.sqlite` publicada pela task
[`atualizar-base-rtc`](atualizar-base-rtc.md). A simulação apoia a conferência
prévia na conta própria e não substitui a decisão humana do responsável fiscal
nem dispara emissão no Asaas.

Vedada como evidência para decisão fiscal desde 23-11-2026 (decisão 2A do Nobel
sobre a revisão do commit `78cbb36`): a simulação tributou isenção, repôs
alíquota de 2026 em 2027 e perdeu itens. O veto cai só quando a correção recusar
esses casos, a base estiver presa à revisão oficial e a reconferência com os
casos da Receita for registrada e liberada pelo Nobel.

## Execução

Consulte a referência
[Reforma Tributária (RTC)](../../../kb/controladoria/fiscal/references/reforma-tributaria-rtc.md)
e execute o mecanismo:

```sh
python3 scripts/controladoria/rtc.py enquadrar --item-lc116 1.01 --data 2026-12-01
python3 scripts/controladoria/rtc.py enquadrar --item-lc116 1.01 --nbs 115021000 --cclasstrib 000001 --cindop 100301 --data 2026-12-01
python3 scripts/controladoria/rtc.py calcular-nfse --regime regular --valor-servico 10000.00 --iss 200.00 --pis 65.00 --cofins 300.00 --data 2026-12-01
python3 scripts/controladoria/rtc.py calcular-nfse --regime simples --valor-servico 10000.00 --op-simp-nac 3 --reg-ap-sn 1 --reg-ap-trib-sn 1 --cativ-sn 09 --fator-r s --p-cbs-sn 0.90 --p-ibs-sn 0.10 --trib-issqn 1 --tp-ret-issqn 1 --data 2027-01-15
```

Sem base local (`base_rtc_ausente`) ou com esquema antigo
(`base_rtc_requer_reconstrucao`), rode primeiro `atualizar-base-rtc`.

O mecanismo recusa com `FALHOU`, erro tipado, sem valores e saída não zero:
multitem, classe ausente/expirada, CST/vínculo de tributo não vigente ou fora de
`SITR_IND_GIBSCBS`, regra ainda não implementada, regime incoerente e base
inválida. Só calcula CST `000`/`200` com alíquota `Padrão`; não presume
tributação integral para isenção. Sem alíquotas explícitas, exige parâmetros
vigentes na data informada. Não antecipa o Simples a 2027. O regular cobre não
optante (`opSimpNac=1`, sem `regApIBSCBSSN`); o Simples cobre opções 3/4 com
apuração 1/2. Regime misto e parâmetro exclusivo de outro regime recebem recusa.

Entradas decimais têm até 13 dígitos inteiros e 4 casas; redução, redutor e
diferimento ficam entre 0 e 100. Compra pública só cobre União em 2027–2028;
demais entes e períodos recebem recusa. O resultado calculado continua marcado
`uso_fiscal: VEDADO_ATE_LIBERACAO_NOBEL`, com digest e proveniência da base.

## Critérios de aceite

- [ ] A versão da base (`versao_base`) e a data de vigência constam da resposta.
- [ ] O enquadramento explicita CST, `cClassTrib`, `cIndOp`, local de
      incidência, reduções e fundamentação legal vigentes.
- [ ] Recusas não contêm base nem total e o processo sai com código não zero.
- [ ] O cálculo informa `base_rg` e `base_sn`, aplica arredondamento único
      `ROUND_HALF_EVEN` por campo publicado e mantém `vIBS = vIBSUF + vIBSMun`.

## Saída

JSON determinístico com as combinações de enquadramento ou a memória de cálculo
das bases e tributos CBS/IBS da NFS-e.
