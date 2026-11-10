#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..', '..');
const sourceDir = path.join(repoRoot, '.claude', 'agents');
const targetDir = path.join(repoRoot, '.codex', 'agents');

function parseFrontmatter(raw) {
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  if (!match) return [{}, raw];
  const yaml = match[1];
  const body = match[2];
  const meta = {};
  let currentKey = null;
  let block = [];
  let foldedBlock = false;
  const blockValue = () => foldedBlock
    ? block.map((line) => line.trim()).join(' ').trim()
    : block.join('\n').replace(/\n$/, '');

  for (const line of yaml.split(/\r?\n/)) {
    const keyValue = line.match(/^([A-Za-z0-9_-]+):(?:\s*(.*))?$/);
    if (keyValue) {
      if (currentKey) {
        meta[currentKey] = blockValue();
        block = [];
      }
      currentKey = null;
      const [, key, value = ''] = keyValue;
      if (['>', '>-', '|', '|-'].includes(value.trim())) {
        currentKey = key;
        foldedBlock = value.trim().startsWith('>');
      } else {
        meta[key] = value.trim();
      }
      continue;
    }

    if (currentKey) {
      block.push(line.replace(/^  /, ''));
    }
  }

  if (currentKey) meta[currentKey] = blockValue();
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

function convertFile(file) {
  const raw = fs.readFileSync(path.join(sourceDir, file), 'utf8');
  const [meta, body] = parseFrontmatter(raw);
  const name = meta.name || path.basename(file, '.md');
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

  lines.push(`developer_instructions = ${tomlMultiline(instructions)}`);

  writeTextIfChanged(path.join(targetDir, `${path.basename(file, '.md')}.toml`), `${lines.join('\n')}\n`);
}

fs.mkdirSync(targetDir, { recursive: true });
for (const file of fs.readdirSync(sourceDir).filter((entry) => entry.endsWith('.md')).sort()) {
  convertFile(file);
}
