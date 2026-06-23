---
# ─── TASK DEFINITION ─────────────────────────────────────────────────────────

```yaml
task: rotearDemanda()
# assinatura invocável — id no Metadata: connections-rotear-demanda (kebab); arquivo em tasks/connections/rotear-demanda.md

responsavel: elpisArk
# Orquestrador-raiz. Campo informacional — não restringe acesso.

departamento: connections

atomic_layer: Config
# Config → decisão de roteamento/orquestração; não produz artefato de negócio

elicit: true
# true → requer clarificação da demanda antes de rotear (ver Elicitação nos Passos).
# Conecta com a seção "Elicitação de Contexto" do elpisArk: o agente faz as
# perguntas; esta task sinaliza que elas são obrigatórias quando a demanda é ambígua.

# ─── INPUTS ───────────────────────────────────────────────────────────────────

inputs:
  - campo: demanda
    tipo: string
    origem: User Input
    obrigatorio: true
    descricao: A demanda recebida — o que o usuário pediu, em texto livre
    validacao: não vazio

  - campo: contexto-departamento
    tipo: string
    origem: User Input
    obrigatorio: false
    descricao: Departamento indicado pelo usuário, se houver (tatico|aquisicao|projetos|controladoria|connections)
    validacao: se presente, deve ser um departamento válido

# ─── OUTPUTS ──────────────────────────────────────────────────────────────────

outputs:
  - campo: decisao-roteamento
    tipo: object
    destino: Console
    persistido: false
    descricao: "Decisão estruturada: {demanda, tipo, executor-alvo, estado, saida}"

  - campo: registro-decisao
    tipo: object
    destino: Agente
    persistido: true
    descricao: "Registro auditável da decisão com justificativa I/O/C/R, repassado ao workflow"

  - campo: sucesso
    tipo: boolean
    destino: Return value
    persistido: false
    descricao: Sucesso ou falha do roteamento
```

---

## Pre-Conditions

O que deve ser verdade **antes** de executar.

```yaml
pre-conditions:
  - [ ] A KB de roteamento existe e está acessível
    blocker: true
    validacao: "kb/roteamento/index.md existe e kb/_index.yaml registra o domínio 'roteamento'"
    error_message: "Pre-condição falhou: KB de roteamento não encontrada"

  - [ ] A demanda foi fornecida e não está vazia
    blocker: true
    validacao: "campo 'demanda' presente e não vazio"
    error_message: "Pre-condição falhou: nenhuma demanda para rotear"
```

---

## Post-Conditions

O que deve ser verdade **depois** de executar com sucesso.

```yaml
post-conditions:
  - [ ] Uma decisão de roteamento foi produzida (delegar | hold | executor temporário)
    blocker: true
    validacao: "decisao-roteamento contém executor-alvo, estado e saida"
    error_message: "Post-condição falhou: nenhuma decisão de executor produzida"

  - [ ] A decisão foi registrada de forma auditável
    blocker: true
    validacao: "registro-decisao contém demanda, alvo, estado, saida e justificativa I/O/C/R"
    error_message: "Post-condição falhou: decisão não registrada"
```

---

## Critérios de Aceite

Checklist pass/fail que define quando a task está **concluída**. Referência leve
ao DEFINE — apenas critérios de conclusão verificáveis.

```yaml
acceptance-criteria:
  - [ ] A demanda foi classificada por tipo (linha da tabela de roteamento)
    blocker: true
    validacao: "tipo da demanda casado com uma linha de patterns/tabela-de-roteamento.md"
    error_message: "Critério não atendido: demanda não classificada"

  - [ ] A saída escolhida é coerente com o estado do executor-alvo
    blocker: true
    validacao: "estado 🟢 → delega; estado 🔴 → hold ou executor temporário"
    error_message: "Critério não atendido: saída incoerente com o estado do alvo"

  - [ ] Nenhuma operação de autoridade negativa foi executada
    blocker: true
    validacao: "a decisão não inclui push/PR/execução de domínio pela raiz"
    error_message: "Critério não atendido: violação de autoridade negativa"

  - [ ] Pontos de migração marcados quando a saída é hold
    blocker: false
    validacao: "hold registra dívida do executor da 2ª camada"
    error_message: "Aviso: hold sem marcar dívida da 2ª camada"
```

