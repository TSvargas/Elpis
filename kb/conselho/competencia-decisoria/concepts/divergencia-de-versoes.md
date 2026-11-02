# Divergência de versões

> **Propósito**: por que um cliente que congela a versão cria passivo de
> SUSTAIN, por que a Orison não suspende suporte por decisão unilateral e o que
> o contrato futuro precisa definir sobre versões, janelas e custo.
>
> **Confiança**: 0.7
>
> **Fonte**: `~/Palantir/conversao/dr-10.md`, MAP-GC-10-D, F-GC-10-10,
> DC-GC-10-011, DC-GC-10-012 e PG-GC-10-05 (Bloco II, FECHADA em 29-10-2026 por
> aprovação Founder com adversarial Opus incorporado; captura de 29-10-2026)
>
> **Validado em**: 02-11-2026

---

## Visão geral

A Orison lança versão suportada; o cliente decide a janela de implantação. Se
atualiza, converge; se congela, a Orison passa a carregar N versões, backports,
patching, incompatibilidade e custos futuros. Política de versões é custo e
contrato, não estética de release.

---

## O conceito

### MAP-GC-10-D · Version Divergence Economics

```txt
ORISON lança versão suportada → cliente decide janela de implantação
                           ├─ atualiza → convergência / suporte contratado
                           └─ congela → N versões, backports, patching,
                                       incompatibilidade e custos futuros
```

A Palantir documenta certas versões que passam a "unsupported". **Não copiar
como direito unilateral de suspender obrigações.** Exigir negociação de
suporte, versões elegíveis, preço da divergência, prazo e segurança, com
portabilidade e exit legítimos. Referências Orison que a fonte encontrou:
DC-GA-119 (stewardship técnico da representação customer-specific) e
F-GA-06-28 (custo de manter N cópias).

### O finding

- **F-GC-10-10:** versões congeladas criam passivo de SUSTAIN; política de
  versões é custo e contrato, não estética de release.

### As decisões

- **DC-GC-10-011 · Release Divergence Liability** (ADAPTAR · REFINAR): definir
  no contrato futuro versões suportadas, janela, custo adicional e
  reconciliação; decisões unilaterais de "unsupported" não são permitidas por
  analogia.
- **DC-GC-10-012 · SUSTAIN Requires Owner and Capacity** (CONVERTER ·
  REFINAR): nomear quem responde por incidente, manutenção, compatibilidade,
  semântica e SLA; horas Founder na DR-12. Não se reduz a versões: incidentes e
  continuidade estão em `indisponibilidade.md`.

### PG-GC-10-05 · Version and Stewardship Economics Gate

Cinco perguntas, resumidas: versões suportadas e janelas estão definidas por
contrato; o cliente pode bloquear update, por quanto tempo e em que condições;
quanto custa carregar N variantes divergentes (DR-12); suporte, patching e exit
têm owner, fonte de pagamento e handoff; segurança ou risco impõem limite, e
como se renegocia ou encerra legitimamente. Falha: não aceitar obrigação
ilimitada de manter forks sem remuneração e sem direitos definidos. Execução em
`tasks/conselho/competencia-decisoria/testar-divergencia-versoes.md`.

---

## Na Elpis

Leitura da conversão, não da fonte:

- Custo e preço da divergência dependem da DR-12; até lá, a task registra as
  horas estimadas com a tarifa interna provisória da DR-07
  (`kb/comercial/venda/concepts/economia-da-conta.md`) e marca o número como
  provisório.
- A comparação com as N obrigações paralelas é a mesma lógica do gate final de
  promoção (`testar-promocao`, PG-GA-06-06); esta task olha a obrigação de uma
  conta, não a decisão de consolidar.
- Observação sobre a origem: a fonte diz que a DC-GA-142 citada no parecer
  adversarial "não aparece na DR-06 consultada" e manda não tratá-la como
  norma. A DC-GA-142 pertence ao Closure Check (Productization como
  consolidação de obrigações) e já está na Elpis
  (`kb/engenharia/ciclo-de-vida/concepts/produtizacao.md`). Esta KB usa as
  referências que o MAP-D escolheu; a observação não corrige a origem nem
  revoga a recepção do Closure (`abertos-na-origem.md`).

---

## Referência rápida

| Pergunta                                         | Resposta                  |
| ------------------------------------------------ | ------------------------- |
| A Orison pode declarar "unsupported" sozinha?    | Não (DC-GC-10-011)        |
| Manter fork sem remuneração nem direitos?        | Não (falha do PG-GC-10-05) |
| Quem decide a janela de implantação?             | O cliente                 |
| Preço da divergência?                            | Contrato futuro; DR-12    |

---

## Relacionados

- [Release e Action](release-e-action.md) — a versão pronta e a entrada
- `kb/engenharia/ciclo-de-vida/concepts/ownership-e-stewardship.md` — DC-GA-119
- `kb/engenharia/ciclo-de-vida/concepts/produtizacao.md` — N obrigações
