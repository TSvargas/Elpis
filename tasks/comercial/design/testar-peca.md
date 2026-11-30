---
id: testar-peca
version: v3
executor: chief
perfil: padrao
mecanismo: scripts/comercial/sincronizar-design-system.py
agents: [revisor-design]
requires_tasks: []
kb_domains: [design, venda, implantacao]
effect: read
integrations: []
---

# Testar peça

Aplica o gate de evidência e claim a uma peça antes de ela ser publicada ou
entregue: diz em que estágio de evidência está cada claim, se o rótulo aparece
onde a promessa é feita, se outcome tem baseline e fonte, se o cliente autorizou
o que é dele e se as limitações estão no mesmo artefato. Confere também a peça
contra a norma de peças do Design System da superfície selecionado no catálogo e
devolve o conteúdo proposto para o cartão de peça.

Origem: `kb/comercial/design/concepts/estagio-de-evidencia.md`,
`concepts/narrativa.md` e `concepts/identidade.md`, com a seção de marca e peças
da norma selecionada em `kb/comercial/design/references/systems/{id}.md` (versão
do sistema selecionado).

## Entradas

| Entrada                                         | Origem          | Obrigatória |
| ----------------------------------------------- | --------------- | ----------- |
| A peça, com versão e superfície (site, deck…)   | Nobel ou agente | sim         |
| Cada claim e o lugar em que aparece             | Nobel ou agente | sim         |
| Evidência de cada claim (path, dado, gate)      | Nobel           | sim         |
| Autorização do cliente para dado, tela, nome    | Nobel           | se houver   |
| Cartões do loop (First Loop, adoption, outcome) | registros       | se houver   |

## Pré-condições

- Identificar DS, versão, repositório e `elpis_ref` da superfície em
  `~/Orison/Tatico/marketplace-design/catalog.json`. Sem escolha registrada, vale o
  padrão `orison`; registrar acento quando houver (`cursor`: laranja padrão,
  azul ou verde). Não aplicar norma do Orison ao cursor.
- Quem conduz rodou
  `python3 scripts/comercial/sincronizar-design-system.py --sistema <id>` e a
  cópia está igual à origem. Divergente ou inacessível, informar a pendência e
  as versões conhecidas; não declarar conformidade com a norma vigente.
- `kb/comercial/design/concepts/estagio-de-evidencia.md`,
  `concepts/narrativa.md` e `concepts/identidade.md` lidos nesta sessão.
- A peça existe; este gate não a escreve nem a reescreve.
- Material de cliente fica onde está: cite o path, sem copiar dado para a
  resposta além do necessário.

## Execução

Separe a peça em claims: cada frase, número, tela ou logo que promete algo. Para
cada claim, o estágio vem do loop, não da peça. LIVE é loop em produção, com
direitos autorizados.

Responda às sete perguntas do gate, claim a claim quando couber:

1. É capability, demo sintética, produção, adoption ou outcome?
2. O rótulo aparece na própria superfície em que a promessa é feita?
3. O contexto sintético de dados e de significado está explícito?
4. Para outcome: há baseline, threshold, período e fonte do resultado?
5. Reconciliação técnica e validação semântica aparecem como fatos separados?
6. O cliente aprovou o uso de dados, tela, nome e referência, quando
   pertinentes?
7. Objeções e limitações estão no mesmo artefato, não escondidas na
   documentação?

Falha: o claim não se publica; corrige-se ou rebaixa-se o estágio.

Confira também:

- **Voz:** a peça promete outcome antes do checkpoint, ou trata "inevitável"
  como garantia de resultado? Isso é promessa acima da prova e exige correção
  antes de publicar.
- **Abertura:** começa pela decisão do interlocutor ou por "IA" e plataforma?
- **Prova social:** caso de cliente só depois de outcome observado e
  autorização; produção em série de referências espera o gatilho de
  `concepts/estagio-de-evidencia.md`.
