#!/usr/bin/env node
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');

const {
  ContractError,
  buildExactInstallArgv,
  buildLocalRestoreArgv,
  executeArgv,
  preflightManager,
  snapshotInstalledState,
  validateExactInstallationDelta,
} = require('./connection-cli-transaction.cjs');
const {
  canonicalStringify,
  compareTargetConfiguration,
  executeTargetTransaction,
  fingerprint,
  prepareTargetMutation,
  readTarget,
  resolveConfigTargets,
  sameFingerprint,
  sanitizeErrorMessage,
  sha256,
  snapshotRef,
} = require('./connection-mcp-transaction.cjs');

const SCHEMA_VERSION = '1';
const IDENTIFIER_PATTERN = /^[A-Za-z0-9][A-Za-z0-9:._/-]{0,255}$/;
const SIMPLE_IDENTIFIER_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/;
const REFERENCE_PATTERN = /^[A-Z][A-Z0-9_]{0,127}$/;
const REF_VALUE_PATTERN = /^\$\{([A-Z][A-Z0-9_]{0,127})\}$/;
const DIGEST_PATTERN = /^sha256:[0-9a-f]{64}$/;
const EXACT_VERSION_PATTERN = /^(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$/;
const HEADER_PATTERN = /^[A-Za-z0-9][A-Za-z0-9-]{0,127}$/;
const SECRET_LITERAL_PATTERN = /(bearer\s+\S+|(?:token|secret|password|passwd|api[_-]?key|client[_-]?secret)\s*[:=]\s*\S+)/i;
const FORBIDDEN_EXECUTABLES = new Set(['npx', 'npm', 'npm-exec', 'pnpm', 'pnpm-dlx', 'yarn', 'yarn-dlx', 'bunx']);
const MAX_INPUT_SIZE = 1024 * 1024;

function assert(condition, code, message) {
  if (!condition) throw new ContractError(code, message);
}

function assertObject(value, field) {
  assert(value && typeof value === 'object' && !Array.isArray(value), 'INVALID_REQUEST', `${field} must be an object`);
}

function assertString(value, field, pattern = null) {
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

function scanLiteralSecrets(value, trail = 'connection_update_request') {
  if (typeof value === 'string') {
    assert(!SECRET_LITERAL_PATTERN.test(value), 'SECRET_INPUT_FORBIDDEN', `${trail} contains a literal secret`);
    return;
  }
  if (!value || typeof value !== 'object') return;
  for (const [key, child] of Object.entries(value)) scanLiteralSecrets(child, `${trail}.${key}`);
}

function normalizeReference(value, field) {
  assertString(value, field);
  const wrapped = value.match(REF_VALUE_PATTERN);
  const normalized = wrapped ? wrapped[1] : value;
  assert(REFERENCE_PATTERN.test(normalized), 'SECRET_INPUT_FORBIDDEN', `${field} must contain only an environment reference name`);
  return normalized;
}

function normalizeReferences(values, field) {
  assert(Array.isArray(values) && values.length <= 32, 'INVALID_REQUEST', `${field} must be a bounded array`);
  return uniqueSorted(values.map((value, index) => normalizeReference(value, `${field}[${index}]`)));
}

function normalizeHeaderReferences(values, field) {
  assert(Array.isArray(values) && values.length <= 32, 'INVALID_REQUEST', `${field} must be a bounded array`);
  const normalized = values.map((item, index) => {
    assertObject(item, `${field}[${index}]`);
    assertKeys(item, ['header_name', 'reference_name'], `${field}[${index}]`);
    assertString(item.header_name, `${field}[${index}].header_name`, HEADER_PATTERN);
    return {
      header_name: item.header_name,
      reference_name: normalizeReference(item.reference_name, `${field}[${index}].reference_name`),
    };
  });
  normalized.sort((left, right) => canonicalStringify(left).localeCompare(canonicalStringify(right)));
  assert(new Set(normalized.map((item) => item.header_name.toLowerCase())).size === normalized.length, 'INVALID_REQUEST', `${field} contains duplicate headers`);
  return normalized;
}

function normalizeStringArray(values, field, pattern = SIMPLE_IDENTIFIER_PATTERN) {
  assert(Array.isArray(values) && values.length > 0 && values.length <= 32, 'INVALID_REQUEST', `${field} must be a non-empty bounded array`);
  for (const value of values) assertString(value, field, pattern);
  return uniqueSorted(values);
}

function normalizeVersion(value, field, nullable = false) {
  if (nullable && value === null) return null;
  assertObject(value, field);
  assertKeys(value, ['policy', 'value'], field);
  assert(value.policy === 'exact_pin', 'VERSION_NOT_PINNED', `${field}.policy must be exact_pin`);
  assertString(value.value, `${field}.value`);
  assert(EXACT_VERSION_PATTERN.test(value.value), 'VERSION_NOT_PINNED', `${field}.value must be exact`);
  return { policy: 'exact_pin', value: value.value };
}

function normalizeRuntimeFingerprints(values, field) {
  assert(Array.isArray(values) && values.length > 0 && values.length <= 8, 'INVALID_REQUEST', `${field} must be a non-empty bounded array`);
  const normalized = values.map((item, index) => {
    assertObject(item, `${field}[${index}]`);
    const output = structuredClone(item);
    assertString(output.runtime, `${field}[${index}].runtime`, SIMPLE_IDENTIFIER_PATTERN);
    if (output.fingerprint !== undefined) assert(DIGEST_PATTERN.test(output.fingerprint), 'INVALID_REQUEST', `${field}[${index}].fingerprint must be sha256`);
    if (output.content_digest !== undefined) assert(DIGEST_PATTERN.test(output.content_digest), 'INVALID_REQUEST', `${field}[${index}].content_digest must be sha256`);
    if (output.target_ref !== undefined) assert(DIGEST_PATTERN.test(output.target_ref), 'INVALID_REQUEST', `${field}[${index}].target_ref must be sha256`);
    if (output.exists !== undefined) assert(typeof output.exists === 'boolean', 'INVALID_REQUEST', `${field}[${index}].exists must be boolean`);
    if (output.mode !== undefined) assert(output.mode === null || Number.isInteger(output.mode), 'INVALID_REQUEST', `${field}[${index}].mode is invalid`);
    return output;
  });
  normalized.sort((left, right) => canonicalStringify(left).localeCompare(canonicalStringify(right)));
  return normalized;
}

function normalizeCliIdentity(value, field) {
  assertObject(value, field);
  assertKeys(value, ['package', 'publisher', 'registry', 'manager', 'scope', 'package_names', 'binary_names'], field);
  for (const key of ['package', 'publisher', 'registry', 'manager', 'scope']) assertString(value[key], `${field}.${key}`);
  const normalized = {
    package: value.package,
    publisher: value.publisher,
    registry: value.registry,
    manager: value.manager,
    scope: value.scope,
    package_names: normalizeStringArray(value.package_names, `${field}.package_names`, /^[A-Za-z0-9@/._-]+$/),
    binary_names: normalizeStringArray(value.binary_names, `${field}.binary_names`),
  };
  assert(normalized.package_names.includes(normalized.package), 'INVALID_REQUEST', `${field}.package must be included in package_names`);
  return normalized;
}

function normalizeMcpIdentity(value, field) {
  assertObject(value, field);
  assertKeys(value, ['server_identifier', 'transport', 'runtime_targets', 'scope', 'surface_path'], field);
  assertString(value.server_identifier, `${field}.server_identifier`, SIMPLE_IDENTIFIER_PATTERN);
  assert(['stdio', 'http', 'sse'].includes(value.transport), 'INVALID_REQUEST', `${field}.transport is invalid`);
  assert(['user', 'project', 'hosted'].includes(value.scope), 'INVALID_REQUEST', `${field}.scope is invalid`);
  assert(['local_process', 'remote_endpoint', 'managed_bridge'].includes(value.surface_path), 'INVALID_REQUEST', `${field}.surface_path is invalid`);
  const runtimeTargets = normalizeStringArray(value.runtime_targets, `${field}.runtime_targets`);
  assert(runtimeTargets.every((runtime) => ['claude-code', 'codex'].includes(runtime)), 'UNSUPPORTED_RUNTIME', `${field}.runtime_targets contains an unsupported runtime`);
  return { ...value, runtime_targets: runtimeTargets };
}

function normalizeRollbackSource(value, currentVersion) {
  assertObject(value, 'desired_state.cli.rollback_source');
  assertKeys(value, ['type', 'source_ref', 'source_digest', 'previous_exact_version'], 'desired_state.cli.rollback_source');
  assert(['local_artifact', 'verified_local_source'].includes(value.type), 'ROLLBACK_SOURCE_UNPROVEN', 'rollback source type is unsupported');
  assertString(value.source_ref, 'desired_state.cli.rollback_source.source_ref');
  assert(!/^[a-z][a-z0-9+.-]*:\/\//i.test(value.source_ref), 'ROLLBACK_SOURCE_UNPROVEN', 'rollback source must be local');
  assert(DIGEST_PATTERN.test(value.source_digest), 'ROLLBACK_SOURCE_UNPROVEN', 'rollback source digest must be sha256');
  assert(EXACT_VERSION_PATTERN.test(value.previous_exact_version), 'ROLLBACK_SOURCE_UNPROVEN', 'previous version must be exact');
  assert(value.previous_exact_version === currentVersion.value, 'ROLLBACK_SOURCE_UNPROVEN', 'rollback version must match current version');
  return structuredClone(value);
}

function normalizeDependencyEvidence(value, executable) {
  assertObject(value, 'desired_state.mcp.dependency_evidence');
  assertKeys(value, ['state', 'executable_identifier', 'exact_version', 'manager_or_origin', 'identity_digest', 'receipt_ref'], 'desired_state.mcp.dependency_evidence');
  assert(['installed_exact', 'installed_unverified', 'missing'].includes(value.state), 'INVALID_REQUEST', 'dependency evidence state is invalid');
  assert(value.executable_identifier === executable, 'DEPENDENCY_EVIDENCE_MISMATCH', 'dependency evidence executable differs');
  if (value.state === 'installed_exact') {
    assertString(value.exact_version, 'desired_state.mcp.dependency_evidence.exact_version');
    assert(/^v?\d+(?:\.\d+)+(?:[-+][0-9A-Za-z.-]+)?$/.test(value.exact_version), 'DEPENDENCY_EVIDENCE_UNVERIFIED', 'dependency version must be exact');
    assertString(value.manager_or_origin, 'desired_state.mcp.dependency_evidence.manager_or_origin');
    assert(DIGEST_PATTERN.test(value.identity_digest), 'DEPENDENCY_EVIDENCE_UNVERIFIED', 'dependency identity digest must be sha256');
    assertString(value.receipt_ref, 'desired_state.mcp.dependency_evidence.receipt_ref');
  }
  return structuredClone(value);
}

function dynamicRunnerInInvocation(executable, args) {
  const normalized = String(executable).toLowerCase().replace(/\s+/g, '-');
  if (FORBIDDEN_EXECUTABLES.has(normalized)) return true;
  const invocation = [executable, ...args].join(' ').toLowerCase();
  return [/(?:^|\s)npx(?:$|\s)/, /npm\s+exec/, /pnpm\s+dlx/, /yarn\s+dlx/, /(?:^|\s)bunx(?:$|\s)/].some((pattern) => pattern.test(invocation));
}

function normalizeEndpoint(value, deps) {
  assertString(value, 'desired_state.mcp.endpoint_reference');
  let endpoint;
  try { endpoint = new URL(value); } catch { throw new ContractError('INVALID_REQUEST', 'endpoint_reference must be absolute'); }
  assert(!endpoint.username && !endpoint.password && !endpoint.search, 'SECRET_INPUT_FORBIDDEN', 'endpoint credentials and query strings are forbidden');
  const local = ['localhost', '127.0.0.1', '::1'].includes(endpoint.hostname);
  assert(endpoint.protocol === 'https:' || (deps.allowLocalHttpFixture === true && local && endpoint.protocol === 'http:'), 'INSECURE_ENDPOINT', 'endpoint must use HTTPS');
  endpoint.hash = '';
  return endpoint.toString();
}

function normalizeCliPayload(value, currentVersion) {
  assertObject(value, 'desired_state.cli');
  assertKeys(value, ['lifecycle_scripts', 'rollback_source'], 'desired_state.cli');
  assertObject(value.lifecycle_scripts, 'desired_state.cli.lifecycle_scripts');
  assertKeys(value.lifecycle_scripts, ['required', 'state', 'evidence'], 'desired_state.cli.lifecycle_scripts');
  assert(typeof value.lifecycle_scripts.required === 'boolean', 'INVALID_REQUEST', 'lifecycle_scripts.required must be boolean');
  assert(Array.isArray(value.lifecycle_scripts.evidence), 'INVALID_REQUEST', 'lifecycle_scripts.evidence must be an array');
  if (value.lifecycle_scripts.required) {
    assert(value.lifecycle_scripts.state === 'reviewed_and_authorized' && value.lifecycle_scripts.evidence.length > 0, 'LIFECYCLE_REVIEW_REQUIRED', 'required lifecycle scripts need review evidence');
  } else {
    assert(value.lifecycle_scripts.state === 'disabled', 'LIFECYCLE_POLICY_INVALID', 'non-required lifecycle scripts must be disabled');
  }
  return {
    lifecycle_scripts: structuredClone(value.lifecycle_scripts),
    rollback_source: normalizeRollbackSource(value.rollback_source, currentVersion),
  };
}

function normalizeMcpPayload(value, identity, deps) {
  assertObject(value, 'desired_state.mcp');
  if (identity.surface_path === 'local_process') {
    assertKeys(value, ['executable_identifier', 'arguments', 'environment_reference_names', 'dependency_evidence'], 'desired_state.mcp');
    assertString(value.executable_identifier, 'desired_state.mcp.executable_identifier', SIMPLE_IDENTIFIER_PATTERN);
    assert(Array.isArray(value.arguments) && value.arguments.length <= 64, 'INVALID_REQUEST', 'desired_state.mcp.arguments must be bounded');
    value.arguments.forEach((argument, index) => assertString(argument, `desired_state.mcp.arguments[${index}]`));
    return {
      executable_identifier: value.executable_identifier,
      arguments: [...value.arguments],
      environment_reference_names: normalizeReferences(value.environment_reference_names, 'desired_state.mcp.environment_reference_names'),
      dependency_evidence: normalizeDependencyEvidence(value.dependency_evidence, value.executable_identifier),
    };
  }
  if (identity.surface_path === 'remote_endpoint') {
    assertKeys(value, ['endpoint_reference', 'auth_reference_names', 'header_reference_names'], 'desired_state.mcp');
    return {
      endpoint_reference: normalizeEndpoint(value.endpoint_reference, deps),
      auth_reference_names: normalizeReferences(value.auth_reference_names, 'desired_state.mcp.auth_reference_names'),
      header_reference_names: normalizeHeaderReferences(value.header_reference_names, 'desired_state.mcp.header_reference_names'),
    };
  }
  assertKeys(value, ['provider'], 'desired_state.mcp');
  assertString(value.provider, 'desired_state.mcp.provider');
  return { provider: value.provider };
}

function computeStateDigest(state) {
  return sha256(canonicalStringify({
    identity: state.identity,
    version: state.version,
    runtime_fingerprints: state.runtime_fingerprints,
  }));
}

function validateRequest(rawRequest, deps = {}) {
  assertObject(rawRequest, 'connection_update_request');
  scanLiteralSecrets(rawRequest);
  assertKeys(rawRequest, ['schema_version', 'system', 'connection_ref', 'surface_id', 'surface_type', 'assessment_ref', 'current_inventory_ref', 'current_validation_ref', 'current_state', 'desired_state', 'reason', 'approval', 'rollback_required'], 'connection_update_request');
  assert(rawRequest.schema_version === SCHEMA_VERSION, 'INVALID_REQUEST', 'schema_version must be "1"');
  for (const field of ['system', 'connection_ref', 'surface_id', 'assessment_ref', 'current_inventory_ref', 'current_validation_ref']) assertString(rawRequest[field], field, IDENTIFIER_PATTERN);
  assert(['cli', 'mcp'].includes(rawRequest.surface_type), 'INVALID_REQUEST', 'surface_type must be cli or mcp');
  assert(rawRequest.rollback_required === true, 'ROLLBACK_REQUIRED', 'rollback_required must be true');
  assertObject(rawRequest.current_state, 'current_state');
  assertKeys(rawRequest.current_state, ['state_digest', 'identity', 'version', 'runtime_fingerprints'], 'current_state');
  assert(DIGEST_PATTERN.test(rawRequest.current_state.state_digest), 'INVALID_REQUEST', 'current_state.state_digest must be sha256');
  assertObject(rawRequest.desired_state, 'desired_state');
  assertKeys(rawRequest.desired_state, ['identity', 'version', 'cli', 'mcp'], 'desired_state');
  assertObject(rawRequest.reason, 'reason');
  assertKeys(rawRequest.reason, ['type', 'evidence'], 'reason');
  assert(['user_requested', 'drift', 'security', 'compatibility', 'capability_change'].includes(rawRequest.reason.type), 'INVALID_REQUEST', 'reason.type is invalid');
  assert(Array.isArray(rawRequest.reason.evidence) && rawRequest.reason.evidence.length <= 32, 'INVALID_REQUEST', 'reason.evidence must be bounded');
  rawRequest.reason.evidence.forEach((item, index) => assertString(item, `reason.evidence[${index}]`));
  assertObject(rawRequest.approval, 'approval');
  assertKeys(rawRequest.approval, ['plan_ref', 'approved'], 'approval');
  assert(rawRequest.approval.plan_ref === null || typeof rawRequest.approval.plan_ref === 'string', 'INVALID_REQUEST', 'approval.plan_ref is invalid');
  assert(typeof rawRequest.approval.approved === 'boolean', 'INVALID_REQUEST', 'approval.approved must be boolean');

  const normalized = structuredClone(rawRequest);
  normalized.reason.evidence = uniqueSorted(normalized.reason.evidence);
  normalized.current_state.runtime_fingerprints = normalizeRuntimeFingerprints(normalized.current_state.runtime_fingerprints, 'current_state.runtime_fingerprints');
  if (normalized.surface_type === 'cli') {
    normalized.current_state.identity = normalizeCliIdentity(normalized.current_state.identity, 'current_state.identity');
    normalized.desired_state.identity = normalizeCliIdentity(normalized.desired_state.identity, 'desired_state.identity');
    normalized.current_state.version = normalizeVersion(normalized.current_state.version, 'current_state.version');
    normalized.desired_state.version = normalizeVersion(normalized.desired_state.version, 'desired_state.version');
    normalized.desired_state.cli = normalizeCliPayload(normalized.desired_state.cli, normalized.current_state.version);
    assert(normalized.desired_state.mcp === null, 'INVALID_REQUEST', 'desired_state.mcp must be null for CLI');
  } else {
    normalized.current_state.identity = normalizeMcpIdentity(normalized.current_state.identity, 'current_state.identity');
    normalized.desired_state.identity = normalizeMcpIdentity(normalized.desired_state.identity, 'desired_state.identity');
    normalized.current_state.version = normalizeVersion(normalized.current_state.version, 'current_state.version', true);
    normalized.desired_state.version = normalizeVersion(normalized.desired_state.version, 'desired_state.version', true);
    normalized.desired_state.mcp = normalizeMcpPayload(normalized.desired_state.mcp, normalized.desired_state.identity, deps);
    assert(normalized.desired_state.cli === null, 'INVALID_REQUEST', 'desired_state.cli must be null for MCP');
  }
  return normalized;
}

function createContext(deps = {}) {
  return {
    homeDir: deps.homeDir || os.homedir(),
    projectRoot: path.resolve(deps.projectRoot || process.cwd()),
  };
}

function cliTransactionIdentity(request, version) {
  return {
    system: request.system,
    packageNames: request.current_state.identity.package_names,
    binaryNames: request.current_state.identity.binary_names,
    manager: request.current_state.identity.manager,
    scope: request.current_state.identity.scope,
    version,
  };
}

function readInjectedInventory(request, deps) {
  assert(typeof deps.inventory === 'function', 'INJECTED_INVENTORY_REQUIRED', 'CLI update requires an injected inventory provider');
  const result = deps.inventory({ system: request.system, surface_id: request.surface_id, probe_level: 'n0' });
  const inventory = result?.surface_inventory || result;
  assertObject(inventory, 'inventory');
  return inventory;
}

function observedCliFingerprints(snapshot) {
  return [{ runtime: 'npm', fingerprint: snapshot.fingerprint }];
}

function observedMcpFingerprints(states) {
  return states.map((state) => ({
    runtime: state.runtime,
    target_ref: state.target_ref,
    ...fingerprint(state),
  })).sort((left, right) => canonicalStringify(left).localeCompare(canonicalStringify(right)));
}

function sameMaterial(left, right) {
  return canonicalStringify(left) === canonicalStringify(right);
}

function logicalHomePath(file, homeDir) {
  const resolved = path.resolve(file);
  const home = path.resolve(homeDir);
  return resolved.startsWith(`${home}${path.sep}`)
    ? `$HOME${resolved.slice(home.length)}`
    : resolved;
}

function resolveRollbackEvidence(request, deps) {
  if (typeof deps.resolveRollbackSource !== 'function') return { evidence: null, blocker: 'rollback_source_unproven' };
  let evidence;
  try { evidence = deps.resolveRollbackSource(structuredClone(request.desired_state.cli.rollback_source)); }
  catch { return { evidence: null, blocker: 'rollback_source_unproven' }; }
  return sameMaterial(evidence, request.desired_state.cli.rollback_source)
    ? { evidence, blocker: null }
    : { evidence: null, blocker: 'rollback_source_unproven' };
}

function resolveDependencyEvidence(request, deps) {
  if (typeof deps.resolveDependencyEvidence !== 'function') return { evidence: null, blocker: 'dependency_evidence_unverified' };
  let evidence;
  try { evidence = deps.resolveDependencyEvidence(structuredClone(request.desired_state.mcp.dependency_evidence)); }
  catch { return { evidence: null, blocker: 'dependency_evidence_unverified' }; }
  if (!sameMaterial(evidence, request.desired_state.mcp.dependency_evidence)) return { evidence: null, blocker: 'dependency_evidence_mismatch' };
  return evidence.state === 'installed_exact'
    ? { evidence, blocker: null }
    : { evidence, blocker: evidence.state === 'missing' ? 'dependency_missing' : 'dependency_evidence_unverified' };
}

function desiredClaudeConfig(request) {
  const identity = request.desired_state.identity;
  const desired = request.desired_state.mcp;
  if (identity.surface_path === 'local_process') {
    const env = Object.fromEntries(desired.environment_reference_names.map((name) => [name, `\${${name}}`]));
    return {
      type: 'stdio',
      command: desired.executable_identifier,
      args: desired.arguments,
      ...(Object.keys(env).length ? { env } : {}),
    };
  }
  const headers = Object.fromEntries([
    ...desired.auth_reference_names.map((name) => ['Authorization', `Bearer \${${name}}`]),
    ...desired.header_reference_names.map((item) => [item.header_name, `\${${item.reference_name}}`]),
  ]);
  return {
    type: identity.transport,
    url: desired.endpoint_reference,
    ...(Object.keys(headers).length ? { headers } : {}),
  };
}

function desiredCodexConfig(request) {
  const identity = request.desired_state.identity;
  const desired = request.desired_state.mcp;
  if (identity.surface_path === 'local_process') {
    return {
      command: desired.executable_identifier,
      args: desired.arguments,
      ...(desired.environment_reference_names.length ? { env_vars: desired.environment_reference_names } : {}),
    };
  }
  return {
    url: desired.endpoint_reference,
    ...(desired.auth_reference_names.length ? { bearer_token_env_var: desired.auth_reference_names[0] } : {}),
    ...(desired.header_reference_names.length ? {
      env_http_headers: Object.fromEntries(desired.header_reference_names.map((item) => [item.header_name, item.reference_name])),
    } : {}),
  };
}

function structuralIdentityChanged(request) {
  return !sameMaterial(request.current_state.identity, request.desired_state.identity);
}

function baseHashPayload(request, plan) {
  return {
    system: request.system,
    connection_ref: request.connection_ref,
    surface_id: request.surface_id,
    surface_type: request.surface_type,
    assessment_ref: request.assessment_ref,
    current_inventory_ref: request.current_inventory_ref,
    current_validation_ref: request.current_validation_ref,
    current_state: {
      state_digest: request.current_state.state_digest,
      identity: request.current_state.identity,
      version: request.current_state.version,
      runtime_fingerprints: request.current_state.runtime_fingerprints,
    },
    desired_state: request.desired_state,
    reason: request.reason,
    action: plan.action,
    runtime_deltas: plan.runtime_deltas,
    expected_delta: plan.expected_delta,
    exact_evidence: plan.exact_evidence,
    rollback_plan: plan.rollback_plan,
    validation_requirements: plan.validation_requirements,
    blockers: plan.blockers,
  };
}

function finalizePlan(request, core) {
  const planHash = sha256(canonicalStringify(baseHashPayload(request, core)));
  return {
    plan_ref: `connection-update-plan:${planHash}`,
    plan_hash: planHash,
    ...core,
  };
}

function buildCliPlan(request, deps, context) {
  const currentIdentity = cliTransactionIdentity(request, request.current_state.version.value);
  const desiredIdentity = cliTransactionIdentity(request, request.desired_state.version.value);
  const inventory = readInjectedInventory(request, deps);
  const normalize = (value) => String(value).toLowerCase();
  const snapshot = snapshotInstalledState(inventory, currentIdentity, normalize);
  const blockers = [];
  if (computeStateDigest(request.current_state) !== request.current_state.state_digest) blockers.push('current_state_digest_mismatch');
  if (inventory.snapshot?.snapshot_ref !== request.current_inventory_ref) blockers.push('current_inventory_ref_mismatch');
  if (!sameMaterial(observedCliFingerprints(snapshot), request.current_state.runtime_fingerprints)) blockers.push('current_fingerprint_mismatch');
  const currentDelta = validateExactInstallationDelta(inventory, currentIdentity, normalize);
  const absent = snapshot.surfaces.length === 0;
  if (absent) blockers.push('connection_absent');
  else if (!currentDelta.passed) blockers.push(...currentDelta.discrepancies.map((item) => `current_state_unproven:${item}`));

  let action = 'blocked';
  let exactEvidence = null;
  let argv = null;
  let rollbackArgv = null;
  if (structuralIdentityChanged(request)) {
    action = 'reassess';
    blockers.length = 0;
    blockers.push('structural_identity_change');
  } else if (request.current_state.identity.manager !== 'npm') {
    blockers.push('pipx_update_unsupported');
  } else if (!absent && currentDelta.passed && request.current_state.version.value === request.desired_state.version.value) {
    action = blockers.length ? 'blocked' : 'no_op';
  } else if (!absent && currentDelta.passed) {
    const rollback = resolveRollbackEvidence(request, deps);
    if (rollback.blocker) blockers.push(rollback.blocker);
    exactEvidence = rollback.evidence;
    const manager = preflightManager('npm', deps, context);
    blockers.push(...manager.blockers);
    if (!blockers.length) {
      const managerPath = logicalHomePath(manager.managerPath, context.homeDir);
      argv = buildExactInstallArgv({
        manager: 'npm',
        managerPath,
        packageName: request.desired_state.identity.package,
        version: request.desired_state.version.value,
        lifecycleScripts: request.desired_state.cli.lifecycle_scripts,
      });
      rollbackArgv = buildLocalRestoreArgv({
        manager: 'npm',
        managerPath,
        sourceRef: request.desired_state.cli.rollback_source.source_ref,
      });
      action = 'update';
    }
  }

  const desiredDigest = computeStateDigest({
    identity: request.desired_state.identity,
    version: request.desired_state.version,
    runtime_fingerprints: request.current_state.runtime_fingerprints,
  });
  const runtimeDeltas = [{
    runtime: 'npm',
    action,
    from_version: request.current_state.version.value,
    to_version: request.desired_state.version.value,
    argv,
  }];
  const core = {
    action,
    current_state_digest: request.current_state.state_digest,
    desired_state_digest: desiredDigest,
    snapshot_before_ref: snapshot.fingerprint,
    runtime_deltas: runtimeDeltas,
    expected_delta: { manager: 'npm', exact_version: request.desired_state.version.value },
    exact_evidence: exactEvidence,
    rollback_plan: {
      required: true,
      transaction: 'restore_previous_exact_version',
      argv: rollbackArgv,
      previous_exact_version: request.current_state.version.value,
      source: exactEvidence,
    },
    validation_requirements: ['inventory_exact_version', 'validar-connection'],
    blockers: uniqueSorted(blockers),
  };
  return { plan: finalizePlan(request, core), inventory, snapshot, currentIdentity, desiredIdentity };
}

function buildMcpPlan(request, deps, context) {
  const current = request.current_state.identity;
  const desired = request.desired_state.identity;
  const desiredDigest = computeStateDigest({
    identity: desired,
    version: request.desired_state.version,
    runtime_fingerprints: request.current_state.runtime_fingerprints,
  });
  if (structuralIdentityChanged(request)) {
    const core = {
      action: 'reassess',
      current_state_digest: request.current_state.state_digest,
      desired_state_digest: desiredDigest,
      snapshot_before_ref: null,
      runtime_deltas: [],
      expected_delta: { configuration: 'not_applicable' },
      exact_evidence: null,
      rollback_plan: { required: false, transaction: 'not_applicable', targets: [] },
      validation_requirements: ['avaliar-connection'],
      blockers: ['structural_identity_change'],
    };
    return { plan: finalizePlan(request, core), states: [], mutations: [] };
  }
  if (current.surface_path === 'managed_bridge') {
    const core = {
      action: 'operator_handoff',
      current_state_digest: request.current_state.state_digest,
      desired_state_digest: desiredDigest,
      snapshot_before_ref: null,
      runtime_deltas: current.runtime_targets.map((runtime) => ({ runtime, action: 'operator_handoff' })),
      expected_delta: { configuration: 'operator_managed' },
      exact_evidence: null,
      rollback_plan: { required: false, transaction: 'not_applicable', targets: [] },
      validation_requirements: ['operator-ui'],
      blockers: [],
    };
    return { plan: finalizePlan(request, core), states: [], mutations: [] };
  }

  const targets = resolveConfigTargets(current.runtime_targets, deps.configTargets, context, deps);
  const states = targets.map((target) => readTarget(target, deps.fsApi || fs));
  const blockers = [];
  if (computeStateDigest(request.current_state) !== request.current_state.state_digest) blockers.push('current_state_digest_mismatch');
  const observed = observedMcpFingerprints(states);
  if (!sameMaterial(observed, request.current_state.runtime_fingerprints)) blockers.push('current_fingerprint_mismatch');
  let exactEvidence = null;
  if (desired.surface_path === 'local_process') {
    if (dynamicRunnerInInvocation(request.desired_state.mcp.executable_identifier, request.desired_state.mcp.arguments)) blockers.push('dynamic_runner_forbidden');
    const dependency = resolveDependencyEvidence(request, deps);
    if (dependency.blocker) blockers.push(dependency.blocker);
    exactEvidence = dependency.evidence;
  }
  const mutations = states.map((state) => {
    const expected = state.runtime === 'claude-code' ? desiredClaudeConfig(request) : desiredCodexConfig(request);
    return { expected, ...prepareTargetMutation(state, current.server_identifier, expected, { allowReplace: true }) };
  });
  for (const [index, mutation] of mutations.entries()) {
    if (mutation.comparison === 'absent') blockers.push(`connection_absent:${states[index].runtime}`);
    if (mutation.comparison === 'invalid') blockers.push(mutation.blocker || `configuration_invalid:${states[index].runtime}`);
  }
  let action = 'blocked';
  if (!blockers.length) action = mutations.some((item) => item.comparison === 'divergent') ? 'update' : 'no_op';
  const runtimeDeltas = states.map((state, index) => ({
    runtime: state.runtime,
    action: blockers.length ? 'blocked' : mutations[index].comparison === 'equivalent' ? 'no_op' : 'update',
    target_ref: state.target_ref,
    before_digest: state.content_digest,
    after_digest: mutations[index].afterBytes ? sha256(mutations[index].afterBytes) : state.content_digest,
  }));
  const snapshotBeforeRef = snapshotRef(observed, (item) => item);
  const core = {
    action,
    current_state_digest: request.current_state.state_digest,
    desired_state_digest: desiredDigest,
    snapshot_before_ref: snapshotBeforeRef,
    runtime_deltas: runtimeDeltas,
    expected_delta: {
      transaction: 'all_or_nothing',
      runtimes: runtimeDeltas.map(({ runtime, action: runtimeAction, after_digest }) => ({ runtime, action: runtimeAction, after_digest })),
    },
    exact_evidence: exactEvidence,
    rollback_plan: {
      required: true,
      transaction: 'all_or_nothing',
      targets: states.map((state) => ({
        runtime: state.runtime,
        target_ref: state.target_ref,
        restore: state.exists ? 'bytes_existence_and_mode' : 'remove_created_file',
      })),
    },
    validation_requirements: ['configuration_exact', 'validar-connection'],
    blockers: uniqueSorted(blockers),
  };
  return { plan: finalizePlan(request, core), states, mutations };
}

function buildPlan(rawRequest, deps = {}) {
  const request = validateRequest(rawRequest, deps);
  const context = createContext(deps);
  const built = request.surface_type === 'cli'
    ? buildCliPlan(request, deps, context)
    : buildMcpPlan(request, deps, context);
  return { request, context, ...built };
}

function handoffFor(request, plan, failures = []) {
  if (plan.action === 'reassess') return { next_artifact: 'avaliar-connection', assimilation_mode: null };
  if (plan.action === 'operator_handoff') return { next_artifact: 'operator-ui', assimilation_mode: null };
  if (failures.includes('connection_absent') || failures.some((item) => item.startsWith('connection_absent:'))) {
    return { next_artifact: request.surface_type === 'cli' ? 'adicionar-cli' : 'adicionar-mcp', assimilation_mode: null };
  }
  if (failures.some((item) => item.startsWith('approval_'))) return { next_artifact: 'decisao-humana', assimilation_mode: null };
  if (['update', 'no_op'].includes(plan.action)) return { next_artifact: 'validar-connection', assimilation_mode: null };
  return { next_artifact: 'decisao-humana', assimilation_mode: null };
}

function outputFor(request, plan, overrides = {}) {
  const failures = uniqueSorted(overrides.failures || plan.blockers);
  const status = overrides.status || (plan.action === 'update' ? 'planned' : plan.action);
  const updated = status === 'updated';
  return {
    connection_update: {
      plan_ref: plan.plan_ref,
      action: plan.action,
      status,
      connection_update_plan: plan,
      snapshot_before_ref: plan.snapshot_before_ref,
      snapshot_after_ref: overrides.snapshot_after_ref ?? null,
      expected_delta_proven: overrides.expected_delta_proven === true,
      previous_state: overrides.previous_state || {
        state_digest: request.current_state.state_digest,
        identity: request.current_state.identity,
        version: request.current_state.version,
      },
      resulting_state: overrides.resulting_state || null,
      rollback: overrides.rollback || {
        required: plan.rollback_plan.required,
        attempted: false,
        status: 'not_attempted',
      },
      technical_connection_status: overrides.technical_connection_status || (updated ? 'updated_pending_validation' : 'unchanged'),
      capability_delta: overrides.capability_delta || {
        state: updated ? 'pending_validation' : 'none',
        added: [],
        changed: [],
        removed: [],
      },
      secret_values_read: false,
      connection_state: { authentication: 'unverified', operation: 'unverified' },
      handoff: overrides.handoff || handoffFor(request, plan, failures),
      quality_gate: {
        passed: overrides.passed ?? (plan.action !== 'blocked'),
        failures,
      },
    },
  };
}

function planUpdate(rawRequest, deps = {}) {
  const { request, plan } = buildPlan(rawRequest, deps);
  if (['reassess', 'operator_handoff'].includes(plan.action)) {
    return outputFor(request, plan, { status: plan.action, passed: true, failures: [] });
  }
  return outputFor(request, plan);
}

function approvalFailures(request, plan) {
  const failures = [];
  if (request.approval.approved !== true) failures.push('approval_missing');
  if (request.approval.plan_ref !== plan.plan_ref) failures.push('approval_plan_ref_mismatch');
  return failures;
}

function resultingState(request, runtimeFingerprints) {
  const state = {
    identity: request.desired_state.identity,
    version: request.desired_state.version,
    runtime_fingerprints: runtimeFingerprints,
  };
  return { ...state, state_digest: computeStateDigest(state) };
}

function executeCliUpdate(built, deps) {
  const { request, plan, context, currentIdentity, desiredIdentity } = built;
  const immediateInventory = readInjectedInventory(request, deps);
  const immediateSnapshot = snapshotInstalledState(immediateInventory, currentIdentity, (value) => String(value).toLowerCase());
  const immediateDelta = validateExactInstallationDelta(immediateInventory, currentIdentity, (value) => String(value).toLowerCase());
  if (immediateSnapshot.fingerprint !== plan.snapshot_before_ref || !immediateDelta.passed) {
    const failures = ['snapshot_changed_before_effect'];
    return outputFor(request, plan, {
      status: 'blocked',
      passed: false,
      failures,
      handoff: handoffFor(request, plan, failures),
    });
  }

  const updateResult = executeArgv(plan.runtime_deltas[0].argv, deps, context);
  const afterInventory = readInjectedInventory(request, deps);
  const desiredDelta = validateExactInstallationDelta(afterInventory, desiredIdentity, (value) => String(value).toLowerCase());
  if (updateResult.code === 0 && desiredDelta.passed) {
    const afterSnapshot = snapshotInstalledState(afterInventory, desiredIdentity, (value) => String(value).toLowerCase());
    const fingerprints = observedCliFingerprints(afterSnapshot);
    return outputFor(request, plan, {
      status: 'updated',
      passed: true,
      failures: [],
      expected_delta_proven: true,
      snapshot_after_ref: afterSnapshot.fingerprint,
      resulting_state: resultingState(request, fingerprints),
      rollback: { required: true, attempted: false, status: 'not_required' },
      technical_connection_status: 'updated_pending_validation',
      capability_delta: { state: 'pending_validation', added: [], changed: [], removed: [] },
      handoff: { next_artifact: 'validar-connection', assimilation_mode: null },
    });
  }

  const rollbackEvidence = resolveRollbackEvidence(request, deps);
  if (rollbackEvidence.blocker) {
    const failures = ['rollback_source_changed', 'unsafe_residual_state'];
    return outputFor(request, plan, {
      status: 'rolled_back',
      passed: false,
      failures,
      expected_delta_proven: false,
      rollback: { required: true, attempted: false, status: 'unsafe_residual_state' },
      technical_connection_status: 'unsafe_residual_state',
      handoff: { next_artifact: 'decisao-humana', assimilation_mode: null },
    });
  }

  const rollbackResult = executeArgv(plan.rollback_plan.argv, deps, context);
  const restoredInventory = readInjectedInventory(request, deps);
  const restoredDelta = validateExactInstallationDelta(restoredInventory, currentIdentity, (value) => String(value).toLowerCase());
  const restored = rollbackResult.code === 0 && restoredDelta.passed;
  const restoredSnapshot = snapshotInstalledState(restoredInventory, currentIdentity, (value) => String(value).toLowerCase());
  const failures = restored ? [] : uniqueSorted([
    ...(updateResult.code === 0 ? [] : ['update_command_failed']),
    ...desiredDelta.discrepancies,
    ...(rollbackResult.code === 0 ? [] : ['rollback_command_failed']),
    ...restoredDelta.discrepancies.map((item) => `rollback_incomplete:${item}`),
    'unsafe_residual_state',
  ]);
  return outputFor(request, plan, {
    status: 'rolled_back',
    passed: restored,
    failures,
    expected_delta_proven: false,
    snapshot_after_ref: restoredSnapshot.fingerprint,
    resulting_state: restored ? {
      state_digest: request.current_state.state_digest,
      identity: request.current_state.identity,
      version: request.current_state.version,
    } : null,
    rollback: {
      required: true,
      attempted: true,
      status: restored ? 'complete' : 'unsafe_residual_state',
    },
    technical_connection_status: restored ? 'restored_previous_state' : 'unsafe_residual_state',
    capability_delta: { state: 'none', added: [], changed: [], removed: [] },
    handoff: { next_artifact: restored ? null : 'decisao-humana', assimilation_mode: null },
  });
}

function executeMcpUpdate(built, deps) {
  const { request, plan, states, mutations } = built;
  const transaction = executeTargetTransaction(
    states,
    mutations.map((mutation) => ({
      skip: mutation.comparison === 'equivalent',
      afterBytes: mutation.afterBytes,
    })),
    {
      ...deps,
      verifyTarget: (after, index) =>
        compareTargetConfiguration(after, request.current_state.identity.server_identifier, mutations[index].expected).comparison === 'equivalent',
    },
  );

  if (!transaction.completed) {
    const rollbackComplete = transaction.rollback.complete;
    const changed = transaction.changed.length > 0;
    const toctou = transaction.error?.code === 'CONFIG_TARGET_DIGEST_MISMATCH';
    const safeRollback = rollbackComplete && changed;
    const failures = safeRollback ? [] : uniqueSorted([
      toctou ? 'snapshot_changed_before_effect' : 'configuration_write_failed',
      ...transaction.rollback.failures,
      ...(rollbackComplete ? [] : ['unsafe_residual_state']),
    ]);
    return outputFor(request, plan, {
      status: safeRollback || !rollbackComplete ? 'rolled_back' : 'blocked',
      passed: safeRollback,
      failures,
      expected_delta_proven: false,
      rollback: {
        required: true,
        attempted: transaction.rollback.attempted,
        status: safeRollback ? 'complete' : rollbackComplete ? 'not_required' : 'unsafe_residual_state',
      },
      technical_connection_status: safeRollback
        ? 'restored_previous_state'
        : rollbackComplete
          ? 'unchanged'
          : 'unsafe_residual_state',
      capability_delta: { state: 'none', added: [], changed: [], removed: [] },
      handoff: {
        next_artifact: safeRollback ? null : 'decisao-humana',
        assimilation_mode: null,
      },
    });
  }

  const afterStates = states.map((state) => readTarget(state, deps.fsApi || fs));
  const proven = afterStates.every((state, index) =>
    compareTargetConfiguration(state, request.current_state.identity.server_identifier, mutations[index].expected).comparison === 'equivalent',
  );
  const afterFingerprints = observedMcpFingerprints(afterStates);
  const afterRef = snapshotRef(afterFingerprints, (item) => item);
  const failures = proven ? [] : ['expected_delta_not_proven'];
  return outputFor(request, plan, {
    status: proven ? 'updated' : 'blocked',
    passed: proven,
    failures,
    expected_delta_proven: proven,
    snapshot_after_ref: afterRef,
    resulting_state: proven ? resultingState(request, afterFingerprints) : null,
    rollback: { required: true, attempted: false, status: proven ? 'not_required' : 'unsafe_residual_state' },
    technical_connection_status: proven ? 'updated_pending_validation' : 'unsafe_residual_state',
    capability_delta: { state: proven ? 'pending_validation' : 'none', added: [], changed: [], removed: [] },
    handoff: proven
      ? { next_artifact: 'validar-connection', assimilation_mode: null }
      : { next_artifact: 'decisao-humana', assimilation_mode: null },
  });
}

function executeNoOp(built, deps) {
  const { request, plan } = built;
  let stable = false;
  let snapshotAfterRef = null;
  let fingerprints = request.current_state.runtime_fingerprints;
  if (request.surface_type === 'cli') {
    const inventory = readInjectedInventory(request, deps);
    const snapshot = snapshotInstalledState(inventory, built.currentIdentity, (value) => String(value).toLowerCase());
    stable = snapshot.fingerprint === plan.snapshot_before_ref &&
      validateExactInstallationDelta(inventory, built.currentIdentity, (value) => String(value).toLowerCase()).passed;
    snapshotAfterRef = snapshot.fingerprint;
    fingerprints = observedCliFingerprints(snapshot);
  } else {
    const afterStates = built.states.map((state) => readTarget(state, deps.fsApi || fs));
    stable = afterStates.every((state, index) =>
      sameFingerprint(state, built.states[index]) &&
      compareTargetConfiguration(state, request.current_state.identity.server_identifier, built.mutations[index].expected).comparison === 'equivalent',
    );
    fingerprints = observedMcpFingerprints(afterStates);
    snapshotAfterRef = snapshotRef(fingerprints, (item) => item);
  }
  const failures = stable ? [] : ['snapshot_changed_before_effect'];
  return outputFor(request, plan, {
    status: stable ? 'no_op' : 'blocked',
    passed: stable,
    failures,
    expected_delta_proven: stable,
    snapshot_after_ref: snapshotAfterRef,
    resulting_state: stable ? {
      state_digest: request.current_state.state_digest,
      identity: request.current_state.identity,
      version: request.current_state.version,
      runtime_fingerprints: fingerprints,
    } : null,
    rollback: { required: plan.rollback_plan.required, attempted: false, status: 'not_required' },
    capability_delta: { state: 'none', added: [], changed: [], removed: [] },
    handoff: stable
      ? { next_artifact: 'validar-connection', assimilation_mode: null }
      : { next_artifact: 'decisao-humana', assimilation_mode: null },
  });
}

function executeUpdate(rawRequest, deps = {}) {
  const built = buildPlan(rawRequest, deps);
  const { request, plan } = built;
  if (plan.action === 'reassess') {
    return outputFor(request, plan, {
      status: 'reassess',
      passed: true,
      failures: [],
      handoff: { next_artifact: 'avaliar-connection', assimilation_mode: null },
    });
  }
  if (plan.action === 'operator_handoff') {
    return outputFor(request, plan, {
      status: 'operator_handoff',
      passed: true,
      failures: [],
      handoff: { next_artifact: 'operator-ui', assimilation_mode: null },
    });
  }
  if (plan.action === 'blocked') {
    return outputFor(request, plan, { status: 'blocked', passed: false });
  }
  const approval = approvalFailures(request, plan);
  if (approval.length) {
    return outputFor(request, plan, {
      status: 'blocked',
      passed: false,
      failures: approval,
      handoff: { next_artifact: 'decisao-humana', assimilation_mode: null },
    });
  }
  if (plan.action === 'no_op') return executeNoOp(built, deps);
  return request.surface_type === 'cli'
    ? executeCliUpdate(built, deps)
    : executeMcpUpdate(built, deps);
}

function normalizeValidation(value, field) {
  assertObject(value, field);
  assertKeys(value, ['validation_ref', 'operations'], field);
  assertString(value.validation_ref, `${field}.validation_ref`, IDENTIFIER_PATTERN);
  assert(Array.isArray(value.operations) && value.operations.length <= 128, 'INVALID_REQUEST', `${field}.operations must be bounded`);
  const operations = value.operations.map((item, index) => {
    assertObject(item, `${field}.operations[${index}]`);
    assertKeys(item, ['operation', 'state', 'capability_state'], `${field}.operations[${index}]`);
    for (const key of ['operation', 'state', 'capability_state']) assertString(item[key], `${field}.operations[${index}].${key}`);
    return structuredClone(item);
  });
  operations.sort((left, right) => left.operation.localeCompare(right.operation));
  return { validation_ref: value.validation_ref, operations };
}

function finalizePostValidation(rawInput) {
  assertObject(rawInput, 'validation_finalization');
  assertKeys(rawInput, ['previous_validation', 'current_validation'], 'validation_finalization');
  const previous = normalizeValidation(rawInput.previous_validation, 'previous_validation');
  const current = normalizeValidation(rawInput.current_validation, 'current_validation');
  const before = new Map(previous.operations.map((item) => [item.operation, item]));
  const after = new Map(current.operations.map((item) => [item.operation, item]));
  const added = [...after.keys()].filter((operation) => !before.has(operation)).sort();
  const removed = [...before.keys()].filter((operation) => !after.has(operation)).sort();
  const changed = [...after.keys()].filter((operation) =>
    before.has(operation) && canonicalStringify(before.get(operation)) !== canonicalStringify(after.get(operation)),
  ).sort();
  const relevant = added.length > 0 || removed.length > 0 || changed.length > 0;
  return {
    previous_validation_ref: previous.validation_ref,
    current_validation_ref: current.validation_ref,
    capability_delta: {
      state: relevant ? 'detected' : 'none',
      added,
      changed,
      removed,
    },
    handoff: {
      next_artifact: relevant ? 'assimilar-connection' : null,
      assimilation_mode: relevant ? 'refresh' : null,
    },
    assimilation_executed: false,
    technical_update_rolled_back: false,
  };
}

function parseCliArgs(argv) {
  const subcommand = argv[0];
  assert(['plan', 'execute', 'finalize'].includes(subcommand), 'INVALID_ARGUMENTS', 'subcommand must be plan, execute or finalize');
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
  return options;
}

function readJsonFile(file, fsApi = fs) {
  const stat = fsApi.statSync(file);
  assert(stat.isFile() && stat.size <= MAX_INPUT_SIZE, 'INVALID_ARGUMENTS', 'JSON input is invalid or too large');
  return JSON.parse(fsApi.readFileSync(file, 'utf8'));
}

function main(argv = process.argv.slice(2), deps = {}) {
  try {
    const options = parseCliArgs(argv);
    const fsApi = deps.fsApi || fs;
    const request = readJsonFile(options.request, fsApi);
    const runtimeDeps = options.targets
      ? { ...deps, configTargets: readJsonFile(options.targets, fsApi) }
      : deps;
    const output = options.subcommand === 'finalize'
      ? finalizePostValidation(request)
      : options.subcommand === 'plan'
        ? planUpdate(request, runtimeDeps)
        : executeUpdate(request, runtimeDeps);
    process.stdout.write(`${JSON.stringify(output, null, 2)}\n`);
    const gate = output.connection_update?.quality_gate;
    return gate && gate.passed !== true ? 3 : 0;
  } catch (error) {
    process.stderr.write(`${JSON.stringify({ error: error.code || 'INVALID_REQUEST', message: sanitizeErrorMessage(error.message) })}\n`);
    return 2;
  }
}

if (require.main === module) process.exitCode = main();

module.exports = {
  ContractError,
  buildPlan,
  computeStateDigest,
  executeUpdate,
  finalizePostValidation,
  main,
  parseCliArgs,
  planUpdate,
  validateRequest,
};
