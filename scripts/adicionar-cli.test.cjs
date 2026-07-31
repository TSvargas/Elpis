'use strict';

const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const {
  buildPlan,
  computePlanRef,
  executeInstallation,
  parseCliArgs,
  planInstallation,
  validateRequest,
} = require('./adicionar-cli.cjs');
const { createSurfaceId } = require('./inventariar-connections.cjs');

const HOME = '/home/operator';
const PROJECT = '/workspace/elpis';
const NPM_PATH = `${HOME}/bin/npm`;
const PIPX_PATH = '/usr/bin/pipx';

function request(overrides = {}) {
  const value = {
    schema_version: '1',
    system: 'generic-system',
    assessment_ref: 'assessment:generic-system:1',
    architecture_decision: {
      selected: 'cli',
      evidence: ['assessment-evidence'],
    },
    approved_cli: {
      canonical_name: 'generic-cli',
      binary_names: ['generic-cli'],
      package_names: ['generic-cli-package'],
      provenance: {
        state: 'proven',
        publisher: 'Generic Publisher',
        official_source: 'https://vendor.invalid/cli',
        package_registry: 'npm',
        package_name: 'generic-cli-package',
        repository: 'https://vendor.invalid/repository',
        license: 'MIT',
        release_status: 'maintained',
        evidence: ['official-source'],
      },
      version: {
        policy: 'exact_pin',
        value: '1.2.3',
      },
      integrity: {
        state: 'registry_managed',
        algorithm: null,
        value: null,
      },
      installation: {
        manager: 'npm',
        scope: 'user',
        lifecycle_scripts: {
          required: false,
          state: 'disabled',
          evidence: [],
        },
      },
    },
    runtimes_required: ['claude-code', 'codex'],
    authorized_operations: ['read-pages'],
    authentication: {
      required: true,
      method: 'vendor-approved operator login',
      performed_by: 'operator',
      prohibited_fallbacks: ['plaintext-token-file'],
    },
    rollback_required: true,
  };
  for (const [key, override] of Object.entries(overrides)) {
    if (key === 'approved_cli') {
      value.approved_cli = {
        ...value.approved_cli,
        ...override,
        provenance: {
          ...value.approved_cli.provenance,
          ...(override.provenance || {}),
        },
        version: {
          ...value.approved_cli.version,
          ...(override.version || {}),
        },
        integrity: {
          ...value.approved_cli.integrity,
          ...(override.integrity || {}),
        },
        installation: {
          ...value.approved_cli.installation,
          ...(override.installation || {}),
          lifecycle_scripts: {
            ...value.approved_cli.installation.lifecycle_scripts,
            ...(override.installation?.lifecycle_scripts || {}),
          },
        },
      };
    } else if (key === 'architecture_decision' || key === 'authentication') {
      value[key] = { ...value[key], ...override };
    } else {
      value[key] = override;
    }
  }
  return value;
}

function packageSurface(value = {}) {
  const manager = value.manager || 'npm';
  const packageName = value.packageName || 'generic-cli-package';
  const provenance = manager === 'npm' ? 'npm_global' : 'pipx';
  const source = provenance;
  return {
    surface_id: createSurfaceId({
      system: 'generic-system',
      type: 'cli',
      runtime: 'local',
      scope: value.scope || 'user',
      identifier: packageName,
    }),
    system: 'generic-system',
    type: 'cli',
    runtime: 'local',
    scope: value.scope || 'user',
    identifier: packageName,
    provenance: value.provenance || provenance,
    version: {
      value: value.version || '1.2.3',
      state: value.versionState || 'proven',
      evidence: [{ source, claim: 'package_version_recorded' }],
    },
    presence: { state: 'present', evidence: [{ source, claim: 'package_present' }] },
    installation: { state: 'installed', evidence: [{ source, claim: 'package_present' }] },
    configuration: { state: 'unverified', evidence: [] },
    authentication: { state: 'unverified', evidence: [] },
    operation: { state: 'unverified', evidence: [] },
    drift: { state: 'unverified', evidence: [] },
    probe_required: true,
    credential_reference: { present: false, mechanism: 'unverified' },
    evidence: [
      { source, claim: 'package_present' },
      { source, claim: 'package_declares_binary', location: 'generic-cli' },
    ],
    warnings: [],
  };
}

