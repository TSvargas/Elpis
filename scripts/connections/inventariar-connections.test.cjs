'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  collectInventory,
  createSurfaceId,
  normalizeCandidateIdentifiers,
  normalizeOptions,
  parseArgs,
  runN1Probe,
} = require('./inventariar-connections.cjs');

function writeJson(file, value) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, `${JSON.stringify(value, null, 2)}\n`);
}

function writeText(file, value) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, value);
}

function executable(file) {
  writeText(file, '#!/bin/sh\nexit 0\n');
  fs.chmodSync(file, 0o755);
}

function exactEvidence(executableIdentifier = 'notion-mcp') {
  return {
    state: 'installed_exact',
    executable_identifier: executableIdentifier,
    exact_version: '1.2.3',
    manager_or_origin: 'fixture-manager',
    identity_digest: `sha256:${'b'.repeat(64)}`,
    receipt_ref: `receipt:${executableIdentifier}:1.2.3`,
  };
}

function createFixture() {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'connection-inventory-'));
  const homeDir = path.join(root, 'private-user-home');
  const projectRoot = path.join(root, 'project');
  const binRoot = path.join(root, 'bin');
  const npmGlobalRoot = path.join(root, 'npm-global');
  const pipxRoot = path.join(root, 'pipx');
  const dpkgStatusPath = path.join(root, 'dpkg-status');
  const claudeConfigPath = path.join(homeDir, '.claude.json');
  const codexConfigPath = path.join(homeDir, '.codex', 'config.toml');

  for (const directory of [homeDir, projectRoot, binRoot, npmGlobalRoot]) {
    fs.mkdirSync(directory, { recursive: true });
  }
  writeJson(path.join(projectRoot, 'package.json'), {
    name: 'fixture-project',
    version: '1.0.0',
  });

  return {
    root,
    homeDir,
    projectRoot,
    binRoot,
    npmGlobalRoot,
    pipxRoot,
    dpkgStatusPath,
    claudeConfigPath,
    codexConfigPath,
    cleanup() {
      fs.rmSync(root, { recursive: true, force: true });
    },
    overrides(extra = {}) {
      return {
        homeDir,
        projectRoot,
        pathValue: binRoot,
        npmGlobalRoot,
        pipxRoot,
        dpkgStatusPath,
        claudeConfigPath,
        codexConfigPath,
        username: 'private-user',
        hostname: 'private-host',
        now: () => '2026-07-23T12:00:00.000Z',
        platform: 'linux',
        arch: 'x64',
        ...extra,
      };
    },
  };
}

function inventory(fixture, options = {}, overrides = {}) {
  return collectInventory(
    {
      target: 'notion',
      mode: 'target_specific',
      probeLevel: 'n0',
      format: 'json',
      projectRoot: fixture.projectRoot,
      ...options,
    },
    fixture.overrides(overrides),
  ).surface_inventory;
}

function withFixture(name, fn) {
  test(name, () => {
    const fixture = createFixture();
    try {
      fn(fixture);
    } finally {
      fixture.cleanup();
    }
  });
}

withFixture('I1: empty inventory is valid', (fixture) => {
  const result = inventory(fixture);
  assert.equal(result.surfaces.length, 0);
  assert.deepEqual(result.quality_gate.failures, []);
});

withFixture('I2: CLI on PATH proves presence and installation only', (fixture) => {
  executable(path.join(fixture.binRoot, 'ntn'));
  const result = inventory(fixture);
  const cli = result.surfaces.find((surface) => surface.identifier === 'ntn');
  assert.equal(cli.presence.state, 'present');
  assert.equal(cli.installation.state, 'installed');
  assert.equal(cli.authentication.state, 'unverified');
  assert.equal(cli.operation.state, 'unverified');
  assert.equal(JSON.stringify(result).includes('[CIRCULAR]'), false);
  assert.ok(
    result.unverified.some(
      (item) =>
        item.surface_id === cli.surface_id &&
        item.fields.includes('authentication') &&
        item.fields.includes('operation'),
    ),
  );
});

withFixture('I3: MCP config reference does not prove operation', (fixture) => {
  writeJson(fixture.claudeConfigPath, {
    projects: {
      [fixture.projectRoot]: {
        mcpServers: {
          notion: { command: 'notion-mcp' },
        },
      },
    },
  });
  const result = inventory(fixture);
  const mcp = result.surfaces.find((surface) => surface.type === 'mcp');
  assert.equal(mcp.presence.state, 'present');
  assert.equal(mcp.configuration.state, 'configured');
  assert.equal(mcp.authentication.state, 'unverified');
  assert.equal(mcp.operation.state, 'unverified');
});

