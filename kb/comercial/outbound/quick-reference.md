# Outbound — referência rápida

> **Atualizado**: 09-11-2026.
>
> **Fonte**: decisão 1A do Nobel e [adaptador Apollo](references/apollo.md).

## Sequência mínima

1. Validar binding e elegibilidade: plano, identidade, ceiling, saldo e reset.
2. Definir ICP, sinais de prioridade, exclusões, teto de páginas e workspace.
3. Buscar pessoas com filtros de empresa quando o endpoint estiver habilitado.
4. Deduplicar localmente por id e identificadores confiáveis; qualificar.
5. Reservar créditos para o shortlist. Sem teto conhecido, não enriquecer lote.
6. Enriquecer apenas o necessário; comparar crédito e resultado por chamada.

## Limites

- Free primeiro, por decisão do Nobel. Não promover upgrade por conveniência.
- `0 créditos` não significa endpoint habilitado nem chamadas ilimitadas.
- Não solicitar celular, email pessoal ou waterfall por default.
- Não repetir enriquecimento só porque a resposta anterior não chegou ao agente.
- 403 interrompe; 429 respeita servidor; timeout exige reconciliação.
- Nenhum envio de email, inclusão em sequence ou ativação nesta capacidade.
- Sem login: Nobel autentica; nunca ler token ou credential store.
- `usage credits` pode ser consumo histórico, não saldo disponível. Sem campo
  inequívoco de saldo/ciclo, solicitar evidência sanitizada ao responsável.

## Consulta

Planos: `artefatos/contracts/PLANOS_SERVICOS.yaml`. Cálculo:
`/task:avaliar-plano-servico`. Tasks: `/task:validar-conexao-outbound`,
`/task:pesquisar-prospects-outbound`, `/task:enriquecer-prospects-outbound`.
