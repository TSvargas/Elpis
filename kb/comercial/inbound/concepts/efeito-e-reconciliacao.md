# Efeito e reconciliação

> **Propósito**: distinguir preparação, veiculação e resultado incerto.
>
> **Confiança**: 0.80 — ajuda local e decisão; sem execução remota.
>
> **Fonte**: Meta Ads CLI 1.1.0; padrões do repositório anterior analisados, não copiados;
> Nobel, 10-11-2026.
>
> **Validado em**: 10-11-2026, documental.

## Pausado é estado remoto

Criar PAUSED já altera a conta, mesmo sem veicular. O default da CLI pode ser
sobrescrito por ACTIVE; pedir PAUSED explicitamente não substitui readback.
Biblioteca de criativos não tem o mesmo estado de campanha. Uma criação nunca é
autorizada apenas porque não gasta imediatamente.

O rascunho descrito pelo MCP da conta de cliente externo depende de tool e usuário. Não existe
paridade presumida entre MCP e CLI. Edição de orçamento, status ou segmentação
em entidade ativa pode ter efeito imediato; seu aval delimita ids, valores,
moeda, nível e duração. Pausar não desfaz gasto ou exposição ocorridos.

## Reconciliação precede repetição

Registrar a intenção antes da primeira mutação. Após cada resposta, ler a
entidade e comparar os campos relevantes com o plano. Em timeout ou erro 5xx,
consultar existência e estado; erro de transporte não comprova ausência. Sem
evidência inequívoca, marcar INDETERMINADO e devolver ao Nobel. Não repetir
create nem compensar por delete; exclusão permanece fora do escopo.

Comparação deve usar dados estruturados e mecanismo determinístico disponível.
Não há script de reconciliação remota validado nesta rodada. Enquanto faltar
mecanismo ou leitura suficiente, execução delegada não passa no gate; devolver
para verificação humana, sem declarar equivalência por narrativa do modelo.

## Decisões separadas

Plano, preparação e ativação têm efeitos diferentes. Aval de preparação não
autoriza publicação. Aval de mídia paga não autoriza capturar listas de
clientes, mudar datasets, consentimentos, billing ou administração. Gasto exige
teto e critério de parada, sem assumir que orçamento diário é teto absoluto de
débito.
