---
id: testar-prontidao-build
version: v2
agents: [revisor-implantacao]
requires_tasks: []
kb_domains: [implantacao]
effect: read
integrations: []
argument-hint: "[loop que vai entrar em build]"
---

# Testar prontidão para build

Aplica o Integration Readiness Gate (PG-GA-04-03) ao loop atual: confere as
dependências mínimas para começar o build e recusa exigir a conta inteira
pronta.

Origem: PG-GA-04-03, DC-GA-075, MC-04-002 e F-GA-04-07, em
`~/Palantir/conversao/dr-04.md`.

Linguagem: Integration aqui é o stage do macro (TRADUZIDO), não a "integração"
da Elpis (registro de MCP, CLI e API).

## Entradas

| Entrada                              | Origem     | Obrigatória |
| ------------------------------------ | ---------- | ----------- |
| First Loop Contract e Actor Coverage | deployment | sim         |
| Estado de acessos, dados e blockers  | deployment | sim         |

## Pré-condições

- `kb/campo/implantacao/concepts/cobertura-institucional.md` lido nesta sessão.
- First Loop Gate com veredito ENTRA e os dois resultados da `testar-atores`
  COBERTO (Actor Coverage e Field Function Coverage); sem eles, pare e aponte
  o gate que falta. Exigir o segundo é ligação local entre os gates, apontada
  na auditoria do Closure Check.
- Em loop do percurso comercial privado da DR-07, o checkpoint de viabilidade da
  DR-07 com veredito VIÁVEL (`tasks/comercial/venda/testar-viabilidade.md`): o
  caixa recebido libera acesso e checkpoint, não o build (DC-GC-07-011,
  DC-GC-07-023, MAP-GC-07-A). Exigi-lo aqui é ligação local entre os gates.

## Execução

Para o **loop atual**, confira cada item, com a evidência:

1. contract ou commercial authority resolvida, quando aplicável;
2. pessoas e owners necessários disponíveis;
3. access e credentials mínimos;
4. data readiness mínima;
5. semantic owner identificado;
6. escopo ou PRD do first loop suficiente;
7. blockers conhecidos que impossibilitam o build resolvidos.

**Não exigir** todos os acessos, definitions e requisitos de loops futuros da
conta inteira (regra do gate, DC-GA-075). Connector técnico não é direito de
conectar: credentials, consent, network, data ownership e access dependem da
instituição (F-GA-04-07).

Regras locais, não da fonte:

- Item que pede acesso ou definição de loop futuro sai da lista e vai como
  observação, não como falta.
- Credencial é citada pelo nome da variável, nunca pelo valor; a existência da
  referência não prova acesso.
- Blocker aberto é classificado como Technical, Institutional ou Human
  (DC-GA-087) e entra no First Loop Contract.
- Com PRONTO PARA BUILD, o marco Foundation Ready pode ser registrado.
- Candidato a script, depois da primeira execução manual conferida: os sete
  itens com evidência e nenhum blocker aberto marcado como impeditivo.

## Critérios de aceite

- [ ] Os sete itens têm evidência ou estão marcados como falta.
- [ ] Nenhum requisito de loop futuro foi cobrado.
- [ ] O veredito é PRONTO PARA BUILD ou NÃO PRONTO, com os blockers
      classificados.

## Saída

Na resposta, neste formato:

```text
Loop: ...
Itens: 1 ... 7 → ok | falta (evidência)
Fora do loop atual (não cobrado): ...
Blockers: ... (Technical | Institutional | Human)
Veredito: PRONTO PARA BUILD | NÃO PRONTO (o que falta)
```

## Falhas conhecidas

| Falha                                  | Resposta                                   |
| -------------------------------------- | ------------------------------------------ |
| "Integração 100% antes de começar"     | Só as dependências do loop atual           |
| Connector instalado, sem consentimento | Falta institucional, não técnica           |
| Semantic owner "a definir"             | Item 5 em falta; build não começa          |
| PRD exaustivo exigido de antemão       | Suficiente para o loop; evolui (DC-GA-076) |
