# Reforma Tributária do Consumo (RTC) — base normativa, cálculo e correções

> **Fonte**: decisão 1A e 1B do Nobel em 23-11-2026; repositórios oficiais da
> Receita Federal em `https://github.com/ReceitaFederal`:
> `calculadora-rtc-regime-regular` v1.7.2 (`V0073`, 09-11-2026, `ADR003`),
> `calculadora-rtc-simples-nacional` v1.0.2 (`ADR001`, `ADR002`, NT 2026.005
> v1.00) e `calculadora-rtc-gerador-danfse` (NTs 008 e 009); LC 214/2025 e LC
> 227/2026.

## 1. Arquitetura local na Elpis

As calculadoras oficiais da Receita Federal são distribuídas em Java 25 (Spring
Boot 4 + Flyway) e Go, mas toda a parametrização normativa vive em scripts SQL
de criação e manutenção (`flyway/sql/criacao/B0001__*.sql`,
`flyway/sql/manutencao/V0002__*.sql` a `V0073__*.sql` e
`flyway/sql/criacao/afterMigrate.sql`) que constroem um banco SQLite autocontido
(`rtc.sqlite`, 55 tabelas).

O mecanismo `scripts/controladoria/rtc.py` compila e atualiza esse banco usando
apenas `python3` e `sqlite3` da biblioteca padrão:

1. Verifica commit, SHA-256 do tarball e manifesto dos 75 arquivos antes de
   executar SQL. Ordena numericamente as migrações `V*.sql` pela versão
   (`int(Vxxxx)`), mantendo `PRAGMA foreign_keys = OFF` durante a aplicação
   porque a migração intermediária `V0011` recria `CLASSIFICACAO_TRIBUTARIA`
   antes das migrações seguintes restaurarem os vínculos.
2. Executa `beforeMigrate.sql`, baseline, sequência contínua e
   `afterMigrate.sql`; preserva os dados de origem e registra o metadado local
   `ELPIS_METADADOS` (esquema 2), digest SQL e proveniência. Não aplica o
   remendo de anexos da Issue #19.
3. Executa `PRAGMA foreign_keys = ON`, `PRAGMA foreign_key_check` e
   `PRAGMA quick_check` antes de substituir `rtc.sqlite` de forma atômica.

Revisão remota fixa: tag 1.7.2, commit
`39363aa84103c6d58f7e8e76acb2f592691ec382`. SHA-256 do tarball:
`4d7cc4c5c81c747adefd35d13f2c158f629ec757030da84f6e2870938c9f6954`. Manifesto
SQL SHA-256: `01a71e8c95d4ab4e9f41603d61e3fa48c9bdfe2025c2240d6e4d735c6b4e13e9`.
O manifesto concatena, em ordem de path relativo, `path`, NUL, SHA-256 do
arquivo e LF; aplica SHA-256 ao conjunto UTF-8. O download só aceita a URL
`https://codeload.github.com/ReceitaFederal/calculadora-rtc-regime-regular/tar.gz/39363aa84103c6d58f7e8e76acb2f592691ec382`.
Limites: 8 MiB comprimidos, 4 MiB por SQL e 8 MiB SQL expandidos. `--url` foi
retirado. `--sql-dir` exige proveniência declarada, callbacks e sequência; é
entrada executável local autorizada, sem atestado automático de origem. Mudança
no digest recompila mesmo com a mesma versão. Esquema 1 é recusado.

## 2. Tabelas normativas e enquadramento (`enquadrar`)

Para emissão e conferência de NFS-e de tecnologia e infraestrutura de IA, o
subcomando `enquadrar` cruza seis estruturas do banco:

- `LISTA_SERVICOS_LC_116` (`LSLC_CD`, `LSLC_DESCRICAO`, vigência): subitens da
  LC 116/2003 (ex.: `1.01` a `1.09`). Aceita código com ponto (`1.01`) ou
  `cTribNac` de 4 ou 6 dígitos (`0101`, `010101`).
- `NBS` (`NBS_CD` de 9 dígitos, `NBS_DESCRICAO`, vigência): Nomenclatura
  Brasileira de Serviços 2.0 (MDIC, atualizada na `V0072`).
