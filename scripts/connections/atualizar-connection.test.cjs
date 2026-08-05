'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  ContractError,
  buildPlan,
  computeStateDigest,
  executeUpdate,
  finalizePostValidation,
  planUpdate,
  validateRequest,
} = require('./atualizar-connection.cjs');
const {
  renderCodexTable,
  resolveConfigTargets,
  readTarget,
} = require('./connection-mcp-transaction.cjs');
const {
  snapshotInstalledState,
} = require('./connection-cli-transaction.cjs');

const SHA_A = `sha256:${'a'.repeat(64)}`;

function cliIdentity(manager = 'npm') {
  return {
    package: 'fixture-package',
    publisher: 'fixture-publisher',
    registry: 'npmjs',
    manager,
    scope: 'user',
    package_names: ['fixture-package'],
    binary_names: ['fixture-cli'],
  };
}

function cliInventory(version, surfacesPresent = true, snapshotRef = 'inventory:cli-current') {
  const surfaces = surfacesPresent ? [
    {
      system: 'fixture-system',
      identifier: 'fixture-package',
      type: 'cli',
      scope: 'user',
      provenance: 'npm_global',
      version: { state: 'proven', value: version },
      installation: { state: 'installed' },
      evidence: [{ source: 'npm_global' }],
    },
    {
      system: 'fixture-system',
      identifier: 'fixture-cli',
      type: 'cli',
      scope: 'user',
      presence: { state: 'present' },
      installation: { state: 'installed' },
      evidence: [{ source: 'path' }],
    },
  ] : [];
  return {
    snapshot: { snapshot_ref: snapshotRef },
    surfaces,
    quality_gate: { passed: true, failures: [] },
  };
}

function cliRequest(currentVersion = '1.0.0', desiredVersion = '2.0.0', options = {}) {
  const identity = options.identity || cliIdentity(options.manager);
  const currentInventory = options.inventory || cliInventory(currentVersion, options.present !== false);
  const txIdentity = {
    system: 'fixture-system',
    packageNames: identity.package_names,
    binaryNames: identity.binary_names,
    manager: identity.manager,
    scope: identity.scope,
    version: currentVersion,
  };
  const snapshot = snapshotInstalledState(currentInventory, txIdentity, (value) => String(value).toLowerCase());
  const currentState = {
    identity,
    version: { policy: 'exact_pin', value: currentVersion },
    runtime_fingerprints: [{ runtime: 'npm', fingerprint: snapshot.fingerprint }],
  };
  currentState.state_digest = computeStateDigest(currentState);
  return {
    schema_version: '1',
    system: 'fixture-system',
    connection_ref: 'connection:fixture',
    surface_id: 'surface:fixture-cli',
    surface_type: 'cli',
    assessment_ref: 'assessment:fixture',
    current_inventory_ref: currentInventory.snapshot.snapshot_ref,
    current_validation_ref: 'validation:before',
    current_state: currentState,
    desired_state: {
      identity: structuredClone(options.desiredIdentity || identity),
      version: { policy: 'exact_pin', value: desiredVersion },
      cli: {
        lifecycle_scripts: { required: false, state: 'disabled', evidence: [] },
        rollback_source: {
          type: 'local_artifact',
          source_ref: '$HOME/cache/fixture-package.tgz',
          source_digest: SHA_A,
          previous_exact_version: currentVersion,
        },
      },
      mcp: null,
    },
    reason: { type: 'user_requested', evidence: ['evidence:fixture'] },
    approval: { plan_ref: null, approved: false },
    rollback_required: true,
  };
}

function cliDeps(inventories, options = {}) {
  let inventoryIndex = 0;
  let runnerIndex = 0;
  const observed = [];
  const list = Array.isArray(inventories) ? inventories : [inventories];
  return {
    homeDir: '/home/operator',
    projectRoot: '/workspace/fixture',
    managerPaths: { npm: '/home/operator/bin/npm' },
    inventory: () => list[Math.min(inventoryIndex++, list.length - 1)],
    ...(options.rollbackEvidence === false ? {} : { resolveRollbackSource: (evidence) => structuredClone(evidence) }),
    runner: (command, args, policy) => {
      observed.push({ command, args, policy });
      const code = options.runnerCodes?.[runnerIndex++] ?? 0;
      return { code, stdout: '', stderr: code ? 'fixture failure' : '' };
    },
    observed,
  };
}

