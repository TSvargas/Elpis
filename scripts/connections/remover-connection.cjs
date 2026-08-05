#!/usr/bin/env node
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');

const {
  baselineAbsent,
  buildLocalRestoreArgv,
  buildUninstallArgv,
  executeArgv,
  preflightManager,
  snapshotInstalledState,
  validateExactInstallationDelta,
} = require('./connection-cli-transaction.cjs');
const {
  ContractError,
  canonicalStringify,
  compareTargetConfiguration,
  executeTargetTransaction,
  fingerprint,
  prepareTargetRemoval,
  readTarget,
  resolveConfigTargets,
  restoreState,
  sameFingerprint,
  sanitizeErrorMessage,
  sha256,
  snapshotRef,
} = require('./connection-mcp-transaction.cjs');

const SCHEMA_VERSION = '1';
const MAX_INPUT_SIZE = 1024 * 1024;
const IDENTIFIER_PATTERN = /^[A-Za-z0-9][A-Za-z0-9:._/-]{0,255}$/;
const SIMPLE_IDENTIFIER_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/;
const REFERENCE_PATTERN = /^[A-Z][A-Z0-9_]{0,127}$/;
const DIGEST_PATTERN = /^sha256:[0-9a-f]{64}$/;
const EXACT_VERSION_PATTERN = /^(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$/;
const IMPACT_REF_PATTERN = /^ephemeral:removal-impact:([0-9a-f]{64})$/;
const ENV_REFERENCE_PATTERN = /\$\{([A-Z][A-Z0-9_]{0,127})\}/g;
const SECRET_LITERAL_PATTERN = /(sk-[A-Za-z0-9_-]{12,}|bearer\s+\S+|(?:token|secret|password|passwd|api[_-]?key|client[_-]?secret)\s*[:=]\s*\S+)/i;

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

function scanLiteralSecrets(value, trail = 'connection_removal_request') {
  if (typeof value === 'string') {
    const withoutReferences = value.replace(ENV_REFERENCE_PATTERN, '');
    ENV_REFERENCE_PATTERN.lastIndex = 0;
    assert(!SECRET_LITERAL_PATTERN.test(withoutReferences), 'SECRET_INPUT_FORBIDDEN', `${trail} contains a literal secret`);
    return;
  }
  if (!value || typeof value !== 'object') return;
  for (const [key, child] of Object.entries(value)) scanLiteralSecrets(child, `${trail}.${key}`);
}

function normalizeStringArray(values, field, options = {}) {
  const { allowEmpty = true, pattern = null, max = 128 } = options;
  assert(Array.isArray(values) && values.length <= max, 'INVALID_REQUEST', `${field} must be a bounded array`);
  if (!allowEmpty) assert(values.length > 0, 'INVALID_REQUEST', `${field} must be non-empty`);
  for (const [index, value] of values.entries()) assertString(value, `${field}[${index}]`, pattern);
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
    assertKeys(item, ['runtime', 'fingerprint', 'target_ref', 'exists', 'content_digest', 'mode'], `${field}[${index}]`);
    assertString(item.runtime, `${field}[${index}].runtime`, SIMPLE_IDENTIFIER_PATTERN);
    if (item.fingerprint !== undefined) assert(DIGEST_PATTERN.test(item.fingerprint), 'INVALID_REQUEST', `${field}[${index}].fingerprint must be sha256`);
    if (item.target_ref !== undefined) assert(DIGEST_PATTERN.test(item.target_ref), 'INVALID_REQUEST', `${field}[${index}].target_ref must be sha256`);
    if (item.content_digest !== undefined) assert(DIGEST_PATTERN.test(item.content_digest), 'INVALID_REQUEST', `${field}[${index}].content_digest must be sha256`);
    if (item.exists !== undefined) assert(typeof item.exists === 'boolean', 'INVALID_REQUEST', `${field}[${index}].exists must be boolean`);
    if (item.mode !== undefined) assert(item.mode === null || Number.isInteger(item.mode), 'INVALID_REQUEST', `${field}[${index}].mode is invalid`);
    return structuredClone(item);
  });
  return normalized.sort((left, right) => canonicalStringify(left).localeCompare(canonicalStringify(right)));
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
    package_names: normalizeStringArray(value.package_names, `${field}.package_names`, { allowEmpty: false, pattern: /^[A-Za-z0-9@/._-]+$/, max: 32 }),
    binary_names: normalizeStringArray(value.binary_names, `${field}.binary_names`, { allowEmpty: false, pattern: SIMPLE_IDENTIFIER_PATTERN, max: 32 }),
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
  const runtimeTargets = normalizeStringArray(value.runtime_targets, `${field}.runtime_targets`, { allowEmpty: false, pattern: SIMPLE_IDENTIFIER_PATTERN, max: 2 });
  const accepted = value.surface_path === 'managed_bridge' ? ['hosted'] : ['claude-code', 'codex'];
  assert(runtimeTargets.every((runtime) => accepted.includes(runtime)), 'UNSUPPORTED_RUNTIME', `${field}.runtime_targets contains an unsupported runtime`);
  return { ...structuredClone(value), runtime_targets: runtimeTargets };
}

function normalizeRollbackSource(value, currentVersion) {
  assertObject(value, 'cli.rollback_source');
  assertKeys(value, ['type', 'source_ref', 'source_digest', 'previous_exact_version'], 'cli.rollback_source');
  assert(['local_artifact', 'verified_local_source'].includes(value.type), 'ROLLBACK_SOURCE_UNPROVEN', 'rollback source type is unsupported');
  assertString(value.source_ref, 'cli.rollback_source.source_ref');
  assert(DIGEST_PATTERN.test(value.source_digest), 'ROLLBACK_SOURCE_UNPROVEN', 'rollback source digest must be sha256');
  assert(EXACT_VERSION_PATTERN.test(value.previous_exact_version), 'ROLLBACK_SOURCE_UNPROVEN', 'rollback version must be exact');
  assert(value.previous_exact_version === currentVersion.value, 'ROLLBACK_SOURCE_UNPROVEN', 'rollback version must match current version');
  return structuredClone(value);
}

function normalizeEvidence(values, field) {
  return normalizeStringArray(values, field, { max: 32 });
}

