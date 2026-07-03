#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..', '..');
const sourceDir = path.join(repoRoot, '.claude', 'agents');
const targetDir = path.join(repoRoot, '.codex', 'agents');
const promptTargetDir = path.join(repoRoot, '.codex', 'prompts');

function parseFrontmatter(raw) {
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  if (!match) return [{}, raw];
  const yaml = match[1];
  const body = match[2];
  const meta = {};
  let currentKey = null;
  let block = [];

  for (const line of yaml.split(/\r?\n/)) {
    const keyValue = line.match(/^([A-Za-z0-9_-]+):(?:\s*(.*))?$/);
    if (keyValue) {
      if (currentKey) {
        meta[currentKey] = block.join('\n').replace(/\n$/, '');
        block = [];
      }
      currentKey = null;
      const [, key, value = ''] = keyValue;
      if (value === '|') {
        currentKey = key;
      } else {
        meta[key] = value.trim();
      }
      continue;
    }

    if (currentKey) {
      block.push(line.replace(/^  /, ''));
    }
  }

  if (currentKey) meta[currentKey] = block.join('\n').replace(/\n$/, '');
  return [meta, body.trim()];
}

function tomlString(value) {
  return JSON.stringify(String(value ?? ''));
}

function tomlMultiline(value) {
  return `'''\n${String(value ?? '').replace(/'''/g, "''' + \"'''\" + '''")}\n'''`;
}

function writeTextIfChanged(target, content) {
  if (fs.existsSync(target) && fs.readFileSync(target, 'utf8') === content) return;
  fs.writeFileSync(target, content);
}

function promptSlugForAgent(file) {
  return path.basename(file, '.md').toLowerCase();
}

function writeAgentPrompt(file, meta) {
  const slug = promptSlugForAgent(file);
  const name = meta.name || path.basename(file, '.md');
  const description = meta.description || `${name} migrated from Claude Code.`;
  const agentPath = `.claude/agents/${file}`;
  const codexAgentPath = `.codex/agents/${path.basename(file, '.md')}.toml`;
  const prompt = [
    '---',
    `description: ${JSON.stringify(`Ativa o agente Orison ${name}`)}`,
    'argument-hint: "$ARGUMENTS"',
    '---',
    '',
    `# Agent ${name}`,
    '',
    `Ative o agente \`${name}\` no fluxo atual usando \`${agentPath}\` como fonte canônica.`,
    '',
    '## Contexto do agente',
    '',
    description.trim(),
    '',
    '## Ativação',
    '',
    `1. Leia \`${agentPath}\` antes de executar comportamento especializado do agente.`,
    `2. Se a intenção for delegação/subagent Codex, use \`${codexAgentPath}\` como configuração nativa do subagente.`,
    '3. Se a intenção for apenas continuar no thread atual, incorpore a persona, responsabilidades, KB policy e handoff rules do agente sem spawnar subagente.',
    '4. Preserve limites de engine: instruções Claude-only no frontmatter não são executáveis no Codex; traduza para a superfície Codex disponível.',
    '5. Use os argumentos do operador como demanda específica:',
    '',
    '```text',
    '$ARGUMENTS',
    '```',
    '',
  ].join('\n');

  writeTextIfChanged(path.join(promptTargetDir, `${slug}-agent.md`), prompt);
}

function modelForClaude(value) {
  const model = String(value || '').toLowerCase();
  if (model === 'opus') return 'gpt-5.5';
  if (model === 'sonnet') return 'gpt-5.4';
  if (model === 'haiku') return 'gpt-5.4-mini';
  return '';
}

function reasoningForClaude(value) {
  const model = String(value || '').toLowerCase();
  if (model === 'opus') return 'high';
  if (model === 'sonnet') return 'medium';
  if (model === 'haiku') return 'low';
  return '';
}

function convertFile(file) {
  const raw = fs.readFileSync(path.join(sourceDir, file), 'utf8');
  const [meta, body] = parseFrontmatter(raw);
  const name = meta.name || path.basename(file, '.md');
  const model = modelForClaude(meta.model);
  const reasoning = reasoningForClaude(meta.model);
  const instructions = [
    'Migrated from .claude/agents/' + file + '.',
    'Use the Codex runtime and tools available in the current session.',
    'When this document references .claude paths, treat them as canonical legacy sources unless a .codex mirror exists.',
    'Do not assume Claude-only frontmatter fields are executable in Codex.',
    '',
    body,
  ].join('\n');

  const lines = [
    `name = ${tomlString(name)}`,
    `description = ${tomlMultiline(meta.description || `${name} migrated from Claude Code.`)}`,
  ];

  if (model) lines.push(`model = ${tomlString(model)}`);
  if (reasoning) lines.push(`model_reasoning_effort = ${tomlString(reasoning)}`);

  lines.push(`developer_instructions = ${tomlMultiline(instructions)}`);

  if (name === 'elpisArk') {
    lines.push('nickname_candidates = ["Ark", "Atlas", "Orison Router"]');
  }

  writeTextIfChanged(path.join(targetDir, `${path.basename(file, '.md')}.toml`), `${lines.join('\n')}\n`);
  writeAgentPrompt(file, meta);
}

fs.mkdirSync(targetDir, { recursive: true });
fs.mkdirSync(promptTargetDir, { recursive: true });
for (const file of fs.readdirSync(sourceDir).filter((entry) => entry.endsWith('.md')).sort()) {
  convertFile(file);
}
