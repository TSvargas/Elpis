'use strict';

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  ContractError,
  buildPlan,
  executeAddition,
  planAddition,
  validateRequest,
} = require('./adicionar-mcp.cjs');

function fixture(t, options = {}) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'adicionar-mcp-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const claude = path.join(root, 'claude.json');
  const codex = path.join(root, 'config.toml');
  const claudeBytes = Buffer.from(options.claude ?? '{\n  "unrelated": {"keep": true}\n}\n');
  const codexBytes = Buffer.from(options.codex ?? '# fixture comment\nmodel = "fixture"\n');
  if (options.createClaude !== false) fs.writeFileSync(claude, claudeBytes, { mode: options.claudeMode ?? 0o640 });
  if (options.createCodex !== false) fs.writeFileSync(codex, codexBytes, { mode: options.codexMode ?? 0o600 });
  return {
    root,
    claude,
    codex,
    claudeBytes,
    codexBytes,
    targets: { 'claude-code': claude, codex },
  };
}

function exactEvidence(overrides = {}) {
  return {
    state: 'installed_exact',
    executable_identifier: 'fixture-mcp',
    exact_version: '1.2.3',
    manager_or_origin: 'fixture-manager',
    identity_digest: `sha256:${'a'.repeat(64)}`,
    receipt_ref: 'receipt:fixture-mcp:1.2.3',
    ...overrides,
  };
}

function requestFor(type = 'local_process', overrides = {}) {
  const request = {
    schema_version: '2',
    system: 'fixture-system',
    candidate_ref: 'candidate:fixture',
    assessment_ref: 'assessment:fixture',
    surface_id: 'fixture:mcp:claude-code:project:fixture-server',
    runtime_targets: ['claude-code'],
    surface_path: { type },
    connection: {
      name: 'fixture-server',
      source: 'registry:fixture',
      publisher: 'fixture-publisher',
      transport: type === 'local_process' ? 'stdio' : 'http',
      scope: type === 'managed_bridge' ? 'hosted' : 'project',
    },
    local_process: type === 'local_process' ? {
      executable_identifier: 'fixture-mcp',
      arguments: ['--stdio'],
      environment_references: ['FIXTURE_TOKEN'],
      dependency_evidence: exactEvidence(),
    } : undefined,
    remote_endpoint: type === 'remote_endpoint' ? {
      endpoint_reference: 'https://mcp.fixture.invalid/v1',
      auth_reference_names: ['FIXTURE_TOKEN'],
      headers_or_auth_references: [],
    } : undefined,
    managed_bridge: type === 'managed_bridge' ? {
      provider: 'fixture-provider',
      operator_handoff: 'Open the provider connection UI.',
    } : undefined,
    approval: { plan_ref: null, approved: false },
    rollback_required: true,
  };
  Object.assign(request, overrides);
  return request;
}

function depsFor(fx, overrides = {}) {
  return {
    projectRoot: fx.root,
    homeDir: path.join(fx.root, 'home'),
    configTargets: fx.targets,
    resolveDependencyEvidence: () => exactEvidence(),
    pathNormalizer: (file) => `$FIXTURE/${path.basename(file)}`,
    ...overrides,
  };
}

function approve(request, planRef) {
  const approved = structuredClone(request);
  approved.approval = { approved: true, plan_ref: planRef };
  return approved;
}

function planRef(request, deps) {
  return planAddition(request, deps).mcp_addition.plan_ref;
}

function expectContractError(fn, code) {
  assert.throws(fn, (error) => error instanceof ContractError && error.code === code);
}

test('public plan refs and serialized outputs remain stable for governed v2 fixtures', (t) => {
  const localFixture = fixture(t);
  const local = planAddition(requestFor('local_process'), depsFor(localFixture));
  const remoteFixture = fixture(t);
  const remote = planAddition(requestFor('remote_endpoint'), depsFor(remoteFixture));
  assert.equal(local.mcp_addition.plan_ref, 'mcp-addition-plan:sha256:5dbb9148e9300af31b3033578c5d39bf518eb03086287763b5e8adda1178d704');
  assert.equal(remote.mcp_addition.plan_ref, 'mcp-addition-plan:sha256:3df21c330e905ce267efc4ecb690608eed3a5d5fd41a1c254f9fab9da777b9b7');
  assert.equal(crypto.createHash('sha256').update(JSON.stringify(local)).digest('hex'), 'd89186ea98812696427fda8b744925f4c659debbc4a225ba3bb7caa4bf52295c');
  assert.equal(crypto.createHash('sha256').update(JSON.stringify(remote)).digest('hex'), '7d226771214d1ae53a87cbb085221b602e96ed3ed0c2fc3e58995fd5a244d51c');
});