function normalizeConsumer(value, field) {
  assertObject(value, field);
  assertKeys(value, ['asset_ref', 'asset_type', 'capability_ids', 'criticality', 'fallback', 'evidence'], field);
  assertString(value.asset_ref, `${field}.asset_ref`, IDENTIFIER_PATTERN);
  assert(['task', 'workflow', 'agent', 'kb'].includes(value.asset_type), 'INVALID_REQUEST', `${field}.asset_type is invalid`);
  assert(['critical', 'important', 'optional', 'unknown'].includes(value.criticality), 'INVALID_REQUEST', `${field}.criticality is invalid`);
  assertObject(value.fallback, `${field}.fallback`);
  assertKeys(value.fallback, ['state', 'capability_ref'], `${field}.fallback`);
  assert(['verified', 'proposed', 'absent', 'unknown'].includes(value.fallback.state), 'INVALID_REQUEST', `${field}.fallback.state is invalid`);
  if (value.fallback.capability_ref !== null && value.fallback.capability_ref !== undefined) {
    assertString(value.fallback.capability_ref, `${field}.fallback.capability_ref`, IDENTIFIER_PATTERN);
  }
  return {
    asset_ref: value.asset_ref,
    asset_type: value.asset_type,
    capability_ids: normalizeStringArray(value.capability_ids, `${field}.capability_ids`, { pattern: IDENTIFIER_PATTERN }),
    criticality: value.criticality,
    fallback: {
      state: value.fallback.state,
      capability_ref: value.fallback.capability_ref ?? null,
    },
    evidence: normalizeEvidence(value.evidence, `${field}.evidence`),
  };
}

function normalizeArkHandoff(value, field) {
  assertObject(value, field);
  assertKeys(value, ['action', 'asset_type', 'meta_workflow', 'proposal_ref', 'authorization_required', 'status'], field);
  assert(value.status === 'proposed', 'INVALID_REQUEST', `${field}.status must remain proposed`);
  if (value.action !== undefined) assert(['create', 'update'].includes(value.action), 'INVALID_REQUEST', `${field}.action is invalid`);
  if (value.asset_type !== undefined) assert(['task', 'workflow', 'agent', 'kb'].includes(value.asset_type), 'INVALID_REQUEST', `${field}.asset_type is invalid`);
  for (const key of ['meta_workflow', 'proposal_ref']) {
    if (value[key] !== undefined) assertString(value[key], `${field}.${key}`, IDENTIFIER_PATTERN);
  }
  if (value.authorization_required !== undefined) assert(value.authorization_required === true, 'INVALID_REQUEST', `${field}.authorization_required must be true`);
  return structuredClone(value);
}

function normalizeGate(value) {
  assertObject(value, 'removal_impact.gate');
  assertKeys(value, ['status', 'conditions', 'blockers'], 'removal_impact.gate');
  assert(['safe', 'conditional', 'blocked'].includes(value.status), 'INVALID_REQUEST', 'removal_impact.gate.status is invalid');
  return {
    status: value.status,
    conditions: normalizeStringArray(value.conditions, 'removal_impact.gate.conditions'),
    blockers: normalizeStringArray(value.blockers, 'removal_impact.gate.blockers'),
  };
}

function normalizeRemovalImpact(value, connectionRef) {
  assertObject(value, 'removal_impact');
  assertKeys(value, ['impact_ref', 'impact_digest', 'connection_ref', 'capability_ids', 'consumers', 'inventory_complete', 'evidence_fresh', 'ark_handoffs', 'gate'], 'removal_impact');
  assertString(value.impact_ref, 'removal_impact.impact_ref');
  assert(IMPACT_REF_PATTERN.test(value.impact_ref), 'INVALID_REQUEST', 'removal_impact.impact_ref is invalid');
  assert(DIGEST_PATTERN.test(value.impact_digest), 'INVALID_REQUEST', 'removal_impact.impact_digest must be sha256');
  assert(value.connection_ref === connectionRef, 'IMPACT_CONNECTION_MISMATCH', 'removal impact belongs to another connection');
  assert(typeof value.inventory_complete === 'boolean', 'INVALID_REQUEST', 'removal_impact.inventory_complete must be boolean');
  assert(typeof value.evidence_fresh === 'boolean', 'INVALID_REQUEST', 'removal_impact.evidence_fresh must be boolean');
  assert(Array.isArray(value.consumers) && value.consumers.length <= 128, 'INVALID_REQUEST', 'removal_impact.consumers must be bounded');
  const capabilityIds = normalizeStringArray(value.capability_ids, 'removal_impact.capability_ids', { pattern: IDENTIFIER_PATTERN });
  const consumers = value.consumers.map((item, index) => normalizeConsumer(item, `removal_impact.consumers[${index}]`));
  consumers.sort((left, right) => canonicalStringify(left).localeCompare(canonicalStringify(right)));
  assert(new Set(consumers.map((item) => item.asset_ref)).size === consumers.length, 'INVALID_REQUEST', 'removal_impact consumers must be unique');
  for (const consumer of consumers) {
    assert(consumer.capability_ids.every((item) => capabilityIds.includes(item)), 'INVALID_REQUEST', `consumer ${consumer.asset_ref} references an unknown capability`);
  }
  assert(Array.isArray(value.ark_handoffs) && value.ark_handoffs.length <= 128, 'INVALID_REQUEST', 'removal_impact.ark_handoffs must be bounded');
  const arkHandoffs = value.ark_handoffs.map((item, index) => normalizeArkHandoff(item, `removal_impact.ark_handoffs[${index}]`));
  arkHandoffs.sort((left, right) => canonicalStringify(left).localeCompare(canonicalStringify(right)));
  return {
    impact_ref: value.impact_ref,
    impact_digest: value.impact_digest,
    connection_ref: value.connection_ref,
    capability_ids: capabilityIds,
    consumers,
    inventory_complete: value.inventory_complete,
    evidence_fresh: value.evidence_fresh,
    ark_handoffs: arkHandoffs,
    gate: normalizeGate(value.gate),
  };
}

