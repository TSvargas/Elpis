#!/usr/bin/env node
'use strict';

const crypto = require('crypto');
const { spawnSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const {
  collectInventory,
  normalizeComponent,
} = require('./inventariar-connections.cjs');

const SCHEMA_VERSION = '1';
const MAX_INPUT_BYTES = 1024 * 1024;
const MAX_OUTPUT_LIMIT = 4096;
const DEFAULT_TIMEOUT_MS = 5000;
const SURFACE_TYPES = new Set(['cli', 'wrapper', 'sdk', 'mcp', 'plugin', 'bridge']);
const VALIDATION_MODES = new Set(['standard', 'prove_absence']);
const LIFECYCLE_CONTEXTS = new Set(['create']);
const REQUIREMENTS = new Set(['required', 'optional']);
const LEVELS = new Set(['n1', 'n2']);
const MUTATIONS = new Set(['none', 'temporary_write']);
const ADAPTER_FAMILIES = new Set(['cli', 'mcp']);
const RESULT_STATES = new Set([
  'success',
  'degraded',
  'failure',
  'auth_failure',
  'ambiguous_error',
]);
const FORBIDDEN_INPUT_KEY =
  /^(argv|command|commands|shell|tool_name|environment|env|token|secret|password|cookie|session|credential_value|payload)$/i;
const SENSITIVE_KEY =
  /(token|secret|password|passwd|api[_-]?key|cookie|bearer|private[_-]?key|client[_-]?secret|credential_value)/i;
const SECRET_TEXT =
  /(?:sk-[A-Za-z0-9_-]{12,}|(?:token|secret|password|api[_-]?key)\s*[:=]\s*[^\s,;]+)/gi;
const SAFE_SENSITIVE_OUTPUT_KEYS = new Set(['secret_values_read']);
const IDENTIFIER = /^[A-Za-z0-9][A-Za-z0-9._:-]{0,191}$/;
const SHA256 = /^[a-f0-9]{64}$/;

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

function assertString(value, field) {
  assert(typeof value === 'string' && value.trim() !== '', 'INVALID_REQUEST', `${field} must be a non-empty string`);
}

function assertAllowedKeys(value, allowed, field) {
  for (const key of Object.keys(value)) {
    assert(allowed.has(key), 'INVALID_REQUEST', `${field}.${key} is not allowed`);
  }
}

function rejectUnsafeInput(value, trail = 'request', seen = new WeakSet()) {
  if (typeof value === 'string') {
    SECRET_TEXT.lastIndex = 0;
    assert(!SECRET_TEXT.test(value), 'SECRET_INPUT_FORBIDDEN', `${trail} contains sensitive material`);
    SECRET_TEXT.lastIndex = 0;
    return;
  }
  if (!value || typeof value !== 'object') return;
  if (seen.has(value)) throw new ContractError('INVALID_REQUEST', `${trail} contains a circular value`);
  seen.add(value);
  for (const [key, child] of Object.entries(value)) {
    if (FORBIDDEN_INPUT_KEY.test(key)) {
      throw new ContractError('EXECUTABLE_INPUT_FORBIDDEN', `${trail}.${key} is forbidden`);
    }
    rejectUnsafeInput(child, `${trail}.${key}`, seen);
  }
  seen.delete(value);
}

function rejectSensitiveDefinition(value, trail = 'probe_definition', seen = new WeakSet()) {
  if (typeof value === 'string') {
    SECRET_TEXT.lastIndex = 0;
    assert(!SECRET_TEXT.test(value), 'DEFINITION_INVALID', `${trail} contains sensitive material`);
    SECRET_TEXT.lastIndex = 0;
    return;
  }
  if (!value || typeof value !== 'object') return;
  if (seen.has(value)) throw new ContractError('DEFINITION_INVALID', `${trail} contains a circular value`);
  seen.add(value);
  for (const [key, child] of Object.entries(value)) {
    assert(!SENSITIVE_KEY.test(key), 'DEFINITION_INVALID', `${trail}.${key} is sensitive`);
    rejectSensitiveDefinition(child, `${trail}.${key}`, seen);
  }
  seen.delete(value);
}

function canonicalize(value) {
  if (Array.isArray(value)) return value.map(canonicalize);
  if (value && typeof value === 'object') {
    return Object.fromEntries(
      Object.keys(value).sort().map((key) => [key, canonicalize(value[key])]),
    );
  }
  return value;
}

function canonicalStringify(value) {
  return JSON.stringify(canonicalize(value));
}

function sha256(value) {
  return crypto.createHash('sha256').update(value).digest('hex');
}

function uniqueSorted(values) {
  return [...new Set(values)].sort();
}

function sanitizeString(value, context = {}) {
  let output = String(value ?? '');
  for (const [needle, replacement] of [
    [context.homeDir, '$HOME'],
    [context.projectRoot, '$PROJECT'],
  ]) {
    if (needle) output = output.split(String(needle)).join(replacement);
  }
  for (const [needle, replacement] of [
    [context.username, '$USER'],
    [context.hostname, '$HOST'],
  ]) {
    if (!needle) continue;
    const escaped = String(needle).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    output = output.replace(
      new RegExp(`(^|[^A-Za-z0-9_-])${escaped}(?=$|[^A-Za-z0-9_-])`, 'g'),
      (_, prefix) => `${prefix}${replacement}`,
    );
  }
  output = output.replace(SECRET_TEXT, '[REDACTED]').replace(/[\r\n\t]+/g, ' ').trim();
  return output.length > MAX_OUTPUT_LIMIT
    ? `${output.slice(0, MAX_OUTPUT_LIMIT - 3)}...`
    : output;
}

function sanitizeForOutput(value, context, seen = new WeakSet()) {
  if (typeof value === 'string') return sanitizeString(value, context);
  if (value === null || typeof value !== 'object') return value;
  if (seen.has(value)) return '[CIRCULAR]';
  seen.add(value);
  if (Array.isArray(value)) {
    const output = value.map((item) => sanitizeForOutput(item, context, seen));
    seen.delete(value);
    return output;
  }
  const output = {};
  for (const [key, child] of Object.entries(value)) {
    output[key] = SENSITIVE_KEY.test(key) && !SAFE_SENSITIVE_OUTPUT_KEYS.has(key)
      ? '[REDACTED]'
      : sanitizeForOutput(child, context, seen);
  }
  seen.delete(value);
  return output;
}

function createContext(deps = {}) {
  return {
    homeDir: deps.homeDir || os.homedir(),
    projectRoot: path.resolve(deps.projectRoot || process.cwd()),
    username: deps.username ?? os.userInfo().username,
    hostname: deps.hostname ?? os.hostname(),
  };
}

function validateExpectedResult(value, field) {
  assertObject(value, field);
  assertAllowedKeys(value, new Set(['contract', 'success_states']), field);
  assert(value.contract === 'adapter_status', 'EXPECTED_RESULT_INVALID', `${field}.contract must be adapter_status`);
  assert(Array.isArray(value.success_states) && value.success_states.length > 0, 'EXPECTED_RESULT_INVALID', `${field}.success_states must be non-empty`);
  for (const state of value.success_states) {
    assert(RESULT_STATES.has(state), 'EXPECTED_RESULT_INVALID', `${field} contains an invalid state`);
  }
  return {
    contract: value.contract,
    success_states: uniqueSorted(value.success_states),
  };
}

function normalizeSelectedSurface(surface) {
  assertObject(surface, 'selected_surface');
  assertAllowedKeys(surface, new Set([
    'surface_id',
    'type',
    'runtime',
    'scope',
    'identifiers',
    'inventory_snapshot_ref',
  ]), 'selected_surface');
  for (const field of ['surface_id', 'runtime', 'scope', 'inventory_snapshot_ref']) {
    assertString(surface[field], `selected_surface.${field}`);
  }
  assert(SURFACE_TYPES.has(surface.type), 'INVALID_REQUEST', 'selected_surface.type is invalid');
  assert(Array.isArray(surface.identifiers) && surface.identifiers.length > 0, 'INVALID_REQUEST', 'selected_surface.identifiers must be non-empty');
  assert(surface.identifiers.length <= 32, 'INVALID_REQUEST', 'selected_surface.identifiers exceeds limit');
  for (const identifier of surface.identifiers) {
    assert(typeof identifier === 'string' && IDENTIFIER.test(identifier), 'INVALID_REQUEST', 'selected_surface identifier is invalid');
  }
  return {
    ...structuredClone(surface),
    identifiers: uniqueSorted(surface.identifiers),
  };
}

function validateAbsenceRequest(rawRequest) {
  assertAllowedKeys(rawRequest, new Set([
    'schema_version',
    'validation_mode',
    'system',
    'assessment_ref',
    'installation_ref',
    'selected_surface',
  ]), 'connection_validation_request');
  assert(rawRequest.schema_version === SCHEMA_VERSION, 'INVALID_REQUEST', 'schema_version must be "1"');
  assert(rawRequest.validation_mode === 'prove_absence', 'INVALID_REQUEST', 'validation_mode must be prove_absence');
  assertString(rawRequest.system, 'system');
  assert(IDENTIFIER.test(rawRequest.system), 'INVALID_REQUEST', 'system is invalid');
  assertString(rawRequest.assessment_ref, 'assessment_ref');
  if (rawRequest.installation_ref !== undefined) assertString(rawRequest.installation_ref, 'installation_ref');
  const selectedSurface = normalizeSelectedSurface(rawRequest.selected_surface);
  assert(['cli', 'mcp'].includes(selectedSurface.type), 'INVALID_REQUEST', 'prove_absence supports only cli or mcp');
  return {
    ...structuredClone(rawRequest),
    selected_surface: selectedSurface,
  };
}

function validateRequest(rawRequest) {
  assertObject(rawRequest, 'connection_validation_request');
  rejectUnsafeInput(rawRequest);
  const validationMode = rawRequest.validation_mode || 'standard';
  assert(VALIDATION_MODES.has(validationMode), 'INVALID_REQUEST', 'validation_mode is invalid');
  if (validationMode === 'prove_absence') return validateAbsenceRequest(rawRequest);
  assertAllowedKeys(rawRequest, new Set([
    'schema_version',
    'validation_mode',
    'lifecycle_context',
    'system',
    'assessment_ref',
    'installation_ref',
    'selected_surface',
    'expected_version',
    'authorized_operations',
    'authentication',
    'probes',
  ]), 'connection_validation_request');
  assert(rawRequest.schema_version === SCHEMA_VERSION, 'INVALID_REQUEST', 'schema_version must be "1"');
  if (rawRequest.lifecycle_context !== undefined) {
    assert(
      LIFECYCLE_CONTEXTS.has(rawRequest.lifecycle_context),
      'INVALID_REQUEST',
      'lifecycle_context is invalid',
    );
  }
  assertString(rawRequest.system, 'system');
  assert(IDENTIFIER.test(rawRequest.system), 'INVALID_REQUEST', 'system is invalid');
  assertString(rawRequest.assessment_ref, 'assessment_ref');
  if (rawRequest.installation_ref !== undefined) assertString(rawRequest.installation_ref, 'installation_ref');
  const surface = normalizeSelectedSurface(rawRequest.selected_surface);

  const version = rawRequest.expected_version;
  assertObject(version, 'expected_version');
  assertAllowedKeys(version, new Set(['value', 'state', 'evidence']), 'expected_version');
  assert(new Set(['proven', 'not_applicable']).has(version.state), 'INVALID_REQUEST', 'expected_version.state is invalid');
  if (version.state === 'proven') assertString(version.value, 'expected_version.value');
  assert(Array.isArray(version.evidence), 'INVALID_REQUEST', 'expected_version.evidence must be an array');

  assert(Array.isArray(rawRequest.authorized_operations) && rawRequest.authorized_operations.length > 0, 'INVALID_REQUEST', 'authorized_operations must be non-empty');
  assert(rawRequest.authorized_operations.length <= 64, 'INVALID_REQUEST', 'authorized_operations exceeds limit');
  const operationIds = new Set();
  const operations = rawRequest.authorized_operations.map((operation, index) => {
    const field = `authorized_operations[${index}]`;
    assertObject(operation, field);
    assertAllowedKeys(operation, new Set(['operation_id', 'requirement', 'authorization']), field);
    assertString(operation.operation_id, `${field}.operation_id`);
    assert(IDENTIFIER.test(operation.operation_id), 'INVALID_REQUEST', `${field}.operation_id is invalid`);
    assert(!operationIds.has(operation.operation_id), 'INVALID_REQUEST', 'operation_id must be unique');
    operationIds.add(operation.operation_id);
    assert(REQUIREMENTS.has(operation.requirement), 'INVALID_REQUEST', `${field}.requirement is invalid`);
    assertObject(operation.authorization, `${field}.authorization`);
    assertAllowedKeys(operation.authorization, new Set(['state', 'evidence']), `${field}.authorization`);
    assert(operation.authorization.state === 'allowed', 'OPERATION_NOT_AUTHORIZED', `${operation.operation_id} is not authorized`);
    assert(Array.isArray(operation.authorization.evidence) && operation.authorization.evidence.length > 0, 'OPERATION_NOT_AUTHORIZED', `${operation.operation_id} lacks authorization evidence`);
    return structuredClone(operation);
  });

  const authentication = rawRequest.authentication;
  assertObject(authentication, 'authentication');
  assertAllowedKeys(authentication, new Set([
    'required',
    'operator_confirmed',
    'confirmation_provenance',
    'evidence_type',
    'secret_storage_requirement',
  ]), 'authentication');
  assert(typeof authentication.required === 'boolean', 'INVALID_REQUEST', 'authentication.required must be boolean');
  assert(typeof authentication.operator_confirmed === 'boolean', 'INVALID_REQUEST', 'authentication.operator_confirmed must be boolean');
  assert(authentication.confirmation_provenance === 'user_provided', 'INVALID_REQUEST', 'authentication confirmation must be user_provided');
  assertString(authentication.evidence_type, 'authentication.evidence_type');
  assertString(authentication.secret_storage_requirement, 'authentication.secret_storage_requirement');

  assert(Array.isArray(rawRequest.probes) && rawRequest.probes.length > 0, 'INVALID_REQUEST', 'probes must be non-empty');
  assert(rawRequest.probes.length <= 64, 'INVALID_REQUEST', 'probes exceeds limit');
  const probeIds = new Set();
  const probes = rawRequest.probes.map((probe, index) => {
    const field = `probes[${index}]`;
    assertObject(probe, field);
    assertAllowedKeys(probe, new Set([
      'probe_id',
      'operation_id',
      'adapter_id',
      'definition_ref',
      'definition_hash',
      'level',
      'mutation',
      'resource_scope',
      'expected_result',
      'cleanup_required',
    ]), field);
    for (const key of ['probe_id', 'operation_id', 'adapter_id', 'definition_ref', 'resource_scope']) {
      assertString(probe[key], `${field}.${key}`);
      assert(IDENTIFIER.test(probe[key]), 'INVALID_REQUEST', `${field}.${key} is invalid`);
    }
    assert(!probeIds.has(probe.probe_id), 'INVALID_REQUEST', 'probe_id must be unique');
    probeIds.add(probe.probe_id);
    assert(operationIds.has(probe.operation_id), 'OPERATION_NOT_AUTHORIZED', `${probe.probe_id} references an unauthorized operation`);
    assert(SHA256.test(probe.definition_hash), 'INVALID_REQUEST', `${field}.definition_hash must be SHA-256`);
    assert(LEVELS.has(probe.level), 'INVALID_REQUEST', `${field}.level is invalid`);
    assert(MUTATIONS.has(probe.mutation), 'INVALID_REQUEST', `${field}.mutation is invalid`);
    assert(typeof probe.cleanup_required === 'boolean', 'INVALID_REQUEST', `${field}.cleanup_required must be boolean`);
    if (probe.mutation === 'temporary_write') {
      assert(probe.cleanup_required === true, 'CLEANUP_REQUIRED', `${probe.probe_id} requires cleanup`);
    }
    return {
      ...structuredClone(probe),
      expected_result: validateExpectedResult(probe.expected_result, `${field}.expected_result`),
    };
  });

  return {
    ...structuredClone(rawRequest),
    selected_surface: surface,
    authorized_operations: operations.sort((a, b) => a.operation_id.localeCompare(b.operation_id)),
    probes: probes.sort((a, b) => a.probe_id.localeCompare(b.probe_id)),
  };
}

function sanitizeDefinition(definition) {
  assertObject(definition, 'probe_definition');
  rejectSensitiveDefinition(definition);
  assertAllowedKeys(definition, new Set([
    'definition_ref',
    'adapter_family',
    'level',
    'mutation',
    'operation_id',
    'schema_or_admin',
    'timeout_ms',
    'output_limit',
    'expected_result_contract',
    'cleanup_definition_ref',
    'execution',
  ]), 'probe_definition');
  assertString(definition.definition_ref, 'probe_definition.definition_ref');
  assert(ADAPTER_FAMILIES.has(definition.adapter_family), 'DEFINITION_INVALID', 'adapter_family is invalid');
  assert(LEVELS.has(definition.level), 'DEFINITION_INVALID', 'definition level is invalid');
  assert(MUTATIONS.has(definition.mutation), 'DEFINITION_INVALID', 'definition mutation is invalid');
  assertString(definition.operation_id, 'probe_definition.operation_id');
  assert(typeof definition.schema_or_admin === 'boolean', 'DEFINITION_INVALID', 'schema_or_admin must be boolean');
  assert(Number.isInteger(definition.timeout_ms) && definition.timeout_ms >= 50, 'DEFINITION_INVALID', 'timeout_ms is invalid');
  assert(Number.isInteger(definition.output_limit) && definition.output_limit >= 1 && definition.output_limit <= MAX_OUTPUT_LIMIT, 'DEFINITION_INVALID', 'output_limit is invalid');
  const expected = validateExpectedResult(definition.expected_result_contract, 'probe_definition.expected_result_contract');
  if (definition.cleanup_definition_ref !== null) {
    assertString(definition.cleanup_definition_ref, 'probe_definition.cleanup_definition_ref');
  }
  assertObject(definition.execution, 'probe_definition.execution');
  if (definition.adapter_family === 'cli') {
    assertAllowedKeys(definition.execution, new Set(['arguments']), 'probe_definition.execution');
    assert(Array.isArray(definition.execution.arguments), 'DEFINITION_INVALID', 'CLI arguments must be an array');
    assert(definition.execution.arguments.length <= 32, 'DEFINITION_INVALID', 'CLI argument limit exceeded');
    for (const argument of definition.execution.arguments) {
      assert(typeof argument === 'string' && argument.length <= 256, 'DEFINITION_INVALID', 'CLI argument is invalid');
    }
  } else {
    assertAllowedKeys(definition.execution, new Set(['binding', 'tool', 'arguments']), 'probe_definition.execution');
    assertString(definition.execution.binding, 'probe_definition.execution.binding');
    assertString(definition.execution.tool, 'probe_definition.execution.tool');
    assertObject(definition.execution.arguments, 'probe_definition.execution.arguments');
    rejectUnsafeInput(definition.execution.arguments, 'probe_definition.execution.arguments');
  }
  return {
    ...structuredClone(definition),
    expected_result_contract: expected,
  };
}

function computeDefinitionHash(definition) {
  return sha256(canonicalStringify(sanitizeDefinition(definition)));
}

const BUILTIN_DEFINITIONS = Object.freeze({
  'local-cli-version-v1': Object.freeze({
    definition_ref: 'local-cli-version-v1',
    adapter_family: 'cli',
    level: 'n1',
    mutation: 'none',
    operation_id: 'inspect-version',
    schema_or_admin: false,
    timeout_ms: 1500,
    output_limit: 1024,
    expected_result_contract: {
      contract: 'adapter_status',
      success_states: ['success'],
    },
    cleanup_definition_ref: null,
    execution: { arguments: ['--version'] },
  }),
});

function definitionRegistry(deps = {}) {
  return { ...BUILTIN_DEFINITIONS, ...(deps.definitions || {}) };
}

function resolveExecutable(name, pathValue, fsApi = fs) {
  for (const directory of String(pathValue || '').split(path.delimiter).filter(Boolean)) {
    const candidate = path.join(directory, name);
    try {
      fsApi.accessSync(candidate, fs.constants.X_OK);
      if (fsApi.statSync(candidate).isFile()) return candidate;
    } catch {
      // Continue over bounded PATH entries.
    }
  }
  return null;
}

function defaultCliAdapter(deps, context) {
  return {
    family: 'cli',
    execute({ definition, surface }) {
      const evidenceProvesPath = (surface.evidence || []).some(
        (item) => item.source === 'path' && item.claim === 'binary_resolved',
      );
      if (!evidenceProvesPath) {
        return { state: 'ambiguous_error', evidence: ['inventory_did_not_prove_cli_path'] };
      }
      const executable = resolveExecutable(
        surface.identifier,
        deps.pathValue ?? process.env.PATH ?? '',
        deps.fsApi || fs,
      );
      if (!executable) {
        return { state: 'ambiguous_error', evidence: ['cli_path_changed_after_inventory'] };
      }
      const provenLocation = (surface.evidence || []).find(
        (item) => item.source === 'path' && item.claim === 'binary_resolved',
      )?.location;
      if (sanitizeString(executable, context) !== provenLocation) {
        return { state: 'ambiguous_error', evidence: ['cli_path_changed_after_inventory'] };
      }
      const runner = deps.cliRunner || ((command, args, policy) => {
        const result = spawnSync(command, args, {
          encoding: 'utf8',
          shell: false,
          timeout: policy.timeout,
          maxBuffer: policy.outputLimit,
          env: policy.env,
        });
        return {
          code: Number.isInteger(result.status) ? result.status : 1,
          stdout: result.stdout || '',
          stderr: result.stderr || result.error?.message || '',
        };
      });
      const result = runner(executable, definition.execution.arguments, {
        shell: false,
        timeout: definition.timeout_ms,
        outputLimit: definition.output_limit,
        env: {
          PATH: deps.pathValue ?? process.env.PATH ?? '',
          LANG: 'C',
          LC_ALL: 'C',
          CI: '1',
          NO_UPDATE_NOTIFIER: '1',
        },
      });
      return {
        state: result.code === 0 ? 'success' : 'failure',
        evidence: [
          result.code === 0 ? 'cli_probe_exit_zero' : 'cli_probe_exit_nonzero',
        ],
        stdout: sanitizeString(String(result.stdout || '').slice(0, definition.output_limit), context),
        stderr: sanitizeString(String(result.stderr || '').slice(0, definition.output_limit), context),
        permission_scope: 'local_process',
        authentication_scope: 'local_only',
      };
    },
  };
}

function defaultMcpAdapter(deps) {
  if (typeof deps.mcpInvoker !== 'function') return null;
  return {
    family: 'mcp',
    execute({ definition }) {
      return deps.mcpInvoker({
        binding: definition.execution.binding,
        tool: definition.execution.tool,
        arguments: structuredClone(definition.execution.arguments),
        timeout_ms: definition.timeout_ms,
        output_limit: definition.output_limit,
      });
    },
  };
}

function adapterRegistry(deps = {}, context = createContext(deps)) {
  return {
    'cli-local': defaultCliAdapter(deps, context),
    ...(defaultMcpAdapter(deps) ? { 'mcp-runtime': defaultMcpAdapter(deps) } : {}),
    ...(deps.adapters || {}),
  };
}

function inventoryOptions(request, deps) {
  return {
    target: request.system,
    mode: 'target_specific',
    probeLevel: 'n0',
    format: 'json',
    projectRoot: deps.projectRoot || process.cwd(),
    candidateIdentifiers: request.selected_surface.type === 'cli'
      ? {
          canonical_name: request.selected_surface.identifiers[0],
          binary_names: request.selected_surface.identifiers,
          package_names: { npm: [], pipx: [] },
        }
      : {},
  };
}

function runInventory(request, deps = {}) {
  const result = typeof deps.inventory === 'function'
    ? deps.inventory(inventoryOptions(request, deps))
    : collectInventory(inventoryOptions(request, deps), deps.inventoryOverrides || {});
  assertObject(result, 'inventory result');
  assertObject(result.surface_inventory, 'surface_inventory');
  return result.surface_inventory;
}

function relevantSurfaces(inventory, request) {
  return (inventory.surfaces || []).filter(
    (surface) =>
      surface.surface_id === request.selected_surface.surface_id ||
      (
        surface.system === normalizeComponent(request.system) &&
        surface.type === request.selected_surface.type &&
        surface.runtime === request.selected_surface.runtime &&
        surface.scope === request.selected_surface.scope &&
        request.selected_surface.identifiers.includes(surface.identifier)
      ),
  );
}

function materialEvidence(items) {
  return (items || []).map((item) => ({
    source: item.source || null,
    claim: item.claim || null,
  }));
}

function materialState(value) {
  return {
    state: value?.state || null,
    evidence: materialEvidence(value?.evidence),
  };
}

function materialSurface(surface) {
  return {
    surface_id: surface.surface_id,
    system: surface.system,
    type: surface.type,
    runtime: surface.runtime,
    scope: surface.scope,
    identifier: surface.identifier,
    provenance: surface.provenance,
    version: {
      value: surface.version?.value ?? null,
      ...materialState(surface.version),
    },
    presence: materialState(surface.presence),
    installation: materialState(surface.installation),
    configuration: materialState(surface.configuration),
    authentication: materialState(surface.authentication),
    operation: materialState(surface.operation),
    drift: materialState(surface.drift),
    probe_required: surface.probe_required,
    credential_reference: {
      present: surface.credential_reference?.present === true,
      mechanism: surface.credential_reference?.mechanism || 'unverified',
    },
    evidence: materialEvidence(surface.evidence),
    warnings: uniqueSorted(surface.warnings || []),
  };
}

function materialRuntime(runtime) {
  return {
    version: runtime?.version
      ? {
          value: runtime.version.value ?? null,
          ...materialState(runtime.version),
        }
      : null,
  };
}

function materialInventoryFingerprint(inventory, request) {
  const material = {
    schema_version: inventory.schema_version,
    target: inventory.target,
    capture_mode: inventory.capture_mode,
    runtimes: Object.fromEntries(
      Object.entries(inventory.runtimes || {}).map(([name, runtime]) => [
        name,
        materialRuntime(runtime),
      ]),
    ),
    surfaces: relevantSurfaces(inventory, request).map(materialSurface),
    quality_gate: inventory.quality_gate,
    security: inventory.security,
  };
  return `inventory:${sha256(canonicalStringify(material)).slice(0, 24)}`;
}

function analyzeInventory(inventory, request) {
  const blockers = [];
  if (inventory.quality_gate?.passed !== true) blockers.push('inventory_quality_gate_failed');
  if (inventory.security?.secret_values_read !== false) blockers.push('inventory_secret_policy_failed');
  const relevant = relevantSurfaces(inventory, request);
  const surface = relevant.find((item) => item.surface_id === request.selected_surface.surface_id);
  if (!surface) {
    blockers.push('selected_surface_absent');
    return { blockers, relevant, surface: null };
  }
  if (surface.type !== request.selected_surface.type) blockers.push('surface_type_drift');
  if (surface.runtime !== request.selected_surface.runtime) blockers.push('surface_runtime_drift');
  if (surface.scope !== request.selected_surface.scope) blockers.push('surface_scope_drift');
  if (!request.selected_surface.identifiers.includes(surface.identifier)) blockers.push('surface_identifier_drift');
  if (
    request.selected_surface.inventory_snapshot_ref !== inventory.snapshot?.snapshot_ref
  ) {
    blockers.push('inventory_snapshot_drift');
  }
  if (request.expected_version.state === 'proven') {
    if (
      surface.version?.state !== 'proven' ||
      surface.version?.value !== request.expected_version.value
    ) {
      blockers.push('version_drift');
    }
  } else if (surface.version?.state !== 'not_applicable') {
    blockers.push('version_applicability_drift');
  }
  return { blockers: uniqueSorted(blockers), relevant, surface };
}

function absenceState(surfaceType, absenceProven) {
  if (!absenceProven) {
    return surfaceType === 'cli'
      ? {
          presence: 'unverified',
          installation: 'unverified',
          configuration: 'not_applicable',
          authentication: 'unverified',
          operation: 'unverified',
        }
      : {
          presence: 'unverified',
          installation: 'not_applicable',
          configuration: 'unverified',
          authentication: 'unverified',
          operation: 'unverified',
        };
  }
  return surfaceType === 'cli'
    ? {
        presence: 'absent',
        installation: 'absent',
        configuration: 'not_applicable',
        authentication: 'not_applicable',
        operation: 'unverified',
      }
    : {
        presence: 'absent',
        installation: 'not_applicable',
        configuration: 'absent',
        authentication: 'not_applicable',
        operation: 'unverified',
      };
}

function surfaceProvesAbsent(surface, surfaceType) {
  if (surfaceType === 'cli') {
    return surface.presence?.state === 'absent' && surface.installation?.state === 'absent';
  }
  return surface.presence?.state === 'absent' && surface.configuration?.state === 'absent';
}

function analyzeAbsenceInventory(inventory, request) {
  const blockers = [];
  if (inventory.quality_gate?.passed !== true) blockers.push('inventory_quality_gate_failed');
  if (inventory.security?.secret_values_read !== false) blockers.push('inventory_secret_policy_failed');
  if (inventory.capture_mode !== 'target_specific') blockers.push('inventory_capture_mode_invalid');
  if (inventory.target !== normalizeComponent(request.system)) blockers.push('inventory_target_mismatch');
  if (!Array.isArray(inventory.sources_checked) || inventory.sources_checked.length === 0) {
    blockers.push('inventory_sources_unverified');
  }
  if (request.selected_surface.inventory_snapshot_ref !== inventory.snapshot?.snapshot_ref) {
    blockers.push('inventory_snapshot_drift');
  }
  const relevant = relevantSurfaces(inventory, request);
  const remaining = relevant.filter(
    (surface) => !surfaceProvesAbsent(surface, request.selected_surface.type),
  );
  if (remaining.length > 0) blockers.push('selected_surface_still_present');
  return {
    absenceProven: blockers.length === 0,
    blockers: uniqueSorted(blockers),
    relevant,
    remaining,
  };
}

function materialAbsenceInventoryFingerprint(inventory, request) {
  const sourceProjection = (items) => (items || [])
    .map((item) => ({
      source: item.source || null,
      status: item.status || null,
    }))
    .sort((left, right) => canonicalStringify(left).localeCompare(canonicalStringify(right)));
  return `inventory:${sha256(canonicalStringify({
    material_inventory_fingerprint: materialInventoryFingerprint(inventory, request),
    sources_checked: sourceProjection(inventory.sources_checked),
    sources_skipped: sourceProjection(inventory.sources_skipped),
  })).slice(0, 24)}`;
}

function proveAbsenceValidation(request, deps = {}) {
  const context = createContext(deps);
  const inventory = runInventory(request, deps);
  const analysis = analyzeAbsenceInventory(inventory, request);
  const inventoryFingerprint = materialAbsenceInventoryFingerprint(inventory, request);
  const planRef = `absence-validation:${sha256(canonicalStringify({
    schema_version: SCHEMA_VERSION,
    validation_mode: 'prove_absence',
    system: normalizeComponent(request.system),
    selected_surface: request.selected_surface,
    inventory_fingerprint: inventoryFingerprint,
  }))}`;
  const state = absenceState(request.selected_surface.type, analysis.absenceProven);
  const output = {
    connection_validation: {
      schema_version: SCHEMA_VERSION,
      validation_mode: 'prove_absence',
      system: normalizeComponent(request.system),
      surface_id: request.selected_surface.surface_id,
      validation_result: analysis.absenceProven ? 'absent' : 'blocked',
    },
    absence_proven: analysis.absenceProven,
    input_validation: { passed: true, failures: [] },
    inventory_before: {
      snapshot_ref: inventory.snapshot?.snapshot_ref || null,
      inventory_fingerprint: inventoryFingerprint,
      relevant_surfaces: analysis.relevant,
    },
    authentication_validation: {
      required: false,
      operator_confirmed: false,
      remote_probe_attempted: false,
      state: analysis.absenceProven ? 'not_applicable' : 'unverified',
      evidence: [],
    },
    probe_plan: {
      plan_ref: planRef,
      probes: [],
      blockers: analysis.blockers,
    },
    probe_execution: {
      attempted: false,
      results: [],
      sensitive_values_redacted: true,
    },
    operation_validation: [],
    connection_state: state,
    secret_values_read: false,
    facts: [
      { claim: 'n0_inventory_captured', evidence: inventory.snapshot?.snapshot_ref || null },
      ...(analysis.absenceProven
        ? [{ claim: 'selected_surface_absent', evidence: inventoryFingerprint }]
        : []),
    ],
    inferences: [],
    unverified: analysis.blockers,
    handoff: {
      next_artifact: analysis.absenceProven ? 'assimilar-connection' : 'decisao-humana',
      assimilation_mode: analysis.absenceProven ? 'refresh' : null,
      blockers: analysis.blockers,
      recommendations: [],
    },
    quality_gate: {
      passed: analysis.absenceProven,
      failures: analysis.blockers,
    },
  };
  return sanitizeForOutput(output, context);
}

function resolveProbes(request, deps, adapters) {
  const definitions = definitionRegistry(deps);
  const blockers = [];
  const resolved = [];
  for (const probe of request.probes) {
    const definitionRaw = definitions[probe.definition_ref];
    if (!definitionRaw) {
      blockers.push(`definition_absent:${probe.probe_id}`);
      continue;
    }
    let definition;
    try {
      definition = sanitizeDefinition(definitionRaw);
    } catch {
      blockers.push(`definition_invalid:${probe.probe_id}`);
      continue;
    }
    const definitionHash = computeDefinitionHash(definition);
    const adapter = adapters[probe.adapter_id];
    if (definitionHash !== probe.definition_hash) blockers.push(`definition_hash_mismatch:${probe.probe_id}`);
    if (!adapter) blockers.push(`adapter_absent:${probe.probe_id}`);
    if (adapter && adapter.family !== definition.adapter_family) blockers.push(`adapter_family_mismatch:${probe.probe_id}`);
    if (
      definition.adapter_family === 'mcp' &&
      definition.execution.binding !== request.selected_surface.runtime
    ) {
      blockers.push(`runtime_binding_mismatch:${probe.probe_id}`);
    }
    if (definition.definition_ref !== probe.definition_ref) blockers.push(`definition_ref_mismatch:${probe.probe_id}`);
    if (definition.operation_id !== probe.operation_id) blockers.push(`operation_mismatch:${probe.probe_id}`);
    if (definition.level !== probe.level) blockers.push(`level_mismatch:${probe.probe_id}`);
    if (definition.mutation !== probe.mutation) blockers.push(`mutation_mismatch:${probe.probe_id}`);
    if (definition.schema_or_admin) blockers.push(`schema_or_admin_forbidden:${probe.probe_id}`);
    if (canonicalStringify(definition.expected_result_contract) !== canonicalStringify(probe.expected_result)) {
      blockers.push(`expected_result_mismatch:${probe.probe_id}`);
    }
    if (
      probe.mutation === 'temporary_write' &&
      (
        !probe.cleanup_required ||
        !definition.cleanup_definition_ref ||
        !definitions[definition.cleanup_definition_ref]
      )
    ) {
      blockers.push(`cleanup_definition_absent:${probe.probe_id}`);
    }
    let cleanupDefinition = null;
    let cleanupDefinitionHash = null;
    if (definition.cleanup_definition_ref && definitions[definition.cleanup_definition_ref]) {
      try {
        cleanupDefinition = sanitizeDefinition(
          definitions[definition.cleanup_definition_ref],
        );
        cleanupDefinitionHash = computeDefinitionHash(cleanupDefinition);
        if (cleanupDefinition.schema_or_admin) {
          blockers.push(`cleanup_schema_or_admin_forbidden:${probe.probe_id}`);
        }
        if (cleanupDefinition.adapter_family !== definition.adapter_family) {
          blockers.push(`cleanup_adapter_family_mismatch:${probe.probe_id}`);
        }
        if (cleanupDefinition.operation_id !== definition.operation_id) {
          blockers.push(`cleanup_operation_mismatch:${probe.probe_id}`);
        }
      } catch {
        blockers.push(`cleanup_definition_invalid:${probe.probe_id}`);
      }
    }
    resolved.push({
      ...structuredClone(probe),
      definition,
      definition_hash: definitionHash,
      cleanup_definition: cleanupDefinition,
      cleanup_definition_hash: cleanupDefinitionHash,
    });
  }
  return { blockers: uniqueSorted(blockers), resolved };
}

function approvalRequirements(resolved) {
  return {
    validation: true,
    read: resolved.some((probe) => probe.level === 'n2' && probe.mutation === 'none'),
    write: resolved.some((probe) => probe.mutation === 'temporary_write'),
    schema_or_admin: false,
  };
}

function planHashPayload(plan) {
  const payload = {
    schema_version: plan.schema_version,
    system: plan.system,
    surface: plan.surface,
    expected_version: plan.expected_version,
    inventory_fingerprint: plan.inventory_fingerprint,
    authorized_operations: plan.authorized_operations,
    probes: plan.probes,
    approval_required: plan.approval_required,
  };
  if (plan.lifecycle_context !== undefined) {
    payload.lifecycle_context = plan.lifecycle_context;
  }
  return payload;
}

function computePlanRef(plan) {
  return `validation-plan:${sha256(canonicalStringify(planHashPayload(plan)))}`;
}

function buildPlan(request, inventory, deps = {}) {
  const context = createContext(deps);
  const adapters = adapterRegistry(deps, context);
  const inventoryAnalysis = analyzeInventory(inventory, request);
  const probeResolution = resolveProbes(request, deps, adapters);
  const blockers = uniqueSorted([
    ...inventoryAnalysis.blockers,
    ...probeResolution.blockers,
    ...(request.authentication.required &&
    probeResolution.resolved.some((probe) => probe.level === 'n2') &&
    !request.authentication.operator_confirmed
      ? ['operator_authentication_not_confirmed']
      : []),
  ]);
  const plan = {
    schema_version: SCHEMA_VERSION,
    system: normalizeComponent(request.system),
    surface: {
      surface_id: request.selected_surface.surface_id,
      type: request.selected_surface.type,
      runtime: request.selected_surface.runtime,
      scope: request.selected_surface.scope,
      identifiers: request.selected_surface.identifiers,
    },
    expected_version: {
      value: request.expected_version.value ?? null,
      state: request.expected_version.state,
    },
    inventory_fingerprint: materialInventoryFingerprint(inventory, request),
    authorized_operations: request.authorized_operations.map((operation) => ({
      operation_id: operation.operation_id,
      requirement: operation.requirement,
      authorization_state: operation.authorization.state,
    })),
    probes: probeResolution.resolved.map((probe) => ({
      probe_id: probe.probe_id,
      operation_id: probe.operation_id,
      adapter_id: probe.adapter_id,
      definition_ref: probe.definition_ref,
      definition_hash: probe.definition_hash,
      level: probe.level,
      mutation: probe.mutation,
      resource_scope: probe.resource_scope,
      expected_result_contract: probe.definition.expected_result_contract,
      cleanup_definition_ref: probe.definition.cleanup_definition_ref,
      cleanup_definition_hash: probe.cleanup_definition_hash,
      timeout_ms: probe.definition.timeout_ms,
      output_limit: probe.definition.output_limit,
    })),
    approval_required: approvalRequirements(probeResolution.resolved),
    blockers,
  };
  if (request.lifecycle_context === 'create') {
    plan.lifecycle_context = 'create';
  }
  plan.plan_ref = computePlanRef(plan);
  return {
    plan,
    inventoryAnalysis,
    resolved: probeResolution.resolved,
    adapters,
    context,
  };
}

function authenticationBase(request, surface) {
  return {
    required: request.authentication.required,
    operator_confirmed: request.authentication.operator_confirmed,
    credential_reference_present:
      request.authentication.evidence_type === 'credential_reference' ||
      surface?.credential_reference?.present === true,
    local_session_detected: surface?.authentication?.state === 'authenticated',
    remote_probe_attempted: false,
    state: 'unverified',
    evidence: [],
  };
}

function outputBase(request, inventory, built) {
  const { plan, inventoryAnalysis } = built;
  const blocked = plan.blockers.length > 0;
  const output = {
    connection_validation: {
      schema_version: SCHEMA_VERSION,
      system: normalizeComponent(request.system),
      surface_id: request.selected_surface.surface_id,
      validation_result: 'blocked',
    },
    input_validation: { passed: true, failures: [] },
    approval: {
      validation_authorized: false,
      read_probe_authorized: false,
      write_probe_authorized: false,
      schema_or_admin_authorized: false,
      plan_ref: plan.plan_ref,
    },
    inventory_before: {
      snapshot_ref: inventory.snapshot?.snapshot_ref || null,
      relevant_surfaces: inventoryAnalysis.relevant,
    },
    authentication_validation: authenticationBase(request, inventoryAnalysis.surface),
    probe_plan: {
      plan_ref: plan.plan_ref,
      probes: plan.probes,
      blockers: plan.blockers,
    },
    probe_execution: {
      attempted: false,
      results: [],
      sensitive_values_redacted: true,
    },
    operation_validation: request.authorized_operations.map((operation) => ({
      operation_id: operation.operation_id,
      requirement: operation.requirement,
      authorization: { state: operation.authorization.state },
      probe: null,
      result: { state: 'unverified', evidence: [] },
      authentication_scope: 'unverified',
      permission_scope: 'unverified',
      limitations: blocked ? ['validation_blocked_before_probe'] : [],
    })),
    connection_state: {
      authentication: 'unverified',
      operation: 'unverified',
      coverage: 'per_operation',
      drift: inventoryAnalysis.blockers.length > 0 ? 'drifted_or_unverified' : 'aligned',
    },
    cleanup: { required: false, attempted: false, passed: true, residuals: [] },
    inventory_after: { snapshot_ref: null, relevant_surfaces: [] },
    drift_validation: {
      state: inventoryAnalysis.blockers.length > 0 ? 'drifted' : 'aligned',
      discrepancies: inventoryAnalysis.blockers,
    },
    facts: [
      { claim: 'inventory_before_captured', evidence: inventory.snapshot?.snapshot_ref || null },
      { claim: 'plan_ref_calculated', evidence: plan.plan_ref },
    ],
    inferences: [],
    unverified: blocked ? plan.blockers : [],
    handoff: {
      next_task: blocked ? 'decisao-humana' : 'none',
      blockers: plan.blockers,
      recommendations: [],
    },
    quality_gate: { passed: true, failures: [] },
  };
  if (request.lifecycle_context === 'create') {
    output.connection_validation.lifecycle_context = 'create';
  }
  return output;
}

function createValidationSummary(output) {
  const operations = output.operation_validation.map((operation) => ({
    operation_id: operation.operation_id,
    validation_state: operation.result.state,
    authorization_state: operation.authorization.state,
    mutation: operation.probe?.mutation || 'none',
    evidence: structuredClone(operation.result.evidence || []),
  }));
  const technicalConnectionStatus = output.connection_validation.validation_result;
  const payload = {
    plan_ref: output.probe_plan.plan_ref,
    operations,
    technical_connection_status: technicalConnectionStatus,
  };
  return {
    validation_ref: `validation:sha256:${sha256(canonicalStringify(payload))}`,
    operations,
    technical_connection_status: technicalConnectionStatus,
  };
}

function planValidation(rawRequest, deps = {}) {
  const request = validateRequest(rawRequest);
  if (request.validation_mode === 'prove_absence') {
    return proveAbsenceValidation(request, deps);
  }
  const inventory = runInventory(request, deps);
  const built = buildPlan(request, inventory, deps);
  return sanitizeForOutput(outputBase(request, inventory, built), built.context);
}

function validateApproval(rawApproval, plan) {
  assertObject(rawApproval, 'connection_validation_approval');
  rejectUnsafeInput(rawApproval, 'connection_validation_approval');
  assertAllowedKeys(rawApproval, new Set([
    'authorized',
    'approved_by',
    'approved_at',
    'plan_ref',
    'read_probe_authorized',
    'write_probe_authorized',
    'schema_or_admin_authorized',
  ]), 'connection_validation_approval');
  const failures = [];
  if (rawApproval.authorized !== true) failures.push('validation_not_authorized');
  if (rawApproval.approved_by !== 'Nobel') failures.push('invalid_approver');
  if (typeof rawApproval.approved_at !== 'string' || Number.isNaN(Date.parse(rawApproval.approved_at))) {
    failures.push('invalid_approval_timestamp');
  }
  if (rawApproval.plan_ref !== plan.plan_ref) failures.push('approval_plan_ref_mismatch');
  if (typeof rawApproval.read_probe_authorized !== 'boolean') {
    failures.push('invalid_read_probe_authorization');
  }
  if (typeof rawApproval.write_probe_authorized !== 'boolean') {
    failures.push('invalid_write_probe_authorization');
  }
  if (rawApproval.schema_or_admin_authorized !== false) failures.push('schema_or_admin_must_remain_false');
  if (plan.approval_required.read && rawApproval.read_probe_authorized !== true) {
    failures.push('read_probe_not_authorized');
  }
  if (plan.approval_required.write && rawApproval.write_probe_authorized !== true) {
    failures.push('write_probe_not_authorized');
  }
  return uniqueSorted(failures);
}

function normalizeAdapterResult(raw, definition, context) {
  const result = raw && typeof raw === 'object' ? raw : {};
  const state = RESULT_STATES.has(result.state) ? result.state : 'ambiguous_error';
  const evidence = Array.isArray(result.evidence)
    ? result.evidence
        .slice(0, 16)
        .map((item) =>
          sanitizeString(String(item).slice(0, definition.output_limit), context),
        )
    : [];
  return {
    state,
    evidence,
    stdout_summary: sanitizeString(String(result.stdout || '').slice(0, definition.output_limit), context),
    stderr_summary: sanitizeString(String(result.stderr || '').slice(0, definition.output_limit), context),
    authentication_scope: sanitizeString(result.authentication_scope || 'unverified', context),
    permission_scope: sanitizeString(result.permission_scope || 'unverified', context),
  };
}

function operationState(adapterState) {
  if (adapterState === 'success') return 'operational';
  if (adapterState === 'degraded') return 'degraded';
  if (adapterState === 'failure' || adapterState === 'auth_failure') return 'non_operational';
  return 'unverified';
}

function updateOperation(output, probe, result) {
  const operation = output.operation_validation.find(
    (item) => item.operation_id === probe.operation_id,
  );
  if (!operation) return;
  operation.probe = {
    probe_id: probe.probe_id,
    level: probe.level,
    mutation: probe.mutation,
  };
  operation.result = {
    state: operationState(result.state),
    evidence: result.evidence,
  };
  operation.authentication_scope = result.authentication_scope;
  operation.permission_scope = result.permission_scope;
  operation.limitations = probe.level === 'n1' ? ['local_probe_only'] : [];
}

function consolidate(operations) {
  const required = operations.filter((operation) => operation.requirement === 'required');
  const states = required.map((operation) => operation.result.state);
  if (required.length > 0 && states.every((state) => state === 'operational')) return 'operational';
  if (states.includes('operational') && states.some((state) => state !== 'operational')) {
    return 'partially_operational';
  }
  if (states.length > 0 && states.every((state) => state === 'non_operational')) {
    return 'non_operational';
  }
  if (states.includes('degraded') && !states.includes('operational')) return 'degraded';
  return 'blocked';
}

function updateAuthentication(output, probe, result) {
  const auth = output.authentication_validation;
  if (probe.level !== 'n2') return;
  auth.remote_probe_attempted = true;
  if (result.state === 'success') {
    auth.state = 'authenticated';
    auth.evidence.push(`remote_probe_success:${probe.probe_id}`);
  } else if (result.state === 'auth_failure') {
    auth.state = 'unauthenticated';
    auth.evidence.push(`typed_auth_failure:${probe.probe_id}`);
  } else if (auth.state !== 'authenticated' && auth.state !== 'unauthenticated') {
    auth.state = 'unverified';
    auth.evidence.push(`ambiguous_or_non_auth_result:${probe.probe_id}`);
  }
}

function runProbe(adapter, probe, request, surface, context) {
  try {
    const raw = adapter.execute({
      definition: probe.definition,
      request: structuredClone(request),
      surface: structuredClone(surface),
      resource_scope: probe.resource_scope,
    });
    return normalizeAdapterResult(raw, probe.definition, context);
  } catch (error) {
    return normalizeAdapterResult(
      { state: 'ambiguous_error', evidence: [`adapter_error:${error.name}`], stderr: error.message },
      probe.definition,
      context,
    );
  }
}

function executeWriteProbe(adapter, probe, request, surface, output, context) {
  const cleanup = output.cleanup;
  cleanup.required = true;
  let baseline;
  let result;
  let cleanupResult;
  let verifyResult;
  let mutationStarted = false;
  try {
    assert(typeof adapter.captureBaseline === 'function', 'CLEANUP_REQUIRED', 'write adapter lacks baseline capture');
    assert(typeof adapter.cleanup === 'function', 'CLEANUP_REQUIRED', 'write adapter lacks cleanup');
    assert(typeof adapter.verifyCleanup === 'function', 'CLEANUP_REQUIRED', 'write adapter lacks cleanup verification');
    baseline = adapter.captureBaseline({
      definition: probe.definition,
      request: structuredClone(request),
      surface: structuredClone(surface),
      resource_scope: probe.resource_scope,
    });
    mutationStarted = true;
    result = runProbe(adapter, probe, request, surface, context);
  } catch (error) {
    result = normalizeAdapterResult(
      { state: 'ambiguous_error', evidence: [`write_probe_error:${error.name}`] },
      probe.definition,
      context,
    );
  } finally {
    if (!mutationStarted) return result;
    cleanup.attempted = true;
    try {
      cleanupResult = adapter.cleanup({
        definition: probe.cleanup_definition,
        baseline,
        request: structuredClone(request),
        surface: structuredClone(surface),
        resource_scope: probe.resource_scope,
      });
      verifyResult = adapter.verifyCleanup({
        definition: probe.cleanup_definition,
        baseline,
        cleanup_result: cleanupResult,
        request: structuredClone(request),
        surface: structuredClone(surface),
        resource_scope: probe.resource_scope,
      });
      cleanup.passed = cleanupResult?.passed === true && verifyResult?.passed === true;
      cleanup.residuals = cleanup.passed
        ? []
        : uniqueSorted([
            ...(cleanupResult?.residuals || []).slice(0, 16),
            ...(verifyResult?.residuals || []).slice(0, 16),
            'unsafe_residual_state',
          ]);
    } catch {
      cleanup.passed = false;
      cleanup.residuals = ['cleanup_execution_failed', 'unsafe_residual_state'];
    }
  }
  return result;
}

function executeValidation(rawRequest, rawApproval, deps = {}) {
  const request = validateRequest(rawRequest);
  if (request.validation_mode === 'prove_absence') {
    return proveAbsenceValidation(request, deps);
  }
  const inventoryBefore = runInventory(request, deps);
  const built = buildPlan(request, inventoryBefore, deps);
  const output = outputBase(request, inventoryBefore, built);
  const approvalFailures = validateApproval(rawApproval, built.plan);
  if (approvalFailures.length > 0) {
    output.quality_gate = { passed: false, failures: approvalFailures };
    output.handoff = {
      next_task: 'decisao-humana',
      blockers: approvalFailures,
      recommendations: [],
    };
    return sanitizeForOutput(output, built.context);
  }
  output.approval = {
    validation_authorized: true,
    read_probe_authorized: rawApproval.read_probe_authorized === true,
    write_probe_authorized: rawApproval.write_probe_authorized === true,
    schema_or_admin_authorized: false,
    plan_ref: built.plan.plan_ref,
  };
  if (built.plan.blockers.length > 0) {
    return sanitizeForOutput(output, built.context);
  }

  output.probe_execution.attempted = true;
  for (const probe of built.resolved) {
    const adapter = built.adapters[probe.adapter_id];
    const result = probe.mutation === 'temporary_write'
      ? executeWriteProbe(
          adapter,
          probe,
          request,
          built.inventoryAnalysis.surface,
          output,
          built.context,
        )
      : runProbe(
          adapter,
          probe,
          request,
          built.inventoryAnalysis.surface,
          built.context,
        );
    output.probe_execution.results.push({
      probe_id: probe.probe_id,
      operation_id: probe.operation_id,
      level: probe.level,
      mutation: probe.mutation,
      result,
    });
    updateOperation(output, probe, result);
    updateAuthentication(output, probe, result);
  }

  const inventoryAfter = runInventory(request, deps);
  const afterAnalysis = analyzeInventory(inventoryAfter, {
    ...request,
    selected_surface: {
      ...request.selected_surface,
      inventory_snapshot_ref: inventoryAfter.snapshot?.snapshot_ref,
    },
  });
  const afterFingerprint = materialInventoryFingerprint(inventoryAfter, request);
  const afterDiscrepancies = uniqueSorted([
    ...afterAnalysis.blockers,
    ...(afterFingerprint === built.plan.inventory_fingerprint
      ? []
      : ['inventory_material_drift_after_probe']),
  ]);
  output.inventory_after = {
    snapshot_ref: inventoryAfter.snapshot?.snapshot_ref || null,
    relevant_surfaces: afterAnalysis.relevant,
  };
  output.connection_validation.validation_result = consolidate(output.operation_validation);
  output.connection_state = {
    authentication: output.authentication_validation.state,
    operation: output.connection_validation.validation_result,
    coverage: 'per_operation',
    drift: afterDiscrepancies.length > 0 ? 'drifted' : 'aligned',
  };
  output.drift_validation = {
    state: afterDiscrepancies.length > 0 ? 'drifted' : 'aligned',
    discrepancies: afterDiscrepancies,
  };
  const integrityFailures = uniqueSorted([
    ...afterDiscrepancies,
    ...(output.cleanup.required && !output.cleanup.passed
      ? ['cleanup_incomplete', ...output.cleanup.residuals]
      : []),
  ]);
  if (integrityFailures.length > 0) {
    output.connection_validation.validation_result = 'blocked';
    output.connection_state.operation = 'blocked';
    output.quality_gate = {
      passed: false,
      failures: integrityFailures,
    };
    output.handoff = {
      next_task: 'decisao-humana',
      blockers: uniqueSorted([
        ...afterDiscrepancies,
        ...(output.cleanup.required && !output.cleanup.passed
          ? ['unsafe_residual_state']
          : []),
      ]),
      recommendations: [],
    };
  } else {
    if (request.lifecycle_context === 'create') {
      output.validation_summary = createValidationSummary(output);
      output.handoff = {
        next_artifact: 'assimilar-connection',
        assimilation_mode: 'initial',
        blockers: [],
        recommendations: [],
      };
    } else {
      output.handoff = {
        next_task:
          output.connection_validation.validation_result === 'operational'
            ? 'none'
            : 'atualizar-connection',
        blockers: [],
        recommendations: [],
      };
    }
  }
  return sanitizeForOutput(output, built.context);
}

function parseCliArgs(argv) {
  const subcommand = argv[0];
  assert(['plan', 'execute'].includes(subcommand), 'INVALID_ARGUMENTS', 'subcommand must be plan or execute');
  const options = { subcommand };
  for (let index = 1; index < argv.length; index += 1) {
    const flag = argv[index];
    const value = argv[index + 1];
    assert(flag === '--request' || flag === '--approval', 'INVALID_ARGUMENTS', `unknown option: ${flag}`);
    assert(value && !value.startsWith('--'), 'INVALID_ARGUMENTS', `missing value for ${flag}`);
    index += 1;
    const key = flag.slice(2);
    assert(!options[key], 'INVALID_ARGUMENTS', `${flag} may be provided once`);
    options[key] = value;
  }
  assertString(options.request, '--request');
  if (subcommand === 'execute') assertString(options.approval, '--approval');
  if (subcommand === 'plan') assert(!options.approval, 'INVALID_ARGUMENTS', '--approval is not valid for plan');
  return options;
}

function readJsonFile(file, fsApi = fs) {
  const stat = fsApi.statSync(file);
  assert(stat.size <= MAX_INPUT_BYTES, 'INVALID_ARGUMENTS', 'JSON input exceeds size limit');
  return JSON.parse(fsApi.readFileSync(file, 'utf8'));
}

function main(argv = process.argv.slice(2), deps = {}) {
  const context = createContext(deps);
  try {
    const options = parseCliArgs(argv);
    const request = readJsonFile(options.request, deps.fsApi || fs);
    const output = options.subcommand === 'plan'
      ? planValidation(request, deps)
      : executeValidation(
          request,
          readJsonFile(options.approval, deps.fsApi || fs),
          deps,
        );
    process.stdout.write(`${JSON.stringify(output, null, 2)}\n`);
    return output.quality_gate.passed ? 0 : 3;
  } catch (error) {
    const sanitized = {
      error: error.code || 'INVALID_REQUEST',
      message: sanitizeString(error.message || 'request failed', context),
    };
    process.stderr.write(`${JSON.stringify(sanitized)}\n`);
    return 2;
  }
}

if (require.main === module) {
  process.exitCode = main();
}

module.exports = {
  BUILTIN_DEFINITIONS,
  ContractError,
  adapterRegistry,
  analyzeInventory,
  buildPlan,
  canonicalStringify,
  computeDefinitionHash,
  computePlanRef,
  consolidate,
  createValidationSummary,
  executeValidation,
  main,
  materialInventoryFingerprint,
  parseCliArgs,
  planValidation,
  sanitizeDefinition,
  sanitizeForOutput,
  validateApproval,
  validateRequest,
};
