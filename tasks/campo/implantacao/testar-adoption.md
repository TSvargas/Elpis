---
id: testar-adoption
version: v2
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [implantacao, competencia-decisoria]
effect: read
integrations: []
argument-hint: "[loop em First Loop Live e a evidência de uso]"
---

# Testar adoption

Aplica o Adoption Gate (PG-GA-04-06) a um loop em operação: confere se há uso
real repetido no Operational Workflow e se a decisão mudou, separando adoption
de training, checklist ou capability disponível.

Origem: PG-GA-04-06, DC-GA-082, MC-04-006, F-GA-04-16 e GP-GA-027, em
`~/Palantir/conversao/dr-04.md`; PG-GC-10-04 (item 4) e DC-GC-10-007, em
`~/Palantir/conversao/dr-10.md`.

Linguagem: adoption, outcome, operator e production são CANDIDATO no Léxico;
capability é NÃO TRADUZIDO; o workflow é o Operational Workflow do cliente.

## Entradas

| Entrada                                           | Origem     | Obrigatória |
| ------------------------------------------------- | ---------- | ----------- |
| First Loop Contract (adoption evidence declarada) | deployment | sim         |
| Cartão Adoption Evidence e registros de uso       | deployment | sim         |

## Pré-condições

- `kb/campo/implantacao/concepts/adoption.md` e o cartão
  `artefatos/templates/implantacao/adoption-evidence.md` lidos nesta sessão.
- O loop está em First Loop Live; antes disso, não há adoption a testar.

## Execução

Adoption exige evidência de uso em operação real. Responda às seis perguntas do
gate, com a evidência de cada resposta:

1. Quem usa?
2. Em qual Operational Workflow?
3. Com que frequência ou evento?
4. Por quanto tempo ou quantas ocorrências?
5. Existe workaround paralelo que neutraliza a capability?
6. O comportamento ou a decisão realmente mudou?

Training concluído ≠ adoption (regra do gate). "Adotado" exige uso real
repetido no Operational Workflow por período ou contexto suficiente; training,
completion e checklist não bastam (DC-GA-082).

### PG-GC-10-04 · item 4 (DR-10)

O Ownership and Outcome Gate da DR-10 roda repartido
(`kb/conselho/competencia-decisoria/concepts/ownership-e-outcome.md`). Aqui
roda o item 4, com resultado próprio:

4. Adoção observada no operador? Go-live não equivale a outcome.

O resultado é SIM só quando as seis perguntas do Adoption Gate dão ADOTADO com
uso do operator; go-live, training ou disponibilidade respondem NÃO. A validação
da adoption é do cliente (DC-GC-10-007 · CONVERTER · MANTER); o veredito desta
task é parecer técnico. Antes do First Loop Live, o item fica NÃO AVALIADO.

Regras locais, não da fonte:

- Compare com a adoption evidence declarada no First Loop Contract antes do
  build. Sem declaração prévia, registre a falta e julgue pelo gate.
- Quem usa precisa ser o operator nomeado no Actor Coverage. Uso pela Elpis
  nunca conta; uso por alguém da Orison só conta no loop interno, com a função
  declarada.
- Pergunta 5 exige busca ativa pelo caminho antigo ainda em uso, não só a
  ausência de relato.
- Pergunta 6 compara com o before state do First Loop Contract.
- ADOTADO só com as seis respostas evidenciadas em operação real;
  EVIDÊNCIA INSUFICIENTE quando o período ainda não basta; NÃO ADOTADO quando há
  workaround que neutraliza a capability ou nem o comportamento nem a decisão
  mudaram. Processo paralelo mantido para auditoria ou contingência, sem
  neutralizar o uso, não bloqueia.
- Com ADOTADO, o marco Adopted pode ser registrado.
- Candidato a script, depois da primeira execução manual conferida: contagem de
  ocorrências por período e comparação com o mínimo declarado.

## Critérios de aceite

- [ ] As seis perguntas têm resposta com evidência ou estão marcadas sem
      resposta.
- [ ] Training, checklist ou disponibilidade não entraram como evidência.
- [ ] O veredito é ADOTADO, NÃO ADOTADO ou EVIDÊNCIA INSUFICIENTE, e o cartão
      está preenchido.
- [ ] O item 4 do PG-GC-10-04 tem resultado próprio.

## Saída

Na resposta, neste formato:

```text
Loop: ... · Operational Workflow: ...
1 Quem usa: ... · 2 Operational Workflow: ... · 3 Frequência: ...
4 Período / ocorrências: ... · 5 Workaround: não | sim (qual)
6 Decisão mudou: ... (contra o before state)
Declarado no First Loop Contract: ... | NÃO DECLARADO
Veredito: ADOTADO | NÃO ADOTADO | EVIDÊNCIA INSUFICIENTE
Operação × desenho: o que foi observado em operação real
PG-GC-10-04 · item 4 · adoção observada no operador: SIM | NÃO | NÃO AVALIADO
```

## Falhas conhecidas

| Falha                             | Resposta                                  |
| --------------------------------- | ----------------------------------------- |
| "Todos foram treinados"           | Training é input; não responde a pergunta |
| Uso alto na primeira semana       | Repetição no período; pode ser novidade   |
| Planilha antiga segue em paralelo | Bloqueia se neutraliza a capability       |
| A Orison usa pelo cliente externo | Não conta; adoption é do operator         |