- `CLASSIF_NBS_INDOP_LC` (`CNIL_LSLC_CD`, `CNIL_NBS_CD`, `CNIL_IOIC_ID`,
  `CNIL_CLTR_ID`, `CNIL_IN_PS_ONEROSA`, `CNIL_IN_ADQ_EXTERIOR`, vigência):
  tabela associativa oficial da NFS-e Nacional que amarra subitem da LC 116,
  código NBS de 9 dígitos, indicador de operação (`cIndOp`) e classificação
  tributária (`cClassTrib`). Possui duas faixas de vigência na base `V0073`:
  `2026-01-01` a `2026-11-30` e `2026-12-01` em diante.
- `INDICADOR_OPERACAO_IBS_CBS` (`IOIC_CD`, `IOIC_TIPO_OPERACAO`,
  `IOIC_LOCAL_INCIDENCIA`, `IOIC_CD_LOCAL_INCIDENCIA`,
  `IOIC_CD_LOCAL_FORNECIMENTO_DFE`, vigência): define o local da operação e da
  incidência do IBS/CBS conforme o Art. 11 da LC 214/2025. Para serviços de TI
  remotos (`1.01`–`1.04`, `1.06`–`1.09`), `cIndOp = 100301` fixa a incidência no
  domicílio principal do destinatário; para licenciamento/cessão de software
  (`1.05`), `cIndOp = 050101` (oneroso) ou `050102` (não oneroso).
- `CLASSIFICACAO_TRIBUTARIA` (`CLTR_CD`, `CLTR_DESCRICAO`, `CLTR_SITR_ID`,
  `CLTR_TIPO_ALIQUOTA`, `CLTR_TPRBSN`, `CLTR_MEMORIA_CALCULO`, vigência) +
  `SITUACAO_TRIBUTARIA` (`SITR_CD`, `SITR_DESCRICAO`, `SITR_IND_GIBSCBS`,
  `SITR_IND_GRED`, `SITR_IND_GDIF`, vigência) + `TRIBUTO_SITUACAO_TRIBUTARIA`
  (`TRST_TBTO_ID IN (2, 3, 4)` para CBS e IBS) + `PERCENTUAL_REDUCAO`
  (`PERE_TBTO_ID`, `PERE_VALOR`) + `FUNDAMENTACAO_LEGAL`.
- `NBS_APLICAVEL` (`NBSA_NBS_CD`, `NBSA_CLTR_ID`, `NBSA_ANXO_ID`) +
  `EXCECAO_NBS_APLICAVEL` + `ANEXO`: restringe quais códigos NBS podem usar
  classificações de regimes diferenciados ou anexos (ex.: Anexo XI para
  segurança da informação `200043` e `200044`).

## 3. Política numérica (`ADR003`) e cálculo do Regime Regular

A partir da versão 1.7.2 (`ADR003`), o cálculo do Regime Regular segue quatro
regras determinísticas implementadas em `rtc.py calcular-nfse`:

1. **Aritmética interna exata (`Decimal`) e arredondamento único
   (`ROUND_HALF_EVEN`):** entradas têm até 13 dígitos inteiros e 4 casas
   decimais; o contexto do cálculo usa 128 dígitos. Escala maior é recusada.
   Cada campo que vai ao documento fiscal é arredondado uma única vez na casa do
   leiaute e passa a ser o operando da etapa seguinte.
2. **Base de Cálculo Unificada da NFS-e (`base_rg` e `base_sn`):**
   - `base_rg = round2(vServ - vDescIncond - vCalcAjusteBCIBSCBS - deduzISSQN - deduzPIS - deduzCOFINS)`,
     onde `deduzISSQN` vale até 2032 (`ano < 2033`) e `deduzPIS`/`deduzCOFINS`
     valem em 2026 (`ano < 2027`).
   - Em locação de imóveis (`situacao = locacao9903`), aplica-se a fração
     `pCopropriedade / 100` sobre `vTotOper`, `vDescIncondTot` e
     `somaAjustesLocImoveis`, sem dedução de ISSQN; locação é vedada a optante
     do Simples Nacional (`EXXX-LOC-SN`).
   - A CLI recusa MEI e regime incoerente. Se ajustes de IBS/CBS igualarem ou
     superarem `vServ` (`E1534`), a base exata for negativa (`BASE-NEGATIVA`) ou
     houver erro de leiaute, retorna falha tipada sem base nem tributo. O
     processo termina com código não zero.