withFixture('I4: hosted MCP uses not_applicable installation', (fixture) => {
  writeJson(fixture.claudeConfigPath, {
    mcpServers: {
      notion: { type: 'http', url: 'https://example.invalid/mcp' },
    },
  });
  const result = inventory(fixture);
  const mcp = result.surfaces.find((surface) => surface.type === 'mcp');
  assert.equal(mcp.scope, 'hosted');
  assert.equal(mcp.installation.state, 'not_applicable');
  assert.equal(mcp.operation.state, 'unverified');
});

withFixture('I5: global package without PATH binary records degradation', (fixture) => {
  writeJson(path.join(fixture.npmGlobalRoot, 'notion-cli', 'package.json'), {
    name: 'notion-cli',
    version: '2.0.0',
    bin: { ntn: 'bin/ntn.js' },
  });
  const result = inventory(fixture);
  const pkg = result.surfaces.find((surface) => surface.provenance === 'npm_global');
  assert.equal(pkg.installation.state, 'installed');
  assert.equal(pkg.operation.state, 'degraded');
  assert.ok(pkg.warnings.includes('global_package_binary_not_on_path'));
});

withFixture('I6: PATH binary without provenance remains unverified', (fixture) => {
  executable(path.join(fixture.binRoot, 'ntn'));
  const result = inventory(fixture);
  const cli = result.surfaces.find((surface) => surface.identifier === 'ntn');
  assert.equal(cli.provenance, 'unverified');
  assert.ok(cli.warnings.includes('binary_provenance_unverified'));
});

withFixture('I7: credential reference is recorded without its value', (fixture) => {
  const secret = 'notion-secret-value-that-must-never-appear';
  writeJson(fixture.claudeConfigPath, {
    projects: {
      [fixture.projectRoot]: {
        mcpServers: {
          notion: {
            command: 'notion-mcp',
            env: { NOTION_TOKEN: secret },
          },
        },
      },
    },
  });
  const output = collectInventory(
    {
      target: 'notion',
      mode: 'target_specific',
      probeLevel: 'n0',
      format: 'json',
      projectRoot: fixture.projectRoot,
    },
    fixture.overrides(),
  );
  const serialized = JSON.stringify(output);
  const mcp = output.surface_inventory.surfaces.find((surface) => surface.type === 'mcp');
  assert.equal(mcp.credential_reference.present, true);
  assert.equal(mcp.credential_reference.mechanism, 'environment_variable');
  assert.deepEqual(mcp.credential_reference.reference_names, ['NOTION_TOKEN']);
  assert.equal(serialized.includes(secret), false);
});

test('I8: N1 side effect is fail-closed', () => {
  const result = runN1Probe('gh', {
    runner: () => ({
      code: 0,
      stdout: 'gh version 1',
      stderr: '',
      sideEffectDetected: true,
    }),
    timeoutMs: 100,
    context: { homeDir: '/home/private', projectRoot: '/project' },
  });
  assert.deepEqual(result, { status: 'skipped', warning: 'n1_side_effect_detected' });
});

withFixture('I9: Claude and Codex bindings remain distinct', (fixture) => {
  writeJson(fixture.claudeConfigPath, {
    mcpServers: {
      notion: { type: 'http', url: 'https://example.invalid/mcp' },
    },
  });
  writeText(
    fixture.codexConfigPath,
    '[plugins."notion@openai-curated"]\nenabled = true\n',
  );
  const result = inventory(fixture);
  const runtimes = new Set(result.surfaces.map((surface) => surface.runtime));
  assert.ok(runtimes.has('claude-code'));
  assert.ok(runtimes.has('codex'));
  assert.equal(new Set(result.surfaces.map((surface) => surface.surface_id)).size, 2);
});

withFixture('I10: target-specific Notion excludes unrelated GitHub records', (fixture) => {
  writeJson(fixture.claudeConfigPath, {
    mcpServers: {
      notion: { command: 'notion-mcp' },
      github: { command: 'github-mcp' },
    },
  });
  const result = inventory(fixture);
  assert.ok(result.surfaces.length > 0);
  assert.ok(result.surfaces.every((surface) => surface.system === 'notion'));
  assert.equal(JSON.stringify(result).includes('github'), false);
});

