---
id: criar-script
version: v1
subtopico: criacao
agents: [arquiteto-de-ativos]
requires_tasks: []
kb_domains: []
effect: write
integrations: []
argument-hint: "[passo a automatizar e a task que o usa]"
---

# Criar script

Transforma um passo já feito à mão e conferido num script que uma task chama:
cálculo determinístico ou wrapper de CLI ou API com efeito declarado.

## Entradas

| Entrada                                  | Origem | Obrigatória |
| ---------------------------------------- | ------ | ----------- |
| Passo e o resultado manual de referência | ficha  | sim         |
| Task que vai chamar o script             | ficha  | sim         |
| Integração, se o script fala com sistema | ficha  | não         |

## Pré-condições

- Existe uma execução manual com resultado conferido (arquivo, saída ou
  registro). Sem ela, pare: o script nasce depois.
- Existe a task consumidora, ou ela é criada na mesma capacidade.
- Escrita em ativo governado: dentro de `criar-capacidade`, a ficha aprovada
  autoriza; fora dele, confirme com o Nobel.

## Execução

1. Arquivo em `scripts/{topico}/{verbo-objeto}.py` (ou `.sh`), kebab-case.
   Script de skill fica em `scripts/` da própria skill.
2. `python3` do sistema, biblioteca padrão e `python3-yaml`. Pacote novo só com
   versão fixa e aprovação do Nobel; runner dinâmico (`npx`, `uvx`) nunca.
3. Docstring no topo com o que faz e o uso. Saída diferente de zero em falha.
   Cálculo: rodar duas vezes com a mesma entrada dá o mesmo resultado.
4. Wrapper de efeito externo: a docstring declara o efeito, o escopo que o
   próprio script impõe (o que pode tocar e o que recusa) e como retomar com
   segurança; escrita lê de volta o que gravou e falha se diferir. CLI sem modo
   seguro entra por lista de comandos permitidos.
5. Segredo só por nome de variável, injetado por `secret-run`; nunca no código,
   no argumento impresso nem no log.
6. Rode com a entrada do caso manual e compare com o resultado de referência.
7. Cite o script na seção Execução da task consumidora e numa linha de
   `scripts/README.md`.

## Critérios de aceite

- [ ] Reproduz o resultado manual de referência.
- [ ] Falha com código diferente de zero e mensagem clara em entrada inválida.
- [ ] Wrapper declara efeito, escopo e retomada na docstring.
- [ ] Citado na task consumidora e em `scripts/README.md`.

## Saída

`scripts/{topico}/{verbo-objeto}.py` e as duas citações. Na resposta: o comando
de uso e a comparação com o caso manual.

## Falhas conhecidas

| Falha                         | Resposta                           |
| ----------------------------- | ---------------------------------- |
| O passo exige julgamento      | Não é script: fica na task         |
| Precisa de pacote fora do apt | Proponha versão fixa ao Nobel      |
| CLI apaga sem confirmação     | Wrapper só com comandos de leitura |
