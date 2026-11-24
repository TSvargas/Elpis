---
id: validar-conexao-places
version: v1
executor: human
mecanismo: scripts/comercial/locais.py
agents: [operador-outbound]
requires_tasks: []
kb_domains: [outbound]
effect: write
integrations: [google-maps-places]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Validar conexão Google Places

Confere titularidade, restrição da chave, quotas e uma leitura de custo zero do
projeto dedicado da Orison.

## Entradas

Evidência sanitizada do projeto, conta de faturamento, API habilitada, restrição
da chave à Places API (New), quotas, alerta e binding no projeto bws
`comercial-campo`. Escolha uma empresa pública conhecida para o teste.

## Pré-condições

Nobel executa o checklist de credenciamento em `~/dotfiles/docs/services.md`. O
condutor compara restrição e delegação antes de autorizar a primeira leitura.
Grant ou escopo incerto mantém PENDENTE. Registre a intenção e a amostra.

## Action Contract

- **Natureza:** escrita de engenharia local do contador e leitura externa.
- **Alvo e mudança:** gasto zero em IDs Only e uma tentativa local por método
  consultado. O credenciamento precede esta task.
- **Execution principal:** chave do projeto GCP dedicado, injetada por
  `secret-run`.
- **Right exigido:** READ da Places API (New) e EXECUTE do contador.
- **Risk tier:** LOW. Leitura unitária sob quota e máscara IDs Only.
- **Writeback externo:** sim, quota técnica. O SKU IDs Only tem tarifa zero.
- **Execução pelo tier:** Nobel prova o escopo da chave e executa ou autoriza a
  consulta delimitada após a conferência do condutor.
- **Side effects:** contagem local e quota de requisições do projeto.
- **Postcondition:** API retorna somente IDs e painel confirma projeto e método.
- **Audit:** guarde evidência sanitizada, operação, SKU e resultado da conexão.
- **Reconciliação:** confirme contador e painel antes de repetir falha ou
  resposta incerta. Se faltar evidência, mantenha o binding pendente.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

Execute `python3 scripts/comercial/locais.py uso` antes da primeira leitura. Na
raiz da Elpis, execute
`secret-run GOOGLE_MAPS_API_KEY -- python3 scripts/comercial/locais.py buscar 'EMPRESA, MUNICÍPIO UF'`.
Confirme um ID conhecido e valide o método Details com
`secret-run GOOGLE_MAPS_API_KEY -- python3 scripts/comercial/locais.py detalhar PLACE_ID`.
Compare o delta de uso por SKU com as tentativas e a evidência do projeto.

## Critérios de aceite

- [ ] Projeto, titularidade, restrições e quotas comprovados pelo titular.
- [ ] Saídas restritas a IDs e tentativas atribuídas ao SKU de cada método.
- [ ] Evidência sanitizada entregue ao Chief para o gate de ativação.

## Saída

Evidência de validação dos dois métodos ou impedimento concreto.