withFixture('secret values and personal paths are sanitized globally', (fixture) => {
  const secret = 'super-private-token-value';
  writeJson(fixture.claudeConfigPath, {
    mcpServers: {
      notion: {
        command: path.join(fixture.homeDir, 'bin', 'notion'),
        api_key: secret,
      },
    },
  });
  const result = inventory(fixture);
  const serialized = JSON.stringify(result);
  assert.equal(serialized.includes(secret), false);
  assert.equal(serialized.includes(fixture.homeDir), false);
  assert.equal(serialized.includes('private-user'), false);
  assert.equal(result.security.secret_values_read, false);
});

test('surface_id is stable and normalized', () => {
  const input = {
    system: 'Notion',
    type: 'MCP',
    runtime: 'Claude Code',
    scope: 'User',
    identifier: 'Claude AI Notion',
  };
  assert.equal(
    createSurfaceId(input),
    'notion:mcp:claude-code:user:claude-ai-notion',
  );
  assert.equal(createSurfaceId(input), createSurfaceId({ ...input }));
});

withFixture('snapshot_ref does not depend on timestamp', (fixture) => {
  executable(path.join(fixture.binRoot, 'ntn'));
  const first = inventory(fixture, {}, {
    now: () => '2026-07-23T12:00:00.000Z',
  });
  const second = inventory(fixture, {}, {
    now: () => '2027-01-01T00:00:00.000Z',
  });
  assert.notEqual(first.snapshot.captured_at, second.snapshot.captured_at);
  assert.equal(first.snapshot.snapshot_ref, second.snapshot.snapshot_ref);
});

withFixture('N0 never executes a binary', (fixture) => {
  executable(path.join(fixture.binRoot, 'ntn'));
  let calls = 0;
  inventory(fixture, { probeLevel: 'n0' }, {
    runner: () => {
      calls += 1;
      return { code: 0, stdout: 'unexpected', stderr: '' };
    },
  });
  assert.equal(calls, 0);
});

test('N1 rejects an adapter that is not allowlisted', () => {
  let calls = 0;
  const result = runN1Probe('ntn', {
    runner: () => {
      calls += 1;
      return { code: 0, stdout: 'version', stderr: '' };
    },
    timeoutMs: 100,
    context: {},
  });
  assert.equal(result.status, 'skipped');
  assert.equal(result.warning, 'n1_adapter_not_allowlisted');
  assert.equal(calls, 0);
});

test('remote runners are forbidden before execution', () => {
  let calls = 0;
  for (const runner of ['npx', 'npm-exec', 'pnpm-dlx', 'yarn-dlx', 'bunx', 'uvx']) {
    const result = runN1Probe(runner, {
      runner: () => {
        calls += 1;
        return { code: 0, stdout: '', stderr: '' };
      },
      timeoutMs: 100,
      context: {},
    });
    assert.equal(result.warning, 'remote_runner_forbidden');
  }
  assert.equal(calls, 0);
});

test('N1 allowlisted runner enforces policy metadata', () => {
  let received;
  const result = runN1Probe('gh', {
    runner: (command, args, policy) => {
      received = { command, args, policy };
      return { code: 0, stdout: 'gh version 2.0.0', stderr: '' };
    },
    timeoutMs: 250,
    context: {},
  });
  assert.equal(result.status, 'checked');
  assert.equal(received.command, 'gh');
  assert.deepEqual(received.args, ['--version']);
  assert.deepEqual(received.policy, {
    timeout: 250,
    networkExpected: false,
    installationPossible: false,
  });
  assert.equal(result.stdout_sanitized, true);
  assert.equal(result.stderr_sanitized, true);
  assert.equal(result.timeout_enforced, true);
});

test('defaults are target-specific, N0, JSON-only, and N2 is rejected', () => {
  const defaults = normalizeOptions({ target: 'notion' });
  assert.equal(defaults.mode, 'target_specific');
  assert.equal(defaults.probeLevel, 'n0');
  assert.equal(defaults.format, 'json');
  assert.throws(
    () => normalizeOptions({ target: 'notion', probeLevel: 'n2' }),
    /invalid probe level/,
  );
});

test('invalid CLI parameters fail before collection', () => {
  assert.throws(() => parseArgs(['--mode', 'target_specific']), /target is required/);
  assert.throws(() => parseArgs(['--target', 'notion', '--format', 'yaml']), /invalid format/);
  assert.throws(() => parseArgs(['--target', 'notion', '--unknown', 'x']), /unknown option/);
});