function calculateImpactGate(impact) {
  const blockers = [];
  if (!impact.inventory_complete) blockers.push('impact_inventory_incomplete');
  if (!impact.evidence_fresh) blockers.push('impact_evidence_stale');
  for (const consumer of impact.consumers) {
    if (consumer.evidence.length === 0) blockers.push(`consumer_evidence_missing:${consumer.asset_ref}`);
    if (consumer.criticality === 'unknown') blockers.push(`consumer_criticality_unknown:${consumer.asset_ref}`);
    if (consumer.fallback.state !== 'verified') blockers.push(`consumer_fallback_${consumer.fallback.state}:${consumer.asset_ref}`);
    if (consumer.fallback.state === 'verified' && !consumer.fallback.capability_ref) blockers.push(`consumer_fallback_reference_missing:${consumer.asset_ref}`);
    if (consumer.criticality === 'critical' && consumer.fallback.state !== 'verified') blockers.push(`critical_consumer_without_fallback:${consumer.asset_ref}`);
  }
  const sortedBlockers = uniqueSorted(blockers);
  if (sortedBlockers.length) return { status: 'blocked', conditions: [], blockers: sortedBlockers };
  const conditions = impact.consumers
    .filter((consumer) => ['important', 'critical'].includes(consumer.criticality))
    .map((consumer) => `acknowledge_consumer:${consumer.asset_ref}`)
    .sort();
  return {
    status: conditions.length ? 'conditional' : 'safe',
    conditions,
    blockers: [],
  };
}

function impactDigestPayload(impact) {
  return {
    connection_ref: impact.connection_ref,
    capability_ids: impact.capability_ids,
    consumers: impact.consumers,
    inventory_complete: impact.inventory_complete,
    evidence_fresh: impact.evidence_fresh,
    ark_handoffs: impact.ark_handoffs,
    gate: impact.gate,
  };
}

function computeImpactDigest(impact) {
  return sha256(canonicalStringify(impactDigestPayload(impact)));
}

function impactIntegrity(impact) {
  const computedDigest = computeImpactDigest(impact);
  const calculatedGate = calculateImpactGate(impact);
  const blockers = [];
  if (computedDigest !== impact.impact_digest) blockers.push('impact_digest_mismatch');
  const refMatch = impact.impact_ref.match(IMPACT_REF_PATTERN);
  if (!refMatch || `sha256:${refMatch[1]}` !== computedDigest) blockers.push('impact_ref_mismatch');
  if (canonicalStringify(calculatedGate) !== canonicalStringify(impact.gate)) blockers.push('impact_gate_mismatch');
  blockers.push(...calculatedGate.blockers);
  return { calculatedGate, computedDigest, blockers: uniqueSorted(blockers) };
}

function normalizeConfigValue(value, field, depth = 0) {
  assert(depth <= 8, 'INVALID_REQUEST', `${field} exceeds maximum depth`);
  if (value === null || typeof value === 'boolean' || typeof value === 'number') return value;
  if (typeof value === 'string') {
    assert(value.length <= 1024, 'INVALID_REQUEST', `${field} is too large`);
    return value;
  }
  if (Array.isArray(value)) {
    assert(value.length <= 64, 'INVALID_REQUEST', `${field} is too large`);
    return value.map((item, index) => normalizeConfigValue(item, `${field}[${index}]`, depth + 1));
  }
  assertObject(value, field);
  assert(Object.keys(value).length <= 64, 'INVALID_REQUEST', `${field} has too many keys`);
  return Object.fromEntries(Object.entries(value).map(([key, child]) => {
    assertString(key, `${field}.key`, /^[A-Za-z0-9_.-]+$/);
    return [key, normalizeConfigValue(child, `${field}.${key}`, depth + 1)];
  }));
}

function extractConfigurationReferences(value, key = null, output = new Set()) {
  if (typeof value === 'string') {
    for (const match of value.matchAll(ENV_REFERENCE_PATTERN)) output.add(match[1]);
    ENV_REFERENCE_PATTERN.lastIndex = 0;
    if (['bearer_token_env_var'].includes(key) && REFERENCE_PATTERN.test(value)) output.add(value);
    return output;
  }
  if (Array.isArray(value)) {
    for (const child of value) {
      if (key === 'env_vars' && typeof child === 'string' && REFERENCE_PATTERN.test(child)) output.add(child);
      extractConfigurationReferences(child, key, output);
    }
    return output;
  }
  if (!value || typeof value !== 'object') return output;
  for (const [childKey, child] of Object.entries(value)) {
    if (key === 'env' && REFERENCE_PATTERN.test(childKey)) output.add(childKey);
    if (key === 'env_http_headers' && typeof child === 'string' && REFERENCE_PATTERN.test(child)) output.add(child);
    extractConfigurationReferences(child, childKey, output);
  }
  return output;
}

function normalizeMcpPayload(value, identity) {
  assertObject(value, 'mcp');
  assertKeys(value, ['expected_configuration', 'credential_reference_names'], 'mcp');
  const references = normalizeStringArray(value.credential_reference_names, 'mcp.credential_reference_names', { pattern: REFERENCE_PATTERN, max: 64 });
  if (identity.surface_path === 'managed_bridge') {
    assertObject(value.expected_configuration, 'mcp.expected_configuration');
    assert(Object.keys(value.expected_configuration).length === 0, 'INVALID_REQUEST', 'managed bridge expected configuration must be empty');
    assert(references.length === 0, 'INVALID_REQUEST', 'managed bridge credential references are externally managed');
    return { expected_configuration: {}, credential_reference_names: [] };
  }
  assertObject(value.expected_configuration, 'mcp.expected_configuration');
  assertKeys(value.expected_configuration, identity.runtime_targets, 'mcp.expected_configuration');
  assert(Object.keys(value.expected_configuration).length === identity.runtime_targets.length, 'INVALID_REQUEST', 'expected configuration must cover every runtime target');
  const expected = Object.fromEntries(identity.runtime_targets.map((runtime) => [
    runtime,
    normalizeConfigValue(value.expected_configuration[runtime], `mcp.expected_configuration.${runtime}`),
  ]));
  const extracted = uniqueSorted([...extractConfigurationReferences(expected)]);
  assert(canonicalStringify(extracted) === canonicalStringify(references), 'CREDENTIAL_REFERENCE_MISMATCH', 'credential reference names do not match expected configuration');
  return { expected_configuration: expected, credential_reference_names: references };
}

function computeStateDigest(state) {
  return sha256(canonicalStringify({
    identity: state.identity,
    version: state.version,
    runtime_fingerprints: state.runtime_fingerprints,
  }));
}

