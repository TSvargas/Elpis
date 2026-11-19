# Outbound

> **Propósito**: produzir candidatos comerciais qualificados com orçamento de
> dados explícito, usando fornecedores como adaptadores.
>
> **Fonte**: decisão do Nobel, ficha 1A de 09-11-2026; ajuda Apollo 2.1.0,
> documentação oficial citada no adaptador e pesquisa LinkedIn CLI First de
> 19-11-2026.
>
> **Validado em**: 19-11-2026, documental; operação autenticada não validada.

## Navegação

- [Referência rápida](quick-reference.md): gates e caminho mínimo.
- [Qualificação e orçamento](concepts/qualificacao-e-orcamento.md): preservar
  créditos para candidatos úteis e medir retorno.
- [Sinais e aquecimento relacional](concepts/sinais-e-aquecimento-relacional.md):
  sinais públicos, janela de familiaridade pré-abordagem e fronteira anti-ban.
- [Prospecção combinada LinkedIn e Apollo](patterns/prospeccao-combinada-linkedin-apollo.md):
  receita CLI First de descoberta, aquecimento humano no PWA e enriquecimento.
- [Apollo](references/apollo.md): superfície, efeitos e limitações.
- [LinkedIn — superfície e limites](references/linkedin-superficie-e-limites.md):
  Desktop PWA no Ubuntu/Wayland, API oficial versus Voyager/CDP e restrições.

## Fronteira

Prospecção cobre descoberta, shortlist e enriquecimento seletivo. `venda`
continua responsável pelos gates da oportunidade, proposta e relação. Esta
fronteira operacional não promove uma teoria de geração de demanda nem altera os
critérios da DR-07. O revisor-comercial revisa; operador-outbound executa
somente as tasks autorizadas. Apollo não define a arquitetura comercial.

CRM, deals e registros de relacionamento ficam funcionalmente junto a venda, mas
não receberam tasks operacionais nesta rodada. Campanhas, envio, ativação de
sequences e gravações continuam fora do escopo do operador. Agendamento fica em
comercial/agendamento, com Cal.com como primeiro adaptador; não integra esta
capacidade.

## Uso e maturidade

Carregar primeiro quick-reference, depois apenas o adaptador necessário.
`arquiteto-ativos` mantém esta KB. Fontes voláteis de preço e plano declarado
ficam em `artefatos/contracts/PLANOS_SERVICOS.yaml`; saldo real, candidatos e
histórico de execução ficam no workspace comercial autorizado, nunca nesta KB. O
pattern de prospecção combinada guia o preparo no terminal e o aquecimento
humano no PWA, sem habilitar automação de conta pessoal. Dependências: venda
para seleção de problema/conta; ontologia para authority e ceiling; criação para
manutenção.

## Nomenclatura aprovada

Em 10-11-2026, Nobel renomeou a capacidade para outbound, retroativamente aos
ativos derivados do Apollo. O escopo permanece descoberta, qualificação e
enriquecimento seletivo; o nome não habilita envio, sequences ou CRM. Inbound
fica em comercial/inbound, inicialmente mídia paga; agendamento segue comum às
duas origens. Esta organização não comprova doutrina completa de aquisição.
