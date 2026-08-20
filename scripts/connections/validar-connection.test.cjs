'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const {
  BUILTIN_DEFINITIONS,
  computeDefinitionHash,
  consolidate,
  executeValidation,
  planValidation,
  validateRequest,
} = require('./validar-connection.cjs');

const SNAPSHOT = 'ephemeral:validation-fixture';
const SURFACE_ID = 'generic-system:mcp:codex:hosted:generic-binding';

function merge(base, overrides) {
  if (!overrides || typeof overrides !== 'object' || Array.isArray(overrides)) {
    return overrides === undefined ? structuredClone(base) : overrides;
  }
  const output = structuredClone(base);
  for (const [key, value] of Object.entries(overrides)) {
    if (
      value &&
      typeof value === 'object' &&
      !Array.isArray(value) &&
      output[key] &&
      typeof output[key] === 'object' &&
      !Array.isArray(output[key])
    ) {
      output[key] = merge(output[key], value);
    } else {
      output[key] = structuredClone(value);
    }
  }
  return output;
}

function definition(overrides = {}) {
  return merge({
    definition_ref: 'generic-read-v1',
    adapter_family: 'mcp',
    level: 'n2',
    mutation: 'none',
    operation_id: 'read-record',
    schema_or_admin: false,
    timeout_ms: 1000,
    output_limit: 128,
    expected_result_contract: {
      contract: 'adapter_status',
      success_states: ['success'],
    },
    cleanup_definition_ref: null,
    execution: {
      binding: 'codex',
      tool: 'read_record',
      arguments: { fixture: 'bounded' },
    },
  }, overrides);
}

function cleanupDefinition() {
  return {
    definition_ref: 'generic-write-cleanup-v1',
    adapter_family: 'mcp',
    level: 'n2',
    mutation: 'temporary_write',
    operation_id: 'write-record',
    schema_or_admin: false,
    timeout_ms: 1000,
    output_limit: 128,
    expected_result_contract: {
      contract: 'adapter_status',
      success_states: ['success'],
    },
    cleanup_definition_ref: null,
    execution: {
      binding: 'codex',
      tool: 'delete_test_record',
      arguments: { fixture: 'bounded' },
    },
  };
}

function surface(overrides = {}) {
  return merge({
    surface_id: SURFACE_ID,
    system: 'generic-system',
    type: 'mcp',
    runtime: 'codex',
    scope: 'hosted',
    identifier: 'generic-binding',
    provenance: 'fixture',
    version: { value: null, state: 'not_applicable', evidence: [] },
    presence: { state: 'present', evidence: [{ source: 'fixture', claim: 'present' }] },
    installation: { state: 'not_applicable', evidence: [] },
    configuration: { state: 'configured', evidence: [{ source: 'fixture', claim: 'configured' }] },
    authentication: { state: 'unverified', evidence: [] },
    operation: { state: 'unverified', evidence: [] },
    drift: { state: 'unverified', evidence: [] },
    probe_required: true,
    credential_reference: { present: false, mechanism: 'unverified' },
    evidence: [{ source: 'fixture', claim: 'binding_present' }],
    warnings: ['configuration_does_not_prove_operation'],
  }, overrides);
}

function inventory(surfaces = [surface()], overrides = {}) {
  return {
    surface_inventory: merge({
      schema_version: '1',
      snapshot: {
        source: 'recurring_inventory',
        captured_at: '2026-07-24T12:00:00.000Z',
        snapshot_ref: SNAPSHOT,
        persistence: 'none',
      },
      capture_mode: 'target_specific',
      target: 'generic-system',
      host: { os: 'linux', architecture: 'x64' },
      runtimes: {
        claude_code: { version: { value: '1', state: 'proven', evidence: [] } },
        codex: { version: { value: '1', state: 'proven', evidence: [] } },
      },
      sources_checked: [{ source: 'fixture', status: 'checked' }],
      sources_skipped: [],
      surfaces,
      facts: [],
      inferences: [],
      unverified: [],
      security: { secret_values_read: false, sensitive_sources_accessed: [] },
      quality_gate: { passed: true, failures: [] },
    }, overrides),
  };
}

function request(options = {}) {
  const defs = options.definitions || { 'generic-read-v1': definition() };
  const probeDefinition = defs[options.definitionRef || 'generic-read-v1'];
  const operationId = options.operationId || probeDefinition.operation_id;
  const value = {
    schema_version: '1',
    system: 'generic-system',
    assessment_ref: 'assessment:generic-system:1',
    installation_ref: 'installation:generic-system:1',
    selected_surface: {
      surface_id: SURFACE_ID,
      type: 'mcp',
      runtime: 'codex',
      scope: 'hosted',
      identifiers: ['generic-binding'],
      inventory_snapshot_ref: SNAPSHOT,
    },
    expected_version: {
      value: null,
      state: 'not_applicable',
      evidence: ['hosted-surface'],
    },
    authorized_operations: [{
      operation_id: operationId,
      requirement: 'required',
      authorization: { state: 'allowed', evidence: ['operator-scope'] },
    }],
    authentication: {
      required: true,
      operator_confirmed: true,
      confirmation_provenance: 'user_provided',
      evidence_type: 'operator_confirmation',
      secret_storage_requirement: 'runtime_managed',
    },
    probes: [{
      probe_id: 'probe-1',
      operation_id: operationId,
      adapter_id: options.adapterId || 'fixture-mcp',
      definition_ref: probeDefinition.definition_ref,
      definition_hash: computeDefinitionHash(probeDefinition),
      level: probeDefinition.level,
      mutation: probeDefinition.mutation,
      resource_scope: 'fixture:test-record',
      expected_result: probeDefinition.expected_result_contract,
      cleanup_required: probeDefinition.mutation === 'temporary_write',
    }],
  };
  return merge(value, options.overrides || {});
}

