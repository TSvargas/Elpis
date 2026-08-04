#!/usr/bin/env node
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');
const {
  ContractError,
  assertNoLiteralSecret,
  atomicWriteFile,
  canonicalStringify,
  compareTargetConfiguration,
  executeTargetTransaction,
  fingerprint,
  parseCodexTable,
  readTarget,
  renderCodexTable,
  resolveConfigTargets,
  sameFingerprint,
  sanitizeErrorMessage,
  sha256,
  snapshotRef,
} = require('./connection-mcp-transaction.cjs');

const SCHEMA_VERSION = '2';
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
const EVIDENCE_STATES = new Set(['installed_exact', 'installed_unverified', 'missing']);
const IDENTITY_DIGEST_PATTERN = /^sha256:[0-9a-f]{64}$/;
const EVIDENCE_REF_PATTERN = /^[A-Za-z0-9][A-Za-z0-9:._/-]{0,255}$/;
const MAX_INPUT_SIZE = 1024 * 1024;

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

function dynamicRunnerInInvocation(executable, args = []) {
  const invocation = [executable, ...args].map((value) => String(value).toLowerCase()).join(' ');
  const patterns = [
    /(?:^|[\s;&|=])npx(?:$|[\s;&|])/,
    /(?:^|[\s;&|=])npm\s+exec(?:$|[\s;&|])/,
    /(?:^|[\s;&|=])pnpm\s+dlx(?:$|[\s;&|])/,
    /(?:^|[\s;&|=])yarn\s+dlx(?:$|[\s;&|])/,
    /(?:^|[\s;&|=])bunx(?:$|[\s;&|])/,
  ];
  return patterns.some((pattern) => pattern.test(invocation));
}

function isExactVersion(value) {
  return typeof value === 'string' &&
    value.length <= 128 &&
    /^v?\d+(?:\.\d+)+(?:[-+][0-9A-Za-z.-]+)?$/.test(value);
}

function normalizeDependencyEvidence(value, executableIdentifier, field) {
  assertObject(value, field);
  assertKeys(value, [
    'state', 'executable_identifier', 'exact_version', 'manager_or_origin',
    'identity_digest', 'receipt_ref',
  ], field);
  assert(EVIDENCE_STATES.has(value.state), 'INVALID_REQUEST', `${field}.state is invalid`);
  assertString(value.executable_identifier, `${field}.executable_identifier`, IDENTIFIER_PATTERN);
  const normalized = {
    state: value.state,
    executable_identifier: value.executable_identifier,
    exact_version: value.exact_version ?? null,
    manager_or_origin: value.manager_or_origin ?? null,
    identity_digest: value.identity_digest ?? null,
    receipt_ref: value.receipt_ref ?? null,
  };
  assert(
    normalized.executable_identifier === executableIdentifier,
    'DEPENDENCY_EVIDENCE_MISMATCH',
    `${field}.executable_identifier does not match local_process.executable_identifier`,
  );
  if (normalized.state === 'installed_exact') {
    assert(isExactVersion(normalized.exact_version), 'DEPENDENCY_EVIDENCE_UNVERIFIED', `${field}.exact_version must be exact`);
    assertString(normalized.manager_or_origin, `${field}.manager_or_origin`, EVIDENCE_REF_PATTERN);
    assert(IDENTITY_DIGEST_PATTERN.test(normalized.identity_digest), 'DEPENDENCY_EVIDENCE_UNVERIFIED', `${field}.identity_digest must be sha256`);
    assertString(normalized.receipt_ref, `${field}.receipt_ref`, EVIDENCE_REF_PATTERN);
  } else {
    for (const key of ['exact_version', 'manager_or_origin', 'identity_digest', 'receipt_ref']) {
      assert(normalized[key] === null, 'DEPENDENCY_EVIDENCE_UNVERIFIED', `${field}.${key} must be null when evidence is not exact`);
    }
  }
  return normalized;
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
  assert(rawRequest.schema_version === SCHEMA_VERSION, 'INVALID_REQUEST', 'schema_version must be "2"');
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
    assertKeys(normalized.local_process, ['executable_identifier', 'arguments', 'environment_references', 'dependency_evidence'], 'local_process');
    normalized.local_process.executable_identifier = normalizeExecutable(normalized.local_process.executable_identifier);
    assert(Array.isArray(normalized.local_process.arguments) && normalized.local_process.arguments.length <= 64, 'INVALID_REQUEST', 'local_process.arguments must be bounded');
    normalized.local_process.arguments.forEach((argument, index) => {
      assertNoLiteralSecret(argument, `local_process.arguments[${index}]`);
      assert(argument.length <= 512, 'INVALID_REQUEST', 'local_process argument is too long');
    });
    assert(
      !dynamicRunnerInInvocation(normalized.local_process.executable_identifier, normalized.local_process.arguments),
      'DYNAMIC_RUNNER_FORBIDDEN',
      'local_process invocation contains a forbidden dynamic runner',
    );
    normalized.local_process.dependency_evidence = normalizeDependencyEvidence(
      normalized.local_process.dependency_evidence,
      normalized.local_process.executable_identifier,
      'local_process.dependency_evidence',
    );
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

function resolveTargets(request, deps, context) {
  if (request.surface_path.type === 'managed_bridge') return [];
  return resolveConfigTargets(request.runtime_targets, deps.configTargets, context, deps);
}

function resolveLocalDependency(request, deps) {
  const fallback = {
    state: 'installed_unverified',
    executable_identifier: request.local_process.executable_identifier,
    exact_version: null,
    manager_or_origin: null,
    identity_digest: null,
    receipt_ref: null,
  };
  if (typeof deps.resolveDependencyEvidence !== 'function') {
    return { evidence: fallback, blocker: 'dependency_evidence_unverified' };
  }
  let resolved;
  try {
    resolved = normalizeDependencyEvidence(
      deps.resolveDependencyEvidence({
        system: request.system,
        executable_identifier: request.local_process.executable_identifier,
        connection_source: request.connection.source,
        connection_publisher: request.connection.publisher,
      }),
      request.local_process.executable_identifier,
      'resolved_dependency_evidence',
    );
  } catch (error) {
    if (error.code === 'DEPENDENCY_EVIDENCE_MISMATCH') {
      return { evidence: fallback, blocker: 'dependency_evidence_mismatch' };
    }
    if (error.code === 'DEPENDENCY_EVIDENCE_UNVERIFIED' || error.code === 'INVALID_REQUEST') {
      return { evidence: fallback, blocker: 'dependency_evidence_unverified' };
    }
    throw error;
  }
  if (resolved.state === 'missing') return { evidence: resolved, blocker: 'dependency_missing' };
  if (resolved.state === 'installed_unverified') {
    return { evidence: resolved, blocker: 'dependency_evidence_unverified' };
  }
  if (canonicalStringify(resolved) !== canonicalStringify(request.local_process.dependency_evidence)) {
    return { evidence: resolved, blocker: 'dependency_evidence_mismatch' };
  }
  return { evidence: resolved, blocker: null };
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

function inspectTarget(state, request) {
  const expected = state.runtime === 'claude-code' ? desiredClaudeConfig(request) : desiredCodexConfig(request);
  const comparison = compareTargetConfiguration(state, request.connection.name, expected);
  if (comparison.comparison === 'equivalent') {
    return { action: 'no_op', blocker: null, expected };
  }
  if (comparison.comparison === 'absent') {
    return { action: 'add', blocker: null, expected, afterBytes: comparison.afterBytes };
  }
  return { action: 'blocked', blocker: comparison.blocker, expected };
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

  const dependency = request.surface_path.type === 'local_process'
    ? resolveLocalDependency(request, deps)
    : { evidence: null, blocker: null };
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
  const snapshotBeforeRef = snapshotRef(configDigests, (item) => item);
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
    ...(dependency.evidence ? { dependency_evidence: dependency.evidence } : {}),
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
      ...(dependency.evidence ? { dependency_evidence: dependency.evidence } : {}),
      rollback_plan: rollbackPlan,
      blockers,
    },
  };
}