function binarySurface(value = {}) {
  const identifier = value.identifier || 'generic-cli';
  return {
    surface_id: createSurfaceId({
      system: 'generic-system',
      type: 'cli',
      runtime: 'local',
      scope: value.scope || 'user',
      identifier,
    }),
    system: 'generic-system',
    type: 'cli',
    runtime: 'local',
    scope: value.scope || 'user',
    identifier,
    provenance: value.provenance || 'unverified',
    version: { value: null, state: 'unverified', evidence: [] },
    presence: { state: 'present', evidence: [{ source: 'path', claim: 'binary_resolved' }] },
    installation: { state: 'installed', evidence: [{ source: 'path', claim: 'binary_resolved' }] },
    configuration: { state: 'unverified', evidence: [] },
    authentication: { state: 'unverified', evidence: [] },
    operation: { state: 'unverified', evidence: [] },
    drift: { state: 'unverified', evidence: [] },
    probe_required: true,
    credential_reference: { present: false, mechanism: 'unverified' },
    evidence: [{ source: 'path', claim: 'binary_resolved', location: '$HOME/bin/generic-cli' }],
    warnings: ['binary_provenance_unverified'],
  };
}

function inventory(surfaces = [], options = {}) {
  const manager = options.manager || 'npm';
  return {
    surface_inventory: {
      schema_version: '1',
      snapshot: {
        source: 'recurring_inventory',
        captured_at: options.capturedAt || '2026-07-23T12:00:00.000Z',
        snapshot_ref: options.snapshotRef || `ephemeral:${options.id || 'snapshot'}`,
        persistence: 'none',
      },
      capture_mode: 'target_specific',
      target: 'generic-system',
      host: { os: 'linux', architecture: 'x64' },
      runtimes: {},
      sources_checked: [
        { source: 'path', status: 'checked' },
        { source: manager === 'npm' ? 'npm_global' : 'pipx', status: 'checked' },
      ],
      sources_skipped: options.sourcesSkipped || [],
      surfaces,
      facts: [],
      inferences: [],
      unverified: [],
      security: { secret_values_read: false, sensitive_sources_accessed: [] },
      quality_gate: {
        passed: options.qualityPassed !== false,
        failures: options.qualityPassed === false ? ['fixture_failure'] : [],
      },
    },
  };
}

function exactInventory(options = {}) {
  return inventory(
    [
      packageSurface({
        manager: options.manager,
        version: options.version,
        provenance: options.provenance,
        scope: options.scope,
      }),
      binarySurface({ scope: options.scope }),
    ],
    { manager: options.manager },
  );
}

function queueInventory(...values) {
  let index = 0;
  return () => structuredClone(values[Math.min(index++, values.length - 1)]);
}

function deps(inventoryFn, overrides = {}) {
  return {
    homeDir: HOME,
    projectRoot: PROJECT,
    pathValue: `${HOME}/bin${path.delimiter}${HOME}/.local/bin${path.delimiter}/usr/bin`,
    managerPaths: { npm: NPM_PATH, pipx: PIPX_PATH },
    pythonPath: '/usr/bin/python3',
    pipxBinDir: `${HOME}/.local/bin`,
    inventory: inventoryFn,
    ...overrides,
  };
}

function approval(planRef, overrides = {}) {
  return {
    authorized: true,
    approved_by: 'Nobel',
    approved_at: '2026-07-23T12:30:00.000Z',
    plan_ref: planRef,
    ...overrides,
  };
}

function planFor(req, before, overrides = {}) {
  return planInstallation(req, deps(queueInventory(before), overrides));
}

test('public plan refs and serialized outputs remain byte-equivalent to the pre-refactor baseline', () => {
  const install = planFor(request(), inventory());
  const noOp = planFor(request(), exactInventory());
  assert.equal(install.installation_plan.plan_ref, 'sha256:12bf99c89f35148122b1d31e3ee68f6a9985a9c94f74992d4cad9db651892a5e');
  assert.equal(noOp.installation_plan.plan_ref, 'sha256:0213f199eacc9beb0ba4a2c90fb7e6a162a435917321dc8bf5017a19c9e99967');
  assert.equal(crypto.createHash('sha256').update(JSON.stringify(install)).digest('hex'), '5773a60cc8faab446c9bb60b39deb4917e1477476672d9f4ff3c7e988d5480a3');
  assert.equal(crypto.createHash('sha256').update(JSON.stringify(noOp)).digest('hex'), 'a12b4baca62bf419ca645b5ac32af4d73317ee64e61f81d9376450363c850841');
});