function absenceRequest(surfaceType, overrides = {}) {
  const cli = surfaceType === 'cli';
  return merge({
    schema_version: '1',
    validation_mode: 'prove_absence',
    system: 'generic-system',
    assessment_ref: 'assessment:generic-system:removal',
    installation_ref: 'removal:generic-system:1',
    selected_surface: {
      surface_id: cli
        ? 'generic-system:cli:local:user:generic-cli'
        : SURFACE_ID,
      type: surfaceType,
      runtime: cli ? 'local' : 'codex',
      scope: cli ? 'user' : 'hosted',
      identifiers: [cli ? 'generic-cli' : 'generic-binding'],
      inventory_snapshot_ref: SNAPSHOT,
    },
  }, overrides);
}

function approval(planRef, overrides = {}) {
  return {
    authorized: true,
    approved_by: 'Nobel',
    approved_at: '2026-07-24T12:05:00.000Z',
    plan_ref: planRef,
    read_probe_authorized: true,
    write_probe_authorized: false,
    schema_or_admin_authorized: false,
    ...overrides,
  };
}

function queueInventory(...values) {
  let index = 0;
  return () => {
    const value = values[Math.min(index, values.length - 1)];
    index += 1;
    return structuredClone(value);
  };
}

function mcpAdapter(result = { state: 'success', evidence: ['fixture-success'] }) {
  return {
    family: 'mcp',
    execute: () => structuredClone(result),
  };
}

function deps(options = {}) {
  return {
    homeDir: '/home/operator',
    projectRoot: '/workspace/elpis',
    username: 'operator',
    hostname: 'fixture-host',
    inventory: options.inventory || queueInventory(inventory()),
    definitions: options.definitions || { 'generic-read-v1': definition() },
    adapters: options.adapters || { 'fixture-mcp': mcpAdapter() },
    ...options.extra,
  };
}

function planFor(req, options = {}) {
  return planValidation(req, deps(options));
}

function executeFor(req, options = {}, approvalOverrides = {}) {
  const before = options.before || inventory();
  const definitions = options.definitions || { 'generic-read-v1': definition() };
  const adapters = options.adapters || { 'fixture-mcp': mcpAdapter() };
  const planned = planValidation(req, deps({
    inventory: queueInventory(before),
    definitions,
    adapters,
  }));
  const executionInventory = options.executionInventory ||
    queueInventory(before, options.after || before);
  return executeValidation(
    req,
    approval(planned.probe_plan.plan_ref, approvalOverrides),
    deps({ inventory: executionInventory, definitions, adapters }),
  );
}

test('V1: absent surface blocks before adapter execution', () => {
  let calls = 0;
  const req = request();
  const output = planFor(req, {
    inventory: queueInventory(inventory([])),
    adapters: {
      'fixture-mcp': {
        family: 'mcp',
        execute: () => {
          calls += 1;
          return { state: 'success' };
        },
      },
    },
  });
  assert.equal(output.connection_validation.validation_result, 'blocked');
  assert.ok(output.probe_plan.blockers.includes('selected_surface_absent'));
  assert.equal(output.probe_execution.attempted, false);
  assert.equal(calls, 0);
});

test('V2: required authentication without operator confirmation blocks N2', () => {
  const req = request({
    overrides: {
      authentication: { operator_confirmed: false },
    },
  });
  assert.equal(req.authentication.operator_confirmed, false);
  const output = planFor(req);
  assert.ok(
    output.probe_plan.blockers.includes('operator_authentication_not_confirmed'),
    JSON.stringify(output.probe_plan.blockers),
  );
  assert.equal(output.authentication_validation.state, 'unverified');
});

test('V3: credential/config evidence without probe never proves authentication', () => {
  let calls = 0;
  const req = request({
    overrides: {
      authentication: { evidence_type: 'credential_reference' },
    },
  });
  const before = inventory([
    surface({ credential_reference: { present: true, mechanism: 'runtime' } }),
  ]);
  const planned = planValidation(req, deps({
    inventory: queueInventory(before),
    adapters: {
      'fixture-mcp': {
        family: 'mcp',
        execute: () => {
          calls += 1;
          return { state: 'success' };
        },
      },
    },
  }));
  const output = executeValidation(
    req,
    approval(planned.probe_plan.plan_ref, { read_probe_authorized: false }),
    deps({
      inventory: queueInventory(before),
      adapters: { 'fixture-mcp': mcpAdapter() },
    }),
  );
  assert.equal(output.authentication_validation.credential_reference_present, true);
  assert.equal(output.authentication_validation.state, 'unverified');
  assert.equal(output.probe_execution.attempted, false);
  assert.equal(calls, 0);
});