withFixture('primary output is valid JSON with only surface_inventory schema', (fixture) => {
  const output = collectInventory(
    {
      target: 'notion',
      mode: 'target_specific',
      probeLevel: 'n0',
      format: 'json',
      projectRoot: fixture.projectRoot,
    },
    fixture.overrides(),
  );
  const parsed = JSON.parse(JSON.stringify(output));
  assert.deepEqual(Object.keys(parsed), ['surface_inventory']);
  assert.equal(parsed.connection_inventory, undefined);
  assert.equal(parsed.surface_inventory.schema_version, '2');
  assert.equal(parsed.surface_inventory.snapshot.persistence, 'none');
});

withFixture('full mode remains bounded to plausible Connection packages', (fixture) => {
  writeJson(path.join(fixture.npmGlobalRoot, 'generic-build-tool', 'package.json'), {
    name: 'generic-build-tool',
    version: '1.0.0',
  });
  writeJson(path.join(fixture.npmGlobalRoot, 'notion-mcp', 'package.json'), {
    name: 'notion-mcp',
    version: '1.0.0',
  });
  const result = inventory(
    fixture,
    { target: null, mode: 'full' },
  );
  const serialized = JSON.stringify(result);
  assert.equal(serialized.includes('generic-build-tool'), false);
  assert.equal(serialized.includes('notion-mcp'), true);
});

withFixture('collector deadline skips remaining sources explicitly', (fixture) => {
  let tick = 0;
  const result = inventory(
    fixture,
    { target: null, mode: 'full', timeoutMs: 50 },
    {
      clock: () => {
        tick += 100;
        return tick;
      },
    },
  );
  assert.ok(
    result.sources_skipped.some((source) => source.source === 'inventory_deadline'),
  );
  assert.equal(result.quality_gate.passed, true);
});

withFixture('I11: explicit candidate identifiers take precedence over hardcoded aliases', (fixture) => {
  executable(path.join(fixture.binRoot, 'ntn'));
  executable(path.join(fixture.binRoot, 'acme-tool'));
  const result = inventory(fixture, {
    candidateIdentifiers: {
      canonical_name: 'acme-tool',
      binary_names: ['acme-tool'],
      package_names: { npm: [], pipx: [] },
    },
  });
  assert.deepEqual(result.surfaces.map((surface) => surface.identifier), ['acme-tool']);
  assert.ok(result.surfaces.every((surface) => surface.system === 'notion'));
});

withFixture('I12: approved package and binary are correlated without promoting provenance', (fixture) => {
  writeJson(path.join(fixture.npmGlobalRoot, 'acme-cli', 'package.json'), {
    name: 'acme-cli',
    version: '3.4.5',
    bin: { 'acme-tool': 'bin/acme.js' },
  });
  executable(path.join(fixture.binRoot, 'acme-tool'));
  const result = inventory(fixture, {
    target: 'acme-system',
    candidateIdentifiers: {
      canonical_name: 'acme-tool',
      binary_names: ['acme-tool'],
      package_names: { npm: ['acme-cli'], pipx: [] },
    },
  });
  const pkg = result.surfaces.find((surface) => surface.identifier === 'acme-cli');
  const binary = result.surfaces.find((surface) => surface.identifier === 'acme-tool');
  assert.equal(pkg.version.value, '3.4.5');
  assert.ok(
    pkg.evidence.some(
      (item) => item.claim === 'package_declares_binary' && item.location === 'acme-tool',
    ),
  );
  assert.equal(binary.provenance, 'unverified');
  assert.equal(binary.operation.state, 'unverified');
});

withFixture('I13: target without internal aliases is discoverable from explicit identifiers', (fixture) => {
  executable(path.join(fixture.binRoot, 'generic-cli'));
  const result = inventory(fixture, {
    target: 'generic-system',
    candidateIdentifiers: {
      canonical_name: 'generic-cli',
      binary_names: ['generic-cli'],
      package_names: { npm: [], pipx: [] },
    },
  });
  assert.equal(result.surfaces.length, 1);
  assert.equal(result.surfaces[0].system, 'generic-system');
  assert.equal(result.surfaces[0].identifier, 'generic-cli');
});