test('C1: architecture decision other than CLI is rejected before inventory', () => {
  let inventoryCalls = 0;
  assert.throws(
    () =>
      planInstallation(
        request({ architecture_decision: { selected: 'mcp' } }),
        deps(() => {
          inventoryCalls += 1;
          return inventory();
        }),
      ),
    /architecture_decision.selected must be cli/,
  );
  assert.equal(inventoryCalls, 0);
});

test('C2: exact preexisting CLI produces no_op and executes no manager', () => {
  const req = request();
  const planned = planFor(req, exactInventory());
  assert.equal(planned.installation_plan.action, 'no_op');
  let runnerCalls = 0;
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(exactInventory(), exactInventory()), {
      runner: () => {
        runnerCalls += 1;
        return { code: 0, stdout: '', stderr: '' };
      },
    }),
  );
  assert.equal(output.cli_installation.installation_result, 'already_present');
  assert.equal(output.quality_gate.passed, true);
  assert.equal(runnerCalls, 0);
});

test('C3: absent authorized CLI with exact delta is installed through shell:false', () => {
  const req = request();
  const before = inventory();
  const planned = planFor(req, before);
  let received;
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before, exactInventory()), {
      runner: (command, args, policy) => {
        received = { command, args, policy };
        return { code: 0, stdout: 'installed', stderr: '' };
      },
    }),
  );
  assert.equal(output.cli_installation.installation_result, 'installed');
  assert.equal(output.delta_validation.passed, true);
  assert.equal(received.command, NPM_PATH);
  assert.equal(received.policy.shell, false);
});

test('C4: missing installation authorization blocks before manager execution', () => {
  const req = request();
  const before = inventory();
  const planned = planFor(req, before);
  let calls = 0;
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref, { authorized: false }),
    deps(queueInventory(before), {
      runner: () => {
        calls += 1;
        return { code: 0, stdout: '', stderr: '' };
      },
    }),
  );
  assert.equal(output.quality_gate.passed, false);
  assert.ok(output.quality_gate.failures.includes('installation_not_authorized'));
  assert.equal(calls, 0);
});

test('C5: unverified third-party provenance is rejected', () => {
  assert.throws(
    () =>
      validateRequest(
        request({
          approved_cli: {
            provenance: { state: 'unverified_candidate' },
          },
        }),
      ),
    /provenance must be proven/,
  );
});

test('C6: unavailable manager yields a governed blocked plan', () => {
  const output = planFor(request(), inventory(), {
    managerPaths: { npm: null, pipx: PIPX_PATH },
  });
  assert.equal(output.installation_plan.action, 'blocked');
  assert.ok(output.installation_plan.blockers.includes('package_manager_unavailable'));
  assert.equal(output.quality_gate.passed, true);
});

test('C7: manager zero without binary triggers safe rollback', () => {
  const req = request();
  const before = inventory();
  const partial = inventory([packageSurface()]);
  const planned = planFor(req, before);
  const calls = [];
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before, partial, inventory()), {
      runner: (command, args, policy) => {
        calls.push({ command, args, policy });
        return { code: 0, stdout: '', stderr: '' };
      },
    }),
  );
  assert.equal(output.cli_installation.installation_result, 'rolled_back');
  assert.equal(output.rollback.baseline_restored, true);
  assert.deepEqual(output.rollback.safety, {
    before_proved_absent: true,
    introduced_surface_identified: true,
    manager_ownership_proven: true,
    uninstall_cannot_remove_preexisting: true,
    rollback_argv_deterministic: true,
  });
  assert.equal(calls.length, 2);
});

test('C8: divergent installed version triggers rollback', () => {
  const req = request();
  const before = inventory();
  const divergent = exactInventory({ version: '9.9.9' });
  const planned = planFor(req, before);
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before, divergent, inventory()), {
      runner: () => ({ code: 0, stdout: '', stderr: '' }),
    }),
  );
  assert.equal(output.cli_installation.installation_result, 'rolled_back');
  assert.ok(
    output.delta_validation.discrepancies.includes(
      'package_version_mismatch:generic-cli-package',
    ),
  );
});

test('C9: preexisting binary with unknown provenance blocks overwrite and removal', () => {
  const output = planFor(request(), inventory([binarySurface()]));
  assert.equal(output.installation_plan.action, 'blocked');
  assert.ok(
    output.installation_plan.blockers.includes('preexisting_binary_provenance_unknown'),
  );
});