test('V4: authorized read-only N2 success proves only observed operation and auth scope', () => {
  const req = request();
  const output = executeFor(req, {
    adapters: {
      'fixture-mcp': mcpAdapter({
        state: 'success',
        evidence: ['remote-read-observed'],
        authentication_scope: 'fixture-workspace',
        permission_scope: 'read-record',
      }),
    },
  });
  assert.equal(output.connection_validation.validation_result, 'operational');
  assert.equal(output.authentication_validation.state, 'authenticated');
  assert.equal(output.operation_validation[0].result.state, 'operational');
  assert.equal(output.operation_validation[0].permission_scope, 'read-record');
});

test('V5: ambiguous N2 failure remains unverified', () => {
  const output = executeFor(request(), {
    adapters: {
      'fixture-mcp': mcpAdapter({
        state: 'ambiguous_error',
        evidence: ['transport-or-auth-unknown'],
      }),
    },
  });
  assert.equal(output.authentication_validation.state, 'unverified');
  assert.equal(output.operation_validation[0].result.state, 'unverified');
  assert.equal(output.connection_validation.validation_result, 'blocked');
  assert.equal(output.quality_gate.passed, true);
});

test('V6: different operation results remain separate and consolidate partially', () => {
  const readDef = definition();
  const writeLikeRead = definition({
    definition_ref: 'generic-search-v1',
    operation_id: 'search-record',
    execution: { binding: 'codex', tool: 'search_record', arguments: { fixture: 'bounded' } },
  });
  const definitions = {
    'generic-read-v1': readDef,
    'generic-search-v1': writeLikeRead,
  };
  const req = request({
    definitions,
    overrides: {
      authorized_operations: [
        {
          operation_id: 'read-record',
          requirement: 'required',
          authorization: { state: 'allowed', evidence: ['operator-scope'] },
        },
        {
          operation_id: 'search-record',
          requirement: 'required',
          authorization: { state: 'allowed', evidence: ['operator-scope'] },
        },
      ],
      probes: [
        {
          probe_id: 'probe-read',
          operation_id: 'read-record',
          adapter_id: 'fixture-read',
          definition_ref: readDef.definition_ref,
          definition_hash: computeDefinitionHash(readDef),
          level: 'n2',
          mutation: 'none',
          resource_scope: 'fixture:read',
          expected_result: readDef.expected_result_contract,
          cleanup_required: false,
        },
        {
          probe_id: 'probe-search',
          operation_id: 'search-record',
          adapter_id: 'fixture-search',
          definition_ref: writeLikeRead.definition_ref,
          definition_hash: computeDefinitionHash(writeLikeRead),
          level: 'n2',
          mutation: 'none',
          resource_scope: 'fixture:search',
          expected_result: writeLikeRead.expected_result_contract,
          cleanup_required: false,
        },
      ],
    },
  });
  const output = executeFor(req, {
    definitions,
    adapters: {
      'fixture-read': mcpAdapter({ state: 'success', evidence: ['read-ok'] }),
      'fixture-search': mcpAdapter({ state: 'failure', evidence: ['search-failed'] }),
    },
  });
  assert.equal(output.connection_validation.validation_result, 'partially_operational');
  assert.deepEqual(
    output.operation_validation.map((item) => item.result.state).sort(),
    ['non_operational', 'operational'],
  );
});

test('V7: unauthorized operation is rejected as input', () => {
  const req = request();
  req.authorized_operations[0].authorization.state = 'denied';
  assert.throws(() => validateRequest(req), /not authorized/);
});

test('V8: write without separate authorization never calls adapter', () => {
  const main = definition({
    definition_ref: 'generic-write-v1',
    operation_id: 'write-record',
    mutation: 'temporary_write',
    cleanup_definition_ref: 'generic-write-cleanup-v1',
    execution: { binding: 'codex', tool: 'create_test_record', arguments: { fixture: 'bounded' } },
  });
  const cleanup = cleanupDefinition();
  const definitions = {
    'generic-write-v1': main,
    'generic-write-cleanup-v1': cleanup,
  };
  const req = request({ definitions, definitionRef: 'generic-write-v1' });
  let calls = 0;
  const adapter = {
    family: 'mcp',
    execute: () => {
      calls += 1;
      return { state: 'success' };
    },
  };
  const output = executeFor(req, { definitions, adapters: { 'fixture-mcp': adapter } });
  assert.ok(output.quality_gate.failures.includes('write_probe_not_authorized'));
  assert.equal(calls, 0);
});

