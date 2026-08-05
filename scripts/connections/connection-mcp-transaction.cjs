'use strict';

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

const IDENTIFIER_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/;
const SENSITIVE_FRAGMENT_PATTERN = /(bearer\s+|(?:token|secret|password|passwd|api[_-]?key|client[_-]?secret)\s*[:=])/i;
const OPAQUE_SECRET_PATTERN = /[A-Za-z0-9_-]{32,}/;
let temporaryCounter = 0;

class ContractError extends Error {
  constructor(code, message) {
    super(message);
    this.name = 'ContractError';
    this.code = code;
  }
}

function assert(condition, code, message) {
  if (!condition) throw new ContractError(code, message);
}

function canonicalize(value) {
  if (Array.isArray(value)) return value.map(canonicalize);
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.keys(value).sort().map((key) => [key, canonicalize(value[key])]));
  }
  return value;
}

function canonicalStringify(value) {
  return JSON.stringify(canonicalize(value));
}

function sha256(value) {
  return `sha256:${crypto.createHash('sha256').update(value).digest('hex')}`;
}

function assertNoLiteralSecret(value, field) {
  assert(typeof value === 'string', 'INVALID_REQUEST', `${field} must be a string`);
  assert(!SENSITIVE_FRAGMENT_PATTERN.test(value), 'SECRET_INPUT_FORBIDDEN', `${field} contains a forbidden literal`);
  assert(!OPAQUE_SECRET_PATTERN.test(value), 'SECRET_INPUT_FORBIDDEN', `${field} contains an opaque literal`);
}

function sanitizeErrorMessage(value) {
  return String(value || 'request failed').replace(/[\r\n\t]+/g, ' ').slice(0, 512);
}

function normalizedPath(file, context, deps = {}) {
  if (typeof deps.pathNormalizer === 'function') return deps.pathNormalizer(file);
  const resolved = path.resolve(file);
  if (resolved === context.projectRoot || resolved.startsWith(`${context.projectRoot}${path.sep}`)) {
    return `$PROJECT${resolved.slice(context.projectRoot.length)}`;
  }
  if (resolved === context.homeDir || resolved.startsWith(`${context.homeDir}${path.sep}`)) {
    return `$HOME${resolved.slice(context.homeDir.length)}`;
  }
  return resolved.split(path.sep).join('/');
}

function resolveConfigTargets(runtimeTargets, configTargets, context, deps = {}) {
  assert(configTargets && typeof configTargets === 'object' && !Array.isArray(configTargets), 'INVALID_REQUEST', 'configTargets must be an object');
  return runtimeTargets.map((runtime) => {
    assert(['claude-code', 'codex'].includes(runtime), 'UNSUPPORTED_RUNTIME', 'runtime target is unsupported');
    const raw = configTargets[runtime];
    const file = typeof raw === 'string' ? raw : raw?.path;
    assert(typeof file === 'string' && file.length > 0 && file.length <= 512, 'INVALID_REQUEST', `configTargets.${runtime} is required`);
    const format = runtime === 'claude-code' ? 'json' : 'toml';
    if (raw && typeof raw === 'object' && raw.format) {
      assert(raw.format === format, 'CONFIG_TARGET_FORMAT_MISMATCH', 'config target format does not match runtime');
    }
    return {
      runtime,
      path: path.resolve(file),
      format,
      target_ref: sha256(normalizedPath(file, context, deps)),
    };
  });
}

function readTarget(target, fsApi = fs) {
  try {
    const stat = fsApi.statSync(target.path);
    assert(stat.isFile(), 'CONFIG_TARGET_INVALID', 'config target must be a file');
    const bytes = fsApi.readFileSync(target.path);
    return {
      ...target,
      exists: true,
      bytes,
      mode: stat.mode & 0o777,
      content_digest: sha256(bytes),
    };
  } catch (error) {
    if (error instanceof ContractError) throw error;
    if (error.code !== 'ENOENT') throw new ContractError('CONFIG_TARGET_UNREADABLE', 'config target is unreadable');
    return {
      ...target,
      exists: false,
      bytes: Buffer.alloc(0),
      mode: null,
      content_digest: sha256(Buffer.alloc(0)),
    };
  }
}