test('C10: npm outside user ownership cannot imply sudo or system install', () => {
  const output = planFor(request(), inventory(), {
    managerPaths: { npm: '/home/operator-other/bin/npm', pipx: PIPX_PATH },
  });
  assert.equal(output.installation_plan.action, 'blocked');
  assert.ok(output.installation_plan.blockers.includes('npm_user_scope_unproven'));
  assert.equal(output.installation_plan.privilege_required, false);
});

test('C11: pipx with bin directory outside PATH blocks without ensurepath', () => {
  const req = request({
    approved_cli: {
      provenance: {
        package_registry: 'pypi',
        package_name: 'generic-cli-package',
      },
      installation: { manager: 'pipx' },
    },
  });
  const output = planFor(req, inventory([], { manager: 'pipx' }), {
    pathValue: '/usr/bin',
  });
  assert.equal(output.installation_plan.action, 'blocked');
  assert.ok(output.installation_plan.blockers.includes('pipx_bin_not_on_path'));
  assert.equal(JSON.stringify(output).includes('ensurepath'), false);
});

test('C12: preexisting different version blocks rollback that could remove it', () => {
  const req = request();
  const before = exactInventory({ version: '0.9.0' });
  const planned = planFor(req, before);
  let calls = 0;
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before), {
      runner: () => {
        calls += 1;
        return { code: 0, stdout: '', stderr: '' };
      },
    }),
  );
  assert.equal(output.cli_installation.installation_result, 'blocked');
  assert.equal(output.rollback.attempted, false);
  assert.equal(calls, 0);
});

test('C13: authentication remains an incomplete operator handoff after install', () => {
  const req = request();
  const before = inventory();
  const planned = planFor(req, before);
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before, exactInventory()), {
      runner: () => ({ code: 0, stdout: '', stderr: '' }),
    }),
  );
  assert.equal(output.authentication_handoff.required, true);
  assert.equal(output.authentication_handoff.performed_by, 'operator');
  assert.equal(output.authentication_handoff.completed, false);
  assert.equal(output.validation_handoff.n2_authorized, false);
});

test('C14: generic official CLI fixture covers the future first case without hardcode', () => {
  const source = fs.readFileSync(path.join(__dirname, 'adicionar-cli.cjs'), 'utf8');
  assert.equal(source.toLowerCase().includes('notion'), false);
  assert.equal(source.toLowerCase().includes('ntn'), false);
  const output = planFor(request(), inventory());
  assert.equal(output.installation_plan.action, 'install');
});

test('plan_ref is stable when only inventory timestamp changes', () => {
  const req = request();
  const first = planFor(req, inventory([], { capturedAt: '2026-01-01T00:00:00.000Z' }));
  const second = planFor(req, inventory([], { capturedAt: '2027-01-01T00:00:00.000Z' }));
  assert.equal(first.installation_plan.plan_ref, second.installation_plan.plan_ref);
});

test('changing version changes plan_ref', () => {
  const first = planFor(request(), inventory());
  const second = planFor(
    request({ approved_cli: { version: { value: '1.2.4' } } }),
    inventory(),
  );
  assert.notEqual(first.installation_plan.plan_ref, second.installation_plan.plan_ref);
});

test('changing argv changes plan_ref', () => {
  const req = validateRequest(request());
  const before = inventory().surface_inventory;
  const { plan } = buildPlan(req, before, deps(queueInventory(inventory())));
  const changed = structuredClone(plan);
  changed.argv.push('--unexpected');
  assert.notEqual(computePlanRef(plan), computePlanRef(changed));
});

test('approval for an old plan is blocked after request changes', () => {
  const before = inventory();
  const oldPlan = planFor(request(), before);
  let calls = 0;
  const output = executeInstallation(
    request({ approved_cli: { version: { value: '1.2.4' } } }),
    approval(oldPlan.installation_plan.plan_ref),
    deps(queueInventory(before), {
      runner: () => {
        calls += 1;
        return { code: 0, stdout: '', stderr: '' };
      },
    }),
  );
  assert.ok(output.quality_gate.failures.includes('approval_plan_ref_mismatch'));
  assert.equal(calls, 0);
});

test('malicious package names and arbitrary command fields are rejected', () => {
  assert.throws(
    () =>
      validateRequest(
        request({
          approved_cli: {
            package_names: ['pkg;touch-pwned'],
            provenance: { package_name: 'pkg;touch-pwned' },
          },
        }),
      ),
    /package name is invalid|contains an invalid value/,
  );
  const unsafe = request();
  unsafe.command = 'npm install something';
  assert.throws(() => validateRequest(unsafe), /request.command is forbidden/);
});