3. **Alíquotas e reduções:**
   - Em 2026 (`ALIQUOTA_REFERENCIA`), as alíquotas de referência são `0.90%`
     para CBS (`TBTO_ID = 2`), `0.10%` para IBS Estadual (`TBTO_ID = 3`) e
     `0.00%` para IBS Municipal (`TBTO_ID = 4`).
   - Não há reposição: ausência ou ambiguidade de parâmetro vigente é recusa,
     salvo alíquotas nominais explicitamente fornecidas. Data é obrigatória.
     Redução e diferimento têm teto de 100, inclusive os valores da base.
   - A alíquota nominal publicada (`pCBS`, `pIBSUF`, `pIBSMun`) é arredondada a
     4 casas decimais.
   - Havendo redução (`PERCENTUAL_REDUCAO`, ex.: `60.00%`) ou redutor de compra
     governamental (`pRedutor`), a alíquota efetiva publicada é
     `pAliqEfet = round4(pAliq * (1 - pRedAliq/100) * (1 - pRedutor/100))`.
   - Só se cobre compra governamental da União em 2027–2028; os demais entes e
     períodos são recusados nos dois regimes. Para `tpEnteGov = 1`, o grupo
     principal zera as alíquotas efetivas do IBS e soma as alíquotas de IBS à
     CBS, enquanto o grupo `gTribCompraGov` preserva as alíquotas e valores
     originais por ente.
4. **Valores de tributo, diferimento e totais:**
   - `vTribCalc = round2(vBC * pAliqEfet / 100)`.
   - Com diferimento (`pDif`),
     `vDif = round2(vBC * pAliqEfet / 100 * pDif / 100)` (sobre o produto exato
     antes de arredondar `vTribCalc`) e
     `vTribDevido = max(0, vTribCalc - vDif)`.
   - `vIBS = vIBSUF + vIBSMun` (soma das duas parcelas já arredondadas a 2
     casas; nunca `round2(vBC * (pIBSUF + pIBSMun))`).
   - A regra oficial soma valores publicados por item. A CLI local recusa
     múltiplos itens até existir cálculo individual das bases e deduções.

O cálculo só aceita classe única vigente, `SITR_IND_GIBSCBS = 1`, CST e os três
vínculos CBS/IBS simultaneamente vigentes, CST `000` ou `200` e alíquota
`Padrão`. Outras classes recebem recusa, inclusive isenção sem grupo IBS/CBS; a
ausência de classe nunca vira redução zero e tributação integral.

## 4. Cálculo do Simples Nacional na NFS-e (NT 2026.005 e `V0071`)

Para documentos do Simples Nacional (vigência a partir de `2027-01-01`), o
cálculo usa a data pedida, sem antecipá-la a 2027. O modelo oficial tem os três
eixos de `SimplesNacionalCalculoService` e `EscolhaParAliquotasService`:

1. **Enquadramento do regime (`ENQUADRAMENTO_REGIME_SIMPLES_NACIONAL`):**
   - No vocabulário `NFSE` (`tpDoc = 10`), combinam-se `opSimpNac` (`3` =
     ME/EPP, `4` = opção pendente) e `regApIBSCBSSN` (`1` = IBS e CBS pelo
     Simples, `2` = excesso de sublimite / só CBS pelo Simples, `3` = regime
     regular):
     - `(3, 1) -> SN_PLENO` (`gera_ibs = 1`, destino `DEVIDO`);
     - `(3, 2) -> SN_SUBLIMITE` (`gera_ibs = 0`, destino `DEVIDO`);
     - `(3, 3)` ou `(4, 3) -> SOMENTE_RECEITA` (`calcula_tributos = 0`, item
       `NAO_CALCULADO`, reporta apenas `vRBSNitem` e `tpRBSN`);
     - `(4, 1) -> PENDENTE` (`gera_ibs = 1`, destino `PENDENTE_SUSPENSO`);
     - `(4, 2) -> PENDENTE_SUBLIMITE` (`gera_ibs = 0`, destino
       `PENDENTE_SUSPENSO`).
   - `opSimpNac` `1` (não optante) ou `2` (MEI) estão fora do escopo
     (`VSN-019`).