test('V9: authorized temporary write captures baseline and cleans up', () => {
  const main = definition({
    definition_ref: 'generic-write-v1',
    operation_id: 'write-record',
    mutation: 'temporary_write',
    cleanup_definition_ref: 'generic-write-cleanup-v1',
    execution: { binding: 'codex', tool: 'create_test_record', arguments: { fixture: 'bounded' } },
  });
  const cleanup = cleanupDefinition();
  const definitions = {
    'generic-write-v1': main,
    'generic-write-cleanup-v1': cleanup,
  };
  const req = request({ definitions, definitionRef: 'generic-write-v1' });
  const calls = [];
  const adapter = {
    family: 'mcp',
    captureBaseline: () => {
      calls.push('baseline');
      return { absent: true };
    },
    execute: () => {
      calls.push('write');
      return { state: 'success', evidence: ['write-observed'] };
    },
    cleanup: () => {
      calls.push('cleanup');
      return { passed: true, residuals: [] };
    },
    verifyCleanup: () => {
      calls.push('verify');
      return { passed: true, residuals: [] };
    },
  };
  const output = executeFor(
    req,
    { definitions, adapters: { 'fixture-mcp': adapter } },
    { write_probe_authorized: true },
  );
  assert.deepEqual(calls, ['baseline', 'write', 'cleanup', 'verify']);
  assert.match(
    output.probe_plan.probes[0].cleanup_definition_hash,
    /^[a-f0-9]{64}$/,
  );
  assert.equal(output.cleanup.passed, true);
  assert.equal(output.quality_gate.passed, true);
});

test('V10: cleanup failure reports unsafe residual and fails quality gate', () => {
  const main = definition({
    definition_ref: 'generic-write-v1',
    operation_id: 'write-record',
    mutation: 'temporary_write',
    cleanup_definition_ref: 'generic-write-cleanup-v1',
    execution: { binding: 'codex', tool: 'create_test_record', arguments: { fixture: 'bounded' } },
  });
  const definitions = {
    'generic-write-v1': main,
    'generic-write-cleanup-v1': cleanupDefinition(),
  };
  const req = request({ definitions, definitionRef: 'generic-write-v1' });
  const adapter = {
    family: 'mcp',
    captureBaseline: () => ({ absent: true }),
    execute: () => ({ state: 'success', evidence: ['write-observed'] }),
    cleanup: () => ({ passed: false, residuals: ['fixture-record-remains'] }),
    verifyCleanup: () => ({ passed: false, residuals: ['fixture-record-observed'] }),
  };
  const output = executeFor(
    req,
    { definitions, adapters: { 'fixture-mcp': adapter } },
    { write_probe_authorized: true },
  );
  assert.equal(output.quality_gate.passed, false);
  assert.ok(output.cleanup.residuals.includes('unsafe_residual_state'));
  assert.equal(output.handoff.next_task, 'decisao-humana');
});

test('V11: version drift blocks before execution', () => {
  const req = request({
    overrides: {
      expected_version: { state: 'proven', value: '1.2.3', evidence: ['assessment'] },
    },
  });
  const before = inventory([
    surface({ version: { value: '1.2.4', state: 'proven', evidence: ['inventory'] } }),
  ]);
  const output = planFor(req, { inventory: queueInventory(before) });
  assert.ok(output.probe_plan.blockers.includes('version_drift'));
});

test('V12: Claude and Codex bindings remain independent identities', () => {
  const claude = surface({
    surface_id: 'generic-system:mcp:claude-code:hosted:generic-binding',
    runtime: 'claude-code',
  });
  const output = planFor(request(), { inventory: queueInventory(inventory([claude])) });
  assert.ok(output.probe_plan.blockers.includes('selected_surface_absent'));

  const claudeDefinition = definition({
    execution: {
      binding: 'claude-code',
      tool: 'read_record',
      arguments: { fixture: 'bounded' },
    },
  });
  const definitions = { 'generic-read-v1': claudeDefinition };
  const bindingDrift = planFor(request({ definitions }), { definitions });
  assert.ok(
    bindingDrift.probe_plan.blockers.includes('runtime_binding_mismatch:probe-1'),
  );
});

test('V13: configured MCP plan does not invoke a tool', () => {
  let calls = 0;
  const output = planFor(request(), {
    adapters: {
      'fixture-mcp': {
        family: 'mcp',
        execute: () => {
          calls += 1;
          return { state: 'success' };
        },
      },
    },
  });
  assert.equal(output.inventory_before.relevant_surfaces[0].configuration.state, 'configured');
  assert.equal(output.probe_execution.attempted, false);
  assert.equal(calls, 0);
});