- **Norma de peça do DS:** formato, tema e selo conforme o sistema escolhido. No
  Orison, filete crimson de 3 px só na marca; no cursor, marca em tinta sem
  crimson. Nos dois, logo v3: "Orison" em Geist 500, O maiúsculo, descritor "AI
  Engineering" nos usos previstos, arquivos em `~/Orison/Tatico/logos/v3/`. Usar
  sprite/arquivo oficial, sem redesenho nem logo da referência estudada.

Regras:

- O estágio se prova pelos registros do deployment lifecycle: LIVE pede o
  parecer PRONTO PARA LIVE da `testar-prontidao-live` e evidência datada de que
  o loop entrou em operação real no escopo autorizado (o marco First Loop Live);
  ADOPTED, a `testar-adoption`; OUTCOME, a `testar-outcome`. O parecer de
  prontidão sozinho não prova LIVE. Sem esses registros, o estágio máximo é MOCK
  ou CAPABILITY.
- Sem evidência para um claim, o estágio dele é o mais baixo que a evidência
  sustenta, e o veredito diz qual rebaixamento resolve.
- A abertura pela decisão entra como achado e hipótese de teach-back, não como
  bloqueio editorial.
- A task devolve o cartão preenchido na resposta; quem conduz o grava, se
  quiser, a partir de `artefatos/templates/design/peca.md`.
- Dado de cliente não vai a Worker restrito (agy).

## Critérios de aceite

- [ ] DS, versão, acento e path da cópia identificados pelo catálogo.
- [ ] Conformidade só declarada após conferência da cópia com a origem.

- [ ] Cada claim tem estágio, rótulo e evidência apontados.
- [ ] Nenhum estágio foi dado pela aparência da peça.
- [ ] Outcome sem baseline, período, critério ou fonte não passa.
- [ ] O cartão proposto tem versão da peça e local de cada claim.

## Saída

Na resposta, neste formato:

```text
Peça: ... · Versão: ... · Superfície: ... · DS: {id} v{versão da cópia} · Acento: {acento ou N/A}
Norma: {elpis_ref} · Sincronização: IGUAL | DIVERGENTE | INACESSÍVEL
Claim 1: "..." (onde)
  Estágio: CAPABILITY | MOCK | LIVE | ADOPTED | OUTCOME · evidência: ...
  2 Rótulo na superfície: SIM | NÃO
  3 Contexto sintético explícito: SIM | NÃO | NÃO SE APLICA
  4 Baseline, threshold, período, fonte: COMPLETOS | FALTAM ({o quê}) | N/A
  5 Reconciliação ≠ validação semântica: SEPARADAS | FUNDIDAS | N/A
  6 Autorização do cliente: SIM | NÃO | NÃO SE APLICA
Claim 2: ...
7 Limitações no mesmo artefato: SIM | NÃO
Voz: PROPORCIONAL | PROMESSA ACIMA DA PROVA ({onde}; corrigir)
Abertura: PELA DECISÃO | POR "IA" OU PLATAFORMA (achado, não bloqueio)
Norma de peça: CONFORME | DESVIO ({o quê})
Veredito: PUBLICAR | REBAIXAR ({claim} → {estágio}) | NÃO PUBLICAR ({claims})
Cartão proposto: (conteúdo para artefatos/templates/design/peca.md)
```

## Falhas conhecidas

| Falha                                    | Resposta                                          |
| ---------------------------------------- | ------------------------------------------------- |
| "Em produção" num mock bem acabado       | Pergunta 1; estágio vem do loop                   |
| Rótulo só no rodapé ou no alt da imagem  | Pergunta 2; na superfície da promessa             |
| Depoimento usado como prova de resultado | Prova social; precisa de medida                   |
| Logo de cliente sem autorização          | Pergunta 6; não publicar                          |
| Limitação só na documentação técnica     | Pergunta 7; trazer para a peça                    |
| "Reduz 30% dos custos" sem baseline      | Pergunta 4; rebaixar ou medir                     |
| "Em operação" com só o PRONTO PARA LIVE  | Regra; falta o First Loop Live                    |
| "Resultado inevitável" no site           | Voz; corrigir antes                               |
| Título da peça em crimson                | Norma do DS; Orison só filete, cursor sem crimson |
