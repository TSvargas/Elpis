'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  calculateImpactGate,
  computeImpactDigest,
  computeStateDigest,
  executeRemoval,
  planRemoval,
  validateRequest,
} = require('./remover-connection.cjs');
const {
  readTarget,
  renderCodexTable,
  resolveConfigTargets,
} = require('./connection-mcp-transaction.cjs');
const { snapshotInstalledState } = require('./connection-cli-transaction.cjs');

const SHA_A = `sha256:${'a'.repeat(64)}`;
const SHA_B = `sha256:${'b'.repeat(64)}`;

function impact(options = {}) {
  const draft = {
    impact_ref: `ephemeral:removal-impact:${'0'.repeat(64)}`,
    impact_digest: `sha256:${'0'.repeat(64)}`,
    connection_ref: 'connection:fixture',
    capability_ids: options.capabilityIds || ['capability:fixture'],
    consumers: options.consumers || [],
    inventory_complete: options.inventoryComplete ?? true,
    evidence_fresh: options.evidenceFresh ?? true,
    ark_handoffs: options.arkHandoffs || [],
    gate: { status: 'safe', conditions: [], blockers: [] },
  };
  draft.gate = calculateImpactGate(draft);
  draft.impact_digest = computeImpactDigest(draft);
  draft.impact_ref = `ephemeral:removal-impact:${draft.impact_digest.slice('sha256:'.length)}`;
  return draft;
}

function consumer(criticality, fallbackState = 'verified', assetRef = 'task:consumer') {
  return {
    asset_ref: assetRef,
    asset_type: 'task',
    capability_ids: ['capability:fixture'],
    criticality,
    fallback: {
      state: fallbackState,
      capability_ref: fallbackState === 'verified' ? 'capability:fallback' : null,
    },
    evidence: ['evidence:consumer'],
  };
}

function cliIdentity(manager = 'npm', scope = 'user') {
  return {
    package: 'fixture-package',
    publisher: 'fixture-publisher',
    registry: 'npmjs',
    manager,
    scope,
    package_names: ['fixture-package'],
    binary_names: ['fixture-cli'],
  };
}