test('V14: CLI read probe uses local definition argv with shell:false', () => {
  const cliDef = BUILTIN_DEFINITIONS['local-cli-version-v1'];
  const cliSurface = surface({
    surface_id: 'generic-system:cli:local:user:generic-cli',
    type: 'cli',
    runtime: 'local',
    scope: 'user',
    identifier: 'generic-cli',
    version: { value: '1.2.3', state: 'proven', evidence: ['fixture'] },
    evidence: [{ source: 'path', claim: 'binary_resolved', location: '$HOME/bin/generic-cli' }],
  });
  const req = request({
    definitions: { 'local-cli-version-v1': cliDef },
    definitionRef: 'local-cli-version-v1',
    adapterId: 'cli-local',
    overrides: {
      selected_surface: {
        surface_id: cliSurface.surface_id,
        type: 'cli',
        runtime: 'local',
        scope: 'user',
        identifiers: ['generic-cli'],
      },
      expected_version: { value: '1.2.3', state: 'proven', evidence: ['fixture'] },
      authentication: { required: false },
    },
  });
  let received;
  const fakeFs = {
    accessSync: () => {},
    statSync: () => ({ isFile: () => true }),
  };
  const before = inventory([cliSurface]);
  const definitions = { 'local-cli-version-v1': cliDef };
  const planned = planValidation(req, deps({
    inventory: queueInventory(before),
    definitions,
    adapters: {},
    extra: {
      pathValue: '/home/operator/bin',
      fsApi: fakeFs,
      cliRunner: (command, args, policy) => {
        received = { command, args, policy };
        return { code: 0, stdout: 'generic-cli 1.2.3', stderr: '' };
      },
    },
  }));
  const output = executeValidation(
    req,
    approval(planned.probe_plan.plan_ref),
    deps({
      inventory: queueInventory(before, before),
      definitions,
      adapters: {},
      extra: {
        pathValue: '/home/operator/bin',
        fsApi: fakeFs,
        cliRunner: (command, args, policy) => {
          received = { command, args, policy };
          return { code: 0, stdout: 'generic-cli 1.2.3', stderr: '' };
        },
      },
    }),
  );
  assert.equal(output.operation_validation[0].result.state, 'operational');
  assert.equal(output.authentication_validation.remote_probe_attempted, false);
  assert.ok(output.operation_validation[0].limitations.includes('local_probe_only'));
  assert.deepEqual(received.args, ['--version']);
  assert.equal(received.policy.shell, false);
});

test('V15: future external fixture is declarative and production runner stays generic', () => {
  const source = fs.readFileSync(path.join(__dirname, 'validar-connection.cjs'), 'utf8').toLowerCase();
  assert.equal(source.includes('notion'), false);
  assert.equal(source.includes('ntn'), false);
  const output = executeFor(request(), {
    adapters: {
      'fixture-mcp': mcpAdapter({
        state: 'success',
        evidence: ['future-adapter-fixture'],
        permission_scope: 'read-record',
      }),
    },
  });
  assert.equal(output.connection_validation.validation_result, 'operational');
});

test('plan_ref is stable across timestamps and changes with material inventory', () => {
  const req = request();
  const first = inventory();
  const later = inventory(undefined, {
    snapshot: { captured_at: '2027-01-01T00:00:00.000Z' },
  });
  const changed = inventory([
    surface({ warnings: ['configuration_does_not_prove_operation', 'material-drift'] }),
  ]);
  const firstPlan = planFor(req, { inventory: queueInventory(first) });
  const laterPlan = planFor(req, { inventory: queueInventory(later) });
  const changedPlan = planFor(req, { inventory: queueInventory(changed) });
  assert.equal(firstPlan.probe_plan.plan_ref, laterPlan.probe_plan.plan_ref);
  assert.notEqual(firstPlan.probe_plan.plan_ref, changedPlan.probe_plan.plan_ref);
});

test('personal evidence paths do not influence plan_ref', () => {
  const req = request();
  const first = inventory([
    surface({
      evidence: [{
        source: 'fixture',
        claim: 'binding_present',
        location: '/home/operator/private/binding',
      }],
    }),
  ]);
  const second = inventory([
    surface({
      evidence: [{
        source: 'fixture',
        claim: 'binding_present',
        location: '/home/other/private/binding',
      }],
    }),
  ]);
  const firstPlan = planFor(req, { inventory: queueInventory(first) });
  const secondPlan = planFor(req, { inventory: queueInventory(second) });
  assert.equal(firstPlan.probe_plan.plan_ref, secondPlan.probe_plan.plan_ref);
});

test('definition hash is plan-bound and old approval blocks after drift', () => {
  const firstDef = definition();
  const secondDef = definition({ timeout_ms: 1500 });
  const firstDefs = { 'generic-read-v1': firstDef };
  const secondDefs = { 'generic-read-v1': secondDef };
  const firstReq = request({ definitions: firstDefs });
  const secondReq = request({ definitions: secondDefs });
  const firstPlan = planValidation(firstReq, deps({ definitions: firstDefs }));
  const secondPlan = planValidation(secondReq, deps({ definitions: secondDefs }));
  assert.notEqual(firstPlan.probe_plan.plan_ref, secondPlan.probe_plan.plan_ref);
  let calls = 0;
  const output = executeValidation(
    secondReq,
    approval(firstPlan.probe_plan.plan_ref),
    deps({
      definitions: secondDefs,
      adapters: {
        'fixture-mcp': {
          family: 'mcp',
          execute: () => {
            calls += 1;
            return { state: 'success' };
          },
        },
      },
    }),
  );
  assert.ok(output.quality_gate.failures.includes('approval_plan_ref_mismatch'));
  assert.equal(calls, 0);
});

