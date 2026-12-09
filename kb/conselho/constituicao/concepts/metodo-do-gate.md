# Método do Gate

> **Propósito**: como o Gate A converteu pesquisa em arquitetura — unidade de
> trabalho, classificação em dois eixos, testes por mecanismo, guardrails e
> encerramento — para classificar mecanismos e converter as DRs seguintes.
>
> **Confiança**: 0.85
>
> **Fonte**: `~/Palantir/conversao/gate-a.md` (índice e regras do Gate A,
> leitura corrente: captura de 11-11-2026 do Gate A fechado em 01-10-2026) e
> DC-GA-008 em `~/Palantir/conversao/dr-00.1.md`
>
> **Validado em**: 19-10-2026

---

## Visão geral

O Gate A converteu os mecanismos das DR-00.1 a DR-06 numa arquitetura teórica
mínima, sem implementar nada durante o Gate. O método é a parte reutilizável:
vale para as conversões do Bloco II e para avaliar qualquer mecanismo que a
Orison queira adotar.

---

## O conceito

### Staging e canonização

Regra do período de adjudicação (Gate A e Bloco II), registrada como contexto: o
Gate é área de staging. Findings, mapas, protocolos, decisões provisórias e
hipóteses ficam nele enquanto a DR está aberta; páginas canônicas não são
reescritas durante a adjudicação. Fechada a DR, só decisões explicitamente
aprovadas podem ser promovidas. A proibição de implementar vale para a
adjudicação, não para a conversão posterior de uma DR fechada, que é o que a
Elpis faz.

O que segue valendo: converter não é canonizar, e canonizar não é implementar.
São fatos distintos, registrados separadamente.

### Unidade de trabalho

Cada DR é uma unidade independente de conversão e encerramento:

```text
DR original + Kit auditado + notas do Founder + Ground Truth relevante
→ limpeza epistemológica
→ extração de mecanismos, mapas, boundaries, gates e failure modes
→ adjudicação → arquitetura teórica Orison → adversarial test
→ fechamento da DR → promoção posterior ao canon
```

### Dois eixos independentes

Toda decisão material recebe os dois. Nunca misturar a transferência do
mecanismo com o efeito sobre a Ground Truth atual.

**Eixo A · tratamento do mecanismo**

- **CONVERTER**: a função causal entra sem mudança material de boundary,
  precondition ou decision right; a implementação pode ser local.
- **ADAPTAR**: a função entra, mas exige mudança material de boundary,
  precondition, decision right, escala ou implementação.
- **ADIAR**: válido e relevante, mas prematuro. Gatilho de reabertura
  obrigatório.
- **TESTAR**: evidência insuficiente; exige hipótese, experimento ou evidência
  futura identificável.
- **DESCARTAR**: não entra sob as premissas atuais. Razão obrigatória; só reabre
  se a premissa mudar materialmente.

**Eixo B · efeito sobre a Orison atual**

- **MANTER**: o artifact ou a regra atual já cumpre a função.
- **REFINAR**: direção correta; boundary, precisão, ownership ou linguagem
  precisam melhorar.
- **ADICIONAR**: "capability/regra necessária não existe hoje" (texto do Gate;
  capability é NÃO TRADUZIDO no Léxico e fica só como citação).
- **SUBSTITUIR**: o artifact atual é trocado conceitualmente.
- **REMOVER**: o artifact atual não sobrevive na arquitetura-alvo.
- **N/A**: nenhum artifact atual afetado.

Regra de encerramento: nenhum mecanismo material fica sem Eixo A; havendo
impacto na Ground Truth, Eixo B também é obrigatório.

### Outputs de cada DR

Decisões (o que a Orison fará), mapas (relações, causalidade, fluxos,
boundaries), protocolos e gates (critérios de mudança, promoção ou passagem de
estado), hipóteses e experimentos (o que não está provado) e handoffs
(consequências para DRs e áreas futuras).

### Testes obrigatórios por mecanismo

Problema resolvido; trigger; inputs; transformação; outputs; decision rights;
ownership e lifecycle; preconditions; failure modes; Input / Output / Cost /
Return; teste de simplicidade (qual a implementação mínima que preserva a função
causal?).

### Conhecimento versionado (DC-GA-008 · ADAPTAR/ADICIONAR)

Durante o Gate, decisões e hipóteses materiais preservam estado, data, origem e
status epistemológico. O lifecycle completo do conhecimento fica para a DR-11.

### Encerramento do Gate A

O Gate termina quando: as DRs foram dissecadas uma a uma; todo mecanismo tem
Eixo A e todo impacto tem Eixo B, com gatilho em ADIAR e razão em DESCARTAR; os
principais mapas e protocolos estão definidos; ownership e boundaries estão
explícitos; gaps, hipóteses e handoffs estão registrados; há arquitetura teórica
coerente para canonização e implementação posteriores; e nenhuma implementação
foi usada como atalho para resolver dúvida teórica.

---

## Referência rápida

| Guardrail do Gate                                        |
| -------------------------------------------------------- |
| Preservar causalidade; minimizar complexidade            |
| Não importar estrutura só porque existe na Palantir      |
| Não rejeitar mecanismo só porque ainda não existe aqui   |
| Não converter nomenclatura antes de estabilizar função   |
| Não implementar durante a adjudicação                    |
| Não usar a Orison incompleta como adversário fictício    |
| Não canonizar hipótese elegante como verdade operacional |
| Complexidade só entra quando paga necessidade causal     |

---

## Relacionados

- [Gates constitucionais](gates-constitucionais.md)
- `tasks/conselho/constituicao/testar-simplicidade.md`