test('I14: malicious or unsupported candidate identifiers are rejected', () => {
  assert.throws(
    () => normalizeCandidateIdentifiers({ binary_names: ['tool;touch-pwned'] }),
    /invalid candidate binary_name/,
  );
  assert.throws(
    () =>
      normalizeCandidateIdentifiers({
        package_names: { npm: ['valid-package'], apt: ['other-package'] },
      }),
    /unsupported candidate package manager/,
  );
  assert.throws(
    () => parseArgs(['--target', 'system', '--candidate-package', 'npm:pkg && bad']),
    /invalid candidate npm_package/,
  );
});

withFixture('I15: candidate identifiers never execute a binary or network runner in N0', (fixture) => {
  executable(path.join(fixture.binRoot, 'generic-cli'));
  let calls = 0;
  const result = inventory(
    fixture,
    {
      target: 'generic-system',
      probeLevel: 'n0',
      candidateIdentifiers: {
        canonical_name: 'generic-cli',
        binary_names: ['generic-cli'],
        package_names: { npm: ['generic-package'], pipx: [] },
      },
    },
    {
      runner: () => {
        calls += 1;
        return { code: 0, stdout: '', stderr: '' };
      },
    },
  );
  assert.deepEqual(result.quality_gate.failures, []);
  assert.equal(calls, 0);
});

withFixture('I16: pipx metadata proves the exact managed package version', (fixture) => {
  const venv = path.join(fixture.pipxRoot, 'generic-cli');
  writeJson(path.join(venv, 'pipx_metadata.json'), {
    main_package: {
      package: 'generic-cli',
      package_version: '1.2.3',
    },
  });
  const result = inventory(fixture, {
    target: 'generic-system',
    candidateIdentifiers: {
      canonical_name: 'generic-cli',
      binary_names: ['generic-cli'],
      package_names: { npm: [], pipx: ['generic-cli'] },
    },
  });
  const surface = result.surfaces.find((item) => item.provenance === 'pipx');
  assert.equal(surface.version.state, 'proven');
  assert.equal(surface.version.value, '1.2.3');
});

test('candidate CLI arguments are repeatable and normalized deterministically', () => {
  const options = parseArgs([
    '--target',
    'generic-system',
    '--candidate-name',
    'generic-cli',
    '--candidate-bin',
    'generic-cli',
    '--candidate-bin',
    'generic-helper',
    '--candidate-package',
    'npm:@vendor/generic-cli',
    '--candidate-package',
    'pipx:generic-cli',
  ]);
  assert.deepEqual(options.candidateIdentifiers, {
    canonical_name: 'generic-cli',
    binary_names: ['generic-cli', 'generic-helper'],
    package_names: {
      npm: ['@vendor/generic-cli'],
      pipx: ['generic-cli'],
    },
  });
});

withFixture('I17: npx Asaas is legacy, floating, drifted, and never executed', (fixture) => {
  writeJson(fixture.claudeConfigPath, {
    mcpServers: {
      asaas: { command: 'npx', args: ['@codespar/mcp-asaas'] },
    },
  });
  const before = fs.readFileSync(fixture.claudeConfigPath);
  let calls = 0;
  const result = inventory(fixture, { target: 'asaas' }, {
    runner: () => { calls += 1; throw new Error('must not execute'); },
  });
  const mcp = result.surfaces.find((surface) => surface.type === 'mcp');
  assert.equal(mcp.presence.state, 'present');
  assert.equal(mcp.configuration.state, 'configured');
  assert.equal(mcp.authentication.state, 'unverified');
  assert.equal(mcp.operation.state, 'unverified');
  assert.equal(mcp.compliance_state, 'legacy_dynamic_runner');
  assert.equal(mcp.update_candidate, true);
  assert.deepEqual(mcp.drift, {
    state: 'drifted',
    evidence: [],
    reason: 'legacy_dynamic_runner',
  });
  assert.equal(mcp.mcp_binding.package_reference, '@codespar/mcp-asaas');
  assert.equal(mcp.mcp_binding.floating_package_reference, true);
  assert(mcp.warnings.includes('floating_package_reference'));
  assert.equal(calls, 0);
  assert.deepEqual(fs.readFileSync(fixture.claudeConfigPath), before);
});

withFixture('I18: Cal.com @latest is legacy and floating in Codex TOML', (fixture) => {
  writeText(
    fixture.codexConfigPath,
    '[mcp_servers.calcom]\ncommand = "npx"\nargs = ["@calcom/cal-mcp@latest"]\n',
  );
  const before = fs.readFileSync(fixture.codexConfigPath);
  const result = inventory(fixture, { target: 'calcom' });
  const mcp = result.surfaces.find((surface) => surface.type === 'mcp');
  assert.equal(mcp.compliance_state, 'legacy_dynamic_runner');
  assert.equal(mcp.mcp_binding.package_reference, '@calcom/cal-mcp@latest');
  assert.equal(mcp.mcp_binding.floating_package_reference, true);
  assert.equal(mcp.drift.reason, 'legacy_dynamic_runner');
  assert.deepEqual(fs.readFileSync(fixture.codexConfigPath), before);
});

