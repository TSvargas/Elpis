---
id: verificar-cobertura
version: v2
executor: worker
perfil: padrao
mecanismo: scripts/engenharia/verificar-cobertura.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: []
effect: read
integrations: []
---

# Verificar cobertura

Confere que cada ID e cada handoff de uma unidade do Programa Palantir tem
destino na Elpis, e que cada destino existe e cita o ID. É o gate de cobertura
da conversão; intermediário, sai quando a conversão terminar.

## Entradas

| Entrada                                    | Origem     | Obrigatória |
| ------------------------------------------ | ---------- | ----------- |
| Fonte: `~/Palantir/conversao/{unidade}.md` | ~/Palantir | sim         |
| Mapa: `artefatos/conversao/{unidade}.md`   | Elpis      | sim         |

## Pré-condições

- O mapa usa paths a partir da raiz da Elpis e uma linha por ID e handoff, no
  formato descrito no próprio mapa.

## Execução

1. Rode
   `python3 scripts/engenharia/verificar-cobertura.py --fonte {fonte} --mapa {mapa}`.
2. Para cada erro, corrija o mapa ou o ativo de destino. Nunca crie ID novo nem
   retire um ID da fonte para fechar a conta: divergência entre fonte e mapa que
   não seja erro de transcrição vira observação sobre a origem no mapa.
3. Repita até 0 erro.
4. Em separado, rode `python3 scripts/engenharia/conferir-lexico.py {destinos}`
   nos arquivos ou diretórios da unidade. Encaminhe a lista de suspeitas ao
   Chief para triagem; código 1 indica suspeitas e código 2, erro de entrada.
   O resultado lexical não altera o gate estrutural de 0 erro.

Cobertura não prova fidelidade: o script confere presença e citação, não
sentido. A revisão adversarial de fidelidade continua obrigatória em cada
unidade.

## Critérios de aceite

- [ ] O script termina com 0 erro.
- [ ] A contagem de IDs por tipo bate com a linha "Conteúdo" da unidade em
      `~/Palantir/README.md`, ou a divergência está registrada como observação
      no mapa.

## Saída

A saída do script, o resultado lexical separado e as correções feitas, na
resposta. A seção Verificação do
mapa registra a data da conferência.

## Falhas conhecidas

| Falha                                  | Resposta                                    |
| -------------------------------------- | ------------------------------------------- |
| Destino cita o tema, mas não o ID      | Cite o ID no ativo, onde o conteúdo aparece |
| ID só referenciado, não definido       | Não entra no mapa; é de outra unidade       |
| Contagem diverge do README da Palantir | Observação no mapa; não ajuste a fonte      |
