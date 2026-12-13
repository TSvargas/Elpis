---
id: consolidar-achados
version: v1
executor: chief
perfil: padrao
mecanismo: scripts/engenharia/conferir-evidencia.py
agents: [operador-engenharia-reversa]
requires_tasks:
  - tasks/engenharia/engenharia-reversa/analisar-artefato.md
kb_domains: [engenharia-reversa]
effect: read
integrations: [rea-local]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Consolidar achados

Transforma evidência em relatório que responde às perguntas e pode ser conferido
por outra pessoa, sem o REA.

Origem: `kb/engenharia/engenharia-reversa/concepts/evidencia-e-confianca.md` e
formato do pacote exportado pelo rea-agents 6.7.0.

## Entradas

| Entrada | Origem | Obrigatória |
| --- | --- | --- |
| Delimitação e autorizações | `delimitar-alvo`, operador | sim |
| Pacote de evidência exportado | Tasks de análise e execução | sim |
| Respostas por pergunta | Tasks de análise e execução | sim |

## Execução

1. Conferir o pacote: `python3 scripts/engenharia/conferir-evidencia.py PACOTE`.
   Código diferente de 0: parar e devolver as falhas.
2. Escrever o relatório na pasta de trabalho, fora do repositório, na ordem da
   Saída. Começar pela resposta, não pelo método.
3. Escrever cada achado no formato que o script lê. A confiança declarada nunca
   passa da evidência citada.
4. Listar toda incógnita aberta pelo `unk_` e dizer o que a resolveria.
5. Conferir: `python3 scripts/engenharia/conferir-evidencia.py PACOTE --relatorio
   RELATORIO`. Corrigir o texto, nunca o pacote.
6. Reler o relatório contra o alvo: o script confere integridade e citação, não se
   a interpretação está certa.

## Critérios de aceite

- [ ] `conferir-evidencia.py` com `--relatorio` termina em código 0.
- [ ] Toda pergunta da delimitação tem resposta, resposta parcial ou incógnita.
- [ ] Sem segredo, dado pessoal nem trecho longo de código do alvo.
- [ ] Limites e motores ausentes aparecem no relatório.

## Saída

```markdown
# {Alvo}: {pergunta central}

## Resposta
{Uma resposta por pergunta, em uma a três frases, com o número do achado.}

## Achados
### A1 — {o que foi encontrado}
- **Confiança:** observed | derived | inferred
- **Evidência:** ev_{12 ou mais hexadecimais}, {arquivo e linha ou endereço}

{O que isso significa para a pergunta.}

## Incógnitas
- unk_{id} — {pergunta}; resolve com {operação ou motor}.

## Limites
{Alvo, SHA-256, versão do REA, cobertura, autorização e o que não foi feito.}
```

Na resposta ao operador: conclusão, paths do relatório e do pacote, incógnitas
que mudam a decisão.

## Falhas conhecidas

| Falha | Resposta |
| --- | --- |
| "acima da evidência citada" | Baixar a confiança ou citar a evidência certa |
| "conteúdo alterado" | Pacote editado ou truncado; exportar de novo da sessão |
| "vínculo quebrado" | Pacote parcial; exportar a sessão inteira |
