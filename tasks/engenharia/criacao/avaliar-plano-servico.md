---
id: avaliar-plano-servico
version: v2
executor: chief
perfil: padrao
mecanismo: scripts/engenharia/calcular-valor-plano.py
agents: [arquiteto-ativos]
requires_tasks: []
kb_domains: []
effect: read
integrations: []
---

# Avaliar plano de serviço

Compara limite funcional, quota, consumo e valor econômico antes de incorporar
uma integração ou recomendar mudança de plano. Não opera conta nem compra.

## Entradas

Serviço e função; plano declarado e evidência disponível; fontes oficiais
datadas; período, moeda e ciclo; volume observado ou cenários; custo de
operação, valor da hora e margem incremental com origem. Ausência não equivale a
zero.

## Pré-condições

Ler o estado vigente em `artefatos/contracts/PLANOS_SERVICOS.yaml` e a
referência funcional antes da pesquisa. Declaração do Nobel comprova o plano
declarado, não saldo, elegibilidade ou entitlement. Consultas autenticadas são
realizadas fora desta task pelo operador autorizado, com gate de credential
ceiling.

## Execução

1. Pesquisar páginas oficiais de planos, preços, créditos e rate limits. Separar
   versões legadas, trial, ciclo anual, número mínimo de assentos, impostos,
   adicionais, excedentes, expiração e uso comercial. Matriz cobre todos os
   planos publicados; dimensão não verificada recebe PENDENTE, nunca ilimitado.
2. Mapear cada família necessária a acesso, efeito e unidade de custo. CLI
   instalada, crédito zero e plano gratuito não provam endpoint habilitado.
   Conflito entre documento e resposta da conta bloqueia aquela operação;
   registrar ambos, sem contornar por outro transporte.
3. Otimizar primeiro o plano vigente: filtrar antes de enriquecer, deduplicar,
   reutilizar resultados válidos no workspace, projetar somente campos úteis,
   limitar paginação, preservar reserva explícita e parar no orçamento.
   Respeitar retenção e termos do serviço. Não consumir quota só porque vai
   expirar.
4. Calcular cenários com
   `python3 scripts/engenharia/calcular-valor-plano.py ENTRADA.json`. JSON exige
   `custo-atual`, `custo-novo`, `operacao-adicional`, `valor-hora`,
   `horas-poupadas`, `margem-incremental` e `perda-evitada`: todos não
   negativos, na mesma moeda e período mensal. Converter assinatura, assentos,
   câmbio, impostos, adicionais e compromisso anual antes de preencher.
   Registrar desembolso e compromisso total separadamente; mensal equivalente
   não é pagamento mensal. Não contar duas vezes tempo poupado e margem da mesma
   hora.
5. Opcional `orcamento-creditos` contém `saldo`, `reserva` e
   `custo-unitario-maximo`, com saldo real ou cenário rotulado. A divisão limita
   o lote; não autoriza consumir créditos. Custo desconhecido ou waterfall sem
   teto verificável impede lote automático. Rate limit é limite simultâneo por
   janela/endpoint/equipe, separado do saldo.
6. Propor MANTER, MEDIR ou AVALIAR UPGRADE: capacidade necessária ausente ou
   gargalo medido, benefício incremental e pior cenário devem sustentar a troca.
   ROI positivo sozinho não comprova valor nem autoriza assinatura.
7. Após mudança comunicada pelo Nobel, reabrir esta task. Obter confirmação de
   plano efetivo, data, ciclo, saldo e permissões; invalidar o retrato anterior.
   Encaminhar delta a `criar-capacidade`, atualizando catálogo, binding e
   referências afetadas, com registro e validação. Não ampliar authority nem
   limites operacionais automaticamente porque o plano passou a permitir mais.

## Critérios de aceite

O Chief condutor lê o parecer e confere cada par de JSONs com
`python3 scripts/engenharia/calcular-valor-plano.py ENTRADA.json --conferir RESULTADO.json`.
O código zero confirma a reprodução do cálculo. A revisão também confere fontes,
datas, premissas e conclusão. Se faltarem dados para calcular, registre quais
faltam, sua influência na decisão e a conclusão pendente. Resultado divergente
volta para correção. Em handoff somente leitura, os JSONs podem vir no relatório
para o condutor conferir em arquivos temporários.

- [ ] Plano anunciado, declarado e observado distinguidos; lacunas explícitas.
- [ ] Acesso, quota, rate limits, efeito e custo separados.
- [ ] Cenários reproduzíveis, premissas identificadas e alternativa gratuita.
- [ ] Mudança futura tem gatilho de atualização e destinos definidos.

## Saída

Parecer e entradas/resultado do cálculo no workspace do trabalho ou dossiê
temporário. A ficha recebe matriz, limites, lacunas e conclusão. A KB guarda
método e referência; saldo e contrato vigente ficam no registro de planos ou
workspace da conta. Apenas proposta: esta task não altera ativos nem billing.

## Falhas conhecidas

Preço dinâmico ou divergente exige confirmação no painel. Sem volume, custo da
hora ou conversão, entregar ponto de equilíbrio e cenários, não ROI factual. Sem
prova de saldo, não executar lote. HTTP 403 interrompe; 429 exige espera
conforme servidor e revisão do orçamento, sem multiplicar chamadas.
