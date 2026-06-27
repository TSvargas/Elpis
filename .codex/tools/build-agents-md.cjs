#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..', '..');
const source = path.join(repoRoot, '.claude', 'CLAUDE.md');
const target = path.join(repoRoot, 'AGENTS.md');

let content = fs.readFileSync(source, 'utf8');

content = content
  .replace(/^# Elpis — Instruções Operacionais/m, '# Elpis - Instrucoes Operacionais para Codex')
  .replace(/\.claude\/commands\/AIOX\//g, '.claude/commands/AIOX/ (engine primaria Claude; espelho em .codex/commands/AIOX/)')
  .replace(/\.claude\/skills\/AIOX\//g, '.claude/skills/AIOX/ (engine primaria Claude; espelho em .codex/skills/AIOX/)')
  .replace(/\.claude\/hooks\//g, '.codex/hooks/ (espelho de .claude/hooks/)')
  .replace(/artefatos\/   \.claude\/agents\/\{conteúdo\}\n   \.claude\/commands\/\{depto\}\/   \.claude\/skills\/\{nome\}\//g, 'artefatos/   .claude/agents/{conteudo}   .codex/agents/{conteudo}\n   .claude/commands/{depto}/   .codex/commands/{depto}/\n   .agents/skills/{nome}/   .codex/skills/{nome}/')
  .replace(/`\.claude\/agents\/\{depto\}-\{papel\}\.md`/g, '`.claude/agents/{depto}-{papel}.md` e `.codex/agents/{depto}-{papel}.toml`')
  .replace(/`\.claude\/skills\/\{nome\}\/SKILL\.md`/g, '`.agents/skills/{nome}/SKILL.md` (descoberta Codex) e `.codex/skills/{nome}/SKILL.md` (espelho)')
  .replace(/`\.claude\/commands\/\{depto\}\/\{verbo\}\.md`/g, '`.codex/commands/{depto}/{verbo}.md` (espelho) e `.codex/prompts/{depto}-{verbo}.md` (compatibilidade CODEX_HOME)')
  .replace(/Qualquer `\.md` ali vira slash command\./g, 'No Codex, `.codex/commands/` e um espelho; prompts achatados em `.codex/prompts/` funcionam apenas quando `CODEX_HOME=$(pwd)/.codex`.')
  .replace(/@\.claude\/rules\//g, '@.codex/rules/');

const header = [
  '<!--',
  '  Generated from .claude/CLAUDE.md for Codex.',
  '  Canonical Claude runtime files stay in .claude/. Codex-native project',
  '  configuration lives in .codex/, repo-scoped skills in .agents/skills/,',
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
  '- `.agents/skills/*/SKILL.md` is the repo-scoped skill location that Codex discovers natively.',
  '- `.codex/skills/` is a complete mirror of `.claude/skills/` for auditability and packaging.',
  '- `.codex/commands/` mirrors `.claude/commands/`; `.codex/prompts/` contains flattened compatibility prompts for `CODEX_HOME=$(pwd)/.codex` sessions.',
  '- `.codex/hooks.json` registers Codex hooks. Hooks are loaded only after the project `.codex/` layer is trusted.',
  '',
  'Codex does not execute Claude-only frontmatter fields. When an old instruction references a Claude-only feature, prefer the Codex-native equivalent above.',
  '',
].join('\n');

fs.writeFileSync(target, `${header}${content}${codexNotes}`);