test('floating package versions are rejected even when policy claims exact_pin', () => {
  assert.throws(
    () =>
      validateRequest(
        request({
          approved_cli: {
            version: { value: '1.x' },
          },
        }),
      ),
    /version must be an exact non-floating value/,
  );
});

test('required lifecycle scripts without review evidence are blocked', () => {
  assert.throws(
    () =>
      validateRequest(
        request({
          approved_cli: {
            installation: {
              lifecycle_scripts: {
                required: true,
                state: 'reviewed_and_authorized',
                evidence: [],
              },
            },
          },
        }),
      ),
    /review evidence is required/,
  );
});

test('npm disables lifecycle scripts when they are not required', () => {
  const output = planFor(request(), inventory());
  assert.ok(output.installation_plan.argv.includes('--ignore-scripts'));
  assert.equal(output.installation_plan.argv.includes('npx'), false);
});

test('pipx adapter uses an exact pin and never invokes ensurepath', () => {
  const req = request({
    approved_cli: {
      provenance: {
        package_registry: 'pypi',
        package_name: 'generic-cli-package',
      },
      installation: { manager: 'pipx' },
    },
  });
  const output = planFor(req, inventory([], { manager: 'pipx' }));
  assert.ok(output.installation_plan.argv.includes('generic-cli-package==1.2.3'));
  assert.equal(output.installation_plan.argv.includes('ensurepath'), false);
});

test('incomplete rollback fails the quality gate with unsafe residual state', () => {
  const req = request();
  const before = inventory();
  const partial = inventory([packageSurface()]);
  const planned = planFor(req, before);
  let call = 0;
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before, partial, partial), {
      runner: () => {
        call += 1;
        return call === 1
          ? { code: 0, stdout: '', stderr: '' }
          : { code: 1, stdout: '', stderr: 'rollback failed' };
      },
    }),
  );
  assert.equal(output.quality_gate.passed, false);
  assert.equal(output.cli_installation.implementation_state, 'unsafe_residual_state');
  assert.equal(output.rollback.baseline_restored, false);
});

test('failed install with no observed change is reported honestly without rollback', () => {
  const req = request();
  const before = inventory();
  const planned = planFor(req, before);
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before, inventory()), {
      runner: () => ({ code: 1, stdout: '', stderr: 'install failed' }),
    }),
  );
  assert.equal(output.cli_installation.installation_result, 'failed');
  assert.equal(output.rollback.attempted, false);
  assert.equal(output.quality_gate.passed, true);
});

test('logs are bounded and redact long sensitive values', () => {
  const req = request();
  const before = inventory();
  const planned = planFor(req, before);
  const sensitive = 's'.repeat(80);
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before, exactInventory()), {
      runner: () => ({
        code: 0,
        stdout: `installed ${sensitive}`,
        stderr: '',
      }),
    }),
  );
  assert.equal(JSON.stringify(output).includes(sensitive), false);
  assert.ok(output.execution.stdout_summary.includes('[REDACTED]'));
});

test('installed output does not promote authentication or operation', () => {
  const req = request();
  const before = inventory();
  const planned = planFor(req, before);
  const output = executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before, exactInventory()), {
      runner: () => ({ code: 0, stdout: '', stderr: '' }),
    }),
  );
  for (const surface of output.inventory_after.relevant_surfaces) {
    assert.notEqual(surface.authentication.state, 'authenticated');
    assert.notEqual(surface.operation.state, 'operational');
  }
});

test('invalid CLI arguments fail closed', () => {
  assert.throws(() => parseCliArgs([]), /subcommand must be plan or execute/);
  assert.throws(() => parseCliArgs(['plan']), /--request is required/);
  assert.throws(
    () => parseCliArgs(['plan', '--request', 'request.json', '--approval', 'approval.json']),
    /--approval is not valid for plan/,
  );
  assert.throws(
    () => parseCliArgs(['execute', '--request', 'request.json']),
    /--approval is required/,
  );
});

test('all manager calls are injected and no real manager is executed', () => {
  const req = request();
  const before = inventory();
  const planned = planFor(req, before);
  const commands = [];
  executeInstallation(
    req,
    approval(planned.installation_plan.plan_ref),
    deps(queueInventory(before, exactInventory()), {
      runner: (command, args, policy) => {
        commands.push({ command, args, policy });
        return { code: 0, stdout: '', stderr: '' };
      },
    }),
  );
  assert.deepEqual(commands.map((item) => item.command), [NPM_PATH]);
  assert.ok(commands.every((item) => item.policy.shell === false));
});
