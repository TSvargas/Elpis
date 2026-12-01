# Referência rápida fiscal (RTC)

**Fonte**: decisão 1A e 1B do Nobel em 23-11-2026, LC 214/2025, LC 227/2026, NT
2026.005 v1.00 e repositórios oficiais da Receita Federal (`calculadora-rtc`
regime regular 1.7.2 e Simples Nacional 1.0.2, `ADR003`).

Conta própria da Orison. Use `scripts/controladoria/rtc.py` pelo binding público
`receita-rtc-publico` para atualizar a base normativa SQLite, validar o
enquadramento de serviços de TI e simular a Base de Cálculo Unificada, a CBS e o
IBS na NFS-e antes de agendar ou conciliar notas no Asaas.

**Vedado como evidência fiscal** desde 23-11-2026 (decisão 2A do Nobel): a
revisão do commit `78cbb36` achou isenção tributada, alíquota de 2026 reposta em
2027 e itens perdidos. Vale até a correção e a reconferência com os casos
oficiais, liberadas pelo Nobel.

## Comandos

```sh
python3 scripts/controladoria/rtc.py atualizar
python3 scripts/controladoria/rtc.py enquadrar --item-lc116 1.01 --data 2026-12-01
python3 scripts/controladoria/rtc.py enquadrar --item-lc116 1.03 --nbs 115022000 --cclasstrib 000001 --cindop 100301 --data 2026-12-01
python3 scripts/controladoria/rtc.py calcular-nfse --regime regular --valor-servico 10000.00 --iss 200.00 --pis 65.00 --cofins 300.00 --data 2026-12-01
python3 scripts/controladoria/rtc.py calcular-nfse --regime simples --valor-servico 10000.00 --op-simp-nac 3 --reg-ap-sn 1 --reg-ap-trib-sn 1 --cativ-sn 09 --fator-r s --p-cbs-sn 0.90 --p-ibs-sn 0.10 --trib-issqn 1 --tp-ret-issqn 1 --data 2027-01-15
```

O banco padrão fica em `$XDG_DATA_HOME/orison/controladoria/rtc.sqlite` ou
`~/.local/share/orison/controladoria/rtc.sqlite` (fora da filebase). Use
`--diretorio` antes do subcomando para apontar outro armazenamento e `--sql-dir`
em `atualizar`, com `--proveniencia "ORIGEM REVISAO"`, para entrada local
autorizada. Origem remota: 1.7.2, commit
`39363aa84103c6d58f7e8e76acb2f592691ec382`; digests na referência completa. Base
antiga exige reconstrução; o operador decide quando substituir a sua base.

## Enquadramento B2B de TI e IA (LC 116 `1.01` a `1.09`)

| Subitem LC 116 | Descrição resumida                         | NBS 2.0 típicos (9 dígitos)           | `cIndOp` padrão   | `cClassTrib` padrão  |
| -------------- | ------------------------------------------ | ------------------------------------- | ----------------- | -------------------- |
| `1.01`         | Análise e desenvolvimento de sistemas      | `115021000`, `115022000`, `115029000` | `100301`          | `000001` (CST `000`) |
| `1.02`         | Programação                                | `115021000`, `115022000`, `115024000` | `100301`          | `000001` (CST `000`) |
| `1.03`         | Processamento, armazenamento ou hospedagem | `115030000`, `115061000`, `115069000` | `100301`          | `000001` (CST `000`) |
| `1.05`         | Licenciamento ou cessão de direito de uso  | `115011000`, `111032100`, `111032900` | `050101`/`050102` | `000001` (CST `000`) |
| `1.06`         | Assessoria e consultoria em informática    | `115040000`, `115050000`              | `100301`          | `000001` (CST `000`) |
| `1.07`         | Suporte técnico em informática             | `115071000`, `115072000`, `115079000` | `100301`          | `000001` (CST `000`) |

- `cIndOp 100301`: serviço prestado de forma remota ou não presencial; local de
  incidência = domicílio principal do destinatário/adquirente (Art. 11 da LC
  214/2025).
- Redução de 60% em cibersegurança e soberania (Anexo XI da LC 214/2025): CST
  `200`, `cClassTrib 200043` (administração pública) ou `200044` (segurança da
  informação e cibernética desenvolvida por sociedade com sócio brasileiro, NBS
  `115029000`).

## Regras de cálculo e arredondamento (`ADR003`)

- **Base Unificada NFS-e (`base_rg` e `base_sn`):**
  - `base_rg = vServ - vDescIncond - vCalcAjusteBCIBSCBS - vISSQN [se ano < 2033] - vPIS [se ano < 2027] - vCOFINS [se ano < 2027]`.
  - `base_sn = vServ - vDescIncond - vCalcAjusteBCIBSCBS` (para optante ME/EPP
    `opSimpNac 3` ou pendente `4`; nula para não optante `1` e MEI `2`).
- **Arredondamento único (`ROUND_HALF_EVEN`):** conta interna exata em
  `Decimal`; cada número publicado é arredondado uma vez (`vBC` e tributos a 2
  casas; alíquotas do regime regular a 4 casas e da NFS-e Simples Nacional a 2
  casas).
- **Invariante de soma:** `vIBS = vIBSUF + vIBSMun` (soma das parcelas já
  arredondadas) e o total da nota é a soma exata dos valores publicados nos
  itens.

## Recusas obrigatórias

`--data` é obrigatório. Não há alíquota de reposição nem antecipação do Simples
para 2027. Recusa retorna `FALHOU`, erro tipado, sem base/total e código não
zero. Multitem, regime incoerente, classe sem vigência simultânea de CST e
vínculos, fora de `SITR_IND_GIBSCBS` ou sem pipeline implementado são recusados.
Cálculo regular cobre CST `000`/`200`, alíquota `Padrão`. Anexos são dados de
origem, com ressalva da Issue #19; não são correções validadas.

Compra pública: apenas União em 2027–2028. Entradas: até 13 dígitos inteiros e 4
casas decimais; redução, redutor e diferimento entre 0 e 100. Mesmo calculado, o
JSON conserva `uso_fiscal: VEDADO_ATE_LIBERACAO_NOBEL`.
