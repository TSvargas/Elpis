#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..', '..');

const paths = {
  claudeAgents: path.join(repoRoot, '.claude', 'agents'),
  claudeCommands: path.join(repoRoot, '.claude', 'commands'),
  codexAgents: path.join(repoRoot, '.codex', 'agents'),
  codexCommands: path.join(repoRoot, '.codex', 'commands'),
};

const missing = [];

function walk(dir) {
  if (!fs.existsSync(dir)) return [];

  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      out.push(...walk(full));
      continue;
    }
    if (entry.isFile()) out.push(full);
  }
  return out;
}

function assertFile(source, target, reason) {
  if (!fs.existsSync(target)) {
    missing.push({
      source: path.relative(repoRoot, source),
      target: path.relative(repoRoot, target),
      reason,
    });
  }
}

function auditCommands() {
  for (const dir of [paths.claudeCommands, paths.codexCommands]) {
    if (fs.existsSync(path.join(dir, 'task'))) {
      missing.push({ source: path.relative(repoRoot, dir),
        target: path.relative(repoRoot, path.join(dir, 'task')),
        reason: 'Task command namespace is retired; use task paths' });
    }
  }
  for (const file of walk(paths.claudeCommands).filter((entry) => entry.endsWith('.md')).sort()) {
    const rel = path.relative(paths.claudeCommands, file);

    assertFile(file, path.join(paths.codexCommands, rel), 'Claude command mirror');
  }
}

function auditAgents() {
  for (const file of walk(paths.claudeAgents).filter((entry) => entry.endsWith('.md')).sort()) {
    const base = path.basename(file, '.md');

    assertFile(file, path.join(paths.codexAgents, `${base}.toml`), 'Codex native subagent TOML');
  }
}

auditCommands();
auditAgents();

if (missing.length > 0) {
  console.error('Codex parity audit failed. Missing compatibility targets:');
  for (const item of missing) {
    console.error(`- ${item.target} (${item.reason}; source: ${item.source})`);
  }
  process.exit(1);
}

console.log('Codex parity OK: commands and agents have Codex surfaces.');