function localEvidence(executable = 'fixture-mcp', state = 'installed_exact') {
  return {
    state,
    executable_identifier: executable,
    exact_version: state === 'installed_exact' ? '1.2.3' : null,
    manager_or_origin: state === 'installed_exact' ? 'npm:fixture' : null,
    identity_digest: state === 'installed_exact' ? SHA_A : null,
    receipt_ref: state === 'installed_exact' ? 'receipt:fixture' : null,
  };
}

function localDesired(executable = 'fixture-mcp', args = ['--stdio'], refs = ['FIXTURE_TOKEN'], evidenceState = 'installed_exact') {
  return {
    executable_identifier: executable,
    arguments: args,
    environment_reference_names: refs,
    dependency_evidence: localEvidence(executable, evidenceState),
  };
}

function localConfig(runtime, desired) {
  if (runtime === 'claude-code') {
    const env = Object.fromEntries(desired.environment_reference_names.map((name) => [name, `\${${name}}`]));
    return {
      type: 'stdio',
      command: desired.executable_identifier,
      args: desired.arguments,
      ...(Object.keys(env).length ? { env } : {}),
    };
  }
  return {
    command: desired.executable_identifier,
    args: desired.arguments,
    ...(desired.environment_reference_names.length ? { env_vars: desired.environment_reference_names } : {}),
  };
}

function remoteConfig(runtime, desired, transport = 'http') {
  if (runtime === 'claude-code') {
    const headers = Object.fromEntries([
      ...desired.auth_reference_names.map((name) => ['Authorization', `Bearer \${${name}}`]),
      ...desired.header_reference_names.map((item) => [item.header_name, `\${${item.reference_name}}`]),
    ]);
    return { type: transport, url: desired.endpoint_reference, ...(Object.keys(headers).length ? { headers } : {}) };
  }
  return {
    url: desired.endpoint_reference,
    ...(desired.auth_reference_names.length ? { bearer_token_env_var: desired.auth_reference_names[0] } : {}),
    ...(desired.header_reference_names.length ? {
      env_http_headers: Object.fromEntries(desired.header_reference_names.map((item) => [item.header_name, item.reference_name])),
    } : {}),
  };
}

function mcpFixture(t, runtimes, currentConfigs) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'connection-update-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const configTargets = {};
  for (const runtime of runtimes) {
    const file = path.join(root, runtime === 'claude-code' ? 'claude.json' : 'config.toml');
    const config = currentConfigs[runtime];
    if (runtime === 'claude-code') {
      fs.writeFileSync(file, `${JSON.stringify({ unrelated: true, mcpServers: config === null ? {} : { 'fixture-server': config } }, null, 2)}\n`, { mode: 0o640 });
    } else {
      const bytes = config === null ? 'model = "fixture"\n' : `model = "fixture"\n\n${renderCodexTable('fixture-server', config)}`;
      fs.writeFileSync(file, bytes, { mode: 0o600 });
    }
    configTargets[runtime] = file;
  }
  const context = { projectRoot: root, homeDir: path.join(root, 'home') };
  const pathNormalizer = (file) => `$FIXTURE/${path.basename(file)}`;
  const targets = resolveConfigTargets(runtimes, configTargets, context, { pathNormalizer });
  const states = targets.map((target) => readTarget(target));
  return { root, configTargets, context, pathNormalizer, targets, states };
}

function stateFingerprints(states) {
  return states.map((state) => ({
    runtime: state.runtime,
    target_ref: state.target_ref,
    exists: state.exists,
    content_digest: state.content_digest,
    mode: state.mode,
  })).sort((left, right) => JSON.stringify(left).localeCompare(JSON.stringify(right)));
}

function mcpIdentity(runtimes, surfacePath = 'local_process', overrides = {}) {
  return {
    server_identifier: 'fixture-server',
    transport: surfacePath === 'local_process' ? 'stdio' : surfacePath === 'remote_endpoint' ? 'http' : 'http',
    runtime_targets: runtimes,
    scope: surfacePath === 'managed_bridge' ? 'hosted' : 'user',
    surface_path: surfacePath,
    ...overrides,
  };
}