2. **Catálogo de atividades (`ATIVIDADE_SIMPLES_NACIONAL`), Fator R e escolha do
   par de alíquotas (`SITUACAO_ISS_PAR_ALIQUOTA_SIMPLES_NACIONAL`):**
   - Atividades `07`, `09`, `10`, `12`, `13` e `14` são admissíveis na NFS-e e
     têm `ATSN_IN_ISS_NO_SIMPLES = 1` (`12` e `13` admitem benefício municipal
     `tpBM`). A atividade `09` é sujeita ao Fator R: usa Anexo `III` quando
     `fatorR = true` e Anexo `V` quando `fatorR = false`.
   - Nos Anexos `III`, `IV` e `V`, escolhe-se o par `SEM_REDISTRIBUICAO` do ISS
     quando o ISS não integra a apuração do Simples naquela operação: excesso de
     sublimite (`CRT = 2` ou `regApIBSCBSSN = 2`), `regApTribSN` `2` ou `3`
     (`ISS_FORA_DO_SIMPLES`), atividade sem ISS no Simples
     (`ATIVIDADE_SEM_ISS`), `tribISSQN` `2`, `3` ou `4` (`ISS_NAO_INCIDE`),
     isenção municipal `tpBM = 1` (`ISENCAO_MUNICIPAL`, apenas atividades `12` e
     `13`) ou retenção de ISS `tpRetISSQN` `2` ou `3` com `tribISSQN = 1`
     (`ISS_RETIDO`). Nos demais casos, aplica-se a regra `PADRAO`
     (`COM_REDISTRIBUICAO`).
3. **Transformação de compra governamental e arredondamento de 2 casas da
   NFS-e:**
   - Para `tpEnteGov = 1` (União): `pCBS' = pCBS + pIBS` e `pIBS' = 0`.
   - Na origem, para `tpEnteGov` em `{2, 3, 4}` (Estados, DF, Municípios): usa o
     fator `f` de `TRANSICAO_ALIQUOTA_COMPRA_GOV_SIMPLES_NACIONAL` (`0.0` em
     2027–2028, `0.1` em 2029, ..., `1.0` a partir de 2033):
     `pIBS' = pIBS + f * pCBS` e `pCBS' = (1 - f) * pCBS`.
   - Na NFS-e (`TDCS_CASAS_ALIQUOTA_CALCULO = 2`), as alíquotas `pIBSSN` e
     `pCBSSN` são arredondadas a **2 casas decimais** (`ROUND_HALF_EVEN`)
     _depois_ da transformação de compra governamental, e o tributo incide sobre
     a alíquota de 2 casas (`round2(vRBSNitem * fatorReceita * pAliq2 / 100)`).

## 5. Issues da comunidade e tratamento local