test('M1: plan add performs zero writes before approval', (t) => {
  const fx = fixture(t);
  const before = fs.readFileSync(fx.claude);
  const output = planAddition(requestFor(), depsFor(fx));
  assert.equal(output.mcp_addition.action, 'add');
  assert.equal(output.mcp_addition.status, 'planned');
  assert.deepEqual(fs.readFileSync(fx.claude), before);
});

test('M2: exact plan-bound approval writes the planned Claude node', (t) => {
  const fx = fixture(t);
  const request = requestFor();
  const deps = depsFor(fx);
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  const config = JSON.parse(fs.readFileSync(fx.claude));
  assert.equal(output.mcp_addition.status, 'added');
  assert.equal(config.unrelated.keep, true);
  assert.equal(config.mcpServers['fixture-server'].command, 'fixture-mcp');
  assert.deepEqual(config.mcpServers['fixture-server'].env, {
    FIXTURE_TOKEN: '${FIXTURE_TOKEN}',
  });
});

test('M3: missing local dependency hands off to adicionar-cli with resume', (t) => {
  const fx = fixture(t);
  const output = planAddition(requestFor(), depsFor(fx, {
    resolveDependencyEvidence: () => exactEvidence({
      state: 'missing',
      exact_version: null,
      manager_or_origin: null,
      identity_digest: null,
      receipt_ref: null,
    }),
  }));
  assert.equal(output.mcp_addition.action, 'blocked');
  assert.equal(output.mcp_addition.handoff.next_artifact, 'adicionar-cli');
  assert.equal(output.mcp_addition.handoff.resume_artifact, 'adicionar-mcp');
});

test('M4: divergent existing configuration blocks without overwrite', (t) => {
  const fx = fixture(t, { claude: '{"mcpServers":{"fixture-server":{"type":"stdio","command":"other"}}}\n' });
  const before = fs.readFileSync(fx.claude);
  const output = planAddition(requestFor(), depsFor(fx));
  assert.equal(output.mcp_addition.action, 'blocked');
  assert.equal(output.mcp_addition.handoff.next_artifact, 'atualizar-connection');
  assert.deepEqual(fs.readFileSync(fx.claude), before);
});

test('M5: equivalent existing configuration is a proven no_op', (t) => {
  const content = JSON.stringify({ mcpServers: { 'fixture-server': { type: 'stdio', command: 'fixture-mcp', args: ['--stdio'], env: { FIXTURE_TOKEN: '${FIXTURE_TOKEN}' } } } }, null, 2) + '\n';
  const fx = fixture(t, { claude: content });
  const request = requestFor();
  const deps = depsFor(fx);
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.status, 'no_op');
  assert.equal(output.mcp_addition.expected_delta_proven, true);
});

test('M6: literal environment secret is rejected before target access', (t) => {
  const fx = fixture(t);
  const request = requestFor();
  request.local_process.environment_references = ['literal-secret-value'];
  expectContractError(() => planAddition(request, depsFor(fx)), 'SECRET_INPUT_FORBIDDEN');
});

test('M7: HTTPS remote endpoint is registered using reference names only', (t) => {
  const fx = fixture(t);
  const request = requestFor('remote_endpoint');
  const deps = depsFor(fx);
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  const config = JSON.parse(fs.readFileSync(fx.claude));
  assert.equal(output.mcp_addition.status, 'added');
  assert.equal(config.mcpServers['fixture-server'].url, 'https://mcp.fixture.invalid/v1');
  assert.equal(config.mcpServers['fixture-server'].headers.Authorization, 'Bearer ${FIXTURE_TOKEN}');
});

test('M8: endpoint userinfo or query string is rejected', (t) => {
  const fx = fixture(t);
  for (const endpoint of ['https://user:pass@mcp.fixture.invalid/v1', 'https://mcp.fixture.invalid/v1?token=value']) {
    const request = requestFor('remote_endpoint');
    request.remote_endpoint.endpoint_reference = endpoint;
    expectContractError(() => planAddition(request, depsFor(fx)), 'SECRET_INPUT_FORBIDDEN');
  }
});