function mcpRequest(fx, identity, desiredMcp, options = {}) {
  const currentState = {
    identity,
    version: null,
    runtime_fingerprints: stateFingerprints(fx.states),
  };
  currentState.state_digest = computeStateDigest(currentState);
  return {
    schema_version: '1',
    system: 'fixture-system',
    connection_ref: 'connection:fixture',
    surface_id: 'surface:fixture-mcp',
    surface_type: 'mcp',
    assessment_ref: 'assessment:fixture',
    current_inventory_ref: 'inventory:mcp-current',
    current_validation_ref: 'validation:before',
    current_state: currentState,
    desired_state: {
      identity: structuredClone(options.desiredIdentity || identity),
      version: null,
      cli: null,
      mcp: desiredMcp,
    },
    reason: { type: 'drift', evidence: ['evidence:fixture'] },
    approval: { plan_ref: null, approved: false },
    rollback_required: true,
  };
}

function mcpDeps(fx, overrides = {}) {
  return {
    configTargets: fx.configTargets,
    projectRoot: fx.context.projectRoot,
    homeDir: fx.context.homeDir,
    pathNormalizer: fx.pathNormalizer,
    resolveDependencyEvidence: (evidence) => structuredClone(evidence),
    ...overrides,
  };
}

function approve(request, planned) {
  request.approval = {
    approved: true,
    plan_ref: planned.connection_update.plan_ref,
  };
  return request;
}

test('U1 CLI npm upgrade exact and deterministic local rollback', () => {
  const current = cliInventory('1.0.0');
  const desired = cliInventory('2.0.0', true, 'inventory:cli-after');
  const request = cliRequest('1.0.0', '2.0.0', { inventory: current });
  const planned = planUpdate(request, cliDeps(current));
  assert.equal(planned.connection_update.action, 'update');
  assert(planned.connection_update.connection_update_plan.runtime_deltas[0].argv.includes('fixture-package@2.0.0'));
  const otherHomeDeps = cliDeps(current);
  otherHomeDeps.homeDir = '/srv/operator';
  otherHomeDeps.managerPaths = { npm: '/srv/operator/bin/npm' };
  assert.equal(planUpdate(request, otherHomeDeps).connection_update.plan_ref, planned.connection_update.plan_ref);
  approve(request, planned);
  const successDeps = cliDeps([current, current, desired]);
  const updated = executeUpdate(request, successDeps);
  assert.equal(updated.connection_update.status, 'updated');
  assert.equal(updated.connection_update.expected_delta_proven, true);
  assert.equal(successDeps.observed[0].policy.shell, false);

  const failedDeps = cliDeps([current, current, desired, current], { runnerCodes: [1, 0] });
  const rolledBack = executeUpdate(request, failedDeps);
  assert.equal(rolledBack.connection_update.status, 'rolled_back');
  assert.equal(rolledBack.connection_update.rollback.status, 'complete');
  assert.equal(rolledBack.connection_update.technical_connection_status, 'restored_previous_state');
  assert(failedDeps.observed[1].args.includes('/home/operator/cache/fixture-package.tgz'));
});

test('U2 CLI npm downgrade uses the desired exact pin', () => {
  const current = cliInventory('2.0.0');
  const desired = cliInventory('1.0.0', true, 'inventory:cli-after');
  const request = cliRequest('2.0.0', '1.0.0', { inventory: current });
  const planned = planUpdate(request, cliDeps(current));
  assert(planned.connection_update.connection_update_plan.runtime_deltas[0].argv.includes('fixture-package@1.0.0'));
  approve(request, planned);
  assert.equal(executeUpdate(request, cliDeps([current, current, desired])).connection_update.status, 'updated');
});

test('U3 CLI blocks when local rollback proof is unavailable', () => {
  const current = cliInventory('1.0.0');
  const request = cliRequest('1.0.0', '2.0.0', { inventory: current });
  const output = planUpdate(request, cliDeps(current, { rollbackEvidence: false }));
  assert.equal(output.connection_update.action, 'blocked');
  assert(output.connection_update.quality_gate.failures.includes('rollback_source_unproven'));
});

test('U4 pipx update and downgrade are blocked', () => {
  const identity = cliIdentity('pipx');
  const current = cliInventory('1.0.0');
  const request = cliRequest('1.0.0', '2.0.0', { inventory: current, identity });
  const output = planUpdate(request, cliDeps(current));
  assert.equal(output.connection_update.action, 'blocked');
  assert(output.connection_update.quality_gate.failures.includes('pipx_update_unsupported'));
});

