# Referência rápida de reuniões comerciais

> **Fonte**: decisões 2A e 4C de 19-11-2026 e 1A, 2A e 3A de 20-11-2026,
> registradas na [tech stack](../../../artefatos/tech-stack.yaml).

## Leitura e follow-up

Consulte gravações comerciais do titular da conta própria. Use o `recording_id`
da listagem e preserve o mesmo período no detalhe. O binding Fireflies exige
ativação pelo Chief. O Nobel gerencia a retenção no painel da conta.

Em reunião de cliente, a decisão 4C exige que o contrato preveja suboperação e
transferência internacional para o Fireflies e que haja consentimento dos
participantes no início. Para transcrição e resumo chegarem a agente em nuvem, o
contrato precisa prever IA com suboperadores. A conferência local usa os
endereços dos convites e o cadastro mantido após a assinatura.

| Classificação          | Condição no cadastro             | Detalhe |
| ---------------------- | -------------------------------- | ------- |
| `cliente-sem-clausula` | Há correspondência com `false`   | Recusa  |
| `cliente-com-clausula` | Há correspondência só com `true` | Libera  |
| `venda`                | Sem correspondência              | Libera  |

O endereço do titular fica fora da classificação. A próxima ação pode seguir
para o CRM conforme a autorização da task de registro. Transcrição e resumo
seguem pelo stdout do consumidor.
