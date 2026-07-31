#!/usr/bin/env node
'use strict';

const crypto = require('crypto');
const fs = require('fs');
const os = require('os');
const path = require('path');

const SCHEMA_VERSION = '1';
const ALLOWED_RUNTIMES = new Set(['claude-code', 'codex']);
const ALLOWED_PATHS = new Set(['local_process', 'remote_endpoint', 'managed_bridge']);
const ALLOWED_TRANSPORTS = new Set(['stdio', 'http', 'sse']);
const ALLOWED_SCOPES = new Set(['user', 'project', 'hosted']);
const FORBIDDEN_EXECUTABLES = new Set([
  'npx',
  'npm',
  'npm-exec',
  'pnpm',
  'pnpm-dlx',
  'yarn',
  'yarn-dlx',
  'bunx',
  'curl',
  'wget',
  'bash',
  'sh',
]);
const IDENTIFIER_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/;
const REFERENCE_PATTERN = /^[A-Z][A-Z0-9_]{0,127}$/;
const HEADER_PATTERN = /^[A-Za-z0-9][A-Za-z0-9-]{0,127}$/;
const REF_VALUE_PATTERN = /^\$\{([A-Z][A-Z0-9_]{0,127})\}$/;
const SENSITIVE_FRAGMENT_PATTERN = /(bearer\s+|(?:token|secret|password|passwd|api[_-]?key|client[_-]?secret)\s*[:=])/i;
const OPAQUE_SECRET_PATTERN = /[A-Za-z0-9_-]{32,}/;
const MAX_INPUT_SIZE = 1024 * 1024;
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

function assertObject(value, field) {
  assert(value && typeof value === 'object' && !Array.isArray(value), 'INVALID_REQUEST', `${field} must be an object`);
}

function assertString(value, field, pattern) {
  assert(typeof value === 'string' && value.length > 0 && value.length <= 512, 'INVALID_REQUEST', `${field} is required`);
  if (pattern) assert(pattern.test(value), 'INVALID_REQUEST', `${field} is invalid`);
}