test('U5 structural identity change returns reassess for CLI and MCP', (t) => {
  const current = cliInventory('1.0.0');
  const request = cliRequest('1.0.0', '2.0.0', {
    inventory: current,
    desiredIdentity: { ...cliIdentity(), publisher: 'different-publisher' },
  });
  const output = planUpdate(request, cliDeps(current));
  assert.equal(output.connection_update.action, 'reassess');
  assert.equal(output.connection_update.handoff.next_artifact, 'avaliar-connection');

  const desired = localDesired();
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': localConfig('claude-code', desired) });
  const identity = mcpIdentity(['claude-code']);
  const mcp = mcpRequest(fx, identity, desired, {
    desiredIdentity: { ...identity, server_identifier: 'different-server' },
  });
  const mcpOutput = planUpdate(mcp, mcpDeps(fx));
  assert.equal(mcpOutput.connection_update.action, 'reassess');
  assert.equal(mcpOutput.connection_update.quality_gate.passed, true);
});

test('U6 absent CLI and MCP return their addition handoffs', (t) => {
  const absentInventory = cliInventory('1.0.0', false);
  const cli = cliRequest('1.0.0', '2.0.0', { inventory: absentInventory, present: false });
  assert.equal(planUpdate(cli, cliDeps(absentInventory)).connection_update.handoff.next_artifact, 'adicionar-cli');

  const desired = localDesired();
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': null });
  const identity = mcpIdentity(['claude-code']);
  const mcp = mcpRequest(fx, identity, desired);
  assert.equal(planUpdate(mcp, mcpDeps(fx)).connection_update.handoff.next_artifact, 'adicionar-mcp');

  const bridgeIdentity = mcpIdentity(['claude-code'], 'managed_bridge');
  const bridge = mcpRequest(fx, bridgeIdentity, { provider: 'fixture-bridge' });
  const bridgeOutput = planUpdate(bridge, mcpDeps(fx));
  assert.equal(bridgeOutput.connection_update.action, 'operator_handoff');
  assert.equal(bridgeOutput.connection_update.handoff.next_artifact, 'operator-ui');
});

test('U7 equivalent MCP configuration returns no_op', (t) => {
  const desired = localDesired();
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': localConfig('claude-code', desired) });
  const request = mcpRequest(fx, mcpIdentity(['claude-code']), desired);
  const planned = planUpdate(request, mcpDeps(fx));
  assert.equal(planned.connection_update.action, 'no_op');
  approve(request, planned);
  const output = executeUpdate(request, mcpDeps(fx));
  assert.equal(output.connection_update.status, 'no_op');
  assert.equal(output.connection_update.capability_delta.state, 'none');
  assert.equal(output.connection_update.handoff.next_artifact, 'validar-connection');
});

test('U8 approved MCP argv change is updated with mode preserved', (t) => {
  const current = localDesired('fixture-mcp', ['--old']);
  const desired = localDesired('fixture-mcp', ['--new']);
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': localConfig('claude-code', current) });
  const request = mcpRequest(fx, mcpIdentity(['claude-code']), desired);
  const planned = planUpdate(request, mcpDeps(fx));
  approve(request, planned);
  const output = executeUpdate(request, mcpDeps(fx));
  assert.equal(output.connection_update.status, 'updated');
  assert.equal(fs.statSync(fx.configTargets['claude-code']).mode & 0o777, 0o640);
});

test('U9 approved remote endpoint change is updated', (t) => {
  const current = { endpoint_reference: 'https://old.example.test/', auth_reference_names: ['API_TOKEN'], header_reference_names: [] };
  const desired = { endpoint_reference: 'https://new.example.test/', auth_reference_names: ['API_TOKEN'], header_reference_names: [] };
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': remoteConfig('claude-code', current) });
  const request = mcpRequest(fx, mcpIdentity(['claude-code'], 'remote_endpoint'), desired);
  const planned = planUpdate(request, mcpDeps(fx));
  approve(request, planned);
  assert.equal(executeUpdate(request, mcpDeps(fx)).connection_update.status, 'updated');
  assert.match(fs.readFileSync(fx.configTargets['claude-code'], 'utf8'), /new\.example\.test/);
});

