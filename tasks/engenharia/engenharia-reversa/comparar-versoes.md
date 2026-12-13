---
id: comparar-versoes
version: v1
executor: worker
perfil: padrao
mecanismo: scripts/engenharia/identificar-alvo.py
agents: [operador-engenharia-reversa]
requires_tasks:
  - tasks/engenharia/engenharia-reversa/delimitar-alvo.md
kb_domains: [engenharia-reversa]
effect: read
integrations: [rea-local]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Comparar versões

Mostra o que mudou entre duas versões do mesmo software, separando mudança de
artefato de mudança de comportamento.

Origem: skill `reverse-engineer-anything` v42 do rea-agents 6.7.0 e
`kb/engenharia/engenharia-reversa/concepts/evidencia-e-confianca.md`.

## Entradas

| Entrada | Origem | Obrigatória |
| --- | --- | --- |
| Versão anterior e versão nova, com SHA-256 | `delimitar-alvo` | sim |
| Autorização do alvo nas duas versões | Operador | sim |
| Pergunta sobre a mudança | Operador | sim |

## Execução

1. Rodar `python3 scripts/engenharia/identificar-alvo.py` nas duas. SHA-256 igual:
   encerrar, não houve mudança. Formatos diferentes: devolver antes de comparar.
2. Analisar cada lado com a mesma rota e os mesmos parâmetros. Diferença de
   limite entre os lados vira mudança falsa.
3. Comparar pela operação do formato:
   - JavaScript: `mcp__rea__compare_application_versions`;
   - .NET: `mcp__rea__compare_managed_members`;
   - pacote: `mcp__rea__compare_artifacts`.
   Em JavaScript, passar os dois lados como `retained-evidence` com o
   `parent_evidence_id` de cada análise. O resultado não tem resumo: exportar e
   filtrar por `status` e `node_kind`, sem ler inteiro.
4. Declarar a confiança que o registro traz. Comparação de JavaScript sai como
   `inferred`; para afirmar `derived`, citar também a análise do lado em que o
   item aparece. Conferir a cobertura dos dois lados. Item ausente em lado parcial é
   "não encontrado", nunca "removido".
5. Separar renomeação provável de remoção mais inclusão, com a base do pareamento.
6. Se a pergunta for sobre comportamento, listar o cenário igual nas duas versões
   que a responderia e devolver para autorização em `observar-execucao`.
7. Exportar o pacote e fechar a sessão.

## Critérios de aceite

- [ ] SHA-256 das duas versões e parâmetros iguais registrados.
- [ ] Cada mudança tem ID de evidência e tipo: incluído, removido, alterado ou
      não pareado.
- [ ] Nenhuma mudança de artefato foi descrita como mudança de comportamento.
- [ ] Itens ambíguos listados, não escolhidos.

## Saída

Tabela de mudanças que respondem à pergunta, itens não pareados, cobertura de
cada lado, incógnitas e path do pacote.

## Falhas conhecidas

| Falha | Resposta |
| --- | --- |
| Código minificado muda todos os nomes | Parear por estrutura; citar a confiança do pareamento |
| Um lado sem motor disponível | Não comparar; devolver o motor ausente |
| Milhares de mudanças | Filtrar pela pergunta; o resto fica no pacote |
| Incógnita que ninguém registrou | A comparação abre uma para os itens não pareados; citá-la no relatório |
