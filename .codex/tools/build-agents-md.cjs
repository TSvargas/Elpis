#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..', '..');
const source = path.join(repoRoot, '.claude', 'CLAUDE.md');
const target = path.join(repoRoot, 'AGENTS.md');

let content = fs.readFileSync(source, 'utf8');

// A seção RTK em .claude/CLAUDE.md é Claude-flavored (hook PreToolUse duro,
// automático). O Codex integra o RTK de outra forma (best-effort, via
// ~/.codex/RTK.md), então trocamos a seção inteira pela versão Codex. Ancorada
// ao fim do documento porque RTK é a última seção do CLAUDE.md.
const RTK_CODEX_SECTION = [
  '## RTK — Compressão de Output (Rust Token Killer)',
  '',
  'RTK está configurado para o **Codex** via `~/.codex/RTK.md` (referenciado no `AGENTS.md` global do Codex). Diferente do Claude Code (hook duro, automático), no Codex a economia é **best-effort**: prefixe comandos de shell com `rtk` — `rtk git status`, `rtk npm test`, `rtk grep ...` — para comprimir a saída (~60-90%) antes de entrar no contexto.',
  '',
  '- `rtk gain` mostra a economia · `rtk proxy <cmd>` executa sem compressão (debug).',
  '- Escopo global (escopo-usuário) — vale para esta e todas as codebases da Orison; sem config versionada no repo.',
  '- **Governança preservada:** mesmo com `rtk`, `git push` / `gh pr create` / `gh pr merge` seguem exclusivos do `@devops` (Constitution Art. II).',
  '',
].join('\n');

