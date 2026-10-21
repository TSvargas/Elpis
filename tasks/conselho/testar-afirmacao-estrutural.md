---
id: testar-afirmacao-estrutural
version: v1
subtopico: constituicao
agents: [revisor-de-doutrina]
requires_tasks: []
kb_domains: [constituicao]
effect: read
integrations: []
argument-hint: "[afirmação arquitetural e onde está a evidência]"
---

# Testar afirmação estrutural

Aplica o Structural Claim Gate (PG-GA-00.1-01) a uma afirmação arquitetural
forte e diz, critério a critério, se ela pode seguir para canonização. Não
canoniza: o veredito é insumo para quem decide.

Origem: PG-GA-00.1-01 e DC-GA-005, em `~/Palantir/conversao/dr-00.1.md`.

## Entradas

| Entrada                                              | Origem          | Obrigatória |
| ---------------------------------------------------- | --------------- | ----------- |
| Afirmação, numa frase verificável                    | Nobel ou agente | sim         |
| Evidência disponível: descrição, execução, resultado | registros       | não         |

Evidência ausente não impede o teste: o critério sem evidência recebe SEM
EVIDÊNCIA.

## Pré-condições

- `kb/conselho/constituicao/concepts/gates-constitucionais.md` lido nesta
  sessão.
- A afirmação é arquitetural e forte: diz como a arquitetura é ou funciona e
  pede canonização. Se não for, diga que o gate não se aplica e pare.
- Decisão normativa já tomada pelo Nobel ou pelo Gate não é revogada por falta
  de evidência. Nesse caso, o gate testa só a afirmação de que a norma funciona,
  e o veredito diz isso.

## Execução

Para cada critério, dê PASSA, NÃO PASSA ou SEM EVIDÊNCIA, citando o arquivo ou
registro que sustenta:

1. **Descrição**: o mecanismo está definido de forma verificável?
2. **Execução**: existe evidência de funcionamento em situação real?
3. **Resultado**: existe resultado compatível, corretamente delimitado?
4. **Adversarial**: limites, alternativas e failure modes foram procurados?

Evidência não se infere: o que não está registrado é SEM EVIDÊNCIA. Pesquisa e
fonte externa informam, não comprovam execução nem resultado.

A busca do critério 4 pode ser feita nesta execução: registre o que foi
procurado. Se quem testa é quem fez a afirmação, diga que é autoverificação.
Regra local, não exigência da fonte: a Elpis prefere que essa busca seja feita
por outro executor, como no revisor adversarial do Closure Check, independente
do processo de construção.

## Critérios de aceite

- [ ] Os quatro critérios têm veredito e evidência citada, ou SEM EVIDÊNCIA.
- [ ] "Apta à canonização" só quando os quatro passam.
- [ ] O veredito diz se a busca adversarial foi autoverificação.
- [ ] Nenhum ativo, nota ou canon foi alterado.

## Saída

Na resposta, neste formato:

```text
Afirmação: ...
1 Descrição:   PASSA | NÃO PASSA | SEM EVIDÊNCIA — evidência
2 Execução:    ...
3 Resultado:   ...
4 Adversarial: ... (autoverificação: sim | não)
Veredito: apta | não apta à canonização — o que falta
```

## Falhas conhecidas

| Falha                                  | Resposta                                       |
| -------------------------------------- | ---------------------------------------------- |
| Afirmação vaga ou não falsificável     | Critério 1 NÃO PASSA; peça a forma verificável |
| Só há descrição e entusiasmo           | Continua hipótese; não canonizar               |
| Resultado de outro contexto (Palantir) | Não prova execução na Orison                   |
| Pedido para canonizar mesmo assim      | Entregue o veredito; a decisão é do Nobel      |