test('U10 legacy dynamic runner may migrate to an evidenced direct executable', (t) => {
  const desired = localDesired('fixture-mcp', ['--stdio']);
  const legacy = { type: 'stdio', command: 'npx', args: ['fixture-mcp'] };
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': legacy });
  const request = mcpRequest(fx, mcpIdentity(['claude-code']), desired);
  const planned = planUpdate(request, mcpDeps(fx));
  assert.equal(planned.connection_update.action, 'update');
  approve(request, planned);
  const output = executeUpdate(request, mcpDeps(fx));
  assert.equal(output.connection_update.status, 'updated');
  assert.doesNotMatch(fs.readFileSync(fx.configTargets['claude-code'], 'utf8'), /"npx"/);
});

test('U11 literal secret is rejected in any request field', () => {
  const current = cliInventory('1.0.0');
  const request = cliRequest('1.0.0', '2.0.0', { inventory: current });
  request.reason.evidence = ['token=literal-value'];
  assert.throws(
    () => validateRequest(request),
    (error) => error instanceof ContractError && error.code === 'SECRET_INPUT_FORBIDDEN',
  );
});

test('U12 wrapped environment references preserve only the name', (t) => {
  const desired = localDesired('fixture-mcp', ['--stdio'], ['${API_TOKEN}']);
  const fx = mcpFixture(t, ['claude-code'], {
    'claude-code': localConfig('claude-code', { ...desired, environment_reference_names: ['API_TOKEN'] }),
  });
  const request = mcpRequest(fx, mcpIdentity(['claude-code']), desired);
  const normalized = validateRequest(request);
  assert.deepEqual(normalized.desired_state.mcp.environment_reference_names, ['API_TOKEN']);
  assert.equal(JSON.stringify(normalized).includes('${API_TOKEN}'), false);
});

test('U13 snapshot mutation immediately before effect blocks by TOCTOU', (t) => {
  const current = localDesired('fixture-mcp', ['--old']);
  const desired = localDesired('fixture-mcp', ['--new']);
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': localConfig('claude-code', current) });
  const request = mcpRequest(fx, mcpIdentity(['claude-code']), desired);
  const planned = planUpdate(request, mcpDeps(fx));
  approve(request, planned);
  const output = executeUpdate(request, mcpDeps(fx, {
    beforeWrite: () => fs.appendFileSync(fx.configTargets['claude-code'], ' '),
  }));
  assert.equal(output.connection_update.status, 'blocked');
  assert(output.connection_update.quality_gate.failures.includes('snapshot_changed_before_effect'));
});

test('U14 incorrect approval blocks and approval does not affect plan_ref', (t) => {
  const current = localDesired('fixture-mcp', ['--old']);
  const desired = localDesired('fixture-mcp', ['--new']);
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': localConfig('claude-code', current) });
  const request = mcpRequest(fx, mcpIdentity(['claude-code']), desired);
  const first = planUpdate(request, mcpDeps(fx));
  request.approval = { approved: true, plan_ref: 'connection-update-plan:wrong' };
  const second = planUpdate(request, mcpDeps(fx));
  assert.equal(first.connection_update.plan_ref, second.connection_update.plan_ref);
  const output = executeUpdate(request, mcpDeps(fx));
  assert.equal(output.connection_update.status, 'blocked');
  assert(output.connection_update.quality_gate.failures.includes('approval_plan_ref_mismatch'));
});

test('U15 second runtime failure restores the first byte-for-byte', (t) => {
  const current = localDesired('fixture-mcp', ['--old']);
  const desired = localDesired('fixture-mcp', ['--new']);
  const fx = mcpFixture(t, ['claude-code', 'codex'], {
    'claude-code': localConfig('claude-code', current),
    codex: localConfig('codex', current),
  });
  const before = Object.fromEntries(Object.entries(fx.configTargets).map(([runtime, file]) => [
    runtime,
    { bytes: fs.readFileSync(file), mode: fs.statSync(file).mode & 0o777 },
  ]));
  const request = mcpRequest(fx, mcpIdentity(['claude-code', 'codex']), desired);
  const planned = planUpdate(request, mcpDeps(fx));
  approve(request, planned);
  const output = executeUpdate(request, mcpDeps(fx, {
    atomicWriter: (state, bytes, mode, write) => {
      if (state.runtime === 'codex') throw new Error('fixture second runtime failure');
      write();
    },
  }));
  assert.equal(output.connection_update.status, 'rolled_back');
  assert.equal(output.connection_update.rollback.status, 'complete');
  for (const [runtime, file] of Object.entries(fx.configTargets)) {
    assert.deepEqual(fs.readFileSync(file), before[runtime].bytes);
    assert.equal(fs.statSync(file).mode & 0o777, before[runtime].mode);
  }
});