function validateRequest(rawRequest) {
  assertObject(rawRequest, 'connection_removal_request');
  scanLiteralSecrets(rawRequest);
  assertKeys(rawRequest, ['schema_version', 'system', 'connection_ref', 'surface_id', 'surface_type', 'assessment_ref', 'current_inventory_ref', 'current_validation_ref', 'current_assimilation_ref', 'current_state', 'removal_impact', 'cli', 'mcp', 'reason', 'approval', 'rollback_required'], 'connection_removal_request');
  assert(rawRequest.schema_version === SCHEMA_VERSION, 'INVALID_REQUEST', 'schema_version must be "1"');
  for (const field of ['system', 'connection_ref', 'surface_id', 'assessment_ref', 'current_inventory_ref', 'current_validation_ref', 'current_assimilation_ref']) {
    assertString(rawRequest[field], field, IDENTIFIER_PATTERN);
  }
  assert(['cli', 'mcp'].includes(rawRequest.surface_type), 'INVALID_REQUEST', 'surface_type must be cli or mcp');
  assert(rawRequest.rollback_required === true, 'ROLLBACK_REQUIRED', 'rollback_required must be true');
  assertObject(rawRequest.current_state, 'current_state');
  assertKeys(rawRequest.current_state, ['state_digest', 'identity', 'version', 'runtime_fingerprints'], 'current_state');
  assert(DIGEST_PATTERN.test(rawRequest.current_state.state_digest), 'INVALID_REQUEST', 'current_state.state_digest must be sha256');
  assertObject(rawRequest.reason, 'reason');
  assertKeys(rawRequest.reason, ['type', 'evidence'], 'reason');
  assert(['user_requested', 'deprecated', 'security', 'replacement', 'unavailable'].includes(rawRequest.reason.type), 'INVALID_REQUEST', 'reason.type is invalid');
  assertObject(rawRequest.approval, 'approval');
  assertKeys(rawRequest.approval, ['plan_ref', 'approved'], 'approval');
  assert(rawRequest.approval.plan_ref === null || typeof rawRequest.approval.plan_ref === 'string', 'INVALID_REQUEST', 'approval.plan_ref is invalid');
  assert(typeof rawRequest.approval.approved === 'boolean', 'INVALID_REQUEST', 'approval.approved must be boolean');

  const normalized = structuredClone(rawRequest);
  normalized.reason.evidence = normalizeEvidence(rawRequest.reason.evidence, 'reason.evidence');
  normalized.current_state.runtime_fingerprints = normalizeRuntimeFingerprints(rawRequest.current_state.runtime_fingerprints, 'current_state.runtime_fingerprints');
  normalized.removal_impact = normalizeRemovalImpact(rawRequest.removal_impact, rawRequest.connection_ref);
  if (rawRequest.surface_type === 'cli') {
    normalized.current_state.identity = normalizeCliIdentity(rawRequest.current_state.identity, 'current_state.identity');
    normalized.current_state.version = normalizeVersion(rawRequest.current_state.version, 'current_state.version');
    assertObject(rawRequest.cli, 'cli');
    assertKeys(rawRequest.cli, ['rollback_source'], 'cli');
    normalized.cli = { rollback_source: normalizeRollbackSource(rawRequest.cli.rollback_source, normalized.current_state.version) };
    assert(rawRequest.mcp === null, 'INVALID_REQUEST', 'mcp must be null for CLI removal');
  } else {
    normalized.current_state.identity = normalizeMcpIdentity(rawRequest.current_state.identity, 'current_state.identity');
    normalized.current_state.version = normalizeVersion(rawRequest.current_state.version, 'current_state.version', true);
    assert(rawRequest.cli === null, 'INVALID_REQUEST', 'cli must be null for MCP removal');
    normalized.mcp = normalizeMcpPayload(rawRequest.mcp, normalized.current_state.identity);
  }
  return normalized;
}

function createContext(deps = {}) {
  return {
    homeDir: deps.homeDir || os.homedir(),
    projectRoot: path.resolve(deps.projectRoot || process.cwd()),
  };
}

function sameMaterial(left, right) {
  return canonicalStringify(left) === canonicalStringify(right);
}

function readInjectedInventory(request, deps) {
  assert(typeof deps.inventory === 'function', 'INJECTED_INVENTORY_REQUIRED', 'CLI removal requires an injected inventory provider');
  const result = deps.inventory({ system: request.system, surface_id: request.surface_id, probe_level: 'n0' });
  const inventory = result?.surface_inventory || result;
  assertObject(inventory, 'inventory');
  return inventory;
}

