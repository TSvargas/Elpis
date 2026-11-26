---
id: testar-pre-venda
version: v3
executor: chief
perfil: padrao
agents: [revisor-comercial]
requires_tasks: []
kb_domains: [venda, doutrina]
effect: read
integrations: []
---

# Testar pré-venda

Aplica o Pre-Sales Scope Gate (PG-GC-07-01) a uma oportunidade depois do contato
e antes da proposta: diz se o escopo da pré-venda está certo, se o operador foi
ouvido e se o próximo passo é diagnóstico, demonstração ou trabalho pago. Quando
o próximo passo proposto é trabalho subsidiado, aplica também o Future Bootcamp
Reopening Gate (PG-GC-07-06).

Origem: PG-GC-07-01, PG-GC-07-06, DC-GC-07-003, DC-GC-07-004, DC-GC-07-005,
DC-GC-07-009, DC-GC-07-010, DC-GC-07-026, MC-GC-07-01, MC-GC-07-02, F-GC-07-02,
F-GC-07-18 e CT-GC-07-02, em `~/Palantir/conversao/dr-07.md`.

Linguagem: operator é CANDIDATO (user ≠ operator); bootcamp é CANDIDATO;
admissibilidade é NÃO TRADUZIDO e aparece só como ADMISSIBILITY, termo da fonte.

## Entradas

| Entrada                                     | Origem         | Obrigatória |
| ------------------------------------------- | -------------- | ----------- |
| Conta e problema, com o veredito da seleção | Nobel, seleção | sim         |
| Quem foi ouvido: sponsor, buyer, operador   | Nobel          | sim         |
| Próximo passo proposto, com output e horas  | Nobel          | sim         |
| Cartão `paid-handoff` da oportunidade       | cartão         | não         |

## Pré-condições

- `kb/comercial/venda/concepts/descoberta-consultiva.md` lido nesta sessão.
- A seleção (`avaliar-problema-conta`) já rodou; sem ela, diga que o par não foi
  selecionado e rode a seleção antes.
- Material do prospect fica onde está e não vai a Worker restrito (agy).

## Execução

Responda às seis perguntas do PG-GC-07-01, com a evidência de cada uma:

1. O problema decisório ou operacional está nomeado, e o sponsor tem caminho até
   o economic buyer?
2. O operador relevante foi ouvido de fato antes da proposta, sem dados nem
   sistemas de produção? Se não, o motivo, o risco e o plano para ouvi-lo antes
   do build estão registrados (DC-GC-07-026)?
3. A consequência econômica e a capacidade de pagar são plausíveis? Quando
   houver, a saída de
   `tasks/comercial/valor-do-problema/estimar-valor-problema.md` entra, com o
   rótulo, como evidência da consequência econômica (regra local de 25-11-2026);
   sem ela, vale a evidência disponível. O critério de "plausível" continua
   explícito na resposta, sem critério novo de veto.

   A capacidade de pagar se julga pelo valor do problema e pelas condições da
   conta, não pelo porte; porte e faturamento só ordenam a lista (DR-14,
   Parâmetros vigentes, item 3, importada por decisão do Nobel de 25-11-2026).

4. O próximo passo tem output, owner, timebox e horas Founder de referência?
5. A atividade é diagnóstico, demonstração ou trabalho específico de cliente?
6. Ela requer dados reais, credentials ou integração? Então é trabalho pago,
   salvo exceção deliberada (DC-GC-07-005).

O gate não preenche o slot ADMISSIBILITY, que continua aberto (nota da fonte).
Um nome na matriz de stakeholders não é operador ouvido (F-GC-07-18); o business
buyer não substitui semantic authority, operational owner nem operador
(DC-GC-07-004).

Demonstração com mock só depois do Gate B (decisão do Nobel em 29-10-2026 sobre
a entrada mock demo do Léxico); antes dele, a pergunta 5 classifica, mas o mock
não vai ao prospect.

Se o próximo passo proposto for bootcamp subsidiado, aplique o PG-GC-07-06 e
responda às sete condições, todas exigidas:

1. Modelo de conta com ticket inicial, TCV realizável, margem de implantação e
   retorno incremental compatíveis.
2. Custo completo e timebox mensuráveis (horas humanas, software, infra,
   preparação, pós-venda).