| Repositório / Issue                            | Defeito na origem                                                                                                                                                                                                                                                                                                                                             | Tratamento em `scripts/controladoria/rtc.py`                                                                                                                                                                                                                  |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `regime-regular #3` e `#10`                    | Divergência de R$ 0,01 entre `vIBS` e `vIBSUF + vIBSMun` (ex.: base `11752.50` com `14.7%` + `3.0%` dava `2080.19` em vez de `1727.62 + 352.58 = 2080.20`) e entre a soma dos itens (`2315.79` + `690.52` a `0.9%` CBS = `20.84 + 6.21 = 27.05`) e o total calculado sobre a base somada (`27.06`).                                                           | Corrigido na origem em v1.7.2 (`ADR003`) e conferido localmente por vetores offline. A CLI recusa os vetores multitem; não atesta equivalência da totalização multitem.                                                                                       |
| `regime-regular #7`                            | `NbsAplicavelRepository` faz `JOIN NBS nbs ON nbs.NBS_CD = n.NBSA_NBS_CD AND LENGTH(nbs.NBS_CD) = 9`, mas `NBSA_NBS_CD` guarda prefixos de 5 ou 6 dígitos (ex.: `'122011'`, `'12203'`), omitindo todas as NBS de 9 dígitos filhas.                                                                                                                            | `rtc.py enquadrar` usa casamento por prefixo (`substr(nbs.NBS_CD, 1, length(n.NBSA_NBS_CD)) = n.NBSA_NBS_CD`) e respeita `EXCECAO_NBS_APLICAVEL`.                                                                                                             |
| `regime-regular #11` e `#12`                   | Consultas de dados abertos de `CLASSIFICACAO_TRIBUTARIA` e `SITUACAO_TRIBUTARIA` não filtravam vigência na própria tabela ou colidiam com códigos do Imposto Seletivo (`TBTO_ID = 1`).                                                                                                                                                                        | `rtc.py enquadrar` exige vigência simultânea em `SITUACAO_TRIBUTARIA`, `TRIBUTO_SITUACAO_TRIBUTARIA` (`TBTO_ID IN (2, 3, 4)`) e `CLASSIFICACAO_TRIBUTARIA`.                                                                                                   |
| `regime-regular #19`                           | A comunidade relata vínculos indevidos de `NBS_APLICAVEL` com `ANEXO`; o incremento genérico de IDs não reconcilia a tabela, inclusive 94/95.                                                                                                                                                                                                                 | Dados oficiais preservados com ressalva `anexos_oficiais_nao_reconciliados_issue_19`. Remendo `+1` retirado; nenhuma contagem de correções é atestada. Conferir mapeamento individual contra norma ou migração oficial antes de usá-lo como evidência fiscal. |
| `regime-regular #20`                           | `afterMigrate.sql` só roda como callback do Flyway; quem executa apenas `B0001` + `V*.sql` fica sem índices nem `ANALYZE`.                                                                                                                                                                                                                                    | `rtc.py atualizar` executa `afterMigrate.sql` ao final das migrações.                                                                                                                                                                                         |
| `gerador-danfse #3`, `#4`, `#5`, `#14` e `#15` | No gerador Go de DANFSE (NTs 008/009): `Totais.VCBS` usava `gIBSCBS.gCBS` em vez de `totCIBS.gCBS` (`#4`), `formatPercent` exibia `0,00%` quando a alíquota era vazia (`#5`), retenções federais omitiam IRRF/CP/CSLL (`#15`), `parse Centavos` sofria erro IEEE-754 (`float64 * 100`) e o QR Code/chave de acesso exigia layout de 50 dígitos (`#3`, `#14`). | Documentado para auditoria de PDFs de terceiros; o binário Go permanece fora da Elpis (decisão 1A) e todo cálculo monetário na Elpis usa `Decimal`.                                                                                                           |

## 6. Reconferência offline e veto fiscal

Em 01-12-2026, a suíte `rtc-teste.py` conferiu vetores da revisão fixada: `T1`,
`T2`, `T4`, `T5` e `RG12_base_unificada_nfse`. Valores de CBS/IBS, alíquota
efetiva e base de locação coincidiram nas asserções transpostas dos testes Java.
`T3` e `issue_total_cbs` receberam a recusa multitem exigida; não foram cálculos
fiscais aprovados. T2/T4/T5 trazem alíquotas nominais explícitas; a base V0073
não fornece referências de 2027.

A suíte permite
`python3 scripts/controladoria/testes/rtc-teste.py --tarball-oficial CAMINHO`:
verifica o tarball, confere os sete JSON de origem, compila a base integral em
temporário e roda o mesmo recorte offline. Sem a opção, usa vetores transpostos
e SQL sintético. Não executa o motor Java, endpoints, todos os cenários de
documentos fiscais nem prova equivalência integral do Simples. T6 (pedágio),
T10/N1 (bens) e o restante da suíte oficial ficam fora deste recorte NFS-e.

O veto da decisão 2A de 23-11-2026 permanece: nenhum resultado é evidência para
decisão fiscal até revisão e liberação pelo Nobel. Os gates técnicos e esta
reconferência parcial não concedem esse aceite.