function cliTransactionIdentity(request) {
  return {
    system: request.system,
    packageNames: request.current_state.identity.package_names,
    binaryNames: request.current_state.identity.binary_names,
    manager: request.current_state.identity.manager,
    scope: request.current_state.identity.scope,
    version: request.current_state.version.value,
  };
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

function logicalHomePath(file, homeDir) {
  const resolved = path.resolve(file);
  const home = path.resolve(homeDir);
  return resolved.startsWith(`${home}${path.sep}`) ? `$HOME${resolved.slice(home.length)}` : resolved;
}

function resolveRollbackEvidence(request, deps) {
  if (/^[a-z][a-z0-9+.-]*:\/\//i.test(request.cli.rollback_source.source_ref)) {
    return { evidence: null, blocker: 'rollback_registry_dependency_forbidden' };
  }
  if (typeof deps.resolveRollbackSource !== 'function') return { evidence: null, blocker: 'rollback_source_unproven' };
  let evidence;
  try { evidence = deps.resolveRollbackSource(structuredClone(request.cli.rollback_source)); }
  catch { return { evidence: null, blocker: 'rollback_source_unproven' }; }
  return sameMaterial(evidence, request.cli.rollback_source)
    ? { evidence, blocker: null }
    : { evidence: null, blocker: 'rollback_source_unproven' };
}

function credentialCleanup(request) {
  const references = request.surface_type === 'mcp' ? request.mcp.credential_reference_names : [];
  return {
    required: references.length > 0,
    owner: 'operator',
    status: 'proposed',
    reference_names: references,
  };
}

function baseHashPayload(request, plan) {
  return {
    schema_version: request.schema_version,
    system: request.system,
    connection_ref: request.connection_ref,
    surface_id: request.surface_id,
    surface_type: request.surface_type,
    assessment_ref: request.assessment_ref,
    current_inventory_ref: request.current_inventory_ref,
    current_validation_ref: request.current_validation_ref,
    current_assimilation_ref: request.current_assimilation_ref,
    current_state: request.current_state,
    removal_impact: request.removal_impact,
    calculated_impact_gate: plan.impact_gate,
    cli: request.cli,
    mcp: request.mcp,
    reason: request.reason,
    action: plan.action,
    current_state_digest: plan.current_state_digest,
    impact_digest: plan.impact_digest,
    snapshot_before_ref: plan.snapshot_before_ref,
    runtime_deltas: plan.runtime_deltas,
    expected_delta: plan.expected_delta,
    rollback_plan: plan.rollback_plan,
    post_removal_checks: plan.post_removal_checks,
    credential_cleanup: plan.credential_cleanup,
    blockers: plan.blockers,
  };
}

function finalizePlan(request, core) {
  const planHash = sha256(canonicalStringify(baseHashPayload(request, core)));
  return {
    plan_ref: `connection-removal-plan:${planHash}`,
    plan_hash: planHash,
    ...core,
  };
}

function buildCliPlan(request, deps, context, impact) {
  const identity = cliTransactionIdentity(request);
  const inventory = readInjectedInventory(request, deps);
  const normalize = (value) => String(value).toLowerCase();
  const snapshot = snapshotInstalledState(inventory, identity, normalize);
  const observed = observedCliFingerprints(snapshot);
  const fatal = [...impact.blockers];
  const drift = [];
  if (computeStateDigest(request.current_state) !== request.current_state.state_digest) fatal.push('current_state_digest_mismatch');
  if (inventory.snapshot?.snapshot_ref !== request.current_inventory_ref) drift.push('current_inventory_ref_mismatch');
  if (!sameMaterial(observed, request.current_state.runtime_fingerprints)) drift.push('current_fingerprint_mismatch');
  const absent = baselineAbsent(inventory, identity, normalize);
  const exact = validateExactInstallationDelta(inventory, identity, normalize);
  if (!absent && !exact.passed) drift.push(...exact.discrepancies.map((item) => `current_identity_drift:${item}`));

  const blockers = [];
  let action = 'blocked';
  let rollbackEvidence = null;
  let executionArgv = null;
  let executionRollbackArgv = null;
  let planArgv = null;
  let planRollbackArgv = null;
  if (fatal.length) {
    blockers.push(...fatal);
  } else if (request.current_state.identity.manager !== 'npm') {
    blockers.push(request.current_state.identity.manager === 'pipx'
      ? 'pipx_removal_unsupported'
      : 'cli_manager_unsupported');
  } else if (request.current_state.identity.scope !== 'user') {
    blockers.push('npm_scope_unproven');
  } else if (drift.length) {
    action = 'reassess';
    blockers.push(...drift);
  } else if (absent) {
    action = 'no_op';
  } else {
    const rollback = resolveRollbackEvidence(request, deps);
    if (rollback.blocker) blockers.push(rollback.blocker);
    rollbackEvidence = rollback.evidence;
    const manager = preflightManager('npm', deps, context);
    blockers.push(...manager.blockers);
    if (!blockers.length) {
      executionArgv = buildUninstallArgv({
        manager: 'npm',
        managerPath: manager.managerPath,
        packageName: request.current_state.identity.package,
      });
      executionRollbackArgv = buildLocalRestoreArgv({
        manager: 'npm',
        managerPath: manager.managerPath,
        sourceRef: request.cli.rollback_source.source_ref,
      });
      const logicalManager = logicalHomePath(manager.managerPath, context.homeDir);
      planArgv = buildUninstallArgv({ manager: 'npm', managerPath: logicalManager, packageName: request.current_state.identity.package });
      planRollbackArgv = buildLocalRestoreArgv({ manager: 'npm', managerPath: logicalManager, sourceRef: request.cli.rollback_source.source_ref });
      action = 'remove';
    }
  }

  const core = {
    action,
    current_state_digest: request.current_state.state_digest,
    impact_digest: impact.computedDigest,
    impact_gate: impact.calculatedGate,
    snapshot_before_ref: snapshot.fingerprint,
    runtime_deltas: [{ runtime: 'npm', action, argv: planArgv, package: request.current_state.identity.package }],
    expected_delta: { presence: 'absent', installation: 'absent', transaction: 'exact_uninstall' },
    rollback_plan: action === 'remove'
      ? { required: true, transaction: 'restore_previous_exact_version', argv: planRollbackArgv, source: rollbackEvidence }
      : { required: false, transaction: 'not_applicable', argv: null, source: null },
    post_removal_checks: ['inventory_n0', 'baseline_absent', 'validar-connection:prove_absence'],
    credential_cleanup: credentialCleanup(request),
    blockers: uniqueSorted(blockers),
  };
  return {
    plan: finalizePlan(request, core),
    inventory,
    snapshot,
    identity,
    executionArgv,
    executionRollbackArgv,
  };
}

function buildMcpPlan(request, deps, context, impact) {
  const identity = request.current_state.identity;
  const fatal = [...impact.blockers];
  if (computeStateDigest(request.current_state) !== request.current_state.state_digest) fatal.push('current_state_digest_mismatch');
  if (identity.surface_path === 'managed_bridge') {
    const action = fatal.length ? 'blocked' : 'operator_handoff';
    const core = {
      action,
      current_state_digest: request.current_state.state_digest,
      impact_digest: impact.computedDigest,
      impact_gate: impact.calculatedGate,
      snapshot_before_ref: null,
      runtime_deltas: identity.runtime_targets.map((runtime) => ({ runtime, action })),
      expected_delta: { configuration: 'operator_managed' },
      rollback_plan: { required: false, transaction: 'not_applicable', targets: [] },
      post_removal_checks: ['operator-ui'],
      credential_cleanup: credentialCleanup(request),
      blockers: uniqueSorted(fatal),
    };
    return { plan: finalizePlan(request, core), states: [], mutations: [] };
  }

  const targets = resolveConfigTargets(identity.runtime_targets, deps.configTargets, context, deps);
  const states = targets.map((target) => readTarget(target, deps.fsApi || fs));
  const observed = observedMcpFingerprints(states);
  const drift = [];
  const invalid = [];
  if (!sameMaterial(observed, request.current_state.runtime_fingerprints)) drift.push('current_fingerprint_mismatch');
  const mutations = states.map((state) => {
    const expected = request.mcp.expected_configuration[state.runtime];
    return { expected, ...prepareTargetRemoval(state, identity.server_identifier, expected) };
  });
  for (const [index, mutation] of mutations.entries()) {
    if (mutation.comparison === 'divergent') drift.push(`configuration_divergent:${states[index].runtime}`);
    if (mutation.comparison === 'invalid') invalid.push(mutation.blocker || `configuration_invalid:${states[index].runtime}`);
  }
  let action = 'blocked';
  const blockers = [];
  if (fatal.length) blockers.push(...fatal);
  else if (invalid.length) blockers.push(...invalid);
  else if (drift.length) {
    action = 'reassess';
    blockers.push(...drift);
  } else if (mutations.every((item) => item.comparison === 'absent')) action = 'no_op';
  else action = 'remove';

  const runtimeDeltas = states.map((state, index) => ({
    runtime: state.runtime,
    action: action === 'remove' && mutations[index].comparison === 'equivalent' ? 'remove' : mutations[index].comparison === 'absent' ? 'no_op' : action,
    target_ref: state.target_ref,
    before_digest: state.content_digest,
    after_digest: mutations[index].afterBytes ? sha256(mutations[index].afterBytes) : state.content_digest,
  }));
  const snapshotBeforeRef = snapshotRef(observed, (item) => item);
  const core = {
    action,
    current_state_digest: request.current_state.state_digest,
    impact_digest: impact.computedDigest,
    impact_gate: impact.calculatedGate,
    snapshot_before_ref: snapshotBeforeRef,
    runtime_deltas: runtimeDeltas,
    expected_delta: { presence: 'absent', configuration: 'absent', transaction: 'all_or_nothing' },
    rollback_plan: action === 'remove'
      ? {
          required: true,
          transaction: 'all_or_nothing',
          targets: states.map((state) => ({ runtime: state.runtime, target_ref: state.target_ref, restore: 'bytes_existence_and_mode' })),
        }
      : { required: false, transaction: 'not_applicable', targets: [] },
    post_removal_checks: ['configuration_absent', 'mode_preserved', 'validar-connection:prove_absence'],
    credential_cleanup: credentialCleanup(request),
    blockers: uniqueSorted(blockers),
  };
  return { plan: finalizePlan(request, core), states, mutations };
}

function buildPlan(rawRequest, deps = {}) {
  const request = validateRequest(rawRequest);
  const context = createContext(deps);
  const impact = impactIntegrity(request.removal_impact);
  const built = request.surface_type === 'cli'
    ? buildCliPlan(request, deps, context, impact)
    : buildMcpPlan(request, deps, context, impact);
  return { request, context, impact, ...built };
}

function handoff(nextArtifact = null, validationMode = null) {
  return { next_artifact: nextArtifact, validation_mode: validationMode, assimilation_mode: null };
}

function absentConnectionState(surfaceType) {
  return surfaceType === 'cli'
    ? { presence: 'absent', installation: 'absent', configuration: 'not_applicable', authentication: 'not_applicable', operation: 'unverified' }
    : { presence: 'absent', installation: 'not_applicable', configuration: 'absent', authentication: 'not_applicable', operation: 'unverified' };
}

function unknownConnectionState(surfaceType) {
  return surfaceType === 'cli'
    ? { presence: 'unverified', installation: 'unverified', configuration: 'not_applicable', authentication: 'unverified', operation: 'unverified' }
    : { presence: 'unverified', installation: 'not_applicable', configuration: 'unverified', authentication: 'unverified', operation: 'unverified' };
}

function outputFor(request, plan, overrides = {}) {
  const status = overrides.status || (plan.action === 'remove' ? 'planned' : plan.action);
  const failures = uniqueSorted(overrides.failures || plan.blockers);
  const provenAbsent = overrides.expected_delta_proven === true && ['removed', 'no_op'].includes(status);
  let defaultHandoff = handoff();
  if (status === 'no_op') defaultHandoff = handoff('validar-connection', 'prove_absence');
  if (plan.action === 'reassess') defaultHandoff = handoff('avaliar-connection');
  if (plan.action === 'operator_handoff') defaultHandoff = handoff('operator-ui');
  if (plan.action === 'blocked') defaultHandoff = handoff('decisao-humana');
  return {
    connection_removal: {
      plan_ref: plan.plan_ref,
      action: plan.action,
      status,
      connection_removal_plan: plan,
      impact_ref: request.removal_impact.impact_ref,
      impact_gate: plan.impact_gate,
      snapshot_before_ref: plan.snapshot_before_ref,
      snapshot_after_ref: overrides.snapshot_after_ref ?? null,
      expected_delta_proven: overrides.expected_delta_proven === true,
      previous_state: {
        state_digest: request.current_state.state_digest,
        identity: request.current_state.identity,
        version: request.current_state.version,
        runtime_fingerprints: request.current_state.runtime_fingerprints,
      },
      resulting_state: overrides.resulting_state || null,
      rollback: overrides.rollback || { required: plan.rollback_plan.required, attempted: false, status: 'not_attempted' },
      technical_connection_status: overrides.technical_connection_status || (status === 'planned' ? 'removal_planned' : 'unchanged'),
      capability_delta: {
        state: 'pending_validation',
        removed: request.removal_impact.capability_ids,
      },
      credential_cleanup: plan.credential_cleanup,
      secret_values_read: false,
      connection_state: overrides.connection_state || (provenAbsent ? absentConnectionState(request.surface_type) : unknownConnectionState(request.surface_type)),
      handoff: overrides.handoff || defaultHandoff,
      quality_gate: {
        passed: overrides.passed ?? (plan.action !== 'blocked'),
        failures,
      },
    },
  };
}

function planRemoval(rawRequest, deps = {}) {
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
  if (plan.impact_gate.status === 'conditional' && request.approval.approved !== true) {
    failures.push('conditional_conditions_not_approved');
  }
  return uniqueSorted(failures);
}

function removedResultingState(request, runtimeFingerprints) {
  const state = { identity: request.current_state.identity, version: null, runtime_fingerprints: runtimeFingerprints };
  return { ...state, state_digest: computeStateDigest(state) };
}

function executeCliNoOp(built, deps) {
  const { request, plan, identity } = built;
  const inventory = readInjectedInventory(request, deps);
  const snapshot = snapshotInstalledState(inventory, identity, (value) => String(value).toLowerCase());
  const stable = snapshot.fingerprint === plan.snapshot_before_ref && baselineAbsent(inventory, identity, (value) => String(value).toLowerCase());
  const failures = stable ? [] : ['snapshot_changed_before_effect'];
  const fingerprints = observedCliFingerprints(snapshot);
  return outputFor(request, plan, {
    status: stable ? 'no_op' : 'blocked',
    passed: stable,
    failures,
    expected_delta_proven: stable,
    snapshot_after_ref: snapshot.fingerprint,
    resulting_state: stable ? removedResultingState(request, fingerprints) : null,
    rollback: { required: false, attempted: false, status: 'not_required' },
    technical_connection_status: stable ? 'absent_pending_validation' : 'unchanged',
    connection_state: stable ? absentConnectionState('cli') : unknownConnectionState('cli'),
    handoff: stable ? handoff('validar-connection', 'prove_absence') : handoff('decisao-humana'),
  });
}

function executeCliRemoval(built, deps) {
  const { request, plan, context, identity, executionArgv, executionRollbackArgv } = built;
  const rollbackBefore = resolveRollbackEvidence(request, deps);
  if (rollbackBefore.blocker || !sameMaterial(rollbackBefore.evidence, plan.rollback_plan.source)) {
    const failures = ['rollback_source_changed'];
    return outputFor(request, plan, { status: 'blocked', passed: false, failures, handoff: handoff('decisao-humana') });
  }
  const immediateInventory = readInjectedInventory(request, deps);
  const immediateSnapshot = snapshotInstalledState(immediateInventory, identity, (value) => String(value).toLowerCase());
  const immediateExact = validateExactInstallationDelta(immediateInventory, identity, (value) => String(value).toLowerCase());
  if (immediateSnapshot.fingerprint !== plan.snapshot_before_ref || !immediateExact.passed) {
    const failures = ['snapshot_changed_before_effect'];
    return outputFor(request, plan, { status: 'blocked', passed: false, failures, handoff: handoff('decisao-humana') });
  }

  const removal = executeArgv(executionArgv, deps, context);
  const afterInventory = readInjectedInventory(request, deps);
  const absent = baselineAbsent(afterInventory, identity, (value) => String(value).toLowerCase());
  const afterSnapshot = snapshotInstalledState(afterInventory, identity, (value) => String(value).toLowerCase());
  if (removal.code === 0 && absent) {
    const fingerprints = observedCliFingerprints(afterSnapshot);
    return outputFor(request, plan, {
      status: 'removed',
      passed: true,
      failures: [],
      expected_delta_proven: true,
      snapshot_after_ref: afterSnapshot.fingerprint,
      resulting_state: removedResultingState(request, fingerprints),
      rollback: { required: true, attempted: false, status: 'not_required' },
      technical_connection_status: 'removed_pending_validation',
      connection_state: absentConnectionState('cli'),
      handoff: handoff('validar-connection', 'prove_absence'),
    });
  }

  const rollbackEvidence = resolveRollbackEvidence(request, deps);
  if (rollbackEvidence.blocker || !sameMaterial(rollbackEvidence.evidence, plan.rollback_plan.source)) {
    const failures = ['rollback_source_changed', 'unsafe_residual_state'];
    return outputFor(request, plan, {
      status: 'rolled_back',
      passed: false,
      failures,
      snapshot_after_ref: afterSnapshot.fingerprint,
      rollback: { required: true, attempted: false, status: 'unsafe_residual_state' },
      technical_connection_status: 'unsafe_residual_state',
      handoff: handoff('decisao-humana'),
    });
  }
  const restored = executeArgv(executionRollbackArgv, deps, context);
  const restoredInventory = readInjectedInventory(request, deps);
  const restoredExact = validateExactInstallationDelta(restoredInventory, identity, (value) => String(value).toLowerCase());
  const restoredSnapshot = snapshotInstalledState(restoredInventory, identity, (value) => String(value).toLowerCase());
  const complete = restored.code === 0 && restoredExact.passed;
  const failures = complete ? [] : uniqueSorted([
    ...(removal.code === 0 ? [] : ['removal_command_failed']),
    ...(restored.code === 0 ? [] : ['rollback_command_failed']),
    ...restoredExact.discrepancies.map((item) => `rollback_incomplete:${item}`),
    'unsafe_residual_state',
  ]);
  return outputFor(request, plan, {
    status: 'rolled_back',
    passed: complete,
    failures,
    snapshot_after_ref: restoredSnapshot.fingerprint,
    resulting_state: complete ? structuredClone(request.current_state) : null,
    rollback: { required: true, attempted: true, status: complete ? 'complete' : 'unsafe_residual_state' },
    technical_connection_status: complete ? 'restored_previous_state' : 'unsafe_residual_state',
    connection_state: complete
      ? { presence: 'present', installation: 'installed', configuration: 'not_applicable', authentication: 'unverified', operation: 'unverified' }
      : unknownConnectionState('cli'),
    handoff: complete ? handoff() : handoff('decisao-humana'),
  });
}

function executeMcpNoOp(built, deps) {
  const { request, plan, states, mutations } = built;
  const current = states.map((state) => readTarget(state, deps.fsApi || fs));
  const stable = current.every((state, index) =>
    sameFingerprint(state, states[index]) &&
    compareTargetConfiguration(state, request.current_state.identity.server_identifier, mutations[index].expected).comparison === 'absent',
  );
  const fingerprints = observedMcpFingerprints(current);
  const afterRef = snapshotRef(fingerprints, (item) => item);
  const failures = stable ? [] : ['snapshot_changed_before_effect'];
  return outputFor(request, plan, {
    status: stable ? 'no_op' : 'blocked',
    passed: stable,
    failures,
    expected_delta_proven: stable,
    snapshot_after_ref: afterRef,
    resulting_state: stable ? removedResultingState(request, fingerprints) : null,
    rollback: { required: false, attempted: false, status: 'not_required' },
    technical_connection_status: stable ? 'absent_pending_validation' : 'unchanged',
    connection_state: stable ? absentConnectionState('mcp') : unknownConnectionState('mcp'),
    handoff: stable ? handoff('validar-connection', 'prove_absence') : handoff('decisao-humana'),
  });
}

function restoreMcpStates(states, deps) {
  const failures = [];
  for (const state of [...states].reverse()) {
    try {
      restoreState(state, deps);
      if (!sameFingerprint(readTarget(state, deps.fsApi || fs), state)) failures.push(`rollback_incomplete:${state.runtime}`);
    } catch {
      failures.push(`rollback_incomplete:${state.runtime}`);
    }
  }
  return { complete: failures.length === 0, failures: uniqueSorted(failures) };
}

function executeMcpRemoval(built, deps) {
  const { request, plan, states, mutations } = built;
  const transaction = executeTargetTransaction(
    states,
    mutations.map((mutation) => ({ skip: mutation.comparison === 'absent', afterBytes: mutation.afterBytes })),
    {
      ...deps,
      verifyTarget: (after, index) =>
        compareTargetConfiguration(after, request.current_state.identity.server_identifier, mutations[index].expected).comparison === 'absent',
    },
  );
  if (!transaction.completed) {
    const changed = transaction.changed.length > 0;
    const rollbackComplete = transaction.rollback.complete;
    const safeRollback = changed && rollbackComplete;
    const failures = safeRollback ? [] : uniqueSorted([
      transaction.error?.code === 'CONFIG_TARGET_DIGEST_MISMATCH' ? 'snapshot_changed_before_effect' : 'configuration_write_failed',
      ...transaction.rollback.failures,
      ...(rollbackComplete ? [] : ['unsafe_residual_state']),
    ]);
    return outputFor(request, plan, {
      status: safeRollback || !rollbackComplete ? 'rolled_back' : 'blocked',
      passed: safeRollback,
      failures,
      rollback: {
        required: true,
        attempted: transaction.rollback.attempted,
        status: safeRollback ? 'complete' : rollbackComplete ? 'not_required' : 'unsafe_residual_state',
      },
      technical_connection_status: safeRollback ? 'restored_previous_state' : rollbackComplete ? 'unchanged' : 'unsafe_residual_state',
      handoff: safeRollback ? handoff() : handoff('decisao-humana'),
    });
  }

  const afterStates = states.map((state) => readTarget(state, deps.fsApi || fs));
  const proven = afterStates.every((state, index) =>
    compareTargetConfiguration(state, request.current_state.identity.server_identifier, mutations[index].expected).comparison === 'absent',
  );
  if (!proven) {
    const restored = restoreMcpStates(transaction.changed, deps);
    const failures = restored.complete ? ['expected_delta_not_proven'] : uniqueSorted(['expected_delta_not_proven', ...restored.failures, 'unsafe_residual_state']);
    return outputFor(request, plan, {
      status: 'rolled_back',
      passed: restored.complete,
      failures,
      rollback: { required: true, attempted: true, status: restored.complete ? 'complete' : 'unsafe_residual_state' },
      technical_connection_status: restored.complete ? 'restored_previous_state' : 'unsafe_residual_state',
      handoff: restored.complete ? handoff() : handoff('decisao-humana'),
    });
  }
  const fingerprints = observedMcpFingerprints(afterStates);
  const afterRef = snapshotRef(fingerprints, (item) => item);
  return outputFor(request, plan, {
    status: 'removed',
    passed: true,
    failures: [],
    expected_delta_proven: true,
    snapshot_after_ref: afterRef,
    resulting_state: removedResultingState(request, fingerprints),
    rollback: { required: true, attempted: false, status: 'not_required' },
    technical_connection_status: 'removed_pending_validation',
    connection_state: absentConnectionState('mcp'),
    handoff: handoff('validar-connection', 'prove_absence'),
  });
}

function executeRemoval(rawRequest, deps = {}) {
  const built = buildPlan(rawRequest, deps);
  const { request, plan } = built;
  if (plan.action === 'reassess') return outputFor(request, plan, { status: 'reassess', passed: true, failures: [], handoff: handoff('avaliar-connection') });
  if (plan.action === 'operator_handoff') return outputFor(request, plan, { status: 'operator_handoff', passed: true, failures: [], handoff: handoff('operator-ui') });
  if (plan.action === 'blocked') return outputFor(request, plan, { status: 'blocked', passed: false, handoff: handoff('decisao-humana') });
  const approval = approvalFailures(request, plan);
  if (approval.length) return outputFor(request, plan, { status: 'blocked', passed: false, failures: approval, handoff: handoff('decisao-humana') });
  if (plan.action === 'no_op') return request.surface_type === 'cli' ? executeCliNoOp(built, deps) : executeMcpNoOp(built, deps);
  return request.surface_type === 'cli' ? executeCliRemoval(built, deps) : executeMcpRemoval(built, deps);
}

function parseCliArgs(argv) {
  const subcommand = argv[0];
  assert(['plan', 'execute'].includes(subcommand), 'INVALID_ARGUMENTS', 'subcommand must be plan or execute');
  const options = { subcommand };
  for (let index = 1; index < argv.length; index += 1) {
    const flag = argv[index];
    const value = argv[index + 1];
    assert(['--request', '--targets'].includes(flag), 'INVALID_ARGUMENTS', `unknown option: ${flag}`);
    assert(value && !value.startsWith('--'), 'INVALID_ARGUMENTS', `missing value for ${flag}`);
    index += 1;
    const key = flag.slice(2);
    assert(!options[key], 'INVALID_ARGUMENTS', `${flag} may be provided once`);
    options[key] = value;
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
    const runtimeDeps = options.targets ? { ...deps, configTargets: readJsonFile(options.targets, fsApi) } : deps;
    const output = options.subcommand === 'plan' ? planRemoval(request, runtimeDeps) : executeRemoval(request, runtimeDeps);
    process.stdout.write(`${JSON.stringify(output, null, 2)}\n`);
    return output.connection_removal.quality_gate.passed ? 0 : 3;
  } catch (error) {
    process.stderr.write(`${JSON.stringify({ error: error.code || 'INVALID_REQUEST', message: sanitizeErrorMessage(error.message) })}\n`);
    return 2;
  }
}

if (require.main === module) process.exitCode = main();

module.exports = {
  ContractError,
  buildPlan,
  calculateImpactGate,
  computeImpactDigest,
  computeStateDigest,
  executeRemoval,
  impactDigestPayload,
  main,
  planRemoval,
  validateRequest,
};
