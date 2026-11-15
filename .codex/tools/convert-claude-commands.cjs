#!/usr/bin/env node
'use strict';

// Espelha .claude/commands em .codex/commands. Os shims /prompts:* foram
// removidos em 09-11-2026 (legado descontinuado no Codex).

const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..', '..');
const sourceDir = path.join(repoRoot, '.claude', 'commands');
const commandMirrorDir = path.join(repoRoot, '.codex', 'commands');

function walk(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walk(full));
    else if (entry.isFile()) out.push(full);
  }
  return out;
}

function copyIfChanged(source, target) {
  const sourceContent = fs.readFileSync(source);
  if (fs.existsSync(target)) {
    const targetContent = fs.readFileSync(target);
    if (sourceContent.equals(targetContent)) return;
  }
  fs.writeFileSync(target, sourceContent);
}

function mirrorClaudeCommands() {
  fs.mkdirSync(commandMirrorDir, { recursive: true });
  for (const file of walk(sourceDir).sort()) {
    if (!file.endsWith('.md')) continue;
    const rel = path.relative(sourceDir, file);
    if (rel.split(path.sep)[0] === 'task') continue;
    const target = path.join(commandMirrorDir, rel);
    fs.mkdirSync(path.dirname(target), { recursive: true });
    copyIfChanged(file, target);
  }
}

mirrorClaudeCommands();
