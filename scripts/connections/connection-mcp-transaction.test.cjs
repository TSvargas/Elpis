'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  ContractError,
  assertNoLiteralSecret,
  compareTargetConfiguration,
  executeTargetTransaction,
  fingerprint,
  prepareTargetMutation,
  readTarget,
  resolveConfigTargets,
  sameFingerprint,
  sanitizeErrorMessage,
  snapshotRef,
} = require('./connection-mcp-transaction.cjs');

function fixture(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'connection-mcp-transaction-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const claude = path.join(root, 'claude.json');
  const codex = path.join(root, 'config.toml');
  fs.writeFileSync(claude, '{\n  "unrelated": true\n}\n', { mode: 0o640 });
  fs.writeFileSync(codex, 'model = "fixture"\n', { mode: 0o600 });
  const targets = resolveConfigTargets(
    ['claude-code', 'codex'],
    { 'claude-code': claude, codex },
    { projectRoot: root, homeDir: path.join(root, 'home') },
    { pathNormalizer: (file) => `$FIXTURE/${path.basename(file)}` },
  );
  return { root, claude, codex, targets };
}

test('reads targets, preserves mode and classifies absent/equivalent/divergent', (t) => {
  const fx = fixture(t);
  const state = readTarget(fx.targets[0]);
  const expected = { type: 'stdio', command: 'fixture-mcp', args: ['--stdio'] };
  const absent = compareTargetConfiguration(state, 'fixture-server', expected);
  assert.equal(absent.comparison, 'absent');
  fs.writeFileSync(fx.claude, absent.afterBytes, { mode: state.mode });
  const configured = readTarget(fx.targets[0]);
  assert.equal(configured.mode, 0o640);
  assert.equal(compareTargetConfiguration(configured, 'fixture-server', expected).comparison, 'equivalent');
  assert.equal(compareTargetConfiguration(configured, 'fixture-server', { ...expected, args: [] }).comparison, 'divergent');
  assert.match(snapshotRef([configured], fingerprint), /^sha256:[0-9a-f]{64}$/);
});

test('prepares replacement bytes for existing JSON and TOML targets', (t) => {
  const fx = fixture(t);
  const initial = { command: 'legacy-runner', args: ['fixture-server'] };
  const desired = { command: 'fixture-mcp', args: ['--stdio'] };
  const states = fx.targets.map((target) => readTarget(target));
  const additions = states.map((state) => compareTargetConfiguration(state, 'fixture-server', initial));
  fs.writeFileSync(fx.claude, additions[0].afterBytes, { mode: states[0].mode });
  fs.writeFileSync(fx.codex, additions[1].afterBytes, { mode: states[1].mode });
  const configured = fx.targets.map((target) => readTarget(target));
  for (const state of configured) {
    const mutation = prepareTargetMutation(state, 'fixture-server', desired, { allowReplace: true });
    assert.equal(mutation.comparison, 'divergent');
    assert.equal(mutation.blocker, null);
    assert(Buffer.isBuffer(mutation.afterBytes));
    const temporary = `${state.path}.replacement`;
    fs.writeFileSync(temporary, mutation.afterBytes, { mode: state.mode });
    const replacementState = readTarget({ ...state, path: temporary });
    assert.equal(compareTargetConfiguration(replacementState, 'fixture-server', desired).comparison, 'equivalent');
    fs.unlinkSync(temporary);
  }
});

test('rolls back all changed targets byte-for-byte when a later write fails', (t) => {
  const fx = fixture(t);
  const states = fx.targets.map((target) => readTarget(target));
  const before = states.map((state) => ({ bytes: state.bytes, mode: state.mode }));
  const expected = { command: 'fixture-mcp', args: ['--stdio'] };
  const mutations = states.map((state) => ({
    afterBytes: compareTargetConfiguration(state, 'fixture-server', expected).afterBytes,
  }));
  const transaction = executeTargetTransaction(states, mutations, {
    atomicWriter: (state, bytes, mode, write) => {
      if (state.runtime === 'codex') throw new Error('fixture write failure');
      write();
    },
    verifyTarget: (after) =>
      compareTargetConfiguration(after, 'fixture-server', expected).comparison === 'equivalent',
  });
  assert.equal(transaction.completed, false);
  assert.equal(transaction.rollback.attempted, true);
  assert.equal(transaction.rollback.complete, true);
  for (let index = 0; index < states.length; index += 1) {
    const restored = readTarget(states[index]);
    assert.equal(sameFingerprint(restored, states[index]), true);
    assert.deepEqual(restored.bytes, before[index].bytes);
    assert.equal(restored.mode, before[index].mode);
  }
});

test('detects TOCTOU before write and performs no rollback when nothing changed', (t) => {
  const fx = fixture(t);
  const state = readTarget(fx.targets[0]);
  const expected = { type: 'stdio', command: 'fixture-mcp', args: [] };
  const mutation = compareTargetConfiguration(state, 'fixture-server', expected);
  const transaction = executeTargetTransaction([state], [{ afterBytes: mutation.afterBytes }], {
    beforeWrite: () => fs.appendFileSync(fx.claude, ' '),
    verifyTarget: () => true,
  });
  assert.equal(transaction.completed, false);
  assert.equal(transaction.error.code, 'CONFIG_TARGET_DIGEST_MISMATCH');
  assert.equal(transaction.rollback.attempted, false);
});

test('rejects literal secrets and sanitizes error output', () => {
  assert.throws(
    () => assertNoLiteralSecret('Bearer literal-value', 'field'),
    (error) => error instanceof ContractError && error.code === 'SECRET_INPUT_FORBIDDEN',
  );
  assert.throws(
    () => resolveConfigTargets(
      ['unsupported'],
      { unsupported: '/tmp/fixture' },
      { projectRoot: '/tmp', homeDir: '/home/operator' },
    ),
    (error) => error instanceof ContractError && error.code === 'UNSUPPORTED_RUNTIME',
  );
  assert.equal(sanitizeErrorMessage('line one\nline two'), 'line one line two');
});
