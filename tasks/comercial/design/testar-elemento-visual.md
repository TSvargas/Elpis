---
id: testar-elemento-visual
version: v1
agents: [revisor-design]
requires_tasks: []
kb_domains: [design, venda]
effect: read
integrations: []
argument-hint: "[elemento visual proposto: componente, efeito, motion, ícone, template ou ativo, com o problema que resolve e as horas previstas]"
---

# Testar elemento visual

Aplica o Simplicity / Capacity / Visual Reuse Gate (PG-GC-09-05) antes de criar
um componente, efeito, motion, ícone, template ou ativo visual novo: diz que
incerteza ele elimina, se algo mais simples já resolve, quanto custa em horas
Founder, se serve com a mesma semântica a várias superfícies e se há gatilho que
justifique a complexidade. A falha não é criar um mini-Blueprint.

Origem: PG-GC-09-05, DC-GC-09-011, DC-GC-09-016, DC-GC-09-017, DC-GC-09-019 e
F-GC-09-08, em `~/Palantir/conversao/dr-09.md`.

Linguagem: adoption e outcome são CANDIDATO; product, quando aparecer,
qualificado.

## Entradas

| Entrada                                        | Origem          | Obrigatória |
| ---------------------------------------------- | --------------- | ----------- |
| O elemento proposto e a referência de onde vem | Nobel ou agente | sim         |
| A incerteza do comprador ou do operador        | Nobel           | sim         |
| Horas previstas para fazer e para manter       | Nobel           | sim         |
| Superfícies em que seria usado                 | Nobel           | sim         |
| Direitos de uso, se vier de terceiro           | Nobel           | se houver   |

## Pré-condições

- `kb/comercial/design/concepts/custo-de-design.md` lido nesta sessão; para
  referência da Palantir, `kb/comercial/design/references/atlas-palantir.md` na
  seção do elemento.
- Este gate não cria nem altera o DS; mudança normativa de cor, tipografia ou
  token é do Gate B (DC-GC-09-020 e handoff Gate B / Brand v2).
- A hora do Founder segue a tarifa interna provisória da DR-07 até a DR-12.

## Execução

Responda às sete perguntas do PG-GC-09-05, com a evidência de cada uma:

1. Que incerteza do comprador ou do operador o elemento realmente elimina?
2. Existe alternativa mais simples em linguagem, texto, ícone ou diagrama já
   existente?
3. O custo inicial e o de manutenção em horas Founder estão registrados?
4. O elemento serve com a mesma semântica à proposta, ao mock, ao produto e ao
   suporte?
5. A evidência a favor é observação, inferência, hipótese ou outcome?
6. Guardar evidência visual agora é necessário? Só as capturas efetivamente
   usadas em decisão.
7. Há gatilho do Gate B ou da DR-12 que justifique a complexidade adicional?

Falha da fonte: ADIAR o componente ou o efeito, em vez de criar um
mini-Blueprint.

Confira também, pela fonte:

- Elemento copiado do Blueprint ou do site da Palantir só entra como componente
  isolado, com requisito, teste e direitos (DC-GC-09-016).
- Motion comunica transição de estado, progresso, falha ou conclusão; hero
  cinematográfico sem retorno demonstrado fica em ADIAR; testar reduced motion,
  desempenho e distração (DC-GC-09-011). Motion não se escolhe a partir de
  transcrição de vídeo (F-GC-09-08).
- Capturar ou inspecionar vídeo e evidência visual da Palantir espera o gatilho
  da DC-GC-09-017.

Regras locais, não da fonte:

- NÃO na 1, ou SIM na 2, encaminha para ADIAR ou para a alternativa simples.
- Sem as horas da 3, o veredito não é PROSSEGUIR.

## Critérios de aceite

- [ ] As sete perguntas respondidas, com evidência.
- [ ] Origem e direitos do elemento declarados.
- [ ] O veredito tem gatilho objetivo quando é ADIAR.

## Saída

Na resposta, neste formato:

```text
Elemento: ... · Referência: ... · Direitos: ...
1 Incerteza eliminada: ...
2 Alternativa mais simples: NENHUMA | {qual}
3 Horas: ... h para fazer · ... h/mês para manter
4 Reuso com a mesma semântica: {superfícies} | SÓ UMA
5 Evidência: OBSERVAÇÃO | INFERÊNCIA | HIPÓTESE | OUTCOME
6 Evidência visual a guardar: {quais} | NENHUMA
7 Gatilho: GATE B | DR-12 | NENHUM
Veredito: PROSSEGUIR (mínimo) | USAR {alternativa} | ADIAR ({gatilho})
```

## Falhas conhecidas

| Falha                                  | Resposta                             |
| -------------------------------------- | ------------------------------------ |
| "Fica mais premium" como razão         | Pergunta 1; que incerteza resolve    |
| Animação de entrada em toda seção      | DC-GC-09-011; só transição de estado |
| Importar a tabela do Blueprint inteira | DC-GC-09-016; componente isolado     |
| Ícone novo para o que um rótulo diz    | Pergunta 2; usar o texto             |
| Assistir aos vídeos da Palantir agora  | DC-GC-09-017; esperar o gatilho      |
