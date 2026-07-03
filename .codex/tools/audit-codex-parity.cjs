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
  codexPrompts: path.join(repoRoot, '.codex', 'prompts'),
  tasks: path.join(repoRoot, 'tasks'),
  workflows: path.join(repoRoot, 'workflows'),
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

function relativeName(root, file, ext) {
  return path
    .relative(root, file)
    .replace(new RegExp(`${ext}$`), '')
    .split(path.sep)
    .join('-')
    .toLowerCase();
}

function promptFile(name) {
  return path.join(paths.codexPrompts, `${name}.md`);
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
  for (const file of walk(paths.claudeCommands).filter((entry) => entry.endsWith('.md')).sort()) {
    const rel = path.relative(paths.claudeCommands, file);
    const promptName = relativeName(paths.claudeCommands, file, '\\.md');

    assertFile(file, path.join(paths.codexCommands, rel), 'Claude command mirror');
    assertFile(file, promptFile(promptName), 'Codex /prompts shim for Claude command');
  }
}

function auditAgents() {
  for (const file of walk(paths.claudeAgents).filter((entry) => entry.endsWith('.md')).sort()) {
    const base = path.basename(file, '.md');
    const promptName = `${base.toLowerCase()}-agent`;

    assertFile(file, path.join(paths.codexAgents, `${base}.toml`), 'Codex native subagent TOML');
    assertFile(file, promptFile(promptName), 'Codex /prompts shim for direct agent activation');
  }
}

function auditTasks() {
  for (const file of walk(paths.tasks).filter((entry) => entry.endsWith('.md')).sort()) {
    const rel = path.relative(paths.tasks, file);
    if (rel === 'README.md' || rel.startsWith(`_template${path.sep}`)) continue;

    const promptName = `${relativeName(paths.tasks, file, '\\.md')}-task`;
    assertFile(file, promptFile(promptName), 'Codex /prompts shim for task');
  }
}

function auditWorkflows() {
  for (const file of walk(paths.workflows).filter((entry) => entry.endsWith('.yaml')).sort()) {
    const rel = path.relative(paths.workflows, file);
    if (rel.startsWith(`template${path.sep}`)) continue;

    const promptName = relativeName(paths.workflows, file, '\\.yaml');
    assertFile(file, promptFile(promptName), 'Codex /prompts shim for workflow');
  }
}

auditCommands();
auditAgents();
auditTasks();
auditWorkflows();

if (missing.length > 0) {
  console.error('Codex parity audit failed. Missing compatibility targets:');
  for (const item of missing) {
    console.error(`- ${item.target} (${item.reason}; source: ${item.source})`);
  }
  process.exit(1);
}

console.log('Codex parity OK: commands, agents, tasks, and workflows have Codex surfaces.');