function cliInventory(version = '1.0.0', present = true, snapshotRef = 'inventory:cli-current') {
  const surfaces = present ? [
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

function cliRequest(options = {}) {
  const identity = options.identity || cliIdentity(options.manager, options.scope);
  const inventory = options.inventory || cliInventory('1.0.0', options.present !== false);
  const txIdentity = {
    system: 'fixture-system',
    packageNames: identity.package_names,
    binaryNames: identity.binary_names,
    manager: identity.manager,
    scope: identity.scope,
    version: '1.0.0',
  };
  const snapshot = snapshotInstalledState(inventory, txIdentity, (value) => String(value).toLowerCase());
  const currentState = {
    identity,
    version: { policy: 'exact_pin', value: '1.0.0' },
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
    current_inventory_ref: inventory.snapshot.snapshot_ref,
    current_validation_ref: 'validation:fixture',
    current_assimilation_ref: 'assimilation:fixture',
    current_state: currentState,
    removal_impact: options.removalImpact || impact(),
    cli: {
      rollback_source: options.rollbackSource || {
        type: 'local_artifact',
        source_ref: '$HOME/cache/fixture-package.tgz',
        source_digest: SHA_A,
        previous_exact_version: '1.0.0',
      },
    },
    mcp: null,
    reason: { type: 'user_requested', evidence: ['evidence:fixture'] },
    approval: { plan_ref: null, approved: false },
    rollback_required: true,
  };
}

function cliDeps(inventories, options = {}) {
  const list = Array.isArray(inventories) ? inventories : [inventories];
  let inventoryIndex = 0;
  let runnerIndex = 0;
  const observed = [];
  return {
    homeDir: '/home/operator',
    projectRoot: '/workspace/fixture',
    managerPaths: { npm: '/home/operator/bin/npm' },
    inventory: () => structuredClone(list[Math.min(inventoryIndex++, list.length - 1)]),
    ...(options.rollbackEvidence === false ? {} : { resolveRollbackSource: (evidence) => structuredClone(evidence) }),
    runner: (command, args, policy) => {
      observed.push({ command, args, policy });
      const code = options.runnerCodes?.[runnerIndex++] ?? 0;
      return { code, stdout: '', stderr: code ? 'fixture failure' : '' };
    },
    observed,
  };
}

function mcpIdentity(runtimes, surfacePath = 'local_process') {
  return {
    server_identifier: 'fixture-server',
    transport: surfacePath === 'local_process' ? 'stdio' : 'http',
    runtime_targets: runtimes,
    scope: surfacePath === 'managed_bridge' ? 'hosted' : 'user',
    surface_path: surfacePath,
  };
}

function expectedConfig(runtime, withCredential = false) {
  if (runtime === 'claude-code') {
    return {
      type: 'stdio',
      command: 'fixture-mcp',
      args: ['--stdio'],
      ...(withCredential ? { env: { FIXTURE_TOKEN: '${FIXTURE_TOKEN}' } } : {}),
    };
  }
  return {
    command: 'fixture-mcp',
    args: ['--stdio'],
    ...(withCredential ? { env_vars: ['FIXTURE_TOKEN'] } : {}),
  };
}

function mcpFixture(t, runtimes, options = {}) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'connection-removal-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const configTargets = {};
  const expected = {};
  for (const runtime of runtimes) {
    const file = path.join(root, runtime === 'claude-code' ? 'claude.json' : 'config.toml');
    expected[runtime] = expectedConfig(runtime, options.withCredential);
    const configured = options.absent === true ? null : options.divergent === true ? { command: 'different-mcp', args: [] } : expected[runtime];
    if (runtime === 'claude-code') {
      fs.writeFileSync(file, `${JSON.stringify({ unrelated: true, mcpServers: configured ? { 'fixture-server': configured } : {} }, null, 2)}\n`, { mode: 0o640 });
    } else {
      fs.writeFileSync(file, configured ? `model = "fixture"\n\n${renderCodexTable('fixture-server', configured)}` : 'model = "fixture"\n', { mode: 0o600 });
    }
    configTargets[runtime] = file;
  }
  const context = { projectRoot: root, homeDir: path.join(root, 'home') };
  const pathNormalizer = (file) => `$FIXTURE/${path.basename(file)}`;
  const targets = resolveConfigTargets(runtimes, configTargets, context, { pathNormalizer });
  const states = targets.map((target) => readTarget(target));
  return { root, configTargets, context, pathNormalizer, targets, states, expected };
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

function mcpRequest(fx, options = {}) {
  const identity = options.identity || mcpIdentity(fx.states.map((state) => state.runtime));
  const currentState = {
    identity,
    version: null,
    runtime_fingerprints: options.runtimeFingerprints || stateFingerprints(fx.states),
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
    current_validation_ref: 'validation:fixture',
    current_assimilation_ref: 'assimilation:fixture',
    current_state: currentState,
    removal_impact: options.removalImpact || impact(),
    cli: null,
    mcp: {
      expected_configuration: options.expected || fx.expected,
      credential_reference_names: options.credentialReferences || [],
    },
    reason: { type: 'deprecated', evidence: ['evidence:fixture'] },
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
    ...overrides,
  };
}

function approve(request, planned) {
  request.approval = { approved: true, plan_ref: planned.connection_removal.plan_ref };
  return request;
}

function bridgeRequest() {
  const identity = mcpIdentity(['hosted'], 'managed_bridge');
  const currentState = {
    identity,
    version: null,
    runtime_fingerprints: [{ runtime: 'hosted', fingerprint: SHA_B }],
  };
  currentState.state_digest = computeStateDigest(currentState);
  return {
    schema_version: '1',
    system: 'fixture-system',
    connection_ref: 'connection:fixture',
    surface_id: 'surface:fixture-bridge',
    surface_type: 'mcp',
    assessment_ref: 'assessment:fixture',
    current_inventory_ref: 'inventory:bridge-current',
    current_validation_ref: 'validation:fixture',
    current_assimilation_ref: 'assimilation:fixture',
    current_state: currentState,
    removal_impact: impact(),
    cli: null,
    mcp: { expected_configuration: {}, credential_reference_names: [] },
    reason: { type: 'replacement', evidence: [] },
    approval: { plan_ref: null, approved: false },
    rollback_required: true,
  };
}

test('R1 absent CLI returns no_op and requires prove_absence handoff', () => {
  const absent = cliInventory('1.0.0', false);
  const request = cliRequest({ inventory: absent, present: false });
  const planned = planRemoval(request, cliDeps(absent));
  assert.equal(planned.connection_removal.action, 'no_op');
  approve(request, planned);
  const output = executeRemoval(request, cliDeps([absent, absent]));
  assert.equal(output.connection_removal.status, 'no_op');
  assert.equal(output.connection_removal.expected_delta_proven, true);
  assert.equal(output.connection_removal.handoff.validation_mode, 'prove_absence');
});

test('R2 exact npm without consumers removes with shell false and deterministic restore plan', () => {
  const current = cliInventory();
  const absent = cliInventory('1.0.0', false, 'inventory:cli-absent');
  const request = cliRequest({ inventory: current });
  const planned = planRemoval(request, cliDeps(current));
  assert.equal(planned.connection_removal.action, 'remove');
  assert(planned.connection_removal.connection_removal_plan.runtime_deltas[0].argv.includes('--ignore-scripts'));
  approve(request, planned);
  const deps = cliDeps([current, current, absent]);
  const output = executeRemoval(request, deps);
  assert.equal(output.connection_removal.status, 'removed');
  assert.equal(output.connection_removal.technical_connection_status, 'removed_pending_validation');
  assert.equal(deps.observed[0].policy.shell, false);
});

test('R3 conditional impact requires exact approval of its conditions', () => {
  const current = cliInventory();
  const absent = cliInventory('1.0.0', false, 'inventory:cli-absent');
  const request = cliRequest({ removalImpact: impact({ consumers: [consumer('important')] }), inventory: current });
  const planned = planRemoval(request, cliDeps(current));
  assert.equal(planned.connection_removal.impact_gate.status, 'conditional');
  const blockedDeps = cliDeps(current);
  const blocked = executeRemoval(request, blockedDeps);
  assert(blocked.connection_removal.quality_gate.failures.includes('conditional_conditions_not_approved'));
  assert.equal(blockedDeps.observed.length, 0);
  approve(request, planned);
  assert.equal(executeRemoval(request, cliDeps([current, current, absent])).connection_removal.status, 'removed');
});

test('R4 blocked impact prevents every technical effect', () => {
  const current = cliInventory();
  const blockedImpacts = [
    impact({ inventoryComplete: false }),
    impact({ evidenceFresh: false }),
    impact({ consumers: [consumer('unknown')] }),
    impact({ consumers: [consumer('optional', 'proposed')] }),
    impact({ consumers: [consumer('important', 'unknown')] }),
    impact({ consumers: [consumer('critical', 'absent')] }),
  ];
  for (const removalImpact of blockedImpacts) {
    const request = cliRequest({ removalImpact, inventory: current });
    const deps = cliDeps(current);
    const output = executeRemoval(request, deps);
    assert.equal(output.connection_removal.action, 'blocked');
    assert.equal(output.connection_removal.handoff.next_artifact, 'decisao-humana');
    assert.equal(deps.observed.length, 0);
  }
});

test('R5 divergent MCP identity returns reassess without changing configuration', (t) => {
  const fx = mcpFixture(t, ['claude-code'], { divergent: true });
  const before = fs.readFileSync(fx.configTargets['claude-code']);
  const output = planRemoval(mcpRequest(fx), mcpDeps(fx));
  assert.equal(output.connection_removal.action, 'reassess');
  assert.equal(output.connection_removal.handoff.next_artifact, 'avaliar-connection');
  assert.deepEqual(fs.readFileSync(fx.configTargets['claude-code']), before);
});

test('R6 missing or remote rollback evidence blocks npm removal', () => {
  const current = cliInventory();
  const missing = planRemoval(cliRequest({ inventory: current }), cliDeps(current, { rollbackEvidence: false }));
  assert(missing.connection_removal.quality_gate.failures.includes('rollback_source_unproven'));
  const digestMismatch = planRemoval(cliRequest({ inventory: current }), {
    ...cliDeps(current),
    resolveRollbackSource: (evidence) => ({ ...evidence, source_digest: SHA_B }),
  });
  assert(digestMismatch.connection_removal.quality_gate.failures.includes('rollback_source_unproven'));
  const remoteRequest = cliRequest({
    inventory: current,
    rollbackSource: {
      type: 'verified_local_source',
      source_ref: 'https://registry.example/fixture.tgz',
      source_digest: SHA_A,
      previous_exact_version: '1.0.0',
    },
  });
  const remote = planRemoval(remoteRequest, cliDeps(current));
  assert(remote.connection_removal.quality_gate.failures.includes('rollback_registry_dependency_forbidden'));
});

test('R7 pipx, unknown manager, and uncertain npm scope are blocked', () => {
  const current = cliInventory();
  const pipx = planRemoval(cliRequest({ identity: cliIdentity('pipx'), inventory: current }), cliDeps(current));
  assert(pipx.connection_removal.quality_gate.failures.includes('pipx_removal_unsupported'));
  const manager = planRemoval(cliRequest({ identity: cliIdentity('unknown'), inventory: current }), cliDeps(current));
  assert(manager.connection_removal.quality_gate.failures.includes('cli_manager_unsupported'));
  const scope = planRemoval(cliRequest({ identity: cliIdentity('npm', 'unverified'), inventory: current }), cliDeps(current));
  assert(scope.connection_removal.quality_gate.failures.some((item) => item.includes('scope')));
});

test('R8 one-runtime MCP removes only the planned entry and leaves local executable untouched', (t) => {
  const fx = mcpFixture(t, ['claude-code']);
  const executable = path.join(fx.root, 'fixture-mcp');
  fs.writeFileSync(executable, 'local executable');
  const request = mcpRequest(fx);
  approve(request, planRemoval(request, mcpDeps(fx)));
  const output = executeRemoval(request, mcpDeps(fx));
  const parsed = JSON.parse(fs.readFileSync(fx.configTargets['claude-code'], 'utf8'));
  assert.equal(output.connection_removal.status, 'removed');
  assert.equal(parsed.unrelated, true);
  assert.deepEqual(parsed.mcpServers, {});
  assert.equal(fs.readFileSync(executable, 'utf8'), 'local executable');
});

test('R9 JSON and TOML removal preserve unrelated content and file modes', (t) => {
  const fx = mcpFixture(t, ['claude-code', 'codex']);
  const modes = Object.fromEntries(fx.states.map((state) => [state.runtime, state.mode]));
  const request = mcpRequest(fx);
  approve(request, planRemoval(request, mcpDeps(fx)));
  assert.equal(executeRemoval(request, mcpDeps(fx)).connection_removal.status, 'removed');
  assert.equal(JSON.parse(fs.readFileSync(fx.configTargets['claude-code'], 'utf8')).unrelated, true);
  assert.equal(fs.readFileSync(fx.configTargets.codex, 'utf8'), 'model = "fixture"\n');
  for (const target of fx.targets) assert.equal(readTarget(target).mode, modes[target.runtime]);
});

test('R10 two MCP runtimes complete as one all-or-nothing transaction', (t) => {
  const fx = mcpFixture(t, ['claude-code', 'codex']);
  const request = mcpRequest(fx);
  const planned = planRemoval(request, mcpDeps(fx));
  assert.equal(planned.connection_removal.connection_removal_plan.expected_delta.transaction, 'all_or_nothing');
  approve(request, planned);
  const output = executeRemoval(request, mcpDeps(fx));
  assert.equal(output.connection_removal.expected_delta_proven, true);
  assert.equal(output.connection_removal.connection_state.configuration, 'absent');
});

test('R11 failure in the second MCP runtime restores the first byte-for-byte', (t) => {
  const fx = mcpFixture(t, ['claude-code', 'codex']);
  const before = Object.fromEntries(Object.entries(fx.configTargets).map(([runtime, file]) => [runtime, fs.readFileSync(file)]));
  const request = mcpRequest(fx);
  approve(request, planRemoval(request, mcpDeps(fx)));
  const output = executeRemoval(request, mcpDeps(fx, {
    atomicWriter: (state, bytes, mode, write) => {
      if (state.runtime === 'codex') throw new Error('fixture failure');
      write();
    },
  }));
  assert.equal(output.connection_removal.status, 'rolled_back');
  assert.equal(output.connection_removal.rollback.status, 'complete');
  for (const [runtime, file] of Object.entries(fx.configTargets)) assert.deepEqual(fs.readFileSync(file), before[runtime]);
});

test('R12 MCP TOCTOU blocks before effect when the approved target changes', (t) => {
  const fx = mcpFixture(t, ['claude-code']);
  const request = mcpRequest(fx);
  approve(request, planRemoval(request, mcpDeps(fx)));
  const output = executeRemoval(request, mcpDeps(fx, {
    beforeWrite: () => fs.appendFileSync(fx.configTargets['claude-code'], ' '),
  }));
  assert.equal(output.connection_removal.status, 'blocked');
  assert(output.connection_removal.quality_gate.failures.includes('snapshot_changed_before_effect'));
});

test('R13 wrong approval blocks before runner execution', () => {
  const current = cliInventory();
  const request = cliRequest({ inventory: current });
  const planned = planRemoval(request, cliDeps(current));
  request.approval = { approved: true, plan_ref: `${planned.connection_removal.plan_ref}:stale` };
  const deps = cliDeps(current);
  const output = executeRemoval(request, deps);
  assert(output.connection_removal.quality_gate.failures.includes('approval_plan_ref_mismatch'));
  assert.equal(deps.observed.length, 0);
});

test('R14 incomplete MCP rollback reports unsafe_residual_state', (t) => {
  const fx = mcpFixture(t, ['claude-code', 'codex']);
  const request = mcpRequest(fx);
  approve(request, planRemoval(request, mcpDeps(fx)));
  const output = executeRemoval(request, mcpDeps(fx, {
    atomicWriter: (state, bytes, mode, write) => {
      if (state.runtime === 'codex') throw new Error('fixture write failure');
      write();
    },
    rollbackWriter: () => { throw new Error('fixture rollback failure'); },
  }));
  assert.equal(output.connection_removal.technical_connection_status, 'unsafe_residual_state');
  assert.equal(output.connection_removal.quality_gate.passed, false);
  assert.equal(output.connection_removal.handoff.next_artifact, 'decisao-humana');
});

test('R15 managed bridge is delegated to operator UI', () => {
  const output = planRemoval(bridgeRequest(), {});
  assert.equal(output.connection_removal.action, 'operator_handoff');
  assert.equal(output.connection_removal.handoff.next_artifact, 'operator-ui');
});

test('R16 credential cleanup remains a proposal and no credential file is read or removed', (t) => {
  const fx = mcpFixture(t, ['claude-code'], { withCredential: true });
  const credentialFile = path.join(fx.root, 'mcp-secrets.env');
  fs.writeFileSync(credentialFile, 'FIXTURE_TOKEN=operator-managed\n', { mode: 0o600 });
  const before = fs.readFileSync(credentialFile);
  const request = mcpRequest(fx, { credentialReferences: ['FIXTURE_TOKEN'] });
  approve(request, planRemoval(request, mcpDeps(fx)));
  const output = executeRemoval(request, mcpDeps(fx));
  assert.deepEqual(output.connection_removal.credential_cleanup, {
    required: true,
    owner: 'operator',
    status: 'proposed',
    reference_names: ['FIXTURE_TOKEN'],
  });
  assert.equal(output.connection_removal.secret_values_read, false);
  assert.deepEqual(fs.readFileSync(credentialFile), before);
});

test('R17 removal does not alter intelligence assets', (t) => {
  const fx = mcpFixture(t, ['claude-code']);
  const asset = path.join(fx.root, 'consumer-task.md');
  fs.writeFileSync(asset, '# Consumer\n');
  const before = fs.readFileSync(asset);
  const request = mcpRequest(fx);
  approve(request, planRemoval(request, mcpDeps(fx)));
  executeRemoval(request, mcpDeps(fx));
  assert.deepEqual(fs.readFileSync(asset), before);
});

test('R18 successful removal hands off prove_absence without promoting auth or operation', (t) => {
  const fx = mcpFixture(t, ['claude-code']);
  const request = mcpRequest(fx);
  approve(request, planRemoval(request, mcpDeps(fx)));
  const output = executeRemoval(request, mcpDeps(fx)).connection_removal;
  assert.deepEqual(output.handoff, {
    next_artifact: 'validar-connection',
    validation_mode: 'prove_absence',
    assimilation_mode: null,
  });
  assert.equal(output.connection_state.authentication, 'not_applicable');
  assert.equal(output.connection_state.operation, 'unverified');
});

test('R19 executor never runs assimilation or Ark handoffs', (t) => {
  const fx = mcpFixture(t, ['claude-code']);
  const request = mcpRequest(fx, {
    removalImpact: impact({ arkHandoffs: [{ status: 'proposed' }] }),
  });
  approve(request, planRemoval(request, mcpDeps(fx)));
  const output = executeRemoval(request, mcpDeps(fx)).connection_removal;
  assert.equal(output.handoff.assimilation_mode, null);
  assert.equal(request.removal_impact.ark_handoffs[0].status, 'proposed');
});

test('R20 impact digest and gate are recalculated instead of trusted', () => {
  const current = cliInventory();
  const digestMismatch = cliRequest({ inventory: current });
  digestMismatch.removal_impact.impact_digest = SHA_B;
  const digestOutput = planRemoval(digestMismatch, cliDeps(current));
  assert(digestOutput.connection_removal.quality_gate.failures.includes('impact_digest_mismatch'));

  const gateMismatchImpact = impact();
  gateMismatchImpact.gate = { status: 'conditional', conditions: ['external-condition'], blockers: [] };
  gateMismatchImpact.impact_digest = computeImpactDigest(gateMismatchImpact);
  gateMismatchImpact.impact_ref = `ephemeral:removal-impact:${gateMismatchImpact.impact_digest.slice(7)}`;
  const gateOutput = planRemoval(cliRequest({ inventory: current, removalImpact: gateMismatchImpact }), cliDeps(current));
  assert(gateOutput.connection_removal.quality_gate.failures.includes('impact_gate_mismatch'));
});

test('request rejects literal secrets and credential reference drift', (t) => {
  const request = cliRequest({ inventory: cliInventory() });
  request.reason.evidence = ['token=literal-value'];
  assert.throws(() => validateRequest(request), /literal secret/);

  const fx = mcpFixture(t, ['claude-code'], { withCredential: true });
  assert.throws(() => validateRequest(mcpRequest(fx)), /credential reference names/);
});

test('failed npm removal restores the exact previous state locally', () => {
  const current = cliInventory();
  const absent = cliInventory('1.0.0', false, 'inventory:cli-absent');
  const request = cliRequest({ inventory: current });
  approve(request, planRemoval(request, cliDeps(current)));
  const deps = cliDeps([current, current, absent, current], { runnerCodes: [1, 0] });
  const output = executeRemoval(request, deps).connection_removal;
  assert.equal(output.status, 'rolled_back');
  assert.equal(output.rollback.status, 'complete');
  assert.equal(output.technical_connection_status, 'restored_previous_state');
  assert(deps.observed[1].args.includes('/home/operator/cache/fixture-package.tgz'));
});