withFixture('I19: npm exec, pnpm dlx, yarn dlx, and bunx are legacy without execution', (fixture) => {
  const invocations = [
    { command: 'npm', args: ['exec', '@vendor/mcp'], runner: 'npm exec' },
    { command: 'pnpm', args: ['dlx', '@vendor/mcp'], runner: 'pnpm dlx' },
    { command: 'yarn', args: ['dlx', '@vendor/mcp'], runner: 'yarn dlx' },
    { command: 'bunx', args: ['@vendor/mcp'], runner: 'bunx' },
  ];
  let calls = 0;
  for (const invocation of invocations) {
    writeJson(fixture.claudeConfigPath, {
      mcpServers: { notion: { command: invocation.command, args: invocation.args } },
    });
    const result = inventory(fixture, {}, {
      runner: () => { calls += 1; throw new Error('must not execute'); },
    });
    const mcp = result.surfaces.find((surface) => surface.type === 'mcp');
    assert.equal(mcp.compliance_state, 'legacy_dynamic_runner');
    assert.equal(mcp.mcp_binding.dynamic_runner, invocation.runner);
  }
  assert.equal(calls, 0);
});

withFixture('I20: direct executable is compliant only with exact resolved evidence', (fixture) => {
  writeJson(fixture.claudeConfigPath, {
    mcpServers: { notion: { command: 'notion-mcp', env: { NOTION_TOKEN: '${NOTION_TOKEN}' } } },
  });
  const result = inventory(fixture, {}, {
    resolveDependencyEvidence: () => exactEvidence(),
  });
  const mcp = result.surfaces.find((surface) => surface.type === 'mcp');
  assert.equal(mcp.compliance_state, 'compliant');
  assert.equal(mcp.update_candidate, false);
  assert.equal(mcp.drift.state, 'aligned');
  assert.equal(mcp.drift.reason, 'exact_dependency_evidence');
  assert.deepEqual(mcp.dependency_evidence, exactEvidence());
  assert.equal(mcp.authentication.state, 'unverified');
  assert.equal(mcp.operation.state, 'unverified');
});

withFixture('I21: executable on PATH without receipt remains unverified', (fixture) => {
  executable(path.join(fixture.binRoot, 'notion-mcp'));
  writeJson(fixture.claudeConfigPath, {
    mcpServers: { notion: { command: 'notion-mcp' } },
  });
  const result = inventory(fixture, {
    candidateIdentifiers: {
      canonical_name: 'notion-mcp',
      binary_names: ['notion-mcp'],
      package_names: { npm: [], pipx: [] },
    },
  });
  const mcp = result.surfaces.find((surface) => surface.type === 'mcp');
  assert.equal(mcp.compliance_state, 'unverified');
  assert.equal(mcp.update_candidate, true);
  assert.equal(mcp.drift.reason, 'exact_dependency_evidence_missing');
});

withFixture('I22: managed bridge is external and not applicable', (fixture) => {
  writeJson(fixture.claudeConfigPath, {
    claudeAiMcpEverConnected: ['notion'],
  });
  const result = inventory(fixture);
  const bridge = result.surfaces.find((surface) => surface.type === 'bridge');
  assert.equal(bridge.installation.state, 'not_applicable');
  assert.equal(bridge.configuration.state, 'not_applicable');
  assert.equal(bridge.compliance_state, 'not_applicable');
  assert.equal(bridge.update_candidate, false);
  assert.equal(bridge.drift.state, 'aligned');
  assert.equal(bridge.drift.reason, 'managed_bridge_external');
  assert.equal(bridge.handoff, 'operator-ui');
});

withFixture('I23: compliance changes alter the snapshot digest', (fixture) => {
  writeJson(fixture.claudeConfigPath, {
    mcpServers: { notion: { command: 'notion-mcp' } },
  });
  const unverified = inventory(fixture);
  const compliant = inventory(fixture, {}, {
    resolveDependencyEvidence: () => exactEvidence(),
  });
  assert.notEqual(unverified.snapshot.snapshot_ref, compliant.snapshot.snapshot_ref);
});