test('M9: managed bridge produces operator handoff and no local config write', (t) => {
  const fx = fixture(t);
  const before = fs.readFileSync(fx.claude);
  const output = executeAddition(requestFor('managed_bridge'), depsFor(fx));
  assert.equal(output.mcp_addition.action, 'operator_handoff');
  assert.equal(output.mcp_addition.handoff.next_artifact, 'operator-ui');
  assert.deepEqual(fs.readFileSync(fx.claude), before);
});

test('M10: independent runtime deltas are planned inside one transaction', (t) => {
  const fx = fixture(t);
  const request = requestFor('remote_endpoint', { runtime_targets: ['codex', 'claude-code'] });
  const plan = buildPlan(request, depsFor(fx)).plan;
  assert.equal(plan.action, 'add');
  assert.deepEqual(plan.runtime_deltas.map((item) => item.runtime), ['claude-code', 'codex']);
  assert.equal(plan.expected_delta.transaction, 'all_or_nothing');
});

test('M11: first write failure leaves baseline untouched', (t) => {
  const fx = fixture(t);
  const before = fs.readFileSync(fx.claude);
  const request = requestFor();
  const deps = depsFor(fx, { atomicWriter: () => { throw new Error('fixture write failure'); } });
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.status, 'blocked');
  assert.equal(output.mcp_addition.rollback.attempted, false);
  assert.deepEqual(fs.readFileSync(fx.claude), before);
});

test('M12: immediate pre-write fingerprint detects TOCTOU', (t) => {
  const fx = fixture(t);
  const request = requestFor();
  const deps = depsFor(fx, { beforeWrite: () => fs.appendFileSync(fx.claude, ' ') });
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.status, 'blocked');
  assert.deepEqual(output.mcp_addition.quality_gate.failures, ['config_target_digest_mismatch']);
});

test('M13: successful registration never promotes authentication', (t) => {
  const fx = fixture(t);
  const request = requestFor();
  const deps = depsFor(fx);
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.connection_state.authentication, 'unverified');
});

test('M14: successful registration never promotes operation', (t) => {
  const fx = fixture(t);
  const request = requestFor();
  const deps = depsFor(fx);
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.connection_state.operation, 'unverified');
});

test('M15: complete rollback restores prior bytes after a later runtime failure', (t) => {
  const fx = fixture(t);
  const request = requestFor('remote_endpoint', { runtime_targets: ['claude-code', 'codex'] });
  const before = fs.readFileSync(fx.claude);
  const deps = depsFor(fx, { atomicWriter: (state, bytes, mode, write) => {
    if (state.runtime === 'codex') throw new Error('fixture second runtime failure');
    write();
  } });
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.status, 'rolled_back');
  assert.equal(output.mcp_addition.rollback.status, 'complete');
  assert.deepEqual(fs.readFileSync(fx.claude), before);
});

test('M16: incomplete rollback reports unsafe_residual_state', (t) => {
  const fx = fixture(t);
  const request = requestFor('remote_endpoint', { runtime_targets: ['claude-code', 'codex'] });
  const deps = depsFor(fx, {
    atomicWriter: (state, bytes, mode, write) => { if (state.runtime === 'codex') throw new Error('fixture failure'); write(); },
    rollbackWriter: () => { throw new Error('fixture rollback failure'); },
  });
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.rollback.status, 'unsafe_residual_state');
  assert.equal(output.mcp_addition.quality_gate.passed, false);
  assert(output.mcp_addition.quality_gate.failures.includes('unsafe_residual_state'));
});

test('M17: request mutation after approval invalidates plan_ref', (t) => {
  const fx = fixture(t);
  const request = requestFor();
  const deps = depsFor(fx);
  const approved = approve(request, planRef(request, deps));
  approved.local_process.arguments.push('--changed');
  const output = executeAddition(approved, deps);
  assert.equal(output.mcp_addition.status, 'blocked');
  assert(output.mcp_addition.quality_gate.failures.includes('approval_plan_ref_mismatch'));
});

test('M18: executor never invokes an injected process runner or installer', (t) => {
  const fx = fixture(t);
  let invoked = false;
  const request = requestFor();
  const deps = depsFor(fx, { runner: () => { invoked = true; throw new Error('must not run'); } });
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.status, 'added');
  assert.equal(invoked, false);
});

