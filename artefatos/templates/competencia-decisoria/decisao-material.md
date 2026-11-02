# Decisão material · {decisão} · {DD-MM-AAAA}

Cartão da DR-10 (MAP-GC-10-A, DC-GC-10-001, PG-GC-10-01). Um por decisão
material. A `tasks/conselho/competencia-decisoria/testar-decisao-material.md`
devolve o conteúdo proposto; quem conduz grava. Desenho analítico: não nomeia
owner, não concede direito e não aprova a decisão (DC-GC-10-020).

Linguagem: outcome, adoption e Audit são CANDIDATO no Léxico.

Cada fundamento leva a natureza: **VIGENTE** (regra herdada, por exemplo a
DC-GA-056 ou um contrato assinado), **CANDIDATO** (critério da DR-10 que espera
a DR-13 e o Gate B, como a herança de tier ou o `unavailability_mode`) ou
**PENDÊNCIA** (o que depende de DR futura ou de quem tem a competência).

## 1. Qual decisão

| Campo            | Valor                                                                                   |
| ---------------- | --------------------------------------------------------------------------------------- |
| Decisão          | {o que se decide, em uma frase}                                                         |
| Problema         | {por que a decisão existe}                                                              |
| Objeto           | {Action · release · conta · contrato · outro}                                           |
| Risco da decisão | {consequência e reversibilidade} · natureza                                             |
| Tier da Action   | {LOW · MEDIUM · HIGH · NÃO DEFINIDO · NÃO SE APLICA} · fonte: Action Contract (VIGENTE) |
| Tier herdado     | {maior tier das Actions afetadas · NÃO SE APLICA} · CANDIDATO (DC-GC-10-005)            |
| Consequência     | {o que muda se decidir errado}                                                          |

## 2. De quem é a competência

| Campo         | Valor                                                 |
| ------------- | ----------------------------------------------------- |
| Domínio       | {Orison · cliente · terceiro qualificado}             |
| Quem a exerce | {pessoa e função} · SEM EVIDÊNCIA                     |
| Fundamento    | {contrato · Authority Contract · lei · DR} · natureza |

Orison: Founder ou delegado legítimo (produto, caixa, técnica). Cliente:
semântica, acesso, operação, aprovação, adoção e outcome. Terceiro: quando lei,
contrato ou risco exigir.

## 3. Execução, verificação e registro

| Campo         | Valor                                                       |
| ------------- | ----------------------------------------------------------- |
| Executor      | {Founder · Elpis · colaborador ou externo sob escopo}       |
| Verificador   | {pessoa e função} · NÃO EXIGIDO (por quê)                   |
| Independente? | {sim · não} · exigido por {risco · Authority Contract}      |
| Registro      | {proposta · evidência · decisão · rationale · data · owner} |
| Onde fica     | {path}                                                      |

## 4. Ausência, falha e sustentação

| Campo              | Valor                                                                           |
| ------------------ | ------------------------------------------------------------------------------- |
| Owner indisponível | {pause · continue · escalate} · para quem                                       |
| Natureza do modo   | {VIGENTE: delegação ou compromisso existente · CANDIDATO: modo proposto, DR-13} |
| Fallback           | {o que acontece} · VIGENTE · PROPOSTO · SEM EVIDÊNCIA                           |
| Quem sustenta      | {lifecycle técnico e econômico}                                                 |
| Custo ao Founder   | {horas estimadas} · provisório até a DR-12                                      |

## 5. Revisões

| Data         | Veredito da `testar-decisao-material` | O que mudou              |
| ------------ | ------------------------------------- | ------------------------ |
| {DD-MM-AAAA} | {PRONTA · AJUSTAR · NÃO PRESUMIR}     | {competência · executor} |
