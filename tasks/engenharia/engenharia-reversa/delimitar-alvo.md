---
id: delimitar-alvo
version: v1
executor: chief
perfil: padrao
mecanismo: scripts/engenharia/identificar-alvo.py
agents: [operador-engenharia-reversa]
requires_tasks: []
kb_domains: [engenharia-reversa]
effect: read
integrations: [rea-local]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Delimitar alvo

Fixa a identidade do alvo, as perguntas e o que precisa ser autorizado, antes de
o REA abrir qualquer arquivo.

Origem: `DISCLAIMER.md` do rea-agents 6.7.0 destilado em
`kb/engenharia/engenharia-reversa/concepts/autorizacao-do-alvo.md`; rotas em
`kb/engenharia/engenharia-reversa/patterns/escolher-rota-por-alvo.md`.

## Entradas

| Entrada | Origem | Obrigatória |
| --- | --- | --- |
| Arquivo, pasta ou endereço em loopback | Operador | sim |
| O que se quer saber e para quê | Operador | sim |
| De quem é o alvo e com que direito se examina | Operador | sim |

## Execução

1. Rodar `python3 scripts/engenharia/identificar-alvo.py ALVO`. Registrar nome,
   SHA-256, formato, rota e alternativas. Alvo web em loopback não tem arquivo:
   registrar a origem exata e a rota `navegador`.
2. Escrever de uma a cinco perguntas. Para cada uma, a evidência que a
   responderia e se o estático basta. Se o código-fonte completo estiver
   disponível, dizer que a leitura direta responde melhor e parar.
3. Conferir a rota com `tasks/engenharia/engenharia-reversa/validar-conexao-rea.md`.
   Rota ausente entra como limite, com o que ainda dá para ler.
4. Montar a proposta de autorização com os campos da Saída. Dono ou direito
   desconhecido fica `SEM RESPOSTA`; não deduzir pela posse do arquivo.
5. Recusar, com o motivo, pedido de contornar DRM, licença, autenticação ou
   proteção técnica, ou de reproduzir código protegido.
6. Devolver a proposta para decisão. Esta task não autoriza o alvo.

## Critérios de aceite

- [ ] SHA-256, formato e rota vieram do script, não de suposição pela extensão.
- [ ] Cada pergunta tem evidência esperada e marca de estático ou execução.
- [ ] Dono, finalidade e direito preenchidos, ou `SEM RESPOSTA` explícito.
- [ ] Nenhuma tool do REA abriu o alvo.

## Saída

```text
ALVO: nome · formato · arquitetura · SHA-256 · path
DONO E DIREITO: quem responde pelo alvo e por que podemos examinar
FINALIDADE: uma frase
PERGUNTAS: P1… com evidência esperada · estático | execução
ROTA: operação inicial · motor ausente, se houver
EXECUÇÃO: não prevista | prevista, com ação e ambiente
FORA: o que não será feito
```

## Falhas conhecidas

| Falha | Resposta |
| --- | --- |
| Formato `desconhecido` (código 1) | Pedir a origem do arquivo; não forçar rota |
| Pasta acima do limite | Apontar a subpasta do aplicativo |
| Instalador que contém o aplicativo | Delimitar o instalador; extrair é passo de `analisar-artefato` |
