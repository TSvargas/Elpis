'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const core = require('./validar-connection.cjs');
const ntn = require('./validar-connection-ntn.cjs');

const SNAPSHOT = 'ephemeral:ntn-validation-fixture';
const SURFACE_ID = 'notion:cli:local:user:ntn';

function cliSurface() {
  return {
    surface_id: SURFACE_ID,
    system: 'notion',
    type: 'cli',
    runtime: 'local',
    scope: 'user',
    identifier: 'ntn',
    provenance: 'fixture',
    version: { value: '0.19.0', state: 'proven', evidence: ['fixture'] },
    presence: { state: 'present', evidence: [{ source: 'path', claim: 'present' }] },
    installation: { state: 'installed', evidence: [{ source: 'fixture', claim: 'installed' }] },
    configuration: { state: 'configured', evidence: [{ source: 'fixture', claim: 'configured' }] },
    authentication: { state: 'unverified', evidence: [] },
    operation: { state: 'unverified', evidence: [] },
    drift: { state: 'unverified', evidence: [] },
    probe_required: true,
    credential_reference: { present: true, mechanism: 'runtime_managed' },
    evidence: [{
      source: 'path',
      claim: 'binary_resolved',
      location: '$HOME/bin/ntn',
    }],
    warnings: ['configuration_does_not_prove_operation'],
  };
}