test('M19: plan hash and output contain reference names but no secret values', (t) => {
  const fx = fixture(t);
  const request = requestFor('remote_endpoint');
  request.remote_endpoint.headers_or_auth_references = [{ header_name: 'X-Workspace', reference_name: '${WORKSPACE_REF}' }];
  request.remote_endpoint.auth_reference_names = [];
  const output = planAddition(request, depsFor(fx));
  const serialized = JSON.stringify(output);
  assert.equal(output.mcp_addition.secret_values_read, false);
  assert(!serialized.includes('/home/'));
  assert(!serialized.includes('Bearer secret'));
  assert.match(output.mcp_addition.plan_ref, /^mcp-addition-plan:sha256:[0-9a-f]{64}$/);
});

test('M20: added result hands off only to validar-connection', (t) => {
  const fx = fixture(t);
  const request = requestFor();
  const deps = depsFor(fx);
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.handoff.next_artifact, 'validar-connection');
});

test('M21: dynamic runners are rejected before process execution', (t) => {
  const fx = fixture(t);
  let processExecuted = false;
  for (const executable of ['npx', 'npm exec', 'pnpm dlx', 'yarn dlx', 'bunx', 'curl', 'wget', 'bash', 'sh']) {
    const request = requestFor();
    request.local_process.executable_identifier = executable;
    expectContractError(() => planAddition(request, depsFor(fx, { runner: () => { processExecuted = true; } })), 'DYNAMIC_RUNNER_FORBIDDEN');
  }
  assert.equal(processExecuted, false);
});

test('M22: swapping a config target after approval causes plan mismatch', (t) => {
  const fx = fixture(t);
  const alternate = path.join(fx.root, 'alternate.json');
  fs.writeFileSync(alternate, '{}\n', { mode: 0o600 });
  const request = requestFor();
  const originalDeps = depsFor(fx);
  const approved = approve(request, planRef(request, originalDeps));
  const swappedDeps = depsFor(fx, { configTargets: { ...fx.targets, 'claude-code': alternate } });
  const output = executeAddition(approved, swappedDeps);
  assert.equal(output.mcp_addition.status, 'blocked');
  assert(output.mcp_addition.quality_gate.failures.includes('approval_plan_ref_mismatch'));
  assert.equal(JSON.parse(fs.readFileSync(alternate)).mcpServers, undefined);
});

test('M23: two-runtime failure restores first target byte-for-byte and preserves mode', (t) => {
  const fx = fixture(t, { claudeMode: 0o640 });
  const before = fs.readFileSync(fx.claude);
  const beforeMode = fs.statSync(fx.claude).mode & 0o777;
  const request = requestFor('remote_endpoint', { runtime_targets: ['claude-code', 'codex'] });
  const deps = depsFor(fx, { atomicWriter: (state, bytes, mode, write) => {
    if (state.runtime === 'codex') throw new Error('fixture second failure');
    write();
  } });
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  assert.equal(output.mcp_addition.status, 'rolled_back');
  assert.deepEqual(fs.readFileSync(fx.claude), before);
  assert.equal(fs.statSync(fx.claude).mode & 0o777, beforeMode);
});

test('M24: TOML comments and unrelated bytes are preserved while one table is appended', (t) => {
  const original = '# keep this comment\nmodel = "gpt-fixture"\n\n[features]\nflag = true\n';
  const fx = fixture(t, { codex: original });
  const request = requestFor('remote_endpoint', { runtime_targets: ['codex'] });
  const deps = depsFor(fx);
  const output = executeAddition(approve(request, planRef(request, deps)), deps);
  const after = fs.readFileSync(fx.codex, 'utf8');
  assert.equal(output.mcp_addition.status, 'added');
  assert(after.startsWith(original));
  assert(after.includes('[mcp_servers."fixture-server"]'));
  assert.equal(after.slice(0, original.length), original);
});

test('M25: literal secrets in env, header, URL, or argv are rejected without disclosure', (t) => {
  const fx = fixture(t);
  const literal = 'sensitive-fixture-value-1234567890-abcdef';
  const cases = [];
  const env = requestFor();
  env.local_process.environment_references = [literal];
  cases.push(env);
  const argument = requestFor();
  argument.local_process.arguments = [`--token=${literal}`];
  cases.push(argument);
  const header = requestFor('remote_endpoint');
  header.remote_endpoint.auth_reference_names = [];
  header.remote_endpoint.headers_or_auth_references = [{ header_name: 'Authorization', reference_name: literal }];
  cases.push(header);
  const url = requestFor('remote_endpoint');
  url.remote_endpoint.endpoint_reference = `https://mcp.fixture.invalid/v1?token=${literal}`;
  cases.push(url);
  for (const request of cases) {
    let captured;
    try { validateRequest(request, depsFor(fx)); } catch (error) { captured = error; }
    assert(captured instanceof ContractError);
    assert(!JSON.stringify({ code: captured.code, message: captured.message }).includes(literal));
  }
});

