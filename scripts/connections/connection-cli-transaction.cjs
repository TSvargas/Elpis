'use strict';

const crypto = require('crypto');
const { spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const MAX_OUTPUT_LENGTH = 1024;
const DEFAULT_TIMEOUT_MS = 120000;
const SENSITIVE_KEY_PATTERN =
  /(token|secret|password|passwd|api[_-]?key|cookie|session|bearer|private[_-]?key|client[_-]?secret)/i;
const FORBIDDEN_INPUT_KEY_PATTERN = /^(command|commands|argv|args|shell|sudo|environment|env)$/i;

class ContractError extends Error {
  constructor(code, message) {
    super(message);
    this.name = 'ContractError';
    this.code = code;
  }
}

function canonicalize(value) {
  if (Array.isArray(value)) return value.map(canonicalize);
  if (value && typeof value === 'object') {
    return Object.fromEntries(
      Object.keys(value)
        .sort()
        .map((key) => [key, canonicalize(value[key])]),
    );
  }
  return value;
}

function canonicalStringify(value) {
  return JSON.stringify(canonicalize(value));
}

function sanitizeString(value, context = {}) {
  let output = String(value ?? '');
  for (const [needle, replacement] of [
    [context.homeDir, '$HOME'],
    [context.projectRoot, '$PROJECT'],
    [context.username, '$USER'],
    [context.hostname, '$HOST'],
  ]) {
    if (needle) output = output.split(String(needle)).join(replacement);
  }
  if (!/^sha256:[0-9a-f]{64}$/.test(output)) {
    output = output.replace(/[A-Za-z0-9_-]{48,}/g, '[REDACTED]');
  }
  output = output.replace(/[\r\n\t]+/g, ' ').trim();
  return output.length > MAX_OUTPUT_LENGTH
    ? `${output.slice(0, MAX_OUTPUT_LENGTH - 3)}...`
    : output;
}

function sanitizeForOutput(value, context = {}, seen = new WeakSet()) {
  if (typeof value === 'string') return sanitizeString(value, context);
  if (value === null || typeof value !== 'object') return value;
  if (seen.has(value)) return '[CIRCULAR]';
  seen.add(value);
  if (Array.isArray(value)) {
    const output = value.map((item) => sanitizeForOutput(item, context, seen));
    seen.delete(value);
    return output;
  }
  const output = {};
  for (const [key, child] of Object.entries(value)) {
    output[key] = SENSITIVE_KEY_PATTERN.test(key)
      ? '[REDACTED]'
      : sanitizeForOutput(child, context, seen);
  }
  seen.delete(value);
  return output;
}

function rejectUnsafeInput(value, trail = 'request', seen = new WeakSet()) {
  if (!value || typeof value !== 'object') return;
  if (seen.has(value)) throw new ContractError('INVALID_REQUEST', `${trail} contains a circular value`);
  seen.add(value);
  for (const [key, child] of Object.entries(value)) {
    if (SENSITIVE_KEY_PATTERN.test(key)) {
      throw new ContractError('SECRET_INPUT_FORBIDDEN', `${trail}.${key} is forbidden`);
    }
    if (FORBIDDEN_INPUT_KEY_PATTERN.test(key)) {
      throw new ContractError('ARBITRARY_COMMAND_FORBIDDEN', `${trail}.${key} is forbidden`);
    }
    rejectUnsafeInput(child, `${trail}.${key}`, seen);
  }
  seen.delete(value);
}

function resolveExecutable(name, pathValue, fsApi = fs) {
  for (const directory of String(pathValue || '').split(path.delimiter).filter(Boolean)) {
    const candidate = path.join(directory, name);
    try {
      fsApi.accessSync(candidate, fs.constants.X_OK);
      if (fsApi.statSync(candidate).isFile()) return candidate;
    } catch {
      // Continue through the bounded PATH entries.
    }
  }
  return null;
}

function isPathWithin(parent, candidate) {
  const relative = path.relative(path.resolve(parent), path.resolve(candidate));
  return (
    relative !== '' &&
    !relative.startsWith(`..${path.sep}`) &&
    relative !== '..' &&
    !path.isAbsolute(relative)
  );
}

function preflightManager(manager, deps, context) {
  const managerPath = deps.managerPaths && Object.hasOwn(deps.managerPaths, manager)
    ? deps.managerPaths[manager]
    : resolveExecutable(manager, deps.pathValue ?? process.env.PATH ?? '', deps.fsApi || fs);
  const blockers = [];
  if (!managerPath) blockers.push('package_manager_unavailable');
  if (manager === 'npm' && managerPath && !isPathWithin(context.homeDir, managerPath)) {
    blockers.push('npm_user_scope_unproven');
  }
  if (manager === 'pipx' && managerPath) {
    const pythonPath = deps.pythonPath === undefined
      ? resolveExecutable('python3', deps.pathValue ?? process.env.PATH ?? '', deps.fsApi || fs)
      : deps.pythonPath;
    if (!pythonPath) blockers.push('pipx_python_unavailable');
    const binDir = deps.pipxBinDir || path.join(context.homeDir, '.local', 'bin');
    const pathEntries = String(deps.pathValue ?? process.env.PATH ?? '')
      .split(path.delimiter)
      .filter(Boolean)
      .map((entry) => path.resolve(entry));
    if (!pathEntries.includes(path.resolve(binDir))) blockers.push('pipx_bin_not_on_path');
  }
  return { managerPath, blockers };
}

function buildExactInstallArgv(spec) {
  if (!['npm', 'pipx'].includes(spec.manager)) {
    throw new ContractError('MANAGER_NOT_ALLOWLISTED', 'manager must be npm or pipx');
  }
  if (spec.manager === 'npm') {
    const argv = [
      spec.managerPath,
      'install',
      '--global',
      `${spec.packageName}@${spec.version}`,
      '--no-audit',
      '--no-fund',
    ];
    if (spec.lifecycleScripts.state === 'disabled') argv.push('--ignore-scripts');
    if (spec.lifecycleScripts.state === 'reviewed_and_authorized') argv.push('--foreground-scripts');
    return argv;
  }
  return [spec.managerPath, 'install', `${spec.packageName}==${spec.version}`];
}

function buildUninstallArgv(spec) {
  if (!['npm', 'pipx'].includes(spec.manager)) {
    throw new ContractError('MANAGER_NOT_ALLOWLISTED', 'manager must be npm or pipx');
  }
  if (spec.manager === 'npm') {
    return [
      spec.managerPath,
      'uninstall',
      '--global',
      spec.packageName,
      '--no-audit',
      '--no-fund',
      '--ignore-scripts',
    ];
  }
  return [spec.managerPath, 'uninstall', spec.packageName];
}

function buildLocalRestoreArgv(spec) {
  if (spec.manager !== 'npm') {
    throw new ContractError('RESTORE_MANAGER_UNSUPPORTED', 'local restore is supported only for npm');
  }
  if (typeof spec.sourceRef !== 'string' || spec.sourceRef.length === 0) {
    throw new ContractError('LOCAL_RESTORE_SOURCE_REQUIRED', 'local restore source is required');
  }
  if (/^[a-z][a-z0-9+.-]*:\/\//i.test(spec.sourceRef)) {
    throw new ContractError('LOCAL_RESTORE_SOURCE_REQUIRED', 'restore source must be local');
  }
  return [
    spec.managerPath,
    'install',
    '--global',
    spec.sourceRef,
    '--no-audit',
    '--no-fund',
    '--ignore-scripts',
  ];
}

function defaultRunner(command, args, options) {
  const result = spawnSync(command, args, {
    encoding: 'utf8',
    shell: false,
    timeout: options.timeout,
    maxBuffer: options.maxBuffer,
    env: options.env,
  });
  return {
    code: Number.isInteger(result.status) ? result.status : 1,
    stdout: result.stdout || '',
    stderr: result.stderr || result.error?.message || '',
  };
}

function executionPolicy(deps, context) {
  return {
    shell: false,
    timeout: deps.timeoutMs || DEFAULT_TIMEOUT_MS,
    maxBuffer: 64 * 1024,
    env: {
      PATH: deps.pathValue ?? process.env.PATH ?? '',
      HOME: context.homeDir,
      LANG: process.env.LANG || 'C',
      LC_ALL: process.env.LC_ALL || 'C',
      CI: '1',
      NO_UPDATE_NOTIFIER: '1',
      npm_config_update_notifier: 'false',
    },
  };
}

function materializeArgv(argv, context) {
  return argv.map((item) =>
    String(item).startsWith('$HOME/')
      ? path.join(context.homeDir, String(item).slice('$HOME/'.length))
      : item,
  );
}

function executeArgv(argv, deps, context) {
  const materialized = materializeArgv(argv, context);
  const runner = deps.runner || defaultRunner;
  return runner(materialized[0], materialized.slice(1), executionPolicy(deps, context));
}

function selectInstalledSurfaces(inventory, identity, normalize) {
  const identifiers = new Set(
    [...identity.packageNames, ...identity.binaryNames].map(normalize),
  );
  return inventory.surfaces.filter(
    (surface) =>
      surface.system === normalize(identity.system) &&
      identifiers.has(normalize(surface.identifier)),
  );
}

function snapshotInstalledState(inventory, identity, normalize) {
  const surfaces = selectInstalledSurfaces(inventory, identity, normalize);
  const payload = {
    snapshot_ref: inventory.snapshot?.snapshot_ref || null,
    surfaces,
  };
  return {
    ...payload,
    fingerprint: `sha256:${crypto.createHash('sha256').update(canonicalStringify(payload)).digest('hex')}`,
  };
}

function validateExactInstallationDelta(inventory, identity, normalize) {
  const discrepancies = [];
  if (inventory.quality_gate?.passed !== true) discrepancies.push('inventory_after_quality_gate_failed');
  const related = selectInstalledSurfaces(inventory, identity, normalize);
  const packageNames = new Set(identity.packageNames.map(normalize));
  const binaryNames = new Set(identity.binaryNames.map(normalize));
  const managerProvenance = identity.manager === 'npm' ? 'npm_global' : 'pipx';
  for (const packageName of packageNames) {
    const surface = related.find(
      (item) =>
        normalize(item.identifier) === packageName &&
        item.provenance === managerProvenance &&
        item.scope === identity.scope,
    );
    if (!surface) {
      discrepancies.push(`approved_package_missing:${packageName}`);
      continue;
    }
    if (surface.installation?.state !== 'installed') discrepancies.push(`package_not_installed:${packageName}`);
    if (surface.version?.state !== 'proven' || surface.version?.value !== identity.version) {
      discrepancies.push(`package_version_mismatch:${packageName}`);
    }
  }
  for (const binaryName of binaryNames) {
    const surface = related.find(
      (item) =>
        normalize(item.identifier) === binaryName &&
        item.type === 'cli' &&
        item.scope === identity.scope &&
        (item.evidence || []).some((evidenceItem) => evidenceItem.source === 'path'),
    );
    if (!surface) {
      discrepancies.push(`approved_binary_missing:${binaryName}`);
      continue;
    }
    if (surface.presence?.state !== 'present') discrepancies.push(`binary_not_present:${binaryName}`);
    if (surface.installation?.state !== 'installed') discrepancies.push(`binary_not_installed:${binaryName}`);
  }
  return {
    passed: discrepancies.length === 0,
    related,
    discrepancies: [...new Set(discrepancies)].sort(),
  };
}

function baselineAbsent(inventory, identity, normalize) {
  return inventory.quality_gate?.passed === true &&
    selectInstalledSurfaces(inventory, identity, normalize).length === 0;
}

module.exports = {
  ContractError,
  baselineAbsent,
  buildExactInstallArgv,
  buildLocalRestoreArgv,
  buildUninstallArgv,
  canonicalStringify,
  executeArgv,
  preflightManager,
  rejectUnsafeInput,
  sanitizeForOutput,
  sanitizeString,
  selectInstalledSurfaces,
  snapshotInstalledState,
  validateExactInstallationDelta,
};
