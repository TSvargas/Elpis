# Fiscal da Orison

> **Propósito:** Enquadramento tributário (LC 116, NBS 2.0, CST, `cClassTrib` e
> `cIndOp`), base de cálculo unificada e simulação de CBS e IBS da Reforma
> Tributária do Consumo (LC 214/2025, LC 227/2026 e NT 2026.005) na conta
> própria.
>
> **Fonte:** decisão 1A e 1B do Nobel em 23-11-2026 e repositórios oficiais da
> Receita Federal ([regime regular 1.7.2][rtc-rg], [Simples Nacional
> 1.0.2][rtc-sn] e [gerador DANFSE][rtc-danfse]).
>
> **Evidência técnica:** base temporária V0073 da revisão 1.7.2 fixada por
> commit e digest; suíte offline com recusas e vetores oficiais transpostos. Os
> anexos da origem continuam ressalvados. Veto fiscal da decisão 2A mantido;
> liberação depende do Nobel.

## Navegação

- [Referência rápida](quick-reference.md): comandos do mecanismo `rtc.py`,
  enquadramento de serviços de TI (`1.01` a `1.09`) e regras de arredondamento.
- [Reforma Tributária (RTC) — base normativa e cálculo](references/reforma-tributaria-rtc.md):
  esquema SQLite oficial, cruzamento `cTribNac` ↔ `NBS` ↔ `CST` ↔ `cClassTrib` ↔
  `cIndOp`, política numérica `ADR003`, cálculo unificado da NFS-e no Regime
  Regular e no Simples Nacional, regras das NTs 008/009 e correções das issues
  da comunidade e limites da implementação local.

## Fronteira

`controladoria/fiscal` apoia o enquadramento e a conferência prévia de CBS e IBS
antes da emissão ou conciliação de NFS-e em `controladoria/financeiro`
(`asaas-controladoria`). O mecanismo `scripts/controladoria/rtc.py` é local e
determinístico: não emite documento fiscal externo nem substitui a escrituração
contábil ou a decisão humana do responsável fiscal sobre o regime da conta
própria.

[rtc-rg]: https://github.com/ReceitaFederal/calculadora-rtc-regime-regular
[rtc-sn]: https://github.com/ReceitaFederal/calculadora-rtc-simples-nacional
[rtc-danfse]: https://github.com/ReceitaFederal/calculadora-rtc-gerador-danfse
