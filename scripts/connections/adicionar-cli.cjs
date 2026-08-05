#!/usr/bin/env node
'use strict';

const crypto = require('crypto');
const fs = require('fs');
const os = require('os');
const path = require('path');

const {
  collectInventory,
  createSurfaceId,
  normalizeComponent,
} = require('./inventariar-connections.cjs');
const {
  ContractError,
  baselineAbsent,
  buildExactInstallArgv,
  buildUninstallArgv,
  canonicalStringify,
  executeArgv,
  preflightManager,
  rejectUnsafeInput,
  sanitizeForOutput,
  sanitizeString,
  selectInstalledSurfaces,
  validateExactInstallationDelta,
} = require('./connection-cli-transaction.cjs');

const SCHEMA_VERSION = '1';
const ALLOWED_MANAGERS = new Set(['npm', 'pipx']);
const ALLOWED_ACTIONS = new Set(['install', 'no_op', 'blocked']);
const LIFECYCLE_STATES = new Set(['disabled', 'reviewed_and_authorized']);
const INTEGRITY_STATES = new Set([
  'proven',
  'registry_managed',
  'unavailable',
  'unverified',
]);
const IDENTIFIER_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/;
const NPM_PACKAGE_PATTERN = /^(?:@[a-z0-9][a-z0-9._-]*\/)?[a-z0-9][a-z0-9._-]*$/;
const PIPX_PACKAGE_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/;
const NPM_EXACT_VERSION_PATTERN =
  /^(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$/;
const PIPX_EXACT_VERSION_PATTERN =
  /^[0-9]+(?:\.[0-9]+)+(?:[._-]?(?:a|b|rc|post|dev)[0-9]+)?(?:\+[A-Za-z0-9]+(?:[._-][A-Za-z0-9]+)*)?$/i;
function uniqueSorted(values) {
  return [...new Set(values)].sort();
}

function assert(condition, code, message) {
  if (!condition) throw new ContractError(code, message);
}

function assertObject(value, field) {
  assert(value && typeof value === 'object' && !Array.isArray(value), 'INVALID_REQUEST', `${field} must be an object`);
}

function assertString(value, field) {
  assert(typeof value === 'string' && value.trim().length > 0, 'INVALID_REQUEST', `${field} is required`);
}

function assertStringArray(value, field, pattern = IDENTIFIER_PATTERN) {
  assert(Array.isArray(value) && value.length > 0, 'INVALID_REQUEST', `${field} must be a non-empty array`);
  assert(value.length <= 16, 'INVALID_REQUEST', `${field} exceeds the bounded limit`);
  for (const item of value) {
    assert(typeof item === 'string' && pattern.test(item), 'INVALID_REQUEST', `${field} contains an invalid value`);
  }
}

function validateRequest(rawRequest) {
  assertObject(rawRequest, 'cli_install_request');
  rejectUnsafeInput(rawRequest);
  assert(rawRequest.schema_version === SCHEMA_VERSION, 'INVALID_REQUEST', 'schema_version must be "1"');
  assertString(rawRequest.system, 'system');
  assert(IDENTIFIER_PATTERN.test(rawRequest.system), 'INVALID_REQUEST', 'system contains invalid characters');
  assertString(rawRequest.assessment_ref, 'assessment_ref');

  assertObject(rawRequest.architecture_decision, 'architecture_decision');
  assert(
    rawRequest.architecture_decision.selected === 'cli',
    'ARCHITECTURE_NOT_CLI',
    'architecture_decision.selected must be cli',
  );
  assert(
    Array.isArray(rawRequest.architecture_decision.evidence),
    'INVALID_REQUEST',
    'architecture_decision.evidence must be an array',
  );

  const cli = rawRequest.approved_cli;
  assertObject(cli, 'approved_cli');
  assertString(cli.canonical_name, 'approved_cli.canonical_name');
  assert(IDENTIFIER_PATTERN.test(cli.canonical_name), 'INVALID_REQUEST', 'canonical_name is invalid');
  assertStringArray(cli.binary_names, 'approved_cli.binary_names');
  assertStringArray(cli.package_names, 'approved_cli.package_names', /^[A-Za-z0-9@/._-]+$/);
  assert(
    cli.package_names.length === 1,
    'INVALID_REQUEST',
    'v1 requires exactly one manager package',
  );

  assertObject(cli.provenance, 'approved_cli.provenance');
  assert(cli.provenance.state === 'proven', 'PROVENANCE_INSUFFICIENT', 'provenance must be proven');
  for (const field of [
    'publisher',
    'official_source',
    'package_registry',
    'package_name',
    'repository',
    'license',
    'release_status',
  ]) {
    assertString(cli.provenance[field], `approved_cli.provenance.${field}`);
  }
  assert(
    Array.isArray(cli.provenance.evidence) && cli.provenance.evidence.length > 0,
    'PROVENANCE_INSUFFICIENT',
    'provenance evidence is required',
  );
  assert(
    cli.package_names.includes(cli.provenance.package_name),
    'INVALID_REQUEST',
    'provenance package_name must be approved',
  );

  assertObject(cli.version, 'approved_cli.version');
  assert(cli.version.policy === 'exact_pin', 'VERSION_NOT_PINNED', 'version policy must be exact_pin');
  assertString(cli.version.value, 'approved_cli.version.value');

  assertObject(cli.integrity, 'approved_cli.integrity');
  assert(
    INTEGRITY_STATES.has(cli.integrity.state),
    'INVALID_REQUEST',
    'integrity state is invalid',
  );
  if (cli.integrity.state === 'proven') {
    assertString(cli.integrity.algorithm, 'approved_cli.integrity.algorithm');
    assertString(cli.integrity.value, 'approved_cli.integrity.value');
  }

  assertObject(cli.installation, 'approved_cli.installation');
  assert(
    ALLOWED_MANAGERS.has(cli.installation.manager),
    'MANAGER_NOT_ALLOWLISTED',
    'manager must be npm or pipx',
  );
  assert(cli.installation.scope === 'user', 'SCOPE_NOT_ALLOWED', 'only user scope is allowed');
  const packagePattern =
    cli.installation.manager === 'npm' ? NPM_PACKAGE_PATTERN : PIPX_PACKAGE_PATTERN;
  const versionPattern =
    cli.installation.manager === 'npm'
      ? NPM_EXACT_VERSION_PATTERN
      : PIPX_EXACT_VERSION_PATTERN;
  assert(
    versionPattern.test(cli.version.value),
    'VERSION_NOT_PINNED',
    'version must be an exact non-floating value',
  );
  for (const packageName of cli.package_names) {
    assert(packagePattern.test(packageName), 'INVALID_REQUEST', 'package name is invalid for manager');
  }
  assertObject(cli.installation.lifecycle_scripts, 'approved_cli.installation.lifecycle_scripts');
  assert(
    typeof cli.installation.lifecycle_scripts.required === 'boolean',
    'INVALID_REQUEST',
    'lifecycle_scripts.required must be boolean',
  );
  assert(
    LIFECYCLE_STATES.has(cli.installation.lifecycle_scripts.state),
    'LIFECYCLE_POLICY_INVALID',
    'lifecycle script policy is not allowlisted',
  );
  if (cli.installation.lifecycle_scripts.required) {
    assert(
      cli.installation.lifecycle_scripts.state === 'reviewed_and_authorized',
      'LIFECYCLE_REVIEW_REQUIRED',
      'required lifecycle scripts must be reviewed and authorized',
    );
    assert(
      Array.isArray(cli.installation.lifecycle_scripts.evidence) &&
        cli.installation.lifecycle_scripts.evidence.length > 0,
      'LIFECYCLE_REVIEW_REQUIRED',
      'lifecycle script review evidence is required',
    );
  } else {
    assert(
      cli.installation.lifecycle_scripts.state === 'disabled',
      'LIFECYCLE_POLICY_INVALID',
      'non-required lifecycle scripts must be disabled',
    );
  }

  assert(
    Array.isArray(rawRequest.runtimes_required),
    'INVALID_REQUEST',
    'runtimes_required must be an array',
  );
  assert(
    Array.isArray(rawRequest.authorized_operations),
    'INVALID_REQUEST',
    'authorized_operations must be an array',
  );
  assertObject(rawRequest.authentication, 'authentication');
  assert(typeof rawRequest.authentication.required === 'boolean', 'INVALID_REQUEST', 'authentication.required must be boolean');
  assertString(rawRequest.authentication.method, 'authentication.method');
  assert(rawRequest.authentication.performed_by === 'operator', 'INVALID_REQUEST', 'authentication must be performed by operator');
  assert(
    Array.isArray(rawRequest.authentication.prohibited_fallbacks),
    'INVALID_REQUEST',
    'authentication.prohibited_fallbacks must be an array',
  );
  assert(rawRequest.rollback_required === true, 'ROLLBACK_REQUIRED', 'rollback_required must be true');

  const normalized = structuredClone(rawRequest);
  normalized.approved_cli.binary_names = uniqueSorted(normalized.approved_cli.binary_names);
  normalized.approved_cli.package_names = uniqueSorted(normalized.approved_cli.package_names);
  normalized.runtimes_required = uniqueSorted(normalized.runtimes_required);
  normalized.authorized_operations = uniqueSorted(normalized.authorized_operations);
  normalized.authentication.prohibited_fallbacks = uniqueSorted(
    normalized.authentication.prohibited_fallbacks,
  );
  return normalized;
}

function createContext(deps = {}) {
  const homeDir = deps.homeDir || os.homedir();
  const projectRoot = path.resolve(deps.projectRoot || process.cwd());
  return {
    homeDir,
    projectRoot,
    username: deps.username ?? os.userInfo().username,
    hostname: deps.hostname ?? os.hostname(),
  };
}

function logicalPath(file, context) {
  return sanitizeString(file, context);
}

function managerPreflight(request, deps, context) {
  const manager = request.approved_cli.installation.manager;
  const { managerPath, blockers } = preflightManager(manager, deps, context);
  return {
    managerPath,
    logicalManagerPath: managerPath ? logicalPath(managerPath, context) : null,
    blockers,
  };
}

function inventoryOptions(request, deps) {
  const manager = request.approved_cli.installation.manager;
  return {
    target: request.system,
    mode: 'target_specific',
    probeLevel: 'n0',
    format: 'json',
    projectRoot: deps.projectRoot || process.cwd(),
    candidateIdentifiers: {
      canonical_name: request.approved_cli.canonical_name,
      binary_names: request.approved_cli.binary_names,
      package_names: {
        npm: manager === 'npm' ? request.approved_cli.package_names : [],
        pipx: manager === 'pipx' ? request.approved_cli.package_names : [],
      },
    },
  };
}

function runInventory(request, deps) {
  const options = inventoryOptions(request, deps);
  const result =
    typeof deps.inventory === 'function'
      ? deps.inventory(options)
      : collectInventory(options, deps.inventoryOverrides || {});
  assertObject(result, 'inventory result');
  assertObject(result.surface_inventory, 'surface_inventory');
  return result.surface_inventory;
}

function expectedSurfaceIds(request) {
  const system = request.system;
  return uniqueSorted([
    ...request.approved_cli.package_names.map((identifier) =>
      createSurfaceId({
        system,
        type: 'cli',
        runtime: 'local',
        scope: 'user',
        identifier,
      }),
    ),
    ...request.approved_cli.binary_names.map((identifier) =>
      createSurfaceId({
        system,
        type: 'cli',
        runtime: 'local',
        scope: 'user',
        identifier,
      }),
    ),
  ]);
}

function cliIdentity(request) {
  return {
    system: request.system,
    packageNames: request.approved_cli.package_names,
    binaryNames: request.approved_cli.binary_names,
    manager: request.approved_cli.installation.manager,
    scope: 'user',
    version: request.approved_cli.version.value,
  };
}

function relevantSurfaces(inventory, request) {
  return selectInstalledSurfaces(inventory, cliIdentity(request), normalizeComponent);
}

function requiredSources(manager) {
  return manager === 'npm' ? ['path', 'npm_global'] : ['path', 'pipx'];
}

function analyzeBefore(inventory, request) {
  const manager = request.approved_cli.installation.manager;
  const blockers = [];
  if (inventory.quality_gate?.passed !== true) blockers.push('inventory_before_quality_gate_failed');
  const checked = new Set((inventory.sources_checked || []).map((item) => item.source));
  for (const source of requiredSources(manager)) {
    if (!checked.has(source)) blockers.push(`inventory_before_source_inconclusive:${source}`);
  }

  const relevant = relevantSurfaces(inventory, request);
  const packageNames = new Set(request.approved_cli.package_names.map(normalizeComponent));
  const binaryNames = new Set(request.approved_cli.binary_names.map(normalizeComponent));
  const packageSurfaces = relevant.filter((surface) =>
    packageNames.has(normalizeComponent(surface.identifier)) &&
    ['npm_global', 'pipx'].includes(surface.provenance),
  );
  const binarySurfaces = relevant.filter((surface) =>
    binaryNames.has(normalizeComponent(surface.identifier)) &&
    (surface.evidence || []).some((item) => item.source === 'path'),
  );
  const expectedProvenance = manager === 'npm' ? 'npm_global' : 'pipx';

  for (const surface of relevant) {
    if (surface.scope !== 'user') blockers.push('preexisting_surface_wrong_scope');
  }
  if (packageSurfaces.length > request.approved_cli.package_names.length) {
    blockers.push('duplicate_package_surface');
  }
  if (binarySurfaces.length > request.approved_cli.binary_names.length) {
    blockers.push('duplicate_binary_surface');
  }
  if (binarySurfaces.length > 0 && packageSurfaces.length === 0) {
    blockers.push('preexisting_binary_provenance_unknown');
  }
  for (const surface of packageSurfaces) {
    if (surface.provenance !== expectedProvenance) blockers.push('preexisting_package_provenance_mismatch');
    if (surface.version?.state !== 'proven') blockers.push('preexisting_version_unverified');
    if (surface.version?.value !== request.approved_cli.version.value) {
      blockers.push('preexisting_version_differs_update_required');
    }
  }

  if (packageSurfaces.length > 0) {
    for (const binaryName of binaryNames) {
      if (!binarySurfaces.some((surface) => normalizeComponent(surface.identifier) === binaryName)) {
        blockers.push('preexisting_package_without_binary_repair_required');
      }
    }
  }

  const exactPresent =
    blockers.length === 0 &&
    packageSurfaces.length === request.approved_cli.package_names.length &&
    binarySurfaces.length === request.approved_cli.binary_names.length;
  const beforeProvedAbsent = blockers.length === 0 && relevant.length === 0;
  let action = 'blocked';
  if (exactPresent) action = 'no_op';
  if (beforeProvedAbsent) action = 'install';
  return {
    action,
    blockers: uniqueSorted(blockers),
    relevant,
    beforeProvedAbsent,
  };
}

function adapterArgv(request, managerPath) {
  const cli = request.approved_cli;
  const spec = {
    manager: cli.installation.manager,
    managerPath,
    packageName: cli.provenance.package_name,
    version: cli.version.value,
    lifecycleScripts: cli.installation.lifecycle_scripts,
  };
  return {
    install: buildExactInstallArgv(spec),
    rollback: buildUninstallArgv(spec),
  };
}

function planHashPayload(plan) {
  return {
    system: plan.system,
    cli: plan.cli,
    publisher_package: plan.publisher_package,
    version: plan.version,
    action: plan.action,
    manager: plan.manager,
    scope: plan.scope,
    argv: plan.argv,
    lifecycle_scripts: plan.lifecycle_scripts,
    expected_surface_ids: plan.expected_surface_ids,
    expected_delta: plan.expected_delta,
    rollback_argv: plan.rollback_plan.argv,
    privilege_required: plan.privilege_required,
    network_required: plan.network_required,
  };
}

function computePlanRef(plan) {
  const hash = crypto
    .createHash('sha256')
    .update(canonicalStringify(planHashPayload(plan)))
    .digest('hex');
  return `sha256:${hash}`;
}

function buildPlan(request, inventoryBefore, deps = {}) {
  const context = createContext(deps);
  const managerState = managerPreflight(request, deps, context);
  const analysis = analyzeBefore(inventoryBefore, request);
  const blockers = uniqueSorted([...managerState.blockers, ...analysis.blockers]);
  const action = blockers.length > 0 ? 'blocked' : analysis.action;
  const argvByAction = managerState.logicalManagerPath
    ? adapterArgv(request, managerState.logicalManagerPath)
    : { install: [], rollback: [] };
  const expectedIds = expectedSurfaceIds(request);
  const expectedDelta =
    action === 'install'
      ? {
          presence: { before: 'absent', after: 'present' },
          installation: { before: 'absent', after: 'installed' },
          version: { after: request.approved_cli.version.value },
        }
      : action === 'no_op'
        ? {
            presence: { before: 'present', after: 'present' },
            installation: { before: 'installed', after: 'installed' },
            version: { before: request.approved_cli.version.value, after: request.approved_cli.version.value },
          }
        : {};
  const plan = {
    plan_ref: null,
    system: normalizeComponent(request.system),
    cli: normalizeComponent(request.approved_cli.canonical_name),
    publisher_package: {
      publisher: request.approved_cli.provenance.publisher,
      package: request.approved_cli.provenance.package_name,
    },
    action,
    blockers,
    manager: request.approved_cli.installation.manager,
    manager_path: managerState.logicalManagerPath,
    package: request.approved_cli.provenance.package_name,
    version: request.approved_cli.version.value,
    scope: 'user',
    argv: action === 'install' ? argvByAction.install : [],
    network_required: action === 'install',
    privilege_required: false,
    lifecycle_scripts: structuredClone(request.approved_cli.installation.lifecycle_scripts),
    expected_surface_ids: expectedIds,
    expected_delta: expectedDelta,
    expected_locations: [
      `manager:${request.approved_cli.installation.manager}:user:${request.approved_cli.provenance.package_name}`,
      ...request.approved_cli.binary_names.map((name) => `path:user:${name}`),
    ],
    rollback_plan: {
      available: argvByAction.rollback.length > 0,
      argv: argvByAction.rollback,
      safe_only_if_before_absent: true,
      expected_delta: {
        baseline_restored: true,
        expected_surface_ids_absent: expectedIds,
      },
    },
    rollback_safety: {
      before_proved_absent: analysis.beforeProvedAbsent,
      introduced_surface_identified: false,
      manager_ownership_proven: false,
      uninstall_cannot_remove_preexisting: analysis.beforeProvedAbsent,
      rollback_argv_deterministic: argvByAction.rollback.length > 0,
    },
  };
  plan.plan_ref = computePlanRef(plan);
  return { plan, analysis, context };
}

function handoffs(request) {
  return {
    authentication_handoff: {
      required: request.authentication.required,
      performed_by: 'operator',
      method: request.authentication.method,
      instructions: request.authentication.method,
      prohibited_fallbacks: structuredClone(request.authentication.prohibited_fallbacks),
      completed: false,
    },
    validation_handoff: {
      next_task: 'validar-connection',
      n2_authorized: false,
      prerequisites: [
        'installation_delta_valid',
        ...(request.authentication.required ? ['operator_auth_when_required'] : []),
      ],
    },
  };
}

function outputBase(request, inventoryBefore, plan) {
  const related = relevantSurfaces(inventoryBefore, request);
  const { authentication_handoff, validation_handoff } = handoffs(request);
  return {
    cli_installation: {
      schema_version: SCHEMA_VERSION,
      system: normalizeComponent(request.system),
      cli: normalizeComponent(request.approved_cli.canonical_name),
      action: plan.action,
      installation_result: 'blocked',
      implementation_state: plan.action === 'blocked' ? 'blocked' : 'planned',
    },
    input_validation: { passed: true, failures: [] },
    approval: {
      architecture_approved: true,
      installation_authorized: false,
      authentication_authorized: false,
      operational_probe_authorized: false,
      plan_ref: plan.plan_ref,
    },
    inventory_before: {
      snapshot_ref: inventoryBefore.snapshot?.snapshot_ref || null,
      expected_surface_ids: plan.expected_surface_ids,
      relevant_surfaces: related,
    },
    installation_plan: plan,
    execution: {
      attempted: false,
      exit_code: null,
      stdout_summary: '',
      stderr_summary: '',
      sensitive_values_redacted: true,
      changed_locations: [],
    },
    inventory_after: { snapshot_ref: null, relevant_surfaces: [] },
    delta_validation: {
      passed: plan.action === 'blocked',
      expected: plan.expected_delta,
      observed: {},
      discrepancies: plan.blockers,
    },
    rollback: {
      attempted: false,
      exit_code: null,
      preserved_preexisting: true,
      baseline_restored: null,
      safety: structuredClone(plan.rollback_safety),
      discrepancies: [],
    },
    authentication_handoff,
    validation_handoff,
    facts: [
      { claim: 'architecture_selected_cli', evidence: request.architecture_decision.evidence },
      { claim: 'inventory_before_captured', evidence: inventoryBefore.snapshot?.snapshot_ref || null },
    ],
    inferences: [],
    unverified: [],
    quality_gate: { passed: true, failures: [] },
  };
}

function planInstallation(rawRequest, deps = {}) {
  const request = validateRequest(rawRequest);
  const inventoryBefore = runInventory(request, deps);
  const { plan, context } = buildPlan(request, inventoryBefore, deps);
  return sanitizeForOutput(outputBase(request, inventoryBefore, plan), context);
}

function validateApproval(rawApproval, planRef) {
  assertObject(rawApproval, 'installation_approval');
  rejectUnsafeInput(rawApproval, 'installation_approval');
  const failures = [];
  if (rawApproval.authorized !== true) failures.push('installation_not_authorized');
  if (rawApproval.approved_by !== 'Nobel') failures.push('invalid_approver');
  if (typeof rawApproval.approved_at !== 'string' || Number.isNaN(Date.parse(rawApproval.approved_at))) {
    failures.push('invalid_approval_timestamp');
  }
  if (rawApproval.plan_ref !== planRef) failures.push('approval_plan_ref_mismatch');
  return failures;
}

function validateInstalledDelta(inventory, request) {
  return validateExactInstallationDelta(
    inventory,
    cliIdentity(request),
    normalizeComponent,
  );
}

function baselineRestored(inventory, request) {
  return baselineAbsent(inventory, cliIdentity(request), normalizeComponent);
}

function blockedExecutionOutput(base, failures, context) {
  base.approval.installation_authorized = false;
  base.cli_installation.installation_result = 'blocked';
  base.cli_installation.implementation_state = 'blocked';
  base.delta_validation.passed = false;
  base.delta_validation.discrepancies = uniqueSorted(failures);
  base.quality_gate = { passed: false, failures: uniqueSorted(failures) };
  return sanitizeForOutput(base, context);
}

function executeInstallation(rawRequest, rawApproval, deps = {}) {
  const request = validateRequest(rawRequest);
  const inventoryBefore = runInventory(request, deps);
  const { plan, analysis, context } = buildPlan(request, inventoryBefore, deps);
  const base = outputBase(request, inventoryBefore, plan);
  const approvalFailures = validateApproval(rawApproval, plan.plan_ref);
  if (approvalFailures.length > 0) {
    return blockedExecutionOutput(base, approvalFailures, context);
  }
  base.approval.installation_authorized = true;

  if (plan.action === 'blocked') {
    base.cli_installation.installation_result = 'blocked';
    base.cli_installation.implementation_state = 'blocked';
    base.delta_validation.discrepancies = plan.blockers;
    return sanitizeForOutput(base, context);
  }

  if (plan.action === 'no_op') {
    const inventoryAfter = runInventory(request, deps);
    const delta = validateInstalledDelta(inventoryAfter, request);
    base.inventory_after = {
      snapshot_ref: inventoryAfter.snapshot?.snapshot_ref || null,
      relevant_surfaces: delta.related,
    };
    base.delta_validation = {
      passed: delta.passed,
      expected: plan.expected_delta,
      observed: { unchanged_exact_installation: delta.passed },
      discrepancies: delta.discrepancies,
    };
    base.cli_installation.installation_result = delta.passed ? 'already_present' : 'blocked';
    base.cli_installation.implementation_state = delta.passed ? 'installation_ready' : 'blocked';
    base.quality_gate = delta.passed
      ? { passed: true, failures: [] }
      : { passed: false, failures: delta.discrepancies };
    return sanitizeForOutput(base, context);
  }

  const installResult = executeArgv(plan.argv, deps, context);
  base.execution = {
    attempted: true,
    exit_code: installResult.code,
    stdout_summary: sanitizeString(installResult.stdout, context),
    stderr_summary: sanitizeString(installResult.stderr, context),
    sensitive_values_redacted: true,
    changed_locations: [],
  };

  const inventoryAfter = runInventory(request, deps);
  const delta = validateInstalledDelta(inventoryAfter, request);
  base.inventory_after = {
    snapshot_ref: inventoryAfter.snapshot?.snapshot_ref || null,
    relevant_surfaces: delta.related,
  };
  base.execution.changed_locations = delta.related.map((surface) => surface.surface_id);
  const executionPassed = installResult.code === 0 && delta.passed;
  base.delta_validation = {
    passed: executionPassed,
    expected: plan.expected_delta,
    observed: {
      manager_exit_code: installResult.code,
      expected_surfaces_present: delta.passed,
    },
    discrepancies: uniqueSorted([
      ...(installResult.code === 0 ? [] : ['install_command_failed']),
      ...delta.discrepancies,
    ]),
  };

  if (executionPassed) {
    base.cli_installation.installation_result = 'installed';
    base.cli_installation.implementation_state = request.authentication.required
      ? 'awaiting_operator_authentication'
      : 'awaiting_operational_validation';
    base.quality_gate = { passed: true, failures: [] };
    return sanitizeForOutput(base, context);
  }

  const residualIntroduced = delta.related.length > 0;
  if (!residualIntroduced) {
    base.cli_installation.installation_result = 'failed';
    base.cli_installation.implementation_state = 'blocked';
    base.quality_gate = { passed: true, failures: [] };
    return sanitizeForOutput(base, context);
  }

  const packageName = normalizeComponent(request.approved_cli.provenance.package_name);
  const managerProvenance =
    request.approved_cli.installation.manager === 'npm' ? 'npm_global' : 'pipx';
  const managerOwnershipProven = delta.related.some(
    (surface) =>
      normalizeComponent(surface.identifier) === packageName &&
      surface.provenance === managerProvenance,
  );
  base.rollback.safety.introduced_surface_identified = residualIntroduced;
  base.rollback.safety.manager_ownership_proven = managerOwnershipProven;
  const rollbackSafe =
    analysis.beforeProvedAbsent &&
    managerOwnershipProven &&
    plan.rollback_plan.available &&
    plan.rollback_safety.uninstall_cannot_remove_preexisting &&
    plan.rollback_safety.rollback_argv_deterministic;
  if (!rollbackSafe) {
    base.cli_installation.installation_result = 'blocked';
    base.cli_installation.implementation_state = 'unsafe_residual_state';
    base.rollback.discrepancies = ['automatic_rollback_not_proven_safe'];
    base.quality_gate = {
      passed: false,
      failures: ['unsafe_residual_state'],
    };
    return sanitizeForOutput(base, context);
  }

  const rollbackResult = executeArgv(plan.rollback_plan.argv, deps, context);
  const inventoryRollback = runInventory(request, deps);
  const restored = rollbackResult.code === 0 && baselineRestored(inventoryRollback, request);
  base.rollback = {
    attempted: true,
    exit_code: rollbackResult.code,
    preserved_preexisting: true,
    baseline_restored: restored,
    safety: base.rollback.safety,
    discrepancies: restored ? [] : ['rollback_incomplete'],
    inventory_snapshot_ref: inventoryRollback.snapshot?.snapshot_ref || null,
  };
  base.cli_installation.installation_result = restored ? 'rolled_back' : 'blocked';
  base.cli_installation.implementation_state = restored ? 'blocked' : 'unsafe_residual_state';
  base.quality_gate = restored
    ? { passed: true, failures: [] }
    : { passed: false, failures: ['rollback_incomplete', 'unsafe_residual_state'] };
  return sanitizeForOutput(base, context);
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
  assert(stat.size <= 1024 * 1024, 'INVALID_ARGUMENTS', 'JSON input exceeds size limit');
  return JSON.parse(fsApi.readFileSync(file, 'utf8'));
}

function sanitizedError(error, context) {
  return {
    error: error.code || 'INVALID_REQUEST',
    message: sanitizeString(error.message || 'request failed', context),
  };
}

function main(argv = process.argv.slice(2), deps = {}) {
  const context = createContext(deps);
  try {
    const options = parseCliArgs(argv);
    const request = readJsonFile(options.request, deps.fsApi || fs);
    const output =
      options.subcommand === 'plan'
        ? planInstallation(request, deps)
        : executeInstallation(
            request,
            readJsonFile(options.approval, deps.fsApi || fs),
            deps,
          );
    process.stdout.write(`${JSON.stringify(output, null, 2)}\n`);
    return output.quality_gate.passed ? 0 : 3;
  } catch (error) {
    process.stderr.write(`${JSON.stringify(sanitizedError(error, context))}\n`);
    return 2;
  }
}

if (require.main === module) {
  process.exitCode = main();
}

module.exports = {
  ALLOWED_MANAGERS,
  ContractError,
  analyzeBefore,
  buildPlan,
  canonicalStringify,
  computePlanRef,
  executeInstallation,
  expectedSurfaceIds,
  main,
  parseCliArgs,
  planInstallation,
  sanitizeForOutput,
  validateApproval,
  validateInstalledDelta,
  validateRequest,
};