test('U16 incomplete rollback produces unsafe_residual_state', (t) => {
  const current = localDesired('fixture-mcp', ['--old']);
  const desired = localDesired('fixture-mcp', ['--new']);
  const fx = mcpFixture(t, ['claude-code', 'codex'], {
    'claude-code': localConfig('claude-code', current),
    codex: localConfig('codex', current),
  });
  const request = mcpRequest(fx, mcpIdentity(['claude-code', 'codex']), desired);
  const planned = planUpdate(request, mcpDeps(fx));
  approve(request, planned);
  const output = executeUpdate(request, mcpDeps(fx, {
    atomicWriter: (state, bytes, mode, write) => {
      if (state.runtime === 'codex') throw new Error('fixture second runtime failure');
      write();
    },
    rollbackWriter: () => {
      throw new Error('fixture rollback failure');
    },
  }));
  assert.equal(output.connection_update.status, 'rolled_back');
  assert.equal(output.connection_update.rollback.status, 'unsafe_residual_state');
  assert.equal(output.connection_update.technical_connection_status, 'unsafe_residual_state');
  assert.equal(output.connection_update.quality_gate.passed, false);
});

test('U17 successful updates keep authentication and operation unverified', (t) => {
  const current = localDesired('fixture-mcp', ['--old']);
  const desired = localDesired('fixture-mcp', ['--new']);
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': localConfig('claude-code', current) });
  const request = mcpRequest(fx, mcpIdentity(['claude-code']), desired);
  approve(request, planUpdate(request, mcpDeps(fx)));
  const output = executeUpdate(request, mcpDeps(fx));
  assert.deepEqual(output.connection_update.connection_state, {
    authentication: 'unverified',
    operation: 'unverified',
  });
  assert.equal(output.connection_update.secret_values_read, false);
});

test('U18 new local executable requires installed_exact evidence', (t) => {
  const current = localDesired('fixture-mcp', ['--old']);
  const desired = localDesired('fixture-mcp', ['--new'], [], 'installed_unverified');
  const fx = mcpFixture(t, ['claude-code'], { 'claude-code': localConfig('claude-code', current) });
  const request = mcpRequest(fx, mcpIdentity(['claude-code']), desired);
  const output = planUpdate(request, mcpDeps(fx));
  assert.equal(output.connection_update.action, 'blocked');
  assert(output.connection_update.quality_gate.failures.includes('dependency_evidence_unverified'));
});

test('U19 post-validation finalization emits no handoff without relevant delta', () => {
  const input = {
    previous_validation: {
      validation_ref: 'validation:before',
      operations: [{ operation: 'read', state: 'proven', capability_state: 'available' }],
    },
    current_validation: {
      validation_ref: 'validation:after',
      operations: [{ operation: 'read', state: 'proven', capability_state: 'available' }],
    },
  };
  const output = finalizePostValidation(input);
  assert.equal(output.capability_delta.state, 'none');
  assert.equal(output.handoff.next_artifact, null);
  assert.equal(output.assimilation_executed, false);
});

test('U20 relevant capability delta emits refresh handoff without executing it', () => {
  const input = {
    previous_validation: {
      validation_ref: 'validation:before',
      operations: [{ operation: 'read', state: 'proven', capability_state: 'available' }],
    },
    current_validation: {
      validation_ref: 'validation:after',
      operations: [
        { operation: 'read', state: 'proven', capability_state: 'expanded' },
        { operation: 'write', state: 'proven', capability_state: 'available' },
      ],
    },
  };
  const output = finalizePostValidation(input);
  assert.equal(output.capability_delta.state, 'detected');
  assert.deepEqual(output.capability_delta.added, ['write']);
  assert.deepEqual(output.capability_delta.changed, ['read']);
  assert.equal(output.handoff.next_artifact, 'assimilar-connection');
  assert.equal(output.handoff.assimilation_mode, 'refresh');
  assert.equal(output.assimilation_executed, false);
  assert.equal(output.technical_update_rolled_back, false);
});
