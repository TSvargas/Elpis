# Indisponibilidade do Founder

> **Propósito**: o que acontece com cada Action e cada loop quando o Founder não
> responde: pausar, continuar dentro de delegação anterior ou escalar, definido
> antes do go-live; por que não existe pausa universal; e quem sustenta o loop.
>
> **Confiança**: 0.75
>
> **Fonte**: `~/Palantir/conversao/dr-10.md`, MAP-GC-10-C, F-GC-10-09,
> DC-GC-10-009, DC-GC-10-010, DC-GC-10-012, DC-GC-10-016 e PG-GC-10-03 (Bloco
> II, FECHADA em 29-10-2026 por aprovação Founder com adversarial Opus
> incorporado; captura de 29-10-2026)
>
> **Validado em**: 02-11-2026

---

## Visão geral

Numa empresa de uma pessoa, a ausência do Founder é risco operacional, não
exceção. A DR-10 pede política ex ante por Action: o que pode esperar, o que
continua sob delegação já válida e o que exige uma pessoa autorizada. Pausar uma
automação própria pode ser seguro; pausar uma Action crítica do cliente pode
destruir SUSTAIN. Nada disso implica automação existente nem cobertura 24/7.

Linguagem: outcome é CANDIDATO no Léxico.

---

## O conceito

### MAP-GC-10-C · Unavailability Contract

```txt
DEFINIR POR ACTION / LOOP ANTES DO GO-LIVE
   PAUSAR      efeito pode aguardar sem violar SUSTAIN
   CONTINUAR   delegação anterior válida, limite/observabilidade claros
   ESCALAR     exige pessoa autorizada, urgência ou risco
          ↓
FOUNDER AUSENTE
   nenhuma nova autorização presumida
   execução existente só conforme compromisso e delegação
   incident / mismatch → registro, contenção e fallback autorizado
```

A opção `unavailability_mode` é **campo candidato do Action Contract**, a
especificar na DR-13 e validar no Gate B; não implica automação já existente
nem cobertura 24/7.

### O finding

- **F-GC-10-09:** Founder ausente pede política ex ante por Action; pause nem
  sempre preserva serviço.

### As decisões

- **DC-GC-10-009 · Unavailability Mode by Action** (ADAPTAR · ADICIONAR,
  candidato): `pause | continue_within_delegation | escalate` definido ex
  ante; alta criticidade exige owner e fallback, sem autorizações implícitas.
- **DC-GC-10-010 · No Universal Pause** (DESCARTAR · N/A): parar todos os
  loops do cliente na ausência do Founder pode violar SUSTAIN; testar cenário e
  escopo. Reabre só para automações que podem esperar.
- **DC-GC-10-012 · SUSTAIN Requires Owner and Capacity** (CONVERTER · REFINAR):
  nomear quem responde por incidente, manutenção, compatibilidade, semântica e
  SLA; horas Founder na DR-12.
- **DC-GC-10-016 · Escalation / Founder Fallback** (ADAPTAR · ADICIONAR,
  candidato): ausência e incidentes exigem modo declarado e pessoa ou processo
  de contingência; não prometer equipe nem IRT inexistente.

### PG-GC-10-03 · Founder Unavailability Gate

Seis perguntas, resumidas: quais loops de SUSTAIN exigem continuidade e quais
podem esperar; o modo `pause | continue_within_delegation | escalate` está
definido por Action no contrato; o modo de continuação é autorizado e protegido
por credencial com scope adequado; quem recebe o incident e faz a triagem se o
Founder não responde; qual o custo, o limite e o tempo do fallback e o que
ocorre nas exceções; houve tabletop antes do go-live, sem afirmar resiliência
sem teste. Falha: não prometer SUSTAIN ou 24x7 que a Orison não consiga
sustentar. Execução em
`tasks/conselho/competencia-decisoria/testar-indisponibilidade.md`.

---

## Na Elpis

Leitura da conversão, não da fonte:

- O Action Contract do Template v0 não ganha `unavailability_mode`: a task
  pergunta pelo modo como desenho e marca a falta como pendência da DR-13, não
  como reprovação do contrato atual (DC-GC-10-020).
- O momento é antes do go-live, junto do `testar-prontidao-live`; os dois
  gates entregam resultados separados.
- A credencial com scope adequado (pergunta 3) é o credential ceiling da
  DC-GA-098, já exigido nas integrações (`INTEGRATION_CONTRACTS.yaml`).

---

## Referência rápida

| Pergunta                                      | Resposta                     |
| --------------------------------------------- | ---------------------------- |
| Founder ausente: pausar tudo?                 | Não (DC-GC-10-010)           |
| Ausência autoriza decisão nova pela Elpis?    | Não; nenhuma autorização     |
|                                               | presumida                    |
| Quando se define o modo?                      | Por Action, antes do go-live |
| A Orison promete 24x7?                        | Não, sem capacidade e teste  |
| Campo obrigatório no Action Contract agora?   | Não; candidato da DR-13      |

---

## Relacionados

- [Competência, execução e verificação](competencia-e-execucao.md) — a
  pergunta 6 da MAP-A
- `kb/campo/implantacao/concepts/production.md` — prontidão e go-live
- `kb/comercial/venda/concepts/sustain-deepen-learn.md` — SUSTAIN na conta