function inventory() {
  return {
    surface_inventory: {
      schema_version: '1',
      snapshot: {
        source: 'recurring_inventory',
        captured_at: '2026-07-24T12:00:00.000Z',
        snapshot_ref: SNAPSHOT,
        persistence: 'none',
      },
      capture_mode: 'target_specific',
      target: 'notion',
      host: { os: 'linux', architecture: 'x64' },
      runtimes: {
        claude_code: { version: { value: '1', state: 'proven', evidence: [] } },
        codex: { version: { value: '1', state: 'proven', evidence: [] } },
      },
      sources_checked: [{ source: 'fixture', status: 'checked' }],
      sources_skipped: [],
      surfaces: [cliSurface()],
      facts: [],
      inferences: [],
      unverified: [],
      security: { secret_values_read: false, sensitive_sources_accessed: [] },
      quality_gate: { passed: true, failures: [] },
    },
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

function requestFor(definition, options = {}) {
  const operationId = options.operationId || definition.operation_id;
  return {
    schema_version: '1',
    system: 'notion',
    assessment_ref: 'assessment:notion:1',
    installation_ref: 'installation:notion:1',
    selected_surface: {
      surface_id: SURFACE_ID,
      type: 'cli',
      runtime: 'local',
      scope: 'user',
      identifiers: ['ntn'],
      inventory_snapshot_ref: SNAPSHOT,
    },
    expected_version: {
      value: '0.19.0',
      state: 'proven',
      evidence: ['fixture'],
    },
    authorized_operations: [{
      operation_id: operationId,
      requirement: 'required',
      authorization: { state: 'allowed', evidence: ['operator-scope'] },
    }],
    authentication: {
      required: definition.level === 'n2',
      operator_confirmed: definition.level === 'n2',
      confirmation_provenance: 'user_provided',
      evidence_type: 'operator_confirmation',
      secret_storage_requirement: 'runtime_managed',
    },
    probes: [{
      probe_id: options.probeId || 'probe-1',
      operation_id: operationId,
      adapter_id: options.adapterId ||
        (definition.level === 'n1' ? 'cli-local' : ntn.NTN_ADAPTER_ID),
      definition_ref: definition.definition_ref,
      definition_hash: core.computeDefinitionHash(definition),
      level: options.level || definition.level,
      mutation: options.mutation || definition.mutation,
      resource_scope: options.resourceScope || 'current-token-user',
      expected_result: definition.expected_result_contract,
      cleanup_required: options.cleanupRequired || false,
    }],
  };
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

function fakeFs() {
  return {
    accessSync: () => {},
    statSync: () => ({ isFile: () => true }),
  };
}

function dependencies(cliRunner, inventoryRunner = queueInventory(inventory())) {
  return {
    homeDir: '/home/operator',
    projectRoot: '/workspace/elpis',
    username: 'operator',
    hostname: 'fixture-host',
    pathValue: '/home/operator/bin',
    fsApi: fakeFs(),
    cliRunner,
    inventory: inventoryRunner,
  };
}

function executeFixture(result, request = requestFor(ntn.NTN_READ_DEFINITION)) {
  const calls = [];
  const runner = (command, args, policy) => {
    calls.push({ command, args, policy });
    return structuredClone(result);
  };
  const planned = ntn.planValidation(
    request,
    dependencies(runner, queueInventory(inventory())),
  );
  const output = ntn.executeValidation(
    request,
    approval(planned.probe_plan.plan_ref),
    dependencies(runner, queueInventory(inventory(), inventory())),
  );
  return { calls, output, planned };
}

function validUser(overrides = {}) {
  return {
    object: 'user',
    id: '00000000-0000-0000-0000-000000000001',
    type: 'person',
    name: 'Private Operator',
    avatar_url: 'https://private.example/avatar.png',
    person: { email: 'private@example.com' },
    ...overrides,
  };
}

test('definition hash is stable and uses the canonical core mechanism', () => {
  const reordered = {
    execution: { arguments: [...ntn.NTN_ARGUMENTS] },
    cleanup_definition_ref: null,
    expected_result_contract: {
      success_states: ['success'],
      contract: 'adapter_status',
    },
    output_limit: 2048,
    timeout_ms: 5000,
    schema_or_admin: false,
    operation_id: 'retrieve-token-user',
    mutation: 'none',
    level: 'n2',
    adapter_family: 'cli',
    definition_ref: 'ntn-current-user-read-v1',
  };
  assert.equal(ntn.NTN_DEFINITION_HASH, core.computeDefinitionHash(reordered));
  assert.match(ntn.NTN_DEFINITION_HASH, /^[a-f0-9]{64}$/);
});

test('external validation metadata is separate from the hashed definition', () => {
  assert.deepEqual(ntn.EXTERNAL_VALIDATION, {
    status: 'unverified_candidate',
    real_ntn_execution_required: true,
  });
  assert.equal('external_validation' in ntn.NTN_READ_DEFINITION, false);
});

test('N1 reuses the generic version definition without proving remote state', () => {
  const definition = core.BUILTIN_DEFINITIONS['local-cli-version-v1'];
  const request = requestFor(definition, {
    operationId: 'inspect-version',
    resourceScope: 'local-binary',
  });
  const runner = () => ({ code: 0, stdout: 'ntn 0.19.0', stderr: '' });
  const planned = ntn.planValidation(
    request,
    dependencies(runner, queueInventory(inventory())),
  );
  const output = ntn.executeValidation(
    request,
    approval(planned.probe_plan.plan_ref, { read_probe_authorized: false }),
    dependencies(runner, queueInventory(inventory(), inventory())),
  );
  assert.equal(output.authentication_validation.state, 'unverified');
  assert.equal(output.authentication_validation.remote_probe_attempted, false);
  assert.deepEqual(output.operation_validation[0].limitations, ['local_probe_only']);
});

test('request cannot override executable behavior or argv', () => {
  const request = requestFor(ntn.NTN_READ_DEFINITION);
  request.argv = ['login'];
  assert.throws(() => core.validateRequest(request), /forbidden/);
});

test('valid user JSON yields only structural success evidence', () => {
  const { output } = executeFixture({
    code: 0,
    stdout: JSON.stringify(validUser()),
    stderr: '',
  });
  const result = output.probe_execution.results[0].result;
  assert.equal(result.state, 'success');
  assert.deepEqual(result.evidence, [
    'response_contract_valid',
    'raw_output_suppressed',
  ]);
  assert.equal(result.authentication_scope, 'retrieve-token-user');
  assert.equal(result.permission_scope, 'read-current-token-user');
});

test('personal fields and raw JSON never appear in the result', () => {
  const { output } = executeFixture({
    code: 0,
    stdout: JSON.stringify(validUser()),
    stderr: 'private stderr',
  });
  const serialized = JSON.stringify(output.probe_execution.results[0].result);
  for (const value of [
    '00000000-0000-0000-0000-000000000001',
    'Private Operator',
    'private@example.com',
    'private.example',
    'private stderr',
  ]) {
    assert.equal(serialized.includes(value), false);
  }
});

test('structured unauthorized response yields auth_failure', () => {
  const { output } = executeFixture({
    code: 1,
    stdout: '',
    stderr: JSON.stringify({
      object: 'error',
      status: 401,
      code: 'unauthorized',
      message: 'free text is ignored',
    }),
  });
  assert.equal(output.probe_execution.results[0].result.state, 'auth_failure');
  assert.equal(output.authentication_validation.state, 'unauthenticated');
});

test('unauthorized substring without structured code remains ambiguous', () => {
  const { output } = executeFixture({
    code: 1,
    stdout: '',
    stderr: 'unauthorized: please log in',
  });
  assert.equal(output.probe_execution.results[0].result.state, 'ambiguous_error');
  assert.equal(output.authentication_validation.state, 'unverified');
});

test('untyped absent session remains ambiguous', () => {
  const { output } = executeFixture({
    code: 1,
    stdout: '',
    stderr: 'No active session',
  });
  assert.equal(output.probe_execution.results[0].result.state, 'ambiguous_error');
});

test('timeout remains ambiguous', () => {
  const { output } = executeFixture({
    code: 1,
    stdout: '',
    stderr: 'ETIMEDOUT',
  });
  assert.equal(output.probe_execution.results[0].result.state, 'ambiguous_error');
});

test('network error remains ambiguous', () => {
  const { output } = executeFixture({
    code: 1,
    stdout: '',
    stderr: 'ENETUNREACH',
  });
  assert.equal(output.probe_execution.results[0].result.state, 'ambiguous_error');
});

test('invalid JSON remains ambiguous', () => {
  const { output } = executeFixture({
    code: 0,
    stdout: '{"object":"user"',
    stderr: '',
  });
  assert.equal(output.probe_execution.results[0].result.state, 'ambiguous_error');
});

test('excessive output is bounded and raw streams stay suppressed', () => {
  const oversized = JSON.stringify(validUser({ name: 'x'.repeat(4096) }));
  const { calls, output } = executeFixture({
    code: 0,
    stdout: oversized,
    stderr: 'y'.repeat(4096),
  });
  const result = output.probe_execution.results[0].result;
  assert.equal(calls[0].policy.outputLimit, 2048);
  assert.equal(result.state, 'ambiguous_error');
  assert.equal(result.stdout_summary, '');
  assert.equal(result.stderr_summary, '');
  assert.equal(JSON.stringify(result).includes('x'.repeat(32)), false);
});

test('child environment excludes token and secret-like variables', () => {
  const previousToken = process.env.NOTION_API_TOKEN;
  const previousSecret = process.env.CUSTOM_CLIENT_SECRET;
  process.env.NOTION_API_TOKEN = 'fixture-token';
  process.env.CUSTOM_CLIENT_SECRET = 'fixture-secret';
  try {
    const { calls } = executeFixture({
      code: 0,
      stdout: JSON.stringify(validUser()),
      stderr: '',
    });
    const environment = calls[0].policy.env;
    assert.equal('NOTION_API_TOKEN' in environment, false);
    assert.equal('CUSTOM_CLIENT_SECRET' in environment, false);
    assert.equal(
      Object.keys(environment).some((key) =>
        /(token|secret|password|cookie|credential|api[_-]?key)/i.test(key),
      ),
      false,
    );
  } finally {
    if (previousToken === undefined) delete process.env.NOTION_API_TOKEN;
    else process.env.NOTION_API_TOKEN = previousToken;
    if (previousSecret === undefined) delete process.env.CUSTOM_CLIENT_SECRET;
    else process.env.CUSTOM_CLIENT_SECRET = previousSecret;
  }
});

test('adapter uses approved executable, closed argv, timeout, and shell:false', () => {
  const { calls } = executeFixture({
    code: 0,
    stdout: JSON.stringify(validUser()),
    stderr: '',
  });
  assert.equal(calls.length, 1);
  assert.equal(calls[0].command, '/home/operator/bin/ntn');
  assert.deepEqual(calls[0].args, [...ntn.NTN_ARGUMENTS]);
  assert.equal(calls[0].policy.timeout, 5000);
  assert.equal(calls[0].policy.shell, false);
});

test('N2 success validates only retrieve-token-user', () => {
  const { output } = executeFixture({
    code: 0,
    stdout: JSON.stringify(validUser()),
    stderr: '',
  });
  assert.equal(output.connection_validation.validation_result, 'operational');
  assert.equal(output.operation_validation.length, 1);
  assert.equal(output.operation_validation[0].operation_id, 'retrieve-token-user');
});

test('write, schema, admin, and arbitrary bodies remain rejected', () => {
  const writeRequest = requestFor(ntn.NTN_READ_DEFINITION, {
    mutation: 'temporary_write',
    cleanupRequired: true,
  });
  const writePlan = ntn.planValidation(
    writeRequest,
    dependencies(() => {
      throw new Error('runner must not execute');
    }),
  );
  assert.ok(writePlan.probe_plan.blockers.includes('mutation_mismatch:probe-1'));

  for (const [key, value] of [
    ['payload', { body: true }],
    ['command', 'pages create'],
    ['tool_name', 'workers deploy'],
  ]) {
    const request = requestFor(ntn.NTN_READ_DEFINITION);
    request[key] = value;
    assert.throws(() => core.validateRequest(request), /forbidden/);
  }

  const adminDefinition = {
    ...structuredClone(ntn.NTN_READ_DEFINITION),
    definition_ref: 'ntn-admin-v1',
    schema_or_admin: true,
  };
  const adminRequest = requestFor(adminDefinition);
  const adminPlan = ntn.planValidation(adminRequest, {
    ...dependencies(() => {
      throw new Error('runner must not execute');
    }),
    definitions: { 'ntn-admin-v1': adminDefinition },
  });
  assert.ok(adminPlan.probe_plan.blockers.includes('schema_or_admin_forbidden:probe-1'));
});

test('generic core contains no Notion or ntn hardcode', () => {
  const source = fs.readFileSync(
    path.join(__dirname, 'validar-connection.cjs'),
    'utf8',
  ).toLowerCase();
  assert.equal(source.includes('notion'), false);
  assert.equal(source.includes('ntn'), false);
});

test('plan resolves the extension without executing any process', () => {
  let calls = 0;
  const request = requestFor(ntn.NTN_READ_DEFINITION);
  const output = ntn.planValidation(
    request,
    dependencies(
      () => {
        calls += 1;
        throw new Error('plan must not execute');
      },
      queueInventory(inventory()),
    ),
  );
  assert.equal(output.quality_gate.passed, true);
  assert.equal(output.probe_plan.blockers.length, 0);
  assert.equal(output.probe_execution.attempted, false);
  assert.equal(calls, 0);
});