test('unknown adapter and schema/admin definition block fail-closed', () => {
  const unknown = planFor(request({ adapterId: 'missing-adapter' }), {
    adapters: {},
  });
  assert.ok(unknown.probe_plan.blockers.includes('adapter_absent:probe-1'));

  const adminDef = definition({ schema_or_admin: true });
  const definitions = { 'generic-read-v1': adminDef };
  const admin = planFor(request({ definitions }), {
    definitions,
  });
  assert.ok(admin.probe_plan.blockers.includes('schema_or_admin_forbidden:probe-1'));
});

test('request rejects free executable behavior and sensitive values', () => {
  for (const [key, value] of [
    ['argv', ['--unsafe']],
    ['tool_name', 'unsafe_tool'],
    ['env', { PATH: '/tmp' }],
    ['token', 'sk-unsafe-value'],
    ['payload', { arbitrary: true }],
  ]) {
    const req = request();
    req[key] = value;
    assert.throws(() => validateRequest(req), /forbidden|not allowed/);
  }
  const secretInEvidence = request();
  secretInEvidence.authorized_operations[0].authorization.evidence = [
    'token=sk-abcdefghijklmnop1234567890',
  ];
  assert.throws(
    () => validateRequest(secretInEvidence),
    /sensitive material/,
  );
});

test('request rejects personal-path resource scopes and incomplete approval shape', () => {
  const unsafeScope = request({
    overrides: {
      probes: [{
        ...request().probes[0],
        resource_scope: '/home/operator/test-record',
      }],
    },
  });
  assert.throws(() => validateRequest(unsafeScope), /resource_scope is invalid/);

  const req = request();
  const planned = planFor(req);
  const incomplete = approval(planned.probe_plan.plan_ref);
  delete incomplete.read_probe_authorized;
  const output = executeValidation(req, incomplete, deps());
  assert.ok(output.quality_gate.failures.includes('invalid_read_probe_authorization'));
});

test('local definitions reject sensitive material before hashing or execution', () => {
  const unsafeDefinition = definition({
    execution: {
      binding: 'codex',
      tool: 'read_record',
      arguments: { api_key: 'sk-abcdefghijklmnop1234567890' },
    },
  });
  assert.throws(
    () => computeDefinitionHash(unsafeDefinition),
    /sensitive/,
  );
});

test('operator confirmation alone does not prove auth; typed auth failure does', () => {
  const confirmedOnly = planFor(request());
  assert.equal(confirmedOnly.authentication_validation.operator_confirmed, true);
  assert.equal(confirmedOnly.authentication_validation.state, 'unverified');

  const typed = executeFor(request(), {
    adapters: {
      'fixture-mcp': mcpAdapter({
        state: 'auth_failure',
        evidence: ['unauthenticated-response'],
      }),
    },
  });
  assert.equal(typed.authentication_validation.state, 'unauthenticated');
  assert.equal(typed.connection_validation.validation_result, 'non_operational');
  assert.equal(typed.quality_gate.passed, true);
});

test('MCP uses injected invoker with definition-owned tool and arguments', () => {
  const def = definition();
  const req = request({ adapterId: 'mcp-runtime' });
  let received;
  const before = inventory();
  const baseDeps = deps({
    inventory: queueInventory(before),
    definitions: { 'generic-read-v1': def },
    adapters: {},
    extra: {
      mcpInvoker: (call) => {
        received = call;
        return { state: 'success', evidence: ['injected-invoker'] };
      },
    },
  });
  const planned = planValidation(req, baseDeps);
  const output = executeValidation(
    req,
    approval(planned.probe_plan.plan_ref),
    deps({
      inventory: queueInventory(before, before),
      definitions: { 'generic-read-v1': def },
      adapters: {},
      extra: {
        mcpInvoker: (call) => {
          received = call;
          return { state: 'success', evidence: ['injected-invoker'] };
        },
      },
    }),
  );
  assert.equal(output.connection_validation.validation_result, 'operational');
  assert.equal(received.tool, 'read_record');
  assert.deepEqual(received.arguments, { fixture: 'bounded' });
});

test('adapter output is bounded, sanitized, and secrets never appear', () => {
  const secret = 'sk-abcdefghijklmnop1234567890';
  const output = executeFor(request(), {
    adapters: {
      'fixture-mcp': mcpAdapter({
        state: 'success',
        evidence: [`token=${secret}`, ...Array.from({ length: 30 }, (_, index) => `evidence-${index}`)],
        stdout: `${secret}${'x'.repeat(1000)}`,
        stderr: '/home/operator/private',
      }),
    },
  });
  const serialized = JSON.stringify(output);
  assert.equal(serialized.includes(secret), false);
  assert.equal(serialized.includes('/home/operator'), false);
  assert.ok(serialized.includes('[REDACTED]'));
  assert.ok(serialized.includes('$HOME'));
  assert.equal(output.probe_execution.results[0].result.evidence.length, 16);
});