---

## Passos de Implementação

### Elicitação Obrigatória

Fazer estas perguntas ANTES de rotear, quando a demanda é ambígua. Conecta com a
seção "Elicitação de Contexto" do elpisArk (as 3 perguntas obrigatórias do agente).

```
ELICIT: Clarificação da Demanda

1. Esta demanda é execução de domínio (precisa de especialista) ou orquestração (rotear/conduzir)?
   → Domínio | Orquestração

2. A demanda é de um único departamento ou cruza departamentos?
   → Único (qual?) | Cross-departamento

3. Há urgência ou irreversibilidade na execução a jusante?
   → Sim (sobe para CRITICAL) | Não
```

Critério de suficiência: com as 3 respostas, classificar e rotear sem aguardar mais
input. Se `contexto-departamento` já veio no input e a natureza é clara, pular 1 e 2.

### Passo 1: Scan da KB de roteamento

Ler `kb/roteamento/index.md` (varrer headings) e consultar `kb/_index.yaml` para o
confidence dos artefatos antes de abrir. Carregar `quick-reference.md` para casos
comuns; `patterns/tabela-de-roteamento.md` para o mapeamento completo.

**Saída esperada:** Tabela de roteamento em contexto, confidence conhecido.

### Passo 2: Classificar a demanda

Casar a demanda com uma linha da tabela (tipo → departamento → executor-alvo). Se
ambíguo após elicitação, consulta pontual ao Notion (`mcp__claude_ai_Notion__notion-search`,
máx. 1 call) para confirmar o dono.

**Condição:** consulta externa apenas se a KB for insuficiente.

**Saída esperada:** Tipo da demanda + executor-alvo + estado atual (🟢 ativo | 🔴 hold).

### Passo 3: Decidir a saída

Aplicar o modelo de `concepts/decisao-de-delegacao.md`:
- estado 🟢 ativo → **delegar** ao alvo;
- estado 🔴 sem executor temporário → **hold** (raiz executa, marca dívida);
- estado 🔴 com executor temporário → **executor temporário** (registra que é temporário).
Verificar `concepts/regra-de-autoridade.md`: se for autoridade negativa, recusar.

**Saída esperada:** `decisao-roteamento` = {demanda, tipo, executor-alvo, estado, saida}.

### Passo 4: Registrar a decisão

Compor `registro-decisao` com a justificativa I/O/C/R (Input, Output, Custo, Retorno)
e os pontos de migração quando a saída é hold. Repassar ao workflow.

**Saída esperada:** `registro-decisao` persistido, auditável.

---

## Error Handling

**Estratégia:** `abort`

**Erros comuns:**

| Erro | Causa | Resolução |
|------|-------|-----------|
| Demanda não classificável | Tipo não casa com nenhuma linha da tabela | Elicitar de novo; se persistir, pedir ao usuário a classificação |
| Executor-alvo em estado indefinido | Tabela ambígua sobre o alvo | Tratar como hold e marcar dívida |
| Conflito KB/Notion sobre o dono | Registry e documentação divergem | Apresentar as duas posições, usuário decide |
| Demanda é autoridade negativa | Pedido de push/PR | Recusar, redirecionar ao executor de autoridade |

---

## Metadata

```yaml
task: connections-rotear-demanda
version: 1.0.0

agents:
  - elpisArk

dependencies:
  tasks: []
  # tasks que devem rodar ANTES desta (pré-requisitos) — semântica distinta do
  # dependencies.tasks do agente, que lista capacidades.
  # Vazio: rotear-demanda é a primeira da cadeia (não tem pré-requisito).
  kb:
    - roteamento

tags:
  - roteamento
  - orquestracao
  - delegacao

created_at: 2026-06-14
updated_at: 2026-06-14
```
