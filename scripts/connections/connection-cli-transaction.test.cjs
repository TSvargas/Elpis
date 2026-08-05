'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');

const {
  ContractError,
  baselineAbsent,
  buildExactInstallArgv,
  buildLocalRestoreArgv,
  buildUninstallArgv,
  executeArgv,
  rejectUnsafeInput,
  sanitizeForOutput,
  snapshotInstalledState,
  validateExactInstallationDelta,
} = require('./connection-cli-transaction.cjs');

const identity = {
  system: 'generic-system',
  packageNames: ['generic-package'],
  binaryNames: ['generic-cli'],
  manager: 'npm',
  scope: 'user',
  version: '1.2.3',
};

function normalize(value) {
  return String(value).toLowerCase();
}

function inventory(surfaces = []) {
  return {
    snapshot: { snapshot_ref: 'ephemeral:fixture' },
    surfaces,
    quality_gate: { passed: true, failures: [] },
  };
}

function exactSurfaces() {
  return [
    {
      system: 'generic-system',
      identifier: 'generic-package',
      type: 'cli',
      scope: 'user',
      provenance: 'npm_global',
      version: { state: 'proven', value: '1.2.3' },
      installation: { state: 'installed' },
      evidence: [{ source: 'npm_global' }],
    },
    {
      system: 'generic-system',
      identifier: 'generic-cli',
      type: 'cli',
      scope: 'user',
      presence: { state: 'present' },
      installation: { state: 'installed' },
      evidence: [{ source: 'path' }],
    },
  ];
}

test('builds the existing exact npm and pipx argv without update semantics', () => {
  const npm = {
    manager: 'npm',
    managerPath: '$HOME/bin/npm',
    packageName: 'generic-package',
    version: '1.2.3',
    lifecycleScripts: { state: 'disabled' },
  };
  assert.deepEqual(buildExactInstallArgv(npm), [
    '$HOME/bin/npm', 'install', '--global', 'generic-package@1.2.3',
    '--no-audit', '--no-fund', '--ignore-scripts',
  ]);
  assert.deepEqual(buildUninstallArgv(npm), [
    '$HOME/bin/npm', 'uninstall', '--global', 'generic-package',
    '--no-audit', '--no-fund', '--ignore-scripts',
  ]);
  assert.deepEqual(buildExactInstallArgv({ ...npm, manager: 'pipx', managerPath: '/usr/bin/pipx' }), [
    '/usr/bin/pipx', 'install', 'generic-package==1.2.3',
  ]);
  assert.deepEqual(buildUninstallArgv({ ...npm, manager: 'pipx', managerPath: '/usr/bin/pipx' }), [
    '/usr/bin/pipx', 'uninstall', 'generic-package',
  ]);
  assert.throws(
    () => buildExactInstallArgv({ ...npm, manager: 'unsupported' }),
    (error) => error instanceof ContractError && error.code === 'MANAGER_NOT_ALLOWLISTED',
  );
});

test('builds deterministic npm restore argv only from a local source', () => {
  assert.deepEqual(buildLocalRestoreArgv({
    manager: 'npm',
    managerPath: '$HOME/bin/npm',
    sourceRef: '$HOME/cache/generic-package-1.2.3.tgz',
  }), [
    '$HOME/bin/npm', 'install', '--global', '$HOME/cache/generic-package-1.2.3.tgz',
    '--no-audit', '--no-fund', '--ignore-scripts',
  ]);
  assert.throws(
    () => buildLocalRestoreArgv({ manager: 'pipx', managerPath: '/usr/bin/pipx', sourceRef: '/tmp/pkg.whl' }),
    (error) => error instanceof ContractError && error.code === 'RESTORE_MANAGER_UNSUPPORTED',
  );
  assert.throws(
    () => buildLocalRestoreArgv({ manager: 'npm', managerPath: '/usr/bin/npm', sourceRef: 'https://registry.invalid/pkg.tgz' }),
    (error) => error instanceof ContractError && error.code === 'LOCAL_RESTORE_SOURCE_REQUIRED',
  );
});

test('executes only through an injected runner with shell disabled', () => {
  let observed;
  const result = executeArgv(
    ['$HOME/bin/npm', '--version'],
    {
      runner: (command, args, policy) => {
        observed = { command, args, policy };
        return { code: 0, stdout: '1.2.3', stderr: '' };
      },
      pathValue: '/home/operator/bin',
    },
    { homeDir: '/home/operator' },
  );
  assert.equal(result.code, 0);
  assert.equal(observed.command, '/home/operator/bin/npm');
  assert.deepEqual(observed.args, ['--version']);
  assert.equal(observed.policy.shell, false);
});

test('snapshots and verifies the exact installed state without mutating inventory', () => {
  const current = inventory(exactSurfaces());
  const before = structuredClone(current);
  const snapshot = snapshotInstalledState(current, identity, normalize);
  assert.match(snapshot.fingerprint, /^sha256:[0-9a-f]{64}$/);
  assert.equal(snapshot.surfaces.length, 2);
  assert.equal(validateExactInstallationDelta(current, identity, normalize).passed, true);
  assert.equal(baselineAbsent(inventory(), identity, normalize), true);
  assert.deepEqual(current, before);
});

test('reports exact-version drift and blocks secret-shaped input', () => {
  const surfaces = exactSurfaces();
  surfaces[0].version.value = '1.2.2';
  assert.deepEqual(
    validateExactInstallationDelta(inventory(surfaces), identity, normalize).discrepancies,
    ['package_version_mismatch:generic-package'],
  );
  assert.throws(
    () => rejectUnsafeInput({ api_key: 'literal' }),
    (error) => error instanceof ContractError && error.code === 'SECRET_INPUT_FORBIDDEN',
  );
  assert.deepEqual(
    sanitizeForOutput({ token: 'literal', message: '/home/operator/result' }, { homeDir: '/home/operator' }),
    { token: '[REDACTED]', message: '$HOME/result' },
  );
});
