#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..', '..');
const sourceDir = path.join(repoRoot, '.claude', 'commands');
const targetDir = path.join(repoRoot, '.codex', 'prompts');

function walk(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walk(full));
    else if (entry.isFile() && entry.name.endsWith('.md')) out.push(full);
  }
  return out;
}

function parse(raw) {
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  if (!match) return [{}, raw];
  const meta = {};
  for (const line of match[1].split(/\r?\n/)) {
    const kv = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (kv) meta[kv[1]] = kv[2].replace(/^["']|["']$/g, '');
  }
  return [meta, match[2].trim()];
}

fs.mkdirSync(targetDir, { recursive: true });
for (const file of walk(sourceDir).sort()) {
  const rel = path.relative(sourceDir, file);
  const commandName = rel.replace(/\.md$/, '').split(path.sep).join('-').toLowerCase();
  const [meta, body] = parse(fs.readFileSync(file, 'utf8'));
  const content = [
    '---',
    `description: ${JSON.stringify(meta.description || `Migrated Claude command ${rel}`)}`,
    'argument-hint: "$ARGUMENTS"',
    '---',
    '',
    `Migrated from .claude/commands/${rel}.`,
    'Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.',
    '',
    body,
    '',
  ].join('\n');
  fs.writeFileSync(path.join(targetDir, `${commandName}.md`), content);
}