3. O cenário de não conversão não ameaça liquidez nem a capacidade dos contratos
   pagos.
4. O funil real já tem dados de win rate, T-cash e diagnóstico de perdas.
5. Demo reproduzível sem false claims e um caminho de prova até o pagamento.
6. Sponsor, operational owner e direitos de acesso conhecidos e legalmente
   claros.
7. A decisão excepcional documenta quem aprova o financiamento e quando parar.

Confira também os gatilhos próprios das decisões, que as sete condições não
substituem:

- **DC-GC-07-009:** conta de ticket e margem suficientes, custo da prova
  integral medido, capacidade de execução sem sacrificar trabalho pago,
  contribuição positiva esperada mesmo com não conversão plausível e autoridade
  para interromper.
- **DC-GC-07-010:** evidência local de mock demo ou de prova paga, pelo menos
  uma segunda oportunidade com o mesmo mecanismo reutilizável, e cash runway e
  retorno esperado calculados; bootcamp não se confunde com primeiro deployment.

Sem todas as condições e todos os gatilhos, o bootcamp fica só como biblioteca
de mecanismo e as duas decisões seguem ADIAR. Com todos atendidos, a saída é
CONDIÇÕES ATENDIDAS e uma proposta de reabertura ao Nobel; atender não reabre:
reabrir é decisão dele.

Regras locais, não da fonte:

- Cada pergunta recebe SIM, NÃO ou SEM EVIDÊNCIA. A pergunta 2 aceita "NÃO, com
  motivo, risco e plano" como resposta suficiente, conforme a fonte.
- Aplicar o PG-GC-07-06 a qualquer trabalho subsidiado que não se chame bootcamp
  (prova com engenharia real, piloto grátis) é extensão conservadora da Elpis: a
  fonte escreve o gate para o bootcamp.
- Trabalho com dados reais antes do caixa, e reabertura aprovada pelo Nobel, são
  exceção ao paid-first: vão à `tratar-excecao` antes de começar. O registro da
  exceção não supre gatilho, financiamento, consentimento, acesso legítimo,
  contrato nem os gates comerciais.
- O veredito é proposta; quem conduz a pré-venda é o Nobel.

## Critérios de aceite

- [ ] As seis perguntas respondidas, cada uma com evidência ou SEM EVIDÊNCIA.
- [ ] Atividade classificada como diagnóstico, demonstração ou trabalho pago.
- [ ] Com trabalho subsidiado proposto, as sete condições do PG-GC-07-06 e os
      gatilhos das DC-GC-07-009 e 010 respondidos, sem declarar a reabertura.
- [ ] Nenhum critério novo de veto criado no lugar do ADMISSIBILITY.

## Saída

Na resposta, neste formato:

```text
Oportunidade: {problema} × {conta}
1 Problema e sponsor → buyer: SIM | NÃO | SEM EVIDÊNCIA — evidência
2 Operador ouvido: SIM | NÃO, com motivo, risco e plano | NÃO
3 Consequência e capacidade de pagar: ...
4 Próximo passo: output ... · owner ... · timebox ... · horas Founder ...
5 Atividade: DIAGNÓSTICO | DEMONSTRAÇÃO | TRABALHO ESPECÍFICO
6 Dados reais, credentials ou integração: NÃO | SIM → trabalho pago ou exceção
PG-GC-07-06 (se aplicável): 7 condições ... · gatilhos DC-GC-07-009/010 ... → CONDIÇÕES ATENDIDAS (proposta ao Nobel) | SEGUE ADIAR
Veredito: SEGUE PARA PROPOSTA | SEGUE COM PENDÊNCIAS ({perguntas}) | PAUSAR
```

## Falhas conhecidas

| Falha                                         | Resposta                                        |
| --------------------------------------------- | ----------------------------------------------- |
| "O diretor aprovou, o operador não importa"   | Pergunta 2; sponsor não é evidência de adoption |
| Pedido de acesso ao sistema para "qualificar" | Pergunta 6; acesso operacional é outro direito  |
| Piloto grátis "para ganhar a conta"           | PG-GC-07-06 e gatilhos; sem todos, ADIAR        |
| Critério novo de exclusão improvisado         | Não preenche ADMISSIBILITY; leve ao Nobel       |