function renderTomlValue(value) {
  if (typeof value === 'string') return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map((item) => JSON.stringify(item)).join(', ')}]`;
  if (value && typeof value === 'object') {
    return `{ ${Object.entries(value).sort(([a], [b]) => a.localeCompare(b)).map(([key, child]) => `${JSON.stringify(key)} = ${JSON.stringify(child)}`).join(', ')} }`;
  }
  throw new ContractError('TOML_VALUE_UNSUPPORTED', 'unsupported TOML value');
}

function renderCodexTable(serverName, config) {
  const lines = [`[mcp_servers.${JSON.stringify(serverName)}]`];
  for (const [key, value] of Object.entries(config)) lines.push(`${key} = ${renderTomlValue(value)}`);
  return `${lines.join('\n')}\n`;
}

function stripTomlComment(line) {
  let quoted = false;
  let escaped = false;
  for (let index = 0; index < line.length; index += 1) {
    const char = line[index];
    if (escaped) { escaped = false; continue; }
    if (char === '\\' && quoted) { escaped = true; continue; }
    if (char === '"') quoted = !quoted;
    if (char === '#' && !quoted) return line.slice(0, index).trim();
  }
  return line.trim();
}

function parseTomlValue(raw) {
  const value = raw.trim();
  if (value.startsWith('{') && value.endsWith('}')) {
    const body = value.slice(1, -1).trim();
    if (!body) return {};
    const output = {};
    for (const part of body.split(',')) {
      const match = part.trim().match(/^("(?:[^"\\]|\\.)*")\s*=\s*("(?:[^"\\]|\\.)*")$/);
      if (!match) throw new ContractError('TOML_EXISTING_UNSUPPORTED', 'existing MCP table uses unsupported inline TOML');
      output[JSON.parse(match[1])] = JSON.parse(match[2]);
    }
    return output;
  }
  try {
    return JSON.parse(value);
  } catch {
    throw new ContractError('TOML_EXISTING_UNSUPPORTED', 'existing MCP table uses unsupported TOML');
  }
}

function tableNameFromHeader(line) {
  const match = line.trim().match(/^\[mcp_servers\.(.+)]$/);
  if (!match) return null;
  const raw = match[1].trim();
  if (raw.startsWith('"')) {
    try { return JSON.parse(raw); } catch { return null; }
  }
  return IDENTIFIER_PATTERN.test(raw) ? raw : null;
}

function codexTableBounds(lines, serverName) {
  let start = -1;
  let end = lines.length;
  for (let index = 0; index < lines.length; index += 1) {
    const name = tableNameFromHeader(lines[index]);
    if (name === serverName) { start = index; continue; }
    if (start >= 0 && /^\s*\[.*]\s*$/.test(lines[index])) { end = index; break; }
  }
  return { start, end };
}

function parseCodexTable(content, serverName) {
  const lines = String(content).split(/\r?\n/);
  const { start, end } = codexTableBounds(lines, serverName);
  if (start < 0) return null;
  const config = {};
  for (const rawLine of lines.slice(start + 1, end)) {
    const line = stripTomlComment(rawLine);
    if (!line) continue;
    const match = line.match(/^([A-Za-z0-9_-]+)\s*=\s*(.+)$/);
    if (!match) throw new ContractError('TOML_EXISTING_UNSUPPORTED', 'existing MCP table cannot be compared safely');
    config[match[1]] = parseTomlValue(match[2]);
  }
  return config;
}

function replaceCodexTable(content, serverName, expected) {
  const lines = String(content).split(/\r?\n/);
  const { start, end } = codexTableBounds(lines, serverName);
  if (start < 0) return null;
  const replacement = renderCodexTable(serverName, expected).trimEnd().split('\n');
  return Buffer.from([...lines.slice(0, start), ...replacement, ...lines.slice(end)].join('\n'));
}

function removeCodexTable(content, serverName) {
  const lines = String(content).split(/\r?\n/);
  const { start, end } = codexTableBounds(lines, serverName);
  if (start < 0) return null;
  return Buffer.from([...lines.slice(0, start), ...lines.slice(end)].join('\n'));
}

function compareTargetConfiguration(state, serverName, expected) {
  if (state.runtime === 'claude-code') {
    let parsed = {};
    if (state.exists && state.bytes.length) {
      try { parsed = JSON.parse(state.bytes.toString('utf8')); }
      catch { return { comparison: 'invalid', blocker: 'configuration_target_invalid' }; }
    }
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
      return { comparison: 'invalid', blocker: 'configuration_target_invalid' };
    }
    const current = parsed.mcpServers?.[serverName];
    if (current !== undefined) {
      return canonicalStringify(current) === canonicalStringify(expected)
        ? { comparison: 'equivalent', blocker: null }
        : { comparison: 'divergent', blocker: 'configuration_divergent' };
    }
    const next = structuredClone(parsed);
    if (next.mcpServers === undefined) next.mcpServers = {};
    if (!next.mcpServers || typeof next.mcpServers !== 'object' || Array.isArray(next.mcpServers)) {
      return { comparison: 'invalid', blocker: 'configuration_target_invalid' };
    }
    next.mcpServers[serverName] = expected;
    return {
      comparison: 'absent',
      blocker: null,
      afterBytes: Buffer.from(`${JSON.stringify(next, null, 2)}\n`),
    };
  }

  let current;
  try { current = parseCodexTable(state.bytes.toString('utf8'), serverName); }
  catch (error) {
    return {
      comparison: 'invalid',
      blocker: error.code || 'configuration_target_invalid',
    };
  }
  if (current) {
    return canonicalStringify(current) === canonicalStringify(expected)
      ? { comparison: 'equivalent', blocker: null }
      : { comparison: 'divergent', blocker: 'configuration_divergent' };
  }
  const original = state.bytes.toString('utf8');
  const separator = original.length === 0 ? '' : original.endsWith('\n\n') ? '' : original.endsWith('\n') ? '\n' : '\n\n';
  return {
    comparison: 'absent',
    blocker: null,
    afterBytes: Buffer.from(`${original}${separator}${renderCodexTable(serverName, expected)}`),
  };
}

function prepareTargetMutation(state, serverName, expected, options = {}) {
  const comparison = compareTargetConfiguration(state, serverName, expected);
  if (comparison.comparison !== 'divergent' || options.allowReplace !== true) {
    return comparison;
  }
  if (state.runtime === 'claude-code') {
    let parsed;
    try { parsed = JSON.parse(state.bytes.toString('utf8')); }
    catch { return { comparison: 'invalid', blocker: 'configuration_target_invalid' }; }
    if (!parsed?.mcpServers || typeof parsed.mcpServers !== 'object' || Array.isArray(parsed.mcpServers)) {
      return { comparison: 'invalid', blocker: 'configuration_target_invalid' };
    }
    const next = structuredClone(parsed);
    next.mcpServers[serverName] = expected;
    return {
      comparison: 'divergent',
      blocker: null,
      afterBytes: Buffer.from(`${JSON.stringify(next, null, 2)}\n`),
    };
  }
  const afterBytes = replaceCodexTable(state.bytes.toString('utf8'), serverName, expected);
  return afterBytes
    ? { comparison: 'divergent', blocker: null, afterBytes }
    : { comparison: 'absent', blocker: null };
}

function prepareTargetRemoval(state, serverName, expected) {
  const comparison = compareTargetConfiguration(state, serverName, expected);
  if (comparison.comparison !== 'equivalent') {
    return { comparison: comparison.comparison, blocker: comparison.blocker };
  }
  if (state.runtime === 'claude-code') {
    let parsed;
    try { parsed = JSON.parse(state.bytes.toString('utf8')); }
    catch { return { comparison: 'invalid', blocker: 'configuration_target_invalid' }; }
    if (!parsed?.mcpServers || typeof parsed.mcpServers !== 'object' || Array.isArray(parsed.mcpServers)) {
      return { comparison: 'invalid', blocker: 'configuration_target_invalid' };
    }
    const next = structuredClone(parsed);
    delete next.mcpServers[serverName];
    return {
      comparison: 'equivalent',
      blocker: null,
      afterBytes: Buffer.from(`${JSON.stringify(next, null, 2)}\n`),
    };
  }
  const afterBytes = removeCodexTable(state.bytes.toString('utf8'), serverName);
  return afterBytes
    ? { comparison: 'equivalent', blocker: null, afterBytes }
    : { comparison: 'absent', blocker: null };
}

function fingerprint(state) {
  return { exists: state.exists, content_digest: state.content_digest, mode: state.mode };
}

function sameFingerprint(left, right) {
  return canonicalStringify(fingerprint(left)) === canonicalStringify(fingerprint(right));
}

function snapshotRef(states, project) {
  return sha256(canonicalStringify(states.map(project)));
}

function atomicWriteFile(file, bytes, mode, fsApi = fs) {
  const directory = path.dirname(file);
  const temporary = path.join(directory, `.connection-mcp-transaction-${process.pid}-${temporaryCounter += 1}.tmp`);
  let created = false;
  try {
    fsApi.writeFileSync(temporary, bytes, { flag: 'wx', mode });
    created = true;
    fsApi.chmodSync(temporary, mode);
    fsApi.renameSync(temporary, file);
    created = false;
  } finally {
    if (created) {
      try { fsApi.unlinkSync(temporary); } catch { /* Best-effort cleanup of an unpublished temp file. */ }
    }
  }
}

function restoreState(state, deps = {}) {
  const fsApi = deps.fsApi || fs;
  if (typeof deps.rollbackWriter === 'function') {
    return deps.rollbackWriter(state, () => restoreState(state, { ...deps, rollbackWriter: null }));
  }
  if (state.exists) {
    atomicWriteFile(state.path, state.bytes, state.mode, fsApi);
    return;
  }
  try { fsApi.unlinkSync(state.path); } catch (error) { if (error.code !== 'ENOENT') throw error; }
}

function executeTargetTransaction(states, mutations, deps = {}) {
  assert(states.length === mutations.length, 'INVALID_TRANSACTION', 'states and mutations must align');
  const fsApi = deps.fsApi || fs;
  const changed = [];
  const results = [];
  let error = null;
  try {
    for (let index = 0; index < states.length; index += 1) {
      const state = states[index];
      const mutation = mutations[index];
      if (mutation.skip === true) {
        results.push({ index, state, changed: false, after: state });
        continue;
      }
      if (typeof deps.beforeWrite === 'function') {
        deps.beforeWrite({ runtime: state.runtime, index, target_ref: state.target_ref });
      }
      const immediate = readTarget(state, fsApi);
      if (!sameFingerprint(immediate, state)) {
        throw new ContractError('CONFIG_TARGET_DIGEST_MISMATCH', 'config target changed after approval');
      }
      const mode = state.mode ?? 0o600;
      if (typeof deps.atomicWriter === 'function') {
        deps.atomicWriter(state, mutation.afterBytes, mode, () => atomicWriteFile(state.path, mutation.afterBytes, mode, fsApi));
      } else {
        atomicWriteFile(state.path, mutation.afterBytes, mode, fsApi);
      }
      changed.push(state);
      const after = readTarget(state, fsApi);
      if (after.mode !== mode || deps.verifyTarget(after, index) !== true) {
        throw new ContractError('EXPECTED_DELTA_NOT_PROVEN', 'written configuration did not match the plan');
      }
      results.push({ index, state, changed: true, after });
    }
  } catch (caught) {
    error = caught;
  }

  const rollbackFailures = [];
  if (error) {
    for (const state of [...changed].reverse()) {
      try {
        restoreState(state, deps);
        const restored = readTarget(state, fsApi);
        if (!sameFingerprint(restored, state)) rollbackFailures.push(`rollback_incomplete:${state.runtime}`);
      } catch {
        rollbackFailures.push(`rollback_incomplete:${state.runtime}`);
      }
    }
  }
  return {
    completed: error === null,
    error,
    changed,
    results,
    rollback: {
      attempted: error !== null && changed.length > 0,
      complete: rollbackFailures.length === 0,
      failures: rollbackFailures,
    },
  };
}

module.exports = {
  ContractError,
  assertNoLiteralSecret,
  atomicWriteFile,
  canonicalStringify,
  compareTargetConfiguration,
  executeTargetTransaction,
  fingerprint,
  parseCodexTable,
  prepareTargetRemoval,
  prepareTargetMutation,
  readTarget,
  renderCodexTable,
  resolveConfigTargets,
  restoreState,
  sameFingerprint,
  sanitizeErrorMessage,
  sha256,
  snapshotRef,
};
