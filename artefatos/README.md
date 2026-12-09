# Artefatos

Artefatos de processo e governança da Elpis.

## Documento: [diretriz-de-criacao.md](diretriz-de-criacao.md)

**Conteúdo:** O que cada necessidade vira (KB, script, task, workflow, agente,
skill, command, integração), a ordem de criação, proveniência e ciclo de vida

## Documento: [registro-de-ativos.md](registro-de-ativos.md)

**Conteúdo:** Log append-only das capacidades criadas, atualizadas e
depreciadas, com origem, escopo e teste de cada unidade promovida

## Documento: [tech-stack.yaml](tech-stack.yaml)

**Conteúdo:** Tech Stack Orison: softwares por área da Nova Orison, com papel,
interface (CLI, MCP, API ou app), plano, estado na Elpis e a fila das próximas
abstrações. Aponta para os planos e os bindings; não os duplica

## Pasta: `templates/`

**Conteúdo:** Moldes de agente e de command. Os demais moldes vivem perto do que
geram: KB em `kb/_template/`, task em `tasks/_template/`, workflow em
`workflows/template/` e DEFINE em `workflows/template/define/`

## Pasta: `contracts/`

**Conteúdo:** `WORKFLOW_CONTRACTS.yaml`: regras comuns a todos os workflows,
estado de retomada e contratos de handoff entre eles.
`INTEGRATION_CONTRACTS.yaml`: registro das integrações (MCP, CLI, API) que as
tasks declaram em `integrations`

## Pasta: `ativos/`

**Conteúdo:** Trabalho em andamento, por projeto ou cliente

[Pesquisa Elpis como Dark Factory](ativos/dark-factory/README.md): retomada do
estudo de novembro, mapa de `study/`, referências públicas e cruzamento com
operações da Orison e dos clientes, instanciações, separação fábrica/produto,
saúde do harness contra context rot e doc rot e programa de promoção. Material
de pesquisa para Chiefs; não constitui capacidade promovida nem autorização de
execução.

## Pasta: `arquivo/`

**Conteúdo:** Artefatos concluídos ou substituídos e ativos depreciados,
mantidos para referência

Moldes são referência, nunca trabalho em andamento. Projeções Codex não são
escritas à mão: são geradas por `.codex/tools/`.

## Pasta: `temporarios/`

Dossiês em uso de abstração de CLIs, separados em `bruta/` e `anotacoes/`. Após
incorporação aceita, `encerrar-abstracao-cli` remove o dossiê por manifesto,
hashes e gates. A limpeza integra `abstrair-cli`; não arquivar a captura em
outra pasta. O registro de ativos preserva proveniência compacta. Contratos,
moldes e registros duráveis não entram nessa limpeza.

## Princípios dos moldes

Os ativos gerados por estes moldes rodam em modelos de fronteira (Claude Opus
5.5 no Claude Code, GPT-6 Astra no Codex). Prompts escritos para modelos antigos
carregam compensações que esses modelos não precisam e que pioram o resultado.
Ao preencher um molde:

1. **Subtraia primeiro.** Escreva o que define o trabalho — objetivo, contexto,
   regras de domínio, limites reais, contrato de saída. Corte o que só ensina um
   modelo fraco a trabalhar. O teste: a instrução restringe o que o trabalho é,
   ou como um modelo fraco deveria fazê-lo? Só a primeira fica.
2. **Profundidade é configuração, não texto.** Nada de "pense passo a passo",
   "seja extremamente minucioso" ou pedidos para mostrar o raciocínio na
   resposta. Quanto o modelo pensa é definido por effort / `reasoning.effort` no
   runtime. Cobertura concreta ("revise cada endpoint do fluxo de pagamento") é
   conteúdo e fica.
3. **Uma regra, uma vez.** Sem repetir a mesma instrução em seções diferentes,
   sem maiúsculas de ênfase, sem "NUNCA/SEMPRE" decorativos. Ênfase só para
   limite real.
4. **Formato rígido só com consumidor.** Estrutura fixa de saída apenas quando
   um parser, uma task, um workflow ou outro agente a consome. No resto,
   prioridades em prosa.
5. **Perguntar só quando muda o resultado.** O agente infere intenção e escopo
   do pedido e do contexto, declara a premissa e segue. Pergunta apenas quando a
   resposta altera materialmente o output. Ações arriscadas, irreversíveis,
   externas ou financeiras exigem confirmação.
6. **Evidência separada de inferência.** Afirmar como fato só o que foi
   verificado em fonte aberta na sessão, citando a fonte. Destilar a fonte,
   nunca copiar verbatim.
7. **Padrões nomeados, não adjetivos.** "Não use jargão de consultoria nem
   promessas sem número" funciona; "seja profissional" não.
8. **O menor texto que cobre o trabalho.** Comece mínimo, rode em casos reais,
   observe onde falha e só então acrescente instrução cirúrgica para a falha
   observada.
9. **Portável.** O corpo do ativo roda em Claude Code e Codex. Campos
   específicos de runtime ficam no frontmatter e são convertidos por
   `.codex/tools/`.
10. **Execução sem supervisão declara término.** Agente ou workflow que roda sem
    operador presente (subagente em loop, pipeline) declara uma condição
    objetiva de conclusão e o que entrega ao final.

Planos e quotas publicados, declaração da Orison e lacunas ficam no catálogo
`contracts/PLANOS_SERVICOS.yaml`. Ele é durável e atualizado por delta;
inventários e simulações consumidas continuam temporários. Não guarda segredos
nem equivale a telemetria da conta.
