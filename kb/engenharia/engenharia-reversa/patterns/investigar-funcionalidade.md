# Investigar uma funcionalidade

> **Propósito**: responder como uma funcionalidade opera, com o menor número de
> leituras e cada conclusão ligada a um registro.
>
> **Confiança**: 0.85
>
> **Fonte**: `SKILL.md`, `evidence-workflows.md` e `javascript-applications.md` da
> skill `reverse-engineer-anything` v42 (rea-agents 6.7.0)
>
> **Validado em**: 13-12-2026 (passos 2, 3, 5 e 6 executados no painel da Elpis;
> rastreio do passo 4 ainda não)

---

## Quando usar

- A pergunta é "como isto funciona", "para onde vai este dado" ou "o que mudou".
- O alvo está autorizado e a rota já foi escolhida.

---

## Implementação

1. **Perguntas antes de leituras.** Escreva de uma a cinco perguntas e, para cada
   uma, a evidência que a responderia. Pergunta que só a execução responde já
   nasce marcada.
2. **Visão geral curta.** Peça `detail: "summary"`. Guarde o
   `parent_evidence_id`: ele aponta para a análise completa, que fica na sessão.
3. **Páginas, não despejo.** Use `inspect_analysis_view` com a visão, o tipo e o
   limite da pergunta. Para JavaScript, `javascript-facts` com `where.kinds`
   (`endpoint`, `storage`, `ipc-channel`) vai direto ao ponto.
4. **Semente e rastreio.** Com um nome, rota ou canal conhecido, use
   `trace_application_feature` (JavaScript) ou `trace_feature` (nativo). Prefira
   uma direção por vez: rastreio amplo traz relações de contenção sem valor.
5. **Incógnitas na hora.** O que a estática não resolve vira `record_unknown`, com
   a operação que resolveria.
6. **Fechamento.** `export_evidence_bundle` para fora do repositório, depois
   `close_binary`. Uma análise de 158 KB de código gerou um pacote de 22 MB.
7. **Conferência.** `python3 scripts/engenharia/conferir-evidencia.py PACOTE
   --relatorio RELATORIO`.

### Parada

Pare quando cada pergunta estiver respondida, parcialmente respondida ou aberta
com incógnita registrada. Curiosidade fora das perguntas vira proposta, não
leitura.

---

## Configuração / Parâmetros

| Parâmetro | Padrão | Descrição |
| --------- | ------ | --------- |
| `detail` | `summary` | Reduz a entrega, não a análise |
| `source_paths` | vazio | Limita a análise a arquivos exatos; o resto fica desconhecido |
| `limit` | 20 a 64 | Linhas por página |
| `integrity_policy` | `fail` | `record-and-continue` só com a divergência citada no relatório |

---

## Exemplo de uso

Pergunta: "o painel da Elpis guarda algo no navegador?". A visão
`javascript-facts` com `kinds: ["endpoint", "storage"]` devolveu quatro fatos.
Dois são `localStorage` (`app.js:1820` e `app.js:1833`): o painel lê e grava o
tema. Se a gravação ocorre a cada troca de tema, a estática não diz.

---

## Ver também

- [Evidência e confiança](../concepts/evidencia-e-confianca.md)
- [Escolher a rota por alvo](escolher-rota-por-alvo.md)
