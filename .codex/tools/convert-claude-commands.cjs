#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const repoRoot = path.resolve(__dirname, '..', '..');
const sourceDir = path.join(repoRoot, '.claude', 'commands');
const commandMirrorDir = path.join(repoRoot, '.codex', 'commands');
const promptTargetDir = path.join(repoRoot, '.codex', 'prompts');
const workflowsDir = path.join(repoRoot, 'workflows');
const tasksDir = path.join(repoRoot, 'tasks');
const claudeCommandPromptNames = new Set();

function walk(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walk(full));
    else if (entry.isFile()) out.push(full);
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

function promptPathForName(name) {
  return path.join(promptTargetDir, `${name}.md`);
}

function copyIfChanged(source, target) {
  const sourceContent = fs.readFileSync(source);
  if (fs.existsSync(target)) {
    const targetContent = fs.readFileSync(target);
    if (sourceContent.equals(targetContent)) return;
  }
  fs.writeFileSync(target, sourceContent);
}

function writeTextIfChanged(target, content) {
  if (fs.existsSync(target) && fs.readFileSync(target, 'utf8') === content) return;
  fs.writeFileSync(target, content);
}

function writePrompt(name, description, sourceLabel, body) {
  const content = [
    '---',
    `description: ${JSON.stringify(description)}`,
    'argument-hint: "$ARGUMENTS"',
    '---',
    '',
    sourceLabel,
    'Prefer native Codex skills for reusable workflows; this prompt is a compatibility shim.',
    '',
    body.trim(),
    '',
  ].join('\n');
  writeTextIfChanged(promptPathForName(name), content);
}

function extractYamlScalar(raw, key) {
  const match = raw.match(new RegExp(`^${key}:\\s*([^\\n#]+)`, 'm'));
  return match ? match[1].trim().replace(/^["']|["']$/g, '') : '';
}

function extractFirstSequenceAgent(raw) {
  const sequenceStart = raw.search(/^sequence:\s*$/m);
  const scoped = sequenceStart >= 0 ? raw.slice(sequenceStart) : raw;
  const match = scoped.match(/^\s+agent:\s*["']?([^"'\n#]+)["']?/m);
  return match ? match[1].trim() : '';
}

function conductorForWorkflow(raw) {
  const departamento = extractYamlScalar(raw, 'departamento');
  const firstAgent = extractFirstSequenceAgent(raw);
  if (firstAgent) return firstAgent;
  if (departamento === 'connections' || departamento === 'x') return 'elpisArk';
  return 'agente condutor declarado no workflow';
}

function relativeCommandName(file) {
  return file.replace(/\.md$/, '').split(path.sep).join('-').toLowerCase();
}

function mirrorClaudeCommands() {
  fs.mkdirSync(commandMirrorDir, { recursive: true });
  for (const file of walk(sourceDir).sort()) {
    if (!file.endsWith('.md')) continue;
    const rel = path.relative(sourceDir, file);
    const target = path.join(commandMirrorDir, rel);
    fs.mkdirSync(path.dirname(target), { recursive: true });
    copyIfChanged(file, target);
  }
}

function writeClaudeCommandPrompts() {
  for (const file of walk(sourceDir).sort()) {
    const rel = path.relative(sourceDir, file);
    const commandName = relativeCommandName(rel);
    claudeCommandPromptNames.add(commandName);
    const [meta, body] = parse(fs.readFileSync(file, 'utf8'));
    writePrompt(
      commandName,
      meta.description || `Migrated Claude command ${rel}`,
      `Migrated from .claude/commands/${rel}.`,
      body,
    );
  }
}

function writeWorkflowPrompts() {
  if (!fs.existsSync(workflowsDir)) return;

  for (const file of walk(workflowsDir).sort()) {
    const rel = path.relative(workflowsDir, file);
    if (!rel.endsWith('.yaml') || rel.startsWith(`template${path.sep}`)) continue;

    const workflowName = rel.replace(/\.yaml$/, '').split(path.sep).join('-').toLowerCase();
    const promptName = workflowName;
    if (claudeCommandPromptNames.has(promptName)) continue;

    const raw = fs.readFileSync(file, 'utf8');
    const id = extractYamlScalar(raw, 'id') || workflowName;
    const name = extractYamlScalar(raw, 'name') || id;
    const defineRef = extractYamlScalar(raw, 'define_ref');
    const conductor = conductorForWorkflow(raw);
    const workflowPath = `workflows/${rel.split(path.sep).join('/')}`;
    const defineLine = defineRef
      ? `   - Antes do primeiro step, confirme que o DEFINE em \`${defineRef}\` existe e tem Clarity Score >= 12/15.`
      : '   - Antes do primeiro step, confirme o gate de entrada definido no workflow.';

    writePrompt(
      promptName,
      `Conduz o workflow Orison ${id} via agente condutor`,
      `Generated from ${workflowPath}.`,
      [
        `# ${name}`,
        '',
        `Conduza o workflow \`${id}\` com \`${conductor}\` como agente condutor quando ele estiver ativo no repo.`,
        '',
        '## Ativação',
        '',
        '1. Resolva o condutor pelo workflow: use o primeiro `sequence[].agent` de orquestração; se ausente, use `elpisArk` para `connections`/`x` ou roteie via `elpisArk` até o orquestrador departamental existir.',
        `2. Carregue \`${workflowPath}\` e conduza a sequência declarada nele.`,
        defineLine,
        '3. Preserve a fonte de verdade: a lógica vive no YAML/DEFINE/task referenciada, não neste prompt.',
        '4. Quando um agente executor for necessário, leia `.claude/agents/{nome}.md` ou use `.codex/agents/{nome}.toml` ao spawnar subagente Codex.',
        '5. Quando houver caminho `.codex` equivalente, use-o como espelho Codex; quando não houver, trate `.claude` como fonte legada canônica.',
      ].join('\n'),
    );
  }
}

function writeTaskPrompts() {
  if (!fs.existsSync(tasksDir)) return;

  for (const file of walk(tasksDir).sort()) {
    const rel = path.relative(tasksDir, file);
    if (!rel.endsWith('.md') || rel.startsWith(`_template${path.sep}`) || rel === 'README.md') continue;

    const taskName = rel.replace(/\.md$/, '').split(path.sep).join('-').toLowerCase();
    const promptName = `${taskName}-task`;
    if (claudeCommandPromptNames.has(promptName)) continue;

    const taskPath = `tasks/${rel.split(path.sep).join('/')}`;
    writePrompt(
      promptName,
      `Executa a task Orison ${taskName}`,
      `Generated from ${taskPath}.`,
      [
        `# Task ${taskName}`,
        '',
        `Execute a task em \`${taskPath}\` seguindo suas precondições, passos, critérios de aceite e post-conditions.`,
        '',
        '## Ativação',
        '',
        '1. Leia a task inteira antes de executar.',
        '2. Se a task declarar responsável/agente, carregue o agente correspondente em `.claude/agents/` ou `.codex/agents/` quando existir.',
        '3. Aplique os gates da própria task e registre qualquer bloqueio explicitamente.',
        '4. Não promova uma task interna a command canônico; este arquivo é só shim de compatibilidade Codex.',
      ].join('\n'),
    );
  }
}

fs.mkdirSync(promptTargetDir, { recursive: true });
mirrorClaudeCommands();
writeClaudeCommandPrompts();
writeWorkflowPrompts();
writeTaskPrompts();