function assertKeys(value, allowed, field) {
  for (const key of Object.keys(value)) {
    assert(allowed.includes(key), 'INVALID_REQUEST', `${field}.${key} is not allowed`);
  }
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

function uniqueSorted(values) {
  return [...new Set(values)].sort();
}

function normalizeReference(value, field) {
  assertString(value, field);
  const wrapped = value.match(REF_VALUE_PATTERN);
  const normalized = wrapped ? wrapped[1] : value;
  assert(REFERENCE_PATTERN.test(normalized), 'SECRET_INPUT_FORBIDDEN', `${field} must be an environment reference name`);
  return normalized;
}

function assertNoLiteralSecret(value, field) {
  assert(typeof value === 'string', 'INVALID_REQUEST', `${field} must be a string`);
  assert(!SENSITIVE_FRAGMENT_PATTERN.test(value), 'SECRET_INPUT_FORBIDDEN', `${field} contains a forbidden literal`);
  assert(!OPAQUE_SECRET_PATTERN.test(value), 'SECRET_INPUT_FORBIDDEN', `${field} contains an opaque literal`);
}

function normalizeReferences(values, field) {
  assert(Array.isArray(values) && values.length <= 32, 'INVALID_REQUEST', `${field} must be a bounded array`);
  return uniqueSorted(values.map((value, index) => normalizeReference(value, `${field}[${index}]`)));
}

function normalizeHeaderReferences(values, field) {
  assert(Array.isArray(values) && values.length <= 32, 'INVALID_REQUEST', `${field} must be a bounded array`);
  const normalized = values.map((value, index) => {
    assertObject(value, `${field}[${index}]`);
    assertKeys(value, ['header_name', 'reference_name'], `${field}[${index}]`);
    assertString(value.header_name, `${field}[${index}].header_name`, HEADER_PATTERN);
    return {
      header_name: value.header_name,
      reference_name: normalizeReference(value.reference_name, `${field}[${index}].reference_name`),
    };
  });
  normalized.sort((left, right) => canonicalStringify(left).localeCompare(canonicalStringify(right)));
  const headerNames = normalized.map((item) => item.header_name.toLowerCase());
  assert(new Set(headerNames).size === headerNames.length, 'INVALID_REQUEST', `${field} contains duplicate headers`);
  return normalized;
}

function normalizeExecutable(value) {
  assertString(value, 'local_process.executable_identifier');
  const normalized = value.toLowerCase().replace(/\s+/g, '-');
  assert(!FORBIDDEN_EXECUTABLES.has(normalized), 'DYNAMIC_RUNNER_FORBIDDEN', 'executable_identifier is a forbidden runner');
  assert(IDENTIFIER_PATTERN.test(value), 'INVALID_REQUEST', 'local_process.executable_identifier is invalid');
  return value;
}

function validateEndpoint(value, localFixtureAllowed) {
  assertString(value, 'remote_endpoint.endpoint_reference');
  assertNoLiteralSecret(value, 'remote_endpoint.endpoint_reference');
  let endpoint;
  try {
    endpoint = new URL(value);
  } catch {
    throw new ContractError('INVALID_REQUEST', 'endpoint_reference must be an absolute URL');
  }
  assert(!endpoint.username && !endpoint.password, 'SECRET_INPUT_FORBIDDEN', 'endpoint userinfo is forbidden');
  assert(!endpoint.search, 'SECRET_INPUT_FORBIDDEN', 'endpoint query strings are forbidden');
  const localHost = ['localhost', '127.0.0.1', '::1'].includes(endpoint.hostname);
  const acceptedProtocol = endpoint.protocol === 'https:' || (localFixtureAllowed && localHost && endpoint.protocol === 'http:');
  assert(acceptedProtocol, 'INSECURE_ENDPOINT', 'endpoint must use HTTPS');
  endpoint.hash = '';
  return endpoint.toString();
}

function validateRequest(rawRequest, deps = {}) {
  assertObject(rawRequest, 'mcp_addition_request');
  assertKeys(rawRequest, [
    'schema_version', 'system', 'candidate_ref', 'assessment_ref', 'surface_id',
    'runtime_targets', 'surface_path', 'connection', 'local_process',
    'remote_endpoint', 'managed_bridge', 'approval', 'rollback_required',
  ], 'mcp_addition_request');
  assert(rawRequest.schema_version === SCHEMA_VERSION, 'INVALID_REQUEST', 'schema_version must be "1"');
  for (const field of ['system', 'candidate_ref', 'assessment_ref', 'surface_id']) {
    assertString(rawRequest[field], field, /^[A-Za-z0-9][A-Za-z0-9:._/-]{0,255}$/);
    assertNoLiteralSecret(rawRequest[field], field);
  }

  assert(Array.isArray(rawRequest.runtime_targets) && rawRequest.runtime_targets.length > 0, 'INVALID_REQUEST', 'runtime_targets must be non-empty');
  assert(rawRequest.runtime_targets.length <= ALLOWED_RUNTIMES.size, 'INVALID_REQUEST', 'runtime_targets exceeds supported runtimes');
  for (const runtime of rawRequest.runtime_targets) {
    assert(ALLOWED_RUNTIMES.has(runtime), 'UNSUPPORTED_RUNTIME', 'runtime target is unsupported');
  }

  assertObject(rawRequest.surface_path, 'surface_path');
  assertKeys(rawRequest.surface_path, ['type'], 'surface_path');
  assert(ALLOWED_PATHS.has(rawRequest.surface_path.type), 'INVALID_REQUEST', 'surface_path.type is invalid');

  assertObject(rawRequest.connection, 'connection');
  assertKeys(rawRequest.connection, ['name', 'source', 'publisher', 'transport', 'scope'], 'connection');
  assertString(rawRequest.connection.name, 'connection.name', IDENTIFIER_PATTERN);
  assertString(rawRequest.connection.source, 'connection.source');
  assertString(rawRequest.connection.publisher, 'connection.publisher');
  assertNoLiteralSecret(rawRequest.connection.source, 'connection.source');
  assertNoLiteralSecret(rawRequest.connection.publisher, 'connection.publisher');
  assert(ALLOWED_TRANSPORTS.has(rawRequest.connection.transport), 'INVALID_REQUEST', 'connection.transport is invalid');
  assert(ALLOWED_SCOPES.has(rawRequest.connection.scope), 'INVALID_REQUEST', 'connection.scope is invalid');

  assertObject(rawRequest.approval, 'approval');
  assertKeys(rawRequest.approval, ['plan_ref', 'approved'], 'approval');
  assert(rawRequest.approval.plan_ref === null || typeof rawRequest.approval.plan_ref === 'string', 'INVALID_REQUEST', 'approval.plan_ref must be null or string');
  assert(typeof rawRequest.approval.approved === 'boolean', 'INVALID_REQUEST', 'approval.approved must be boolean');
  assert(rawRequest.rollback_required === true, 'ROLLBACK_REQUIRED', 'rollback_required must be true');

  const normalized = structuredClone(rawRequest);
  normalized.runtime_targets = uniqueSorted(normalized.runtime_targets);
  const pathType = normalized.surface_path.type;

  if (pathType === 'local_process') {
    assert(normalized.connection.transport === 'stdio', 'TRANSPORT_PATH_MISMATCH', 'local_process requires stdio');
    assert(normalized.connection.scope !== 'hosted', 'SCOPE_PATH_MISMATCH', 'local_process cannot use hosted scope');
    assertObject(normalized.local_process, 'local_process');
    assertKeys(normalized.local_process, ['executable_identifier', 'arguments', 'dependency_ref', 'environment_references'], 'local_process');
    normalized.local_process.executable_identifier = normalizeExecutable(normalized.local_process.executable_identifier);
    assert(Array.isArray(normalized.local_process.arguments) && normalized.local_process.arguments.length <= 64, 'INVALID_REQUEST', 'local_process.arguments must be bounded');
    normalized.local_process.arguments.forEach((argument, index) => {
      assertNoLiteralSecret(argument, `local_process.arguments[${index}]`);
      assert(argument.length <= 512, 'INVALID_REQUEST', 'local_process argument is too long');
    });
    assertString(normalized.local_process.dependency_ref, 'local_process.dependency_ref');
    normalized.local_process.environment_references = normalizeReferences(normalized.local_process.environment_references, 'local_process.environment_references');
    assert(normalized.remote_endpoint == null && normalized.managed_bridge == null, 'INVALID_REQUEST', 'inactive surface path payloads must be absent');
  }

  if (pathType === 'remote_endpoint') {
    assert(['http', 'sse'].includes(normalized.connection.transport), 'TRANSPORT_PATH_MISMATCH', 'remote_endpoint requires http or sse');
    assertObject(normalized.remote_endpoint, 'remote_endpoint');
    assertKeys(normalized.remote_endpoint, ['endpoint_reference', 'auth_reference_names', 'headers_or_auth_references', 'local_test_fixture'], 'remote_endpoint');
    const fixtureAllowed = deps.allowLocalHttpFixture === true && normalized.remote_endpoint.local_test_fixture === true;
    normalized.remote_endpoint.endpoint_reference = validateEndpoint(normalized.remote_endpoint.endpoint_reference, fixtureAllowed);
    normalized.remote_endpoint.auth_reference_names = normalizeReferences(normalized.remote_endpoint.auth_reference_names, 'remote_endpoint.auth_reference_names');
    assert(normalized.remote_endpoint.auth_reference_names.length <= 1, 'INVALID_REQUEST', 'v1 supports one bearer auth reference');
    normalized.remote_endpoint.headers_or_auth_references = normalizeHeaderReferences(normalized.remote_endpoint.headers_or_auth_references, 'remote_endpoint.headers_or_auth_references');
    const explicitAuthorization = normalized.remote_endpoint.headers_or_auth_references.some((item) => item.header_name.toLowerCase() === 'authorization');
    assert(!(explicitAuthorization && normalized.remote_endpoint.auth_reference_names.length), 'INVALID_REQUEST', 'authorization reference is ambiguous');
    assert(normalized.local_process == null && normalized.managed_bridge == null, 'INVALID_REQUEST', 'inactive surface path payloads must be absent');
  }

  if (pathType === 'managed_bridge') {
    assert(normalized.connection.scope === 'hosted', 'SCOPE_PATH_MISMATCH', 'managed_bridge requires hosted scope');
    assertObject(normalized.managed_bridge, 'managed_bridge');
    assertKeys(normalized.managed_bridge, ['provider', 'operator_handoff'], 'managed_bridge');
    assertString(normalized.managed_bridge.provider, 'managed_bridge.provider');
    assertString(normalized.managed_bridge.operator_handoff, 'managed_bridge.operator_handoff');
    assertNoLiteralSecret(normalized.managed_bridge.provider, 'managed_bridge.provider');
    assertNoLiteralSecret(normalized.managed_bridge.operator_handoff, 'managed_bridge.operator_handoff');
    assert(normalized.local_process == null && normalized.remote_endpoint == null, 'INVALID_REQUEST', 'inactive surface path payloads must be absent');
  }
  return normalized;
}

function createContext(deps = {}) {
  return {
    homeDir: deps.homeDir || os.homedir(),
    projectRoot: path.resolve(deps.projectRoot || process.cwd()),
  };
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

function resolveTargets(request, deps, context) {
  if (request.surface_path.type === 'managed_bridge') return [];
  assertObject(deps.configTargets, 'configTargets');
  return request.runtime_targets.map((runtime) => {
    const raw = deps.configTargets[runtime];
    const file = typeof raw === 'string' ? raw : raw?.path;
    assertString(file, `configTargets.${runtime}`);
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

function inventoryForLocal(request, deps) {
  assert(deps.inventory, 'INVENTORY_DEPENDENCY_REQUIRED', 'local_process requires injected inventory');
  const raw = typeof deps.inventory === 'function' ? deps.inventory({
    target: request.system,
    mode: 'target_specific',
    probeLevel: 'n0',
    candidateIdentifiers: { binary_names: [request.local_process.executable_identifier] },
  }) : deps.inventory;
  const inventory = raw?.surface_inventory || raw;
  assertObject(inventory, 'surface_inventory');
  if (inventory.quality_gate?.passed !== true || inventory.security?.secret_values_read !== false) {
    return { present: false, blocker: 'inventory_dependency_unproven' };
  }
  const surface = (inventory.surfaces || []).find((item) =>
    item.surface_id === request.local_process.dependency_ref &&
    item.type === 'cli' &&
    item.runtime === 'local' &&
    item.identifier === request.local_process.executable_identifier &&
    item.presence?.state === 'present' &&
    item.installation?.state === 'installed' &&
    (item.evidence || []).some((evidence) => evidence.source === 'path'),
  );
  return surface ? { present: true, blocker: null } : { present: false, blocker: 'dependency_missing' };
}

function desiredClaudeConfig(request) {
  if (request.surface_path.type === 'local_process') {
    const env = Object.fromEntries(request.local_process.environment_references.map((name) => [name, `\${${name}}`]));
    return {
      type: 'stdio',
      command: request.local_process.executable_identifier,
      args: request.local_process.arguments,
      ...(Object.keys(env).length ? { env } : {}),
    };
  }
  const headers = Object.fromEntries([
    ...request.remote_endpoint.auth_reference_names.map((name) => ['Authorization', `Bearer \${${name}}`]),
    ...request.remote_endpoint.headers_or_auth_references.map((item) => [item.header_name, `\${${item.reference_name}}`]),
  ]);
  return {
    type: request.connection.transport,
    url: request.remote_endpoint.endpoint_reference,
    ...(Object.keys(headers).length ? { headers } : {}),
  };
}

function desiredCodexConfig(request) {
  if (request.surface_path.type === 'local_process') {
    return {
      command: request.local_process.executable_identifier,
      args: request.local_process.arguments,
      ...(request.local_process.environment_references.length ? { env_vars: request.local_process.environment_references } : {}),
    };
  }
  return {
    url: request.remote_endpoint.endpoint_reference,
    ...(request.remote_endpoint.auth_reference_names.length ? { bearer_token_env_var: request.remote_endpoint.auth_reference_names[0] } : {}),
    ...(request.remote_endpoint.headers_or_auth_references.length ? {
      env_http_headers: Object.fromEntries(request.remote_endpoint.headers_or_auth_references.map((item) => [item.header_name, item.reference_name])),
    } : {}),
  };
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

function parseCodexTable(content, serverName) {
  const lines = String(content).split(/\r?\n/);
  let start = -1;
  let end = lines.length;
  for (let index = 0; index < lines.length; index += 1) {
    const name = tableNameFromHeader(lines[index]);
    if (name === serverName) { start = index; continue; }
    if (start >= 0 && /^\s*\[.*]\s*$/.test(lines[index])) { end = index; break; }
  }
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

function inspectTarget(state, request) {
  const expected = state.runtime === 'claude-code' ? desiredClaudeConfig(request) : desiredCodexConfig(request);
  if (state.runtime === 'claude-code') {
    let parsed = {};
    if (state.exists && state.bytes.length) {
      try { parsed = JSON.parse(state.bytes.toString('utf8')); }
      catch { return { action: 'blocked', blocker: 'configuration_target_invalid', expected }; }
    }
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return { action: 'blocked', blocker: 'configuration_target_invalid', expected };
    const current = parsed.mcpServers?.[request.connection.name];
    if (current !== undefined) {
      return canonicalStringify(current) === canonicalStringify(expected)
        ? { action: 'no_op', blocker: null, expected }
        : { action: 'blocked', blocker: 'configuration_divergent', expected };
    }
    const next = structuredClone(parsed);
    if (next.mcpServers === undefined) next.mcpServers = {};
    if (!next.mcpServers || typeof next.mcpServers !== 'object' || Array.isArray(next.mcpServers)) {
      return { action: 'blocked', blocker: 'configuration_target_invalid', expected };
    }
    next.mcpServers[request.connection.name] = expected;
    return { action: 'add', blocker: null, expected, afterBytes: Buffer.from(`${JSON.stringify(next, null, 2)}\n`) };
  }

  let current;
  try { current = parseCodexTable(state.bytes.toString('utf8'), request.connection.name); }
  catch (error) { return { action: 'blocked', blocker: error.code || 'configuration_target_invalid', expected }; }
  if (current) {
    return canonicalStringify(current) === canonicalStringify(expected)
      ? { action: 'no_op', blocker: null, expected }
      : { action: 'blocked', blocker: 'configuration_divergent', expected };
  }
  const original = state.bytes.toString('utf8');
  const separator = original.length === 0 ? '' : original.endsWith('\n\n') ? '' : original.endsWith('\n') ? '\n' : '\n\n';
  return {
    action: 'add',
    blocker: null,
    expected,
    afterBytes: Buffer.from(`${original}${separator}${renderCodexTable(request.connection.name, expected)}`),
  };
}

function fingerprint(state) {
  return { exists: state.exists, content_digest: state.content_digest, mode: state.mode };
}

function sameFingerprint(left, right) {
  return canonicalStringify(fingerprint(left)) === canonicalStringify(fingerprint(right));
}

function buildPlan(rawRequest, deps = {}) {
  const request = validateRequest(rawRequest, deps);
  const context = createContext(deps);
  if (request.surface_path.type === 'managed_bridge') {
    const core = {
      candidate_ref: request.candidate_ref,
      action: 'operator_handoff',
      runtime_deltas: request.runtime_targets.map((runtime) => ({ runtime, action: 'operator_handoff' })),
      config_target_digests: [],
      snapshot_before_ref: null,
      expected_delta: { installation: 'not_applicable', configuration: 'not_applicable' },
      rollback_plan: { required: false, transaction: 'not_applicable', targets: [] },
      blockers: [],
    };
    const hash = sha256(canonicalStringify({
      runtime_targets: request.runtime_targets,
      server_identifier: request.connection.name,
      transport: request.connection.transport,
      scope: request.connection.scope,
      provider: request.managed_bridge.provider,
      operator_handoff: request.managed_bridge.operator_handoff,
      expected_delta: core.expected_delta,
      rollback: core.rollback_plan,
    }));
    return { request, states: [], inspections: [], plan: { plan_ref: `mcp-addition-plan:${hash}`, plan_hash: hash, ...core } };
  }

  const dependency = request.surface_path.type === 'local_process' ? inventoryForLocal(request, deps) : { present: true, blocker: null };
  const states = resolveTargets(request, deps, context).map((target) => readTarget(target, deps.fsApi || fs));
  const inspections = states.map((state) => inspectTarget(state, request));
  const blockers = uniqueSorted([
    ...(dependency.blocker ? [dependency.blocker] : []),
    ...inspections.map((item) => item.blocker).filter(Boolean),
  ]);
  let action = 'blocked';
  if (blockers.length === 0) action = inspections.some((item) => item.action === 'add') ? 'add' : 'no_op';
  const runtimeDeltas = states.map((state, index) => ({
    runtime: state.runtime,
    action: blockers.length ? 'blocked' : inspections[index].action,
    target_ref: state.target_ref,
    before_digest: state.content_digest,
    after_digest: inspections[index].afterBytes ? sha256(inspections[index].afterBytes) : state.content_digest,
  }));
  const configDigests = states.map((state) => ({
    runtime: state.runtime,
    target_ref: state.target_ref,
    content_digest: state.content_digest,
    mode: state.mode,
  }));
  const snapshotBeforeRef = sha256(canonicalStringify(configDigests));
  const expectedDelta = {
    transaction: 'all_or_nothing',
    runtimes: runtimeDeltas.map((delta) => ({ runtime: delta.runtime, action: delta.action, after_digest: delta.after_digest })),
  };
  const rollbackPlan = {
    required: true,
    transaction: 'all_or_nothing',
    targets: states.map((state) => ({ runtime: state.runtime, target_ref: state.target_ref, restore: state.exists ? 'bytes_and_mode' : 'remove_created_file' })),
  };
  const hashPayload = {
    runtimes: request.runtime_targets,
    config_target_digests: configDigests,
    server_identifier: request.connection.name,
    transport: request.connection.transport,
    executable: request.local_process?.executable_identifier || null,
    argv: request.local_process?.arguments || [],
    endpoint: request.remote_endpoint?.endpoint_reference || null,
    auth_reference_names: request.remote_endpoint?.auth_reference_names || request.local_process?.environment_references || [],
    header_auth_references: request.remote_endpoint?.headers_or_auth_references || [],
    scope: request.connection.scope,
    expected_delta: expectedDelta,
    rollback: rollbackPlan,
  };
  const hash = sha256(canonicalStringify(hashPayload));
  return {
    request,
    states,
    inspections,
    plan: {
      plan_ref: `mcp-addition-plan:${hash}`,
      plan_hash: hash,
      candidate_ref: request.candidate_ref,
      action,
      runtime_deltas: runtimeDeltas,
      config_target_digests: configDigests,
      snapshot_before_ref: snapshotBeforeRef,
      expected_delta: expectedDelta,
      rollback_plan: rollbackPlan,
      blockers,
    },
  };
}

function handoffFor(action, blockers = []) {
  if (action === 'operator_handoff') return { next_artifact: 'operator-ui', resume_artifact: null };
  if (blockers.includes('dependency_missing') || blockers.includes('inventory_dependency_unproven')) {
    return { next_artifact: 'adicionar-cli', resume_artifact: 'adicionar-mcp' };
  }
  if (blockers.includes('configuration_divergent')) return { next_artifact: 'atualizar-connection', resume_artifact: null };
  if (blockers.some((item) => item.startsWith('approval_'))) return { next_artifact: 'decisao-humana', resume_artifact: 'adicionar-mcp' };
  if (action === 'add' || action === 'no_op') return { next_artifact: 'validar-connection', resume_artifact: null };
  return { next_artifact: 'decisao-humana', resume_artifact: 'adicionar-mcp' };
}

function outputFor(plan, overrides = {}) {
  const successfulState = ['added', 'no_op'].includes(overrides.status);
  const qualityFailures = overrides.failures || plan.blockers;
  return {
    mcp_addition: {
      plan_ref: plan.plan_ref,
      action: plan.action,
      status: overrides.status || (plan.action === 'blocked' ? 'blocked' : plan.action === 'operator_handoff' ? 'operator_handoff' : 'planned'),
      mcp_addition_plan: plan,
      runtime_results: overrides.runtime_results || [],
      snapshot_before_ref: plan.snapshot_before_ref,
      snapshot_after_ref: overrides.snapshot_after_ref ?? null,
      expected_delta_proven: overrides.expected_delta_proven === true,
      rollback: overrides.rollback || { required: plan.rollback_plan.required, attempted: false, status: 'not_attempted' },
      secret_values_read: false,
      connection_state: successfulState
        ? { presence: 'present', configuration: 'configured', authentication: 'unverified', operation: 'unverified' }
        : { presence: 'unverified', configuration: 'unverified', authentication: 'unverified', operation: 'unverified' },
      handoff: overrides.handoff || handoffFor(plan.action, qualityFailures),
      quality_gate: { passed: overrides.passed ?? plan.action !== 'blocked', failures: uniqueSorted(qualityFailures) },
    },
  };
}

function planAddition(rawRequest, deps = {}) {
  const { plan } = buildPlan(rawRequest, deps);
  return outputFor(plan);
}

function atomicWriteFile(file, bytes, mode, fsApi = fs) {
  const directory = path.dirname(file);
  const temporary = path.join(directory, `.adicionar-mcp-${process.pid}-${temporaryCounter += 1}.tmp`);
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
  if (typeof deps.rollbackWriter === 'function') return deps.rollbackWriter(state, () => restoreState(state, { ...deps, rollbackWriter: null }));
  if (state.exists) {
    atomicWriteFile(state.path, state.bytes, state.mode, fsApi);
    return;
  }
  try { fsApi.unlinkSync(state.path); } catch (error) { if (error.code !== 'ENOENT') throw error; }
}

function executeAddition(rawRequest, deps = {}) {
  const built = buildPlan(rawRequest, deps);
  const { request, plan, states, inspections } = built;
  if (plan.action === 'operator_handoff') return outputFor(plan, { status: 'operator_handoff', passed: true, handoff: handoffFor('operator_handoff') });
  if (plan.action === 'blocked') return outputFor(plan, { status: 'blocked', passed: false });
  const approvalFailures = [];
  if (request.approval.approved !== true) approvalFailures.push('approval_missing');
  if (request.approval.plan_ref !== plan.plan_ref) approvalFailures.push('approval_plan_ref_mismatch');
  if (approvalFailures.length) {
    return outputFor(plan, { status: 'blocked', passed: false, failures: approvalFailures, handoff: handoffFor('blocked', approvalFailures) });
  }

  if (plan.action === 'no_op') {
    const afterStates = states.map((state) => readTarget(state, deps.fsApi || fs));
    const stable = afterStates.every((state, index) => sameFingerprint(state, states[index]) && inspectTarget(state, request).action === 'no_op');
    const failures = stable ? [] : ['config_target_digest_mismatch'];
    return outputFor(plan, {
      status: stable ? 'no_op' : 'blocked',
      passed: stable,
      failures,
      expected_delta_proven: stable,
      snapshot_after_ref: sha256(canonicalStringify(afterStates.map(fingerprint))),
      runtime_results: afterStates.map((state) => ({ runtime: state.runtime, action: stable ? 'no_op' : 'blocked', target_ref: state.target_ref })),
      handoff: stable ? handoffFor('no_op') : handoffFor('blocked', failures),
    });
  }

  const changed = [];
  const runtimeResults = [];
  let executionFailure = null;
  try {
    for (let index = 0; index < states.length; index += 1) {
      const state = states[index];
      const inspection = inspections[index];
      if (inspection.action === 'no_op') {
        runtimeResults.push({ runtime: state.runtime, action: 'no_op', target_ref: state.target_ref });
        continue;
      }
      if (typeof deps.beforeWrite === 'function') deps.beforeWrite({ runtime: state.runtime, index, target_ref: state.target_ref });
      const immediate = readTarget(state, deps.fsApi || fs);
      if (!sameFingerprint(immediate, state)) throw new ContractError('CONFIG_TARGET_DIGEST_MISMATCH', 'config target changed after approval');
      const mode = state.mode ?? 0o600;
      if (typeof deps.atomicWriter === 'function') deps.atomicWriter(state, inspection.afterBytes, mode, () => atomicWriteFile(state.path, inspection.afterBytes, mode, deps.fsApi || fs));
      else atomicWriteFile(state.path, inspection.afterBytes, mode, deps.fsApi || fs);
      changed.push(state);
      const after = readTarget(state, deps.fsApi || fs);
      if (after.mode !== mode || inspectTarget(after, request).action !== 'no_op') {
        throw new ContractError('EXPECTED_DELTA_NOT_PROVEN', 'written configuration did not match the plan');
      }
      runtimeResults.push({ runtime: state.runtime, action: 'added', target_ref: state.target_ref, snapshot_after_ref: sha256(canonicalStringify(fingerprint(after))) });
    }
  } catch (error) {
    executionFailure = error;
  }

  if (executionFailure) {
    const rollbackFailures = [];
    for (const state of [...changed].reverse()) {
      try {
        restoreState(state, deps);
        const restored = readTarget(state, deps.fsApi || fs);
        if (!sameFingerprint(restored, state)) rollbackFailures.push(`rollback_incomplete:${state.runtime}`);
      } catch {
        rollbackFailures.push(`rollback_incomplete:${state.runtime}`);
      }
    }
    const rollbackComplete = rollbackFailures.length === 0;
    const executionFailures = uniqueSorted([
      executionFailure.code === 'CONFIG_TARGET_DIGEST_MISMATCH' ? 'config_target_digest_mismatch' : 'configuration_write_failed',
      ...rollbackFailures,
      ...(rollbackComplete ? [] : ['unsafe_residual_state']),
    ]);
    const safelyRolledBack = rollbackComplete && changed.length > 0;
    return outputFor(plan, {
      status: safelyRolledBack ? 'rolled_back' : 'blocked',
      passed: safelyRolledBack,
      failures: safelyRolledBack ? [] : executionFailures,
      expected_delta_proven: false,
      runtime_results: [...runtimeResults, {
        runtime: states[Math.min(runtimeResults.length, states.length - 1)]?.runtime || null,
        action: 'blocked',
        failure: executionFailures[0],
      }],
      rollback: {
        required: true,
        attempted: changed.length > 0,
        status: rollbackComplete ? (changed.length ? 'complete' : 'not_required') : 'unsafe_residual_state',
      },
      handoff: handoffFor('blocked', executionFailures),
    });
  }

  const afterStates = states.map((state) => readTarget(state, deps.fsApi || fs));
  const proven = afterStates.every((state) => inspectTarget(state, request).action === 'no_op');
  const afterRef = sha256(canonicalStringify(afterStates.map((state) => ({ runtime: state.runtime, target_ref: state.target_ref, ...fingerprint(state) }))));
  return outputFor(plan, {
    status: proven ? 'added' : 'blocked',
    passed: proven,
    failures: proven ? [] : ['expected_delta_not_proven'],
    expected_delta_proven: proven,
    snapshot_after_ref: afterRef,
    runtime_results: runtimeResults,
    handoff: proven ? handoffFor('add') : handoffFor('blocked', ['expected_delta_not_proven']),
  });
}

function parseCliArgs(argv) {
  const subcommand = argv[0];
  assert(['plan', 'execute'].includes(subcommand), 'INVALID_ARGUMENTS', 'subcommand must be plan or execute');
  const options = { subcommand };
  for (let index = 1; index < argv.length; index += 2) {
    const flag = argv[index];
    const value = argv[index + 1];
    assert(['--request', '--targets'].includes(flag), 'INVALID_ARGUMENTS', `unknown option: ${flag}`);
    assert(value && !value.startsWith('--'), 'INVALID_ARGUMENTS', `missing value for ${flag}`);
    assert(!options[flag.slice(2)], 'INVALID_ARGUMENTS', `${flag} may be provided once`);
    options[flag.slice(2)] = value;
  }
  assertString(options.request, '--request');
  assertString(options.targets, '--targets');
  return options;
}

function readJsonFile(file, fsApi = fs) {
  const stat = fsApi.statSync(file);
  assert(stat.isFile() && stat.size <= MAX_INPUT_SIZE, 'INVALID_ARGUMENTS', 'JSON input is invalid or too large');
  return JSON.parse(fsApi.readFileSync(file, 'utf8'));
}

function sanitizedError(error) {
  return { error: error.code || 'INVALID_REQUEST', message: String(error.message || 'request failed').replace(/[\r\n\t]+/g, ' ').slice(0, 512) };
}

function main(argv = process.argv.slice(2), deps = {}) {
  try {
    const options = parseCliArgs(argv);
    const fsApi = deps.fsApi || fs;
    const request = readJsonFile(options.request, fsApi);
    const configTargets = readJsonFile(options.targets, fsApi);
    const output = options.subcommand === 'plan'
      ? planAddition(request, { ...deps, configTargets })
      : executeAddition(request, { ...deps, configTargets });
    process.stdout.write(`${JSON.stringify(output, null, 2)}\n`);
    return output.mcp_addition.quality_gate.passed ? 0 : 3;
  } catch (error) {
    process.stderr.write(`${JSON.stringify(sanitizedError(error))}\n`);
    return 2;
  }
}

if (require.main === module) process.exitCode = main();

module.exports = {
  ContractError,
  atomicWriteFile,
  buildPlan,
  canonicalStringify,
  executeAddition,
  inspectTarget,
  main,
  parseCliArgs,
  parseCodexTable,
  planAddition,
  renderCodexTable,
  sha256,
  validateRequest,
};