content = content.replace(/## RTK — Compressão de Output[\s\S]*$/, RTK_CODEX_SECTION);

content = content
  .replace(/^# Elpis — Instruções Operacionais/m, '# Elpis - Instrucoes Operacionais para Codex')
  .replace(/\.claude\/commands\/AIOX\//g, '.claude/commands/AIOX/ (engine primaria Claude; espelho em .codex/commands/AIOX/)')
  .replace(/\.claude\/skills\/AIOX\//g, '.claude/skills/AIOX/ (engine primaria Claude; espelho em .codex/skills/AIOX/)')
  .replace(/\.claude\/hooks\//g, '.codex/hooks/ (espelho de .claude/hooks/)')
  .replace(/artefatos\/   \.claude\/agents\/\{conteúdo\}\n   \.claude\/commands\/\{depto\}\/   \.claude\/skills\/\{nome\}\//g, 'artefatos/   .claude/agents/{conteudo}   .codex/agents/{conteudo}\n   .claude/commands/{depto}/   .codex/commands/{depto}/\n   .codex/skills/{nome}/')
  .replace(/`\.claude\/agents\/\{depto\}-\{papel\}\.md`/g, '`.claude/agents/{depto}-{papel}.md` e `.codex/agents/{depto}-{papel}.toml`')
  .replace(/`\.claude\/skills\/\{nome\}\/SKILL\.md`/g, '`.codex/skills/{nome}/SKILL.md`')
  .replace(/\| Skills \| `\.codex\/skills\/\{nome\}\/SKILL\.md` \| Spec canônica agentskills\.io\. Sem prefixo departamental\. \|/g, '| Skills | `.codex/skills/{nome}/SKILL.md` | Espelho/auditoria das skills Claude. Sem prefixo departamental. |\n| Codex Skills nativas | `.agents/skills/{nome}/SKILL.md` | Path oficial repo-scoped do Codex; `elpis-runtime` e a skill canônica do harness. |')
  .replace(/`\.claude\/commands\/\{depto\}\/\{verbo\}\.md`/g, '`.codex/commands/{depto}/{verbo}.md` (espelho) e `.codex/prompts/{depto}-{verbo}.md` (compatibilidade CODEX_HOME)')
  .replace(/Qualquer `\.md` ali vira slash command\./g, 'No Codex, `.codex/commands/` e um espelho; prompts achatados em `.codex/prompts/` funcionam apenas quando `CODEX_HOME=$(pwd)/.codex`.')
  .replace(/\*\*Criar agente:\*\* `\/connections:criar-agente`\. \*\*Criar KB:\*\* `\/connections:criar-kb`\. São commands diretos \(Variante C — ativam o elpisArk apontando ao workflow\)\./g, '**Criar agente:** `/connections:criar-agente`. **Criar KB:** `/connections:criar-kb`. **Criar task:** `/connections:criar-task`. **Criar workflow:** `/connections:criar-workflow`. São commands diretos no Claude Code (Variante C — ativam o elpisArk apontando ao workflow). No Codex, use os equivalentes `/prompts:connections-criar-*` ou `$elpis-runtime`.')
  .replace(/\*\*Criar task, criar workflow, atualizar KB, atualizar agente, rotear:\*\* \*\*não têm command\*\* — são conduzidos pelo elpisArk como parte de operação maior\. Acione pedindo ao elpisArk \(`\/connections:ark`\), não por `\/`\./g, '**Atualizar KB, atualizar agente, atualizar task, atualizar workflow e rotear:** são conduzidos pelo elpisArk como parte de operação maior. Acione pedindo ao elpisArk (`/connections:ark`) ou via `$elpis-runtime`; no Codex os prompts derivados existem para compatibilidade/auditoria, não como redefinição de autoridade.')
  .replace(/\*\*Distrito \(ao criar task ou workflow\):\*\* decidir se o ativo é \*\*ponto de entrada\*\* \(uso diário → ganha command Variante C → vira `\/\{depto\}:\{verbo\}`\) ou \*\*interno\*\* \(conduzido pelo elpisArk → sem command\)\. Só vira `\/` o que é gesto de rotina do operador\./g, '**Distrito (ao criar task ou workflow):** decidir se o ativo é **ponto de entrada** (uso diário → ganha command Claude Variante C → vira `/{depto}:{verbo}`) ou **interno** (conduzido pelo elpisArk → sem command Claude). Só vira `/` o que é gesto de rotina do operador. A camada Codex é derivada: tasks/workflows internos ainda podem ganhar `/prompts:*` para paridade e operação direta, sem virar command Claude.')
  .replace(/@\.claude\/rules\//g, '@.codex/rules/');

const header = [
  '<!--',
  '  Generated from .claude/CLAUDE.md for Codex.',
  '  Canonical Claude runtime files stay in .claude/. Codex-native project',
  '  configuration and Elpis skill mirrors live in .codex/,',
  '  and this root AGENTS.md is the file Codex auto-loads for repository guidance.',
  '-->',
  '',
].join('\n');

const codexNotes = [
  '',
  '---',
  '',
  '## Codex Runtime Mapping',
  '',
  '- `AGENTS.md` at repo root is the Codex entrypoint for durable project guidance.',
  '- `.codex/config.toml` configures the project-scoped Codex session once the repo is trusted.',
  '- `.codex/agents/*.toml` contains custom Codex subagents migrated from `.claude/agents/*.md`.',
  '- `.codex/skills/` is a complete mirror of `.claude/skills/` for auditability and packaging.',
  '- `.agents/skills/` contains native repo-scoped Codex skills that Codex can discover directly.',
  '- `.codex/commands/` mirrors `.claude/commands/`; `.codex/prompts/` contains flattened compatibility prompts for agents, commands, tasks, and workflows in `CODEX_HOME=$(pwd)/.codex` sessions.',
  '- `.codex/tools/audit-codex-parity.cjs` verifies that every Claude command/agent and every Orison task/workflow has its expected Codex surface.',
  '- `.codex/hooks.json` registers Codex hooks. Hooks are loaded only after the project `.codex/` layer is trusted.',
  '',
  'Codex does not execute Claude-only frontmatter fields. When an old instruction references a Claude-only feature, prefer the Codex-native equivalent above.',
  '',
].join('\n');

fs.writeFileSync(target, `${header}${content}${codexNotes}`);
