---
id: configurar-vps
version: v1
executor: worker
perfil: padrao
agents: [operador-deploy]
requires_tasks: [tasks/engenharia/infraestrutura/validar-conexao-infraestrutura.md]
kb_domains: [infraestrutura]
effect: write
integrations: [hostinger-conta]
artifact-classification:
  role: Tooling/Deployment
  scope: Shared Orison Mechanism
  lifecycle: Orison Shared Lifecycle
---

# Configurar VPS

Prepara VPS já comprada para acesso e proteção; deploy de software pertence a
`engenharia/deployment`. Roteiro documental, sujeito a conferência no primeiro
uso real.

## Entradas

Identificador da VPS comprada, Ubuntu LTS e data center no Brasil disponíveis,
hostname, chave SSH pública do Nobel, regras SSH/HTTP/HTTPS, script de
pós-instalação revisado, escolha de Monarx, destino do audit e concessões.

## Pré-condições

Ceiling DENTRO e conexão validada; compra feita pelo Nobel. Antes da primeira
mutação registrar alvo, parâmetros e concessão específica do Nobel para cada
operação reservada desta execução, incluindo setup, hostname, chave, firewall,
script, Monarx quando usado e snapshot. Sem concessões ou dados suficientes,
parar. Não ler credenciais ou arquivos de sessão. Conferir ajuda e efeitos da
versão instalada; não usar opções que exponham credenciais.

## Action Contract

- **Natureza:** escrita externa de engenharia via integração.
- **Alvo e mudança:** VPS identificada, de recém-comprada para configurada e
  protegida; snapshot poderá substituir o anterior.
- **Execution principal:** Nobel pela sessão delegada.
- **Right exigido:** EXECUTE com concessões específicas por operação reservada.
- **Risk tier:** HIGH: alterações de acesso e segurança têm alcance remoto e
  reversibilidade limitada; snapshot anterior pode ser sobrescrito.
- **Writeback externo:** sim; tier HIGH inclui o efeito remoto.
- **Execução pelo tier:** Nobel decide; execução delegada apenas com concessão
  explícita para cada operação.
- **Side effects:** alterações de acesso, firewall, dados e snapshot da VM.
- **Postcondition:** estado, chave pública, regras e snapshot conferidos por
  leitura de volta; ações assíncronas concluídas.
- **Audit:** registrar concessões, alvo, passos, IDs de ações e estados no
  workspace autorizado, sem segredos.
- **Reconciliação:** ler estado remoto e consultar `vps actions get` antes de
  repetir; divergência ou resultado desconhecido interrompe e é devolvido.

Linguagem: write-back e Audit são CANDIDATO no Léxico.

## Execução

1. Identificar a VM e consultar catálogo de templates e data centers. Verificar
   Ubuntu LTS e região Brasil disponíveis; não inventar IDs.
2. Com concessão específica, executar `vps virtual-machines setup` com os IDs
   escolhidos e opções autorizadas para hostname, chave pública, script e Monarx
   quando aplicáveis. Conferir ajuda: setup aceita esses parâmetros. Não passar
   senha nem ler a senha gerada. Consultar `vps actions get` para cada ação
   assíncrona até conclusão, respeitando 429 e `Retry-After`.
3. Com concessão específica para cada operação necessária, ajustar hostname e
   chave pública se não aplicados no setup; criar, configurar e ativar firewall
   apenas com SSH, HTTP e HTTPS. Conferir regras e aplicação à VM por leitura.
4. Com concessão específica, criar snapshot após setup e proteção; há um por VM
   e o novo substitui o anterior. Consultar a ação e ler de volta o estado.
5. Em erro ou timeout, consultar o estado e a ação antes de qualquer tentativa;
   não repetir mutação de resultado incerto. Não comprar nem fazer deploy.

## Critérios de aceite

- [ ] Concessões por operação e VM identificada registradas antes da mutação.
- [ ] Setup, acesso, firewall, script e opção Monarx conferidos por leitura.
- [ ] Snapshot e ações assíncronas conferidos ou pendência registrada.

## Saída

Relatório sanitizado no workspace autorizado com parâmetros não secretos,
concessões, ações, leituras de volta e pendências. Validade restrita à VM e ao
estado observados.