test('M26: installed but unverified dependency hands off to decisao-humana', (t) => {
  const fx = fixture(t);
  const output = planAddition(requestFor(), depsFor(fx, {
    resolveDependencyEvidence: () => exactEvidence({
      state: 'installed_unverified',
      exact_version: null,
      manager_or_origin: null,
      identity_digest: null,
      receipt_ref: null,
    }),
  }));
  assert.equal(output.mcp_addition.action, 'blocked');
  assert.equal(output.mcp_addition.handoff.next_artifact, 'decisao-humana');
  assert(output.mcp_addition.quality_gate.failures.includes('dependency_evidence_unverified'));
});

test('M27: exact request evidence is insufficient without an injected resolver', (t) => {
  const fx = fixture(t);
  const output = planAddition(requestFor(), depsFor(fx, { resolveDependencyEvidence: undefined }));
  assert.equal(output.mcp_addition.action, 'blocked');
  assert.equal(output.mcp_addition.handoff.next_artifact, 'decisao-humana');
});

test('M28: evidence resolved for another executable is blocked', (t) => {
  const fx = fixture(t);
  const output = planAddition(requestFor(), depsFor(fx, {
    resolveDependencyEvidence: () => exactEvidence({ executable_identifier: 'other-mcp' }),
  }));
  assert.equal(output.mcp_addition.action, 'blocked');
  assert(output.mcp_addition.quality_gate.failures.includes('dependency_evidence_mismatch'));
});

test('M29: non-exact resolved version is blocked as unverified', (t) => {
  const fx = fixture(t);
  const output = planAddition(requestFor(), depsFor(fx, {
    resolveDependencyEvidence: () => exactEvidence({ exact_version: 'latest' }),
  }));
  assert.equal(output.mcp_addition.action, 'blocked');
  assert(output.mcp_addition.quality_gate.failures.includes('dependency_evidence_unverified'));
});

test('M30: dynamic runner hidden in argv or a shell wrapper is rejected without execution', (t) => {
  const fx = fixture(t);
  let processExecuted = false;
  const invocations = [
    { executable: 'env', arguments: ['npx', '@vendor/mcp'] },
    { executable: 'env', arguments: ['npm', 'exec', '@vendor/mcp'] },
    { executable: 'env', arguments: ['pnpm dlx @vendor/mcp'] },
    { executable: 'env', arguments: ['yarn dlx @vendor/mcp'] },
    { executable: 'env', arguments: ['bunx @vendor/mcp'] },
    { executable: 'sh', arguments: ['-c', 'npx @vendor/mcp'] },
  ];
  for (const invocation of invocations) {
    const request = requestFor();
    request.local_process.executable_identifier = invocation.executable;
    request.local_process.arguments = invocation.arguments;
    request.local_process.dependency_evidence = exactEvidence({
      executable_identifier: invocation.executable,
    });
    expectContractError(
      () => planAddition(request, depsFor(fx, { runner: () => { processExecuted = true; } })),
      'DYNAMIC_RUNNER_FORBIDDEN',
    );
  }
  assert.equal(processExecuted, false);
});

test('M31: legacy schema v1 cannot silently omit exact dependency evidence', (t) => {
  const fx = fixture(t);
  const request = requestFor();
  request.schema_version = '1';
  delete request.local_process.dependency_evidence;
  expectContractError(() => planAddition(request, depsFor(fx)), 'INVALID_REQUEST');
});

test('M32: resolved exact evidence is bound to the public plan hash', (t) => {
  const fx = fixture(t);
  const request = requestFor();
  const first = planAddition(request, depsFor(fx));
  const changed = exactEvidence({
    exact_version: '1.2.4',
    receipt_ref: 'receipt:fixture-mcp:1.2.4',
  });
  const changedRequest = requestFor();
  changedRequest.local_process.dependency_evidence = changed;
  const second = planAddition(changedRequest, depsFor(fx, {
    resolveDependencyEvidence: () => changed,
  }));
  assert.notEqual(first.mcp_addition.plan_ref, second.mcp_addition.plan_ref);
  assert.deepEqual(first.mcp_addition.mcp_addition_plan.dependency_evidence, exactEvidence());
});