test('cleanup runs in finally when write adapter throws', () => {
  const main = definition({
    definition_ref: 'generic-write-v1',
    operation_id: 'write-record',
    mutation: 'temporary_write',
    cleanup_definition_ref: 'generic-write-cleanup-v1',
    execution: { binding: 'codex', tool: 'create_test_record', arguments: { fixture: 'bounded' } },
  });
  const definitions = {
    'generic-write-v1': main,
    'generic-write-cleanup-v1': cleanupDefinition(),
  };
  const req = request({ definitions, definitionRef: 'generic-write-v1' });
  let cleanupCalls = 0;
  const adapter = {
    family: 'mcp',
    captureBaseline: () => ({ absent: true }),
    execute: () => {
      throw new Error('fixture failure');
    },
    cleanup: () => {
      cleanupCalls += 1;
      return { passed: true, residuals: [] };
    },
    verifyCleanup: () => ({ passed: true, residuals: [] }),
  };
  const output = executeFor(
    req,
    { definitions, adapters: { 'fixture-mcp': adapter } },
    { write_probe_authorized: true },
  );
  assert.equal(cleanupCalls, 1);
  assert.equal(output.cleanup.passed, true);
  assert.equal(output.operation_validation[0].result.state, 'unverified');
});

test('material drift after probe fails quality gate and blocks handoff', () => {
  const before = inventory();
  const after = inventory([
    surface({
      warnings: ['configuration_does_not_prove_operation', 'post-probe-drift'],
    }),
  ]);
  const output = executeFor(request(), {
    before,
    after,
    adapters: { 'fixture-mcp': mcpAdapter() },
  });
  assert.equal(output.drift_validation.state, 'drifted');
  assert.ok(
    output.drift_validation.discrepancies.includes(
      'inventory_material_drift_after_probe',
    ),
  );
  assert.equal(output.connection_validation.validation_result, 'blocked');
  assert.equal(output.quality_gate.passed, false);
  assert.equal(output.handoff.next_task, 'decisao-humana');
});

test('cleanup is not attempted when baseline capture fails before mutation', () => {
  const main = definition({
    definition_ref: 'generic-write-v1',
    operation_id: 'write-record',
    mutation: 'temporary_write',
    cleanup_definition_ref: 'generic-write-cleanup-v1',
    execution: { binding: 'codex', tool: 'create_test_record', arguments: { fixture: 'bounded' } },
  });
  const definitions = {
    'generic-write-v1': main,
    'generic-write-cleanup-v1': cleanupDefinition(),
  };
  const req = request({ definitions, definitionRef: 'generic-write-v1' });
  let cleanupCalls = 0;
  const adapter = {
    family: 'mcp',
    captureBaseline: () => {
      throw new Error('baseline unavailable');
    },
    execute: () => ({ state: 'success' }),
    cleanup: () => {
      cleanupCalls += 1;
      return { passed: true };
    },
    verifyCleanup: () => ({ passed: true }),
  };
  const output = executeFor(
    req,
    { definitions, adapters: { 'fixture-mcp': adapter } },
    { write_probe_authorized: true },
  );
  assert.equal(cleanupCalls, 0);
  assert.equal(output.cleanup.attempted, false);
  assert.equal(output.operation_validation[0].result.state, 'unverified');
});

test('consolidation preserves its per-operation basis', () => {
  const operations = [
    { requirement: 'required', result: { state: 'operational' } },
    { requirement: 'required', result: { state: 'degraded' } },
  ];
  const before = structuredClone(operations);
  assert.equal(consolidate(operations), 'partially_operational');
  assert.deepEqual(operations, before);
});

test('all fixtures use injected runners and no external runner is called', () => {
  let calls = 0;
  const output = executeFor(request(), {
    adapters: {
      'fixture-mcp': {
        family: 'mcp',
        execute: () => {
          calls += 1;
          return { state: 'success', evidence: ['injected-only'] };
        },
      },
    },
  });
  assert.equal(calls, 1);
  assert.equal(output.probe_execution.results.length, 1);
});

test('PA1: prove_absence confirms a missing CLI with the removal state contract', () => {
  const output = planValidation(
    absenceRequest('cli'),
    deps({ inventory: queueInventory(inventory([])) }),
  );
  assert.equal(output.absence_proven, true);
  assert.deepEqual(output.connection_state, {
    presence: 'absent',
    installation: 'absent',
    configuration: 'not_applicable',
    authentication: 'not_applicable',
    operation: 'unverified',
  });
  assert.equal(output.handoff.next_artifact, 'assimilar-connection');
  assert.equal(output.handoff.assimilation_mode, 'refresh');
  assert.equal(output.quality_gate.passed, true);
});

test('PA2: prove_absence confirms a missing MCP entry', () => {
  const output = planValidation(
    absenceRequest('mcp'),
    deps({ inventory: queueInventory(inventory([])) }),
  );
  assert.equal(output.absence_proven, true);
  assert.deepEqual(output.connection_state, {
    presence: 'absent',
    installation: 'not_applicable',
    configuration: 'absent',
    authentication: 'not_applicable',
    operation: 'unverified',
  });
  assert.equal(output.connection_validation.validation_result, 'absent');
});

