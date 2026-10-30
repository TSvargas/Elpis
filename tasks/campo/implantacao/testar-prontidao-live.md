---
id: testar-prontidao-live
version: v2
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [implantacao]
effect: read
integrations: []
argument-hint: "[loop que quer entrar em First Loop Live]"
---

# Testar prontidão para live

Aplica o Production Readiness Gate (PG-GA-04-05) antes do First Loop Live:
confere os onze itens, inclusive a baseline medida antes, e diz se o loop pode
entrar em operação real.

Origem: PG-GA-04-05, DC-GA-081, F-GA-04-15 e F-GA-04-26, em
`~/Palantir/conversao/dr-04.md`.

Linguagem: production, operator e outcome são CANDIDATO no Léxico; Action e
authority são TRADUZIDO.

## Entradas

| Entrada                                                  | Origem     | Obrigatória |
| -------------------------------------------------------- | ---------- | ----------- |
| First Loop Contract e Outcome Evidence ("Antes do live") | deployment | sim         |
| Pareceres do `ontologista` sobre as peças do loop        | deployment | sim         |
| Evidência de teste, observability e operator             | deployment | sim         |

## Pré-condições

- `kb/campo/implantacao/concepts/production.md` lido nesta sessão.
- Prontidão para build com veredito PRONTO PARA BUILD.

## Execução

Antes do `First Loop Live`, confira cada item, com a evidência:

1. representation/state validada;
2. logic/proposal validada;
3. operational action path testado;
4. authority/approval confirmados;
5. credential ceiling compatível;
6. risk tier e Action contract onde aplicável;
7. technical reconciliation e failure path testados;
8. observability mínima pronta;
9. operator com acesso, contexto e training necessários;
10. rollback ou containment proporcional ao risco;
11. **baseline do outcome medida e registrada antes do First Loop Live**.

**Regra de irreversibilidade:** sem baseline registrada, o loop não entra em
live, salvo decisão explícita de que o outcome não requer before/after, e isso
consta no First Loop Contract (regra do gate). A exceção abre o live, não o
outcome: sem baseline, o `testar-outcome` fica em EVIDÊNCIA INSUFICIENTE no
elo 1. Como julgar o outcome nesse caso é tensão da fonte (PG-GA-04-05 ×
PG-GA-04-07), levada ao Nobel; observação da conversão. Production é gate técnico
operacional, não evidência de uso (F-GA-04-15).

Regras locais, não da fonte:

- Itens 1 e 4 a 7: confira se o parecer do `ontologista` (State Contract,
  authority, Action Contract, reconciliação) existe, basta e está atual, sem
  reaplicar os gates; no item 1, também a validação do meaning pelo semantic
  owner.
- Item 2: o parecer de fronteira Function/Action só diz se a operação lê ou
  muta. A lógica precisa de evidência própria, validada contra as regras e os
  casos do loop por quem detém a regra no cliente (thresholds, constraints e
  regras de decisão são do domínio, F-GA-04-10).
- Item 7 no caminho humano autorizado, sem Action técnica (F-GA-04-11,
  DC-GA-078): o parecer de reconciliação é NÃO SE APLICA, e o item exige o teste
  do caminho institucional e do tratamento de falha dele. Com Action externa, o
  parecer do `testar-reconciliacao` é obrigatório.
- Marca dos itens 1, 2 e 4 a 7: CONFERIDO, FALTA PARECER, PARECER
  DESATUALIZADO ou NÃO SE APLICA (só o item 6 e o parecer do item 7, sem Action
  técnica).
- Credential ceiling VIOLADO no parecer de authority bloqueia o live
  (`testar-authority`).
- Item 3 testado quer dizer exercitado, não só desenhado.
- PRONTO PARA LIVE só com os itens 1 a 7 CONFERIDO (o 6 e o parecer do 7 podem
  ser NÃO SE APLICA sem Action técnica, com o caminho institucional testado), os
  itens 8 a 10 com evidência e a baseline registrada ou a exceção decidida.
  Qualquer FALTA PARECER, PARECER DESATUALIZADO ou falta dá BLOQUEADO.
- A exceção de baseline só vale com quem decidiu, em que função e por quê,
  registrado no First Loop Contract. Em loop do percurso comercial privado da
  DR-07, a baseline já foi medida no checkpoint de viabilidade da DR-07, antes
  do build (PG-GC-07-03), e a exceção não dispensa esse checkpoint.
- Candidato a script, depois da primeira execução manual conferida: data da
  baseline anterior à data prevista do live e onze itens marcados.

## Critérios de aceite

- [ ] Os onze itens têm marca e evidência.
- [ ] A baseline está registrada antes do live, ou a exceção está decidida e
      registrada.
- [ ] O veredito é PRONTO PARA LIVE ou BLOQUEADO, com os itens que bloqueiam.

## Saída

Na resposta, neste formato:

```text
Loop: ...
Itens 1 a 7: CONFERIDO | FALTA PARECER | PARECER DESATUALIZADO | NÃO SE APLICA (parecer de ...)
Itens 8 a 10: ok | falta (evidência)
Baseline: valor ... medida em ... | exceção decidida por ... | AUSENTE
Veredito: PRONTO PARA LIVE | BLOQUEADO (itens: ...)
```

## Falhas conhecidas

| Falha                              | Resposta                                     |
| ---------------------------------- | -------------------------------------------- |
| "A baseline a gente mede depois"   | BLOQUEADO; a baseline retroativa perde força |
| Build e testes verdes = pronto     | Faltam authority, ceiling e operator         |
| Parecer de authority de outro loop | PARECER DESATUALIZADO; vale para este loop   |
| Treinamento marcado como adoption  | Item 9 é input; adoption vem depois          |