function handoffFor(action, blockers = []) {
  if (action === 'operator_handoff') return { next_artifact: 'operator-ui', resume_artifact: null };
  if (blockers.includes('dependency_missing')) {
    return { next_artifact: 'adicionar-cli', resume_artifact: 'adicionar-mcp' };
  }
  if (blockers.includes('dependency_evidence_unverified') || blockers.includes('dependency_evidence_mismatch')) {
    return { next_artifact: 'decisao-humana', resume_artifact: 'adicionar-mcp' };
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
      snapshot_after_ref: snapshotRef(afterStates, fingerprint),
      runtime_results: afterStates.map((state) => ({ runtime: state.runtime, action: stable ? 'no_op' : 'blocked', target_ref: state.target_ref })),
      handoff: stable ? handoffFor('no_op') : handoffFor('blocked', failures),
    });
  }

  const transaction = executeTargetTransaction(
    states,
    inspections.map((inspection) => ({
      skip: inspection.action === 'no_op',
      afterBytes: inspection.afterBytes,
    })),
    {
      ...deps,
      verifyTarget: (after) => inspectTarget(after, request).action === 'no_op',
    },
  );
  const runtimeResults = transaction.results.map((result) => ({
    runtime: result.state.runtime,
    action: result.changed ? 'added' : 'no_op',
    target_ref: result.state.target_ref,
    ...(result.changed
      ? { snapshot_after_ref: sha256(canonicalStringify(fingerprint(result.after))) }
      : {}),
  }));

  if (!transaction.completed) {
    const rollbackFailures = transaction.rollback.failures;
    const rollbackComplete = transaction.rollback.complete;
    const executionFailures = uniqueSorted([
      transaction.error.code === 'CONFIG_TARGET_DIGEST_MISMATCH' ? 'config_target_digest_mismatch' : 'configuration_write_failed',
      ...rollbackFailures,
      ...(rollbackComplete ? [] : ['unsafe_residual_state']),
    ]);
    const safelyRolledBack = rollbackComplete && transaction.changed.length > 0;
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
        attempted: transaction.rollback.attempted,
        status: rollbackComplete ? (transaction.changed.length ? 'complete' : 'not_required') : 'unsafe_residual_state',
      },
      handoff: handoffFor('blocked', executionFailures),
    });
  }

  const afterStates = states.map((state) => readTarget(state, deps.fsApi || fs));
  const proven = afterStates.every((state) => inspectTarget(state, request).action === 'no_op');
  const afterRef = snapshotRef(afterStates, (state) => ({
    runtime: state.runtime,
    target_ref: state.target_ref,
    ...fingerprint(state),
  }));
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
  return {
    error: error.code || 'INVALID_REQUEST',
    message: sanitizeErrorMessage(error.message),
  };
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