test('PA3: prove_absence fails closed while the selected surface remains', () => {
  const output = planValidation(absenceRequest('mcp'), deps());
  assert.equal(output.absence_proven, false);
  assert.equal(output.quality_gate.passed, false);
  assert.ok(output.quality_gate.failures.includes('selected_surface_still_present'));
  assert.equal(output.connection_state.presence, 'unverified');
  assert.equal(output.connection_state.configuration, 'unverified');
  assert.equal(output.handoff.next_artifact, 'decisao-humana');
  assert.equal(output.handoff.assimilation_mode, null);
});

test('PA4: prove_absence never resolves or executes N2 adapters and does not promote auth or operation', () => {
  let calls = 0;
  const output = executeValidation(
    absenceRequest('mcp'),
    null,
    deps({
      inventory: queueInventory(inventory([])),
      adapters: {
        'fixture-mcp': {
          family: 'mcp',
          execute: () => {
            calls += 1;
            return { state: 'success' };
          },
        },
      },
    }),
  );
  assert.equal(calls, 0);
  assert.equal(output.probe_execution.attempted, false);
  assert.deepEqual(output.probe_execution.results, []);
  assert.equal(output.authentication_validation.state, 'not_applicable');
  assert.equal(output.connection_state.operation, 'unverified');
});

test('PA5: explicit standard mode preserves the prior validation plan', () => {
  const implicit = planFor(request());
  const explicit = planFor(request({ overrides: { validation_mode: 'standard' } }));
  assert.deepEqual(explicit, implicit);
});

test('VC1: create lifecycle context is plan-bound and remains side-effect free', () => {
  const legacy = planFor(request());
  const createRequest = request({ overrides: { lifecycle_context: 'create' } });
  const planned = planFor(createRequest);
  assert.equal(planned.connection_validation.lifecycle_context, 'create');
  assert.notEqual(planned.probe_plan.plan_ref, legacy.probe_plan.plan_ref);
  assert.equal(planned.probe_execution.attempted, false);
  assert.equal(Object.hasOwn(planned, 'validation_summary'), false);
});

test('VC2: successful create validation emits an initial assimilation handoff', () => {
  const createRequest = request({ overrides: { lifecycle_context: 'create' } });
  const output = executeFor(createRequest);
  assert.match(output.validation_summary.validation_ref, /^validation:sha256:[a-f0-9]{64}$/);
  assert.equal(output.validation_summary.technical_connection_status, 'operational');
  assert.deepEqual(output.validation_summary.operations, [{
    operation_id: 'read-record',
    validation_state: 'operational',
    authorization_state: 'allowed',
    mutation: 'none',
    evidence: ['fixture-success'],
  }]);
  assert.deepEqual(output.handoff, {
    next_artifact: 'assimilar-connection',
    assimilation_mode: 'initial',
    blockers: [],
    recommendations: [],
  });
});

test('VC3: standard outside create preserves legacy output and handoff', () => {
  const output = executeFor(request());
  assert.equal(Object.hasOwn(output.connection_validation, 'lifecycle_context'), false);
  assert.equal(Object.hasOwn(output, 'validation_summary'), false);
  assert.deepEqual(output.handoff, {
    next_task: 'none',
    blockers: [],
    recommendations: [],
  });
});

test('VC4: lifecycle context is closed and unavailable to prove_absence', () => {
  assert.throws(
    () => validateRequest(request({ overrides: { lifecycle_context: 'update' } })),
    /lifecycle_context is invalid/,
  );
  assert.throws(
    () => validateRequest(absenceRequest('mcp', { lifecycle_context: 'create' })),
    /not allowed/,
  );
});

test('PA6: incomplete or stale N0 inventory cannot prove absence', () => {
  const incomplete = planValidation(
    absenceRequest('mcp'),
    deps({
      inventory: queueInventory(inventory([], {
        sources_checked: [],
        quality_gate: { passed: false, failures: ['fixture_incomplete'] },
      })),
    }),
  );
  assert.equal(incomplete.absence_proven, false);
  assert.ok(incomplete.quality_gate.failures.includes('inventory_quality_gate_failed'));
  assert.ok(incomplete.quality_gate.failures.includes('inventory_sources_unverified'));

  const stale = planValidation(
    absenceRequest('mcp', {
      selected_surface: { inventory_snapshot_ref: 'ephemeral:stale-fixture' },
    }),
    deps({ inventory: queueInventory(inventory([])) }),
  );
  assert.equal(stale.absence_proven, false);
  assert.ok(stale.quality_gate.failures.includes('inventory_snapshot_drift'));
});

test('PA7: prove_absence rejects authentication, operations, and probes in its request', () => {
  for (const [field, value] of [
    ['authentication', { required: false }],
    ['authorized_operations', []],
    ['probes', []],
  ]) {
    const req = absenceRequest('mcp');
    req[field] = value;
    assert.throws(() => validateRequest(req), /not allowed/);
  }
});
