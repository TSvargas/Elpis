#!/usr/bin/env node
'use strict';

const crypto = require('crypto');
const { spawnSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const DEFAULT_TIMEOUT_MS = 1500;
const DEFAULT_MAX_SURFACES = 100;
const MAX_EVIDENCE_LENGTH = 320;

const MODES = new Set(['target_specific', 'full']);
const PROBE_LEVELS = new Set(['n0', 'n1']);
const FORMATS = new Set(['json']);
const CANDIDATE_MANAGERS = new Set(['npm', 'pipx']);
const SURFACE_TYPES = new Set(['cli', 'wrapper', 'sdk', 'mcp', 'plugin', 'bridge']);
const RUNTIMES = new Set(['local', 'claude-code', 'codex', 'hosted']);
const SCOPES = new Set(['system', 'user', 'project', 'hosted', 'unverified']);
const STATE_ENUMS = Object.freeze({
  version: new Set(['proven', 'unverified', 'not_applicable']),
  presence: new Set(['present', 'absent', 'unverified']),
  installation: new Set(['installed', 'absent', 'unverified', 'not_applicable']),
  configuration: new Set(['configured', 'absent', 'unverified', 'not_applicable']),
  authentication: new Set([
    'authenticated',
    'unauthenticated',
    'unverified',
    'not_applicable',
  ]),
  operation: new Set(['operational', 'degraded', 'non_operational', 'unverified']),
  drift: new Set(['aligned', 'drifted', 'unverified']),
});
const COMPLIANCE_STATES = new Set([
  'compliant',
  'legacy_dynamic_runner',
  'unverified',
  'not_applicable',
]);
const IDENTITY_DIGEST_PATTERN = /^sha256:[0-9a-f]{64}$/;
const SAFE_EVIDENCE_PATTERN = /^[A-Za-z0-9][A-Za-z0-9:._/-]{0,255}$/;

const SENSITIVE_KEY_PATTERN =
  /(token|secret|password|passwd|api[_-]?key|apikey|cookie|session|credential|authorization|bearer|private[_-]?key|client[_-]?secret)/i;

const REMOTE_RUNNERS = new Set([
  'npx',
  'npm-exec',
  'pnpm-dlx',
  'yarn-dlx',
  'bunx',
  'uvx',
  'pip-install',
  'curl-shell',
]);

const TARGET_ALIASES = Object.freeze({
  github: ['github', 'gh'],
  notion: ['notion', 'notionhq', 'ntn'],
});

const CONNECTION_CANDIDATE_TOKENS = new Set([
  'bridge',
  'github',
  'mcp',
  'notion',
  'notionhq',
  'plugin',
]);

const N1_ADAPTERS = Object.freeze({
  claude: {
    command: 'claude',
    args: ['--version'],
    adapter_allowlisted: true,
    network_expected: false,
    installation_possible: false,
    timeout_enforced: true,
    stdout_sanitized: true,
    stderr_sanitized: true,
  },
  gh: {
    command: 'gh',
    args: ['--version'],
    adapter_allowlisted: true,
    network_expected: false,
    installation_possible: false,
    timeout_enforced: true,
    stdout_sanitized: true,
    stderr_sanitized: true,
  },
  node: {
    command: 'node',
    args: ['--version'],
    adapter_allowlisted: true,
    network_expected: false,
    installation_possible: false,
    timeout_enforced: true,
    stdout_sanitized: true,
    stderr_sanitized: true,
  },
});

function normalizeComponent(value) {
  const normalized = String(value ?? '')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .replace(/-{2,}/g, '-');
  return normalized || 'unverified';
}

function createSurfaceId({ system, type, runtime, scope, identifier }) {
  return [system, type, runtime, scope, identifier].map(normalizeComponent).join(':');
}

function targetAliases(target) {
  const normalized = normalizeComponent(target);
  return new Set([normalized, ...(TARGET_ALIASES[normalized] || [])].map(normalizeComponent));
}

function uniqueSorted(values) {
  return [...new Set(values)].sort();
}

function validateCandidateValue(value, kind) {
  const text = String(value ?? '');
  const patterns = {
    canonical_name: /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/,
    binary_name: /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/,
    npm_package: /^(?:@[a-z0-9][a-z0-9._-]*\/)?[a-z0-9][a-z0-9._-]*$/,
    pipx_package: /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/,
  };
  if (!patterns[kind]?.test(text)) {
    throw new Error(`invalid candidate ${kind}`);
  }
  return text;
}

function normalizeCandidateIdentifiers(input = {}) {
  if (!input || typeof input !== 'object' || Array.isArray(input)) {
    throw new Error('candidate_identifiers must be an object');
  }
  const packages = input.package_names || input.packageNames || {};
  if (!packages || typeof packages !== 'object' || Array.isArray(packages)) {
    throw new Error('candidate package_names must be an object');
  }
  for (const manager of Object.keys(packages)) {
    if (!CANDIDATE_MANAGERS.has(manager)) {
      throw new Error(`unsupported candidate package manager: ${manager}`);
    }
  }
  const canonicalValue = input.canonical_name || input.canonicalName || null;
  const canonicalName = canonicalValue
    ? validateCandidateValue(canonicalValue, 'canonical_name')
    : null;
  const binaryValues = input.binary_names || input.binaryNames || [];
  if (!Array.isArray(binaryValues)) throw new Error('candidate binary_names must be an array');
  const binaryNames = uniqueSorted(
    binaryValues.map((value) => validateCandidateValue(value, 'binary_name')),
  );
  const packageNames = {
    npm: uniqueSorted(
      (packages.npm || []).map((value) => validateCandidateValue(value, 'npm_package')),
    ),
    pipx: uniqueSorted(
      (packages.pipx || []).map((value) => validateCandidateValue(value, 'pipx_package')),
    ),
  };
  if (binaryNames.length > 16 || packageNames.npm.length > 16 || packageNames.pipx.length > 16) {
    throw new Error('candidate identifier limit exceeded');
  }
  return {
    canonical_name: canonicalName,
    binary_names: binaryNames,
    package_names: packageNames,
  };
}

function explicitCandidateSet(options, kind, manager = null) {
  const candidates = options.candidateIdentifiers;
  if (!candidates) return new Set();
  let values = [];
  if (kind === 'binary') values = candidates.binary_names;
  if (kind === 'package' && manager) values = candidates.package_names[manager] || [];
  if (values.length === 0 && candidates.canonical_name) values = [candidates.canonical_name];
  return new Set(values.map(normalizeComponent));
}

function matchesCandidate(value, options, kind, manager = null) {
  const explicit = explicitCandidateSet(options, kind, manager);
  if (explicit.size > 0) return explicit.has(normalizeComponent(value));
  return matchesTarget(value, options.target);
}

function tokenSet(value) {
  return new Set(
    String(value ?? '')
      .toLowerCase()
      .split(/[^a-z0-9]+/)
      .map(normalizeComponent)
      .filter(Boolean),
  );
}

function matchesTarget(value, target) {
  if (!target) {
    const tokens = tokenSet(value);
    return [...tokens].some((token) => CONNECTION_CANDIDATE_TOKENS.has(token));
  }
  const tokens = tokenSet(value);
  return [...targetAliases(target)].some((alias) => tokens.has(alias));
}

function sanitizeString(value, context) {
  let output = String(value ?? '');
  const replacements = [
    [context.homeDir, '$HOME'],
    [context.projectRoot, '$PROJECT'],
    [context.username, '$USER'],
    [context.hostname, '$HOST'],
  ];
  for (const [needle, replacement] of replacements) {
    if (!needle) continue;
    output = output.split(String(needle)).join(replacement);
  }
  output = output.replace(/[\r\n\t]+/g, ' ').trim();
  return output.length > MAX_EVIDENCE_LENGTH
    ? `${output.slice(0, MAX_EVIDENCE_LENGTH - 3)}...`
    : output;
}

function sanitizeForOutput(value, context, seen = new WeakSet()) {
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
    if (SENSITIVE_KEY_PATTERN.test(key)) {
      if (key === 'credential_reference' || key === 'secret_values_read') {
        output[key] = sanitizeForOutput(child, context, seen);
      } else {
        output[key] = '[REDACTED]';
      }
      continue;
    }
    output[key] = sanitizeForOutput(child, context, seen);
  }
  seen.delete(value);
  return output;
}

function readJsonSanitized(file, context, fsApi = fs) {
  const parsed = JSON.parse(fsApi.readFileSync(file, 'utf8'));
  return sanitizeForOutput(parsed, context);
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

function computeSnapshotRef(surfaceInventory, context) {
  const stable = structuredClone(surfaceInventory);
  delete stable.snapshot.captured_at;
  delete stable.snapshot.snapshot_ref;
  const sanitized = sanitizeForOutput(stable, context);
  const hash = crypto.createHash('sha256').update(canonicalStringify(sanitized)).digest('hex');
  return `ephemeral:${hash.slice(0, 24)}`;
}

function state(stateValue, evidence = []) {
  return { state: stateValue, evidence };
}

function evidence(source, claim, location) {
  const item = { source, claim };
  if (location) item.location = location;
  return item;
}

function makeSurface(input) {
  const identity = {
    system: normalizeComponent(input.system),
    type: input.type,
    runtime: input.runtime,
    scope: input.scope,
    identifier: normalizeComponent(input.identifier),
  };
  if (!SURFACE_TYPES.has(identity.type)) throw new Error(`invalid surface type: ${identity.type}`);
  if (!RUNTIMES.has(identity.runtime)) throw new Error(`invalid runtime: ${identity.runtime}`);
  if (!SCOPES.has(identity.scope)) throw new Error(`invalid scope: ${identity.scope}`);

  return {
    surface_id: createSurfaceId(identity),
    ...identity,
    provenance: input.provenance || 'unverified',
    version: input.version || { value: null, ...state('unverified') },
    presence: input.presence || state('present'),
    installation: input.installation || state('unverified'),
    configuration: input.configuration || state('unverified'),
    authentication: input.authentication || state('unverified'),
    operation: input.operation || state('unverified'),
    compliance_state: input.compliance_state || 'unverified',
    update_candidate: input.update_candidate ?? false,
    drift: {
      ...(input.drift || state('unverified')),
      reason: input.drift?.reason || 'compliance_not_evaluated',
    },
    probe_required: input.probe_required ?? true,
    credential_reference: input.credential_reference || {
      present: false,
      mechanism: 'unverified',
    },
    evidence: input.evidence || [],
    warnings: input.warnings || [],
    ...(input.mcp_binding ? { mcp_binding: input.mcp_binding } : {}),
    ...(input.dependency_evidence ? { dependency_evidence: input.dependency_evidence } : {}),
    ...(input.handoff ? { handoff: input.handoff } : {}),
  };
}

function sourceResult(source, status, surfaces = [], warnings = []) {
  return { source, status, surfaces, warnings };
}

function logicalPath(file, context) {
  return sanitizeString(file, context);
}

function safeExists(file, fsApi = fs) {
  try {
    fsApi.accessSync(file, fs.constants.F_OK);
    return true;
  } catch {
    return false;
  }
}

function isExecutable(file, fsApi = fs) {
  try {
    fsApi.accessSync(file, fs.constants.X_OK);
    return fsApi.statSync(file).isFile();
  } catch {
    return false;
  }
}

function resolveExecutable(name, pathValue, fsApi = fs) {
  for (const directory of String(pathValue || '').split(path.delimiter).filter(Boolean)) {
    const candidate = path.join(directory, name);
    if (isExecutable(candidate, fsApi)) return candidate;
  }
  return null;
}

function inferPackageType(packageName, packageJson = {}) {
  if (matchesTarget(packageName, 'mcp') || tokenSet(packageName).has('mcp')) return 'mcp';
  if (packageJson.bin && Object.keys(packageJson.bin).length > 0) return 'cli';
  return 'sdk';
}

function packageEntries(root, context, fsApi = fs) {
  if (!safeExists(root, fsApi)) return [];
  const entries = [];
  for (const name of fsApi.readdirSync(root).sort()) {
    if (name.startsWith('.')) continue;
    const full = path.join(root, name);
    if (!fsApi.statSync(full).isDirectory()) continue;
    if (name.startsWith('@')) {
      for (const nested of fsApi.readdirSync(full).sort()) {
        entries.push({ name: `${name}/${nested}`, directory: path.join(full, nested) });
      }
    } else {
      entries.push({ name, directory: full });
    }
  }
  return entries.map((entry) => {
    const manifest = path.join(entry.directory, 'package.json');
    if (!safeExists(manifest, fsApi)) return { ...entry, manifest: null, data: {} };
    try {
      return {
        ...entry,
        manifest,
        data: readJsonSanitized(manifest, context, fsApi),
      };
    } catch {
      return { ...entry, manifest, data: {} };
    }
  });
}

function collectPath(options, deps) {
  const surfaces = [];
  const explicit = explicitCandidateSet(options, 'binary');
  const targets =
    explicit.size > 0
      ? [...explicit]
      : options.target
        ? [...targetAliases(options.target)]
        : [...new Set(Object.values(TARGET_ALIASES).flat())];

  for (const alias of targets.sort()) {
    const resolved = resolveExecutable(alias, deps.pathValue, deps.fsApi);
    if (!resolved) continue;
    const system = normalizeComponent(options.target || alias);
    const ev = [evidence('path', 'binary_resolved', logicalPath(resolved, deps.context))];
    const surface = makeSurface({
      system,
      type: 'cli',
      runtime: 'local',
      scope: resolved.startsWith(deps.context.homeDir) ? 'user' : 'system',
      identifier: alias,
      provenance: 'unverified',
      presence: state('present', ev),
      installation: state('installed', ev),
      configuration: state('unverified'),
      authentication: state('unverified'),
      operation: state('unverified'),
      drift: state('unverified'),
      evidence: ev,
      warnings: ['binary_provenance_unverified'],
    });
    surfaces.push(surface);
  }
  return sourceResult('path', 'checked', surfaces);
}

function collectProjectManifests(options, deps) {
  const manifest = path.join(deps.projectRoot, 'package.json');
  if (!safeExists(manifest, deps.fsApi)) {
    return sourceResult('project_manifests', 'skipped', [], ['package_json_absent']);
  }

  let data;
  try {
    data = readJsonSanitized(manifest, deps.context, deps.fsApi);
  } catch {
    return sourceResult('project_manifests', 'skipped', [], ['package_json_invalid']);
  }

  const dependencies = {
    ...(data.dependencies || {}),
    ...(data.devDependencies || {}),
    ...(data.optionalDependencies || {}),
  };
  const surfaces = [];
  for (const [name, version] of Object.entries(dependencies)) {
    if (!matchesCandidate(name, options, 'package', 'npm')) continue;
    const installed = safeExists(path.join(deps.projectRoot, 'node_modules', name), deps.fsApi);
    const ev = [
      evidence('project_manifests', 'dependency_declared', '$PROJECT/package.json'),
    ];
    surfaces.push(
      makeSurface({
        system: options.target || name,
        type: inferPackageType(name),
        runtime: 'local',
        scope: 'project',
        identifier: name,
        provenance: 'package.json',
        version: { value: String(version), ...state('proven', ev) },
        presence: state('present', ev),
        installation: state(installed ? 'installed' : 'absent', ev),
        evidence: ev,
        warnings: installed ? [] : ['declared_dependency_not_installed'],
      }),
    );
  }

  for (const scriptName of Object.keys(data.scripts || {})) {
    if (!matchesCandidate(scriptName, options, 'binary')) continue;
    const ev = [evidence('project_manifests', 'wrapper_declared', '$PROJECT/package.json')];
    surfaces.push(
      makeSurface({
        system: options.target || scriptName,
        type: 'wrapper',
        runtime: 'local',
        scope: 'project',
        identifier: scriptName,
        provenance: 'package.json#scripts',
        presence: state('present', ev),
        installation: state('not_applicable', ev),
        configuration: state('configured', ev),
        evidence: ev,
      }),
    );
  }
  return sourceResult('project_manifests', 'checked', surfaces);
}

function collectProjectBins(options, deps) {
  const binRoot = path.join(deps.projectRoot, 'node_modules', '.bin');
  if (!safeExists(binRoot, deps.fsApi)) {
    return sourceResult('project_bins', 'skipped', [], ['project_bin_directory_absent']);
  }
  const surfaces = [];
  for (const name of deps.fsApi.readdirSync(binRoot).sort()) {
    if (!matchesCandidate(name, options, 'binary')) continue;
    const ev = [evidence('project_bins', 'project_binary_present', '$PROJECT/node_modules/.bin')];
    surfaces.push(
      makeSurface({
        system: options.target || name,
        type: 'cli',
        runtime: 'local',
        scope: 'project',
        identifier: name,
        provenance: 'project_bin',
        presence: state('present', ev),
        installation: state('installed', ev),
        evidence: ev,
      }),
    );
  }
  return sourceResult('project_bins', 'checked', surfaces);
}

function collectNpmGlobal(options, deps) {
  const root = deps.npmGlobalRoot;
  if (!root || !safeExists(root, deps.fsApi)) {
    return sourceResult('npm_global', 'unsupported', [], ['npm_global_root_unavailable']);
  }
  const surfaces = [];
  for (const entry of packageEntries(root, deps.context, deps.fsApi)) {
    const packageName = entry.data.name || entry.name;
    if (!matchesCandidate(packageName, options, 'package', 'npm')) continue;
    const type = inferPackageType(packageName, entry.data);
    const binNames =
      typeof entry.data.bin === 'string'
        ? [normalizeComponent(packageName)]
        : Object.keys(entry.data.bin || {});
    const binaryAvailable = binNames.some((name) =>
      Boolean(resolveExecutable(name, deps.pathValue, deps.fsApi)),
    );
    const ev = [
      evidence('npm_global', 'package_directory_present', logicalPath(entry.directory, deps.context)),
      ...binNames.map((name) => evidence('npm_global', 'package_declares_binary', name)),
    ];
    const warnings = [];
    let operationState = 'unverified';
    if (binNames.length > 0 && !binaryAvailable) {
      warnings.push('global_package_binary_not_on_path');
      operationState = 'degraded';
    }
    surfaces.push(
      makeSurface({
        system: options.target || packageName,
        type,
        runtime: 'local',
        scope: 'user',
        identifier: packageName,
        provenance: 'npm_global',
        version: entry.data.version
          ? { value: String(entry.data.version), ...state('proven', ev) }
          : { value: null, ...state('unverified') },
        presence: state('present', ev),
        installation: state('installed', ev),
        operation: state(operationState),
        evidence: ev,
        warnings,
      }),
    );
  }
  return sourceResult('npm_global', 'checked', surfaces);
}

function collectPipx(options, deps) {
  const root = deps.pipxRoot;
  if (!root) {
    return sourceResult('pipx', 'unsupported', [], ['pipx_home_unavailable']);
  }
  if (!safeExists(root, deps.fsApi)) {
    return sourceResult('pipx', 'checked', [], ['pipx_home_absent']);
  }
  const surfaces = [];
  for (const name of deps.fsApi.readdirSync(root).sort()) {
    if (!matchesCandidate(name, options, 'package', 'pipx')) continue;
    const directory = path.join(root, name);
    if (!deps.fsApi.statSync(directory).isDirectory()) continue;
    const ev = [evidence('pipx', 'venv_present', logicalPath(directory, deps.context))];
    let packageVersion = null;
    const metadataPath = path.join(directory, 'pipx_metadata.json');
    if (safeExists(metadataPath, deps.fsApi)) {
      try {
        const metadata = readJsonSanitized(metadataPath, deps.context, deps.fsApi);
        packageVersion = metadata.main_package?.package_version || null;
        if (packageVersion) {
          ev.push(evidence('pipx', 'package_version_recorded', logicalPath(metadataPath, deps.context)));
        }
      } catch {
        // Invalid metadata leaves version unverified without discarding presence evidence.
      }
    }
    surfaces.push(
      makeSurface({
        system: options.target || name,
        type: 'cli',
        runtime: 'local',
        scope: 'user',
        identifier: name,
        provenance: 'pipx',
        version: packageVersion
          ? { value: String(packageVersion), ...state('proven', ev) }
          : { value: null, ...state('unverified') },
        presence: state('present', ev),
        installation: state('installed', ev),
        evidence: ev,
      }),
    );
  }
  return sourceResult('pipx', 'checked', surfaces);
}

function parseDpkgStatus(content) {
  return String(content)
    .split(/\n\s*\n/)
    .map((block) => {
      const fields = {};
      for (const line of block.split(/\r?\n/)) {
        const match = line.match(/^([A-Za-z][A-Za-z0-9-]*):\s*(.*)$/);
        if (match && ['Package', 'Status', 'Version'].includes(match[1])) {
          fields[match[1].toLowerCase()] = match[2].trim();
        }
      }
      return fields;
    })
    .filter((entry) => entry.package);
}

function collectDpkg(options, deps) {
  const file = deps.dpkgStatusPath;
  if (!file || !safeExists(file, deps.fsApi)) {
    return sourceResult('dpkg', 'unsupported', [], ['dpkg_status_unavailable']);
  }
  let packages;
  try {
    packages = parseDpkgStatus(deps.fsApi.readFileSync(file, 'utf8'));
  } catch {
    return sourceResult('dpkg', 'skipped', [], ['dpkg_status_unreadable']);
  }
  const surfaces = packages
    .filter((entry) => entry.status === 'install ok installed')
    .filter((entry) => matchesTarget(entry.package, options.target))
    .map((entry) => {
      const ev = [evidence('dpkg', 'package_installed', '/var/lib/dpkg/status')];
      return makeSurface({
        system: options.target || entry.package,
        type: 'sdk',
        runtime: 'local',
        scope: 'system',
        identifier: entry.package,
        provenance: 'dpkg',
        version: entry.version
          ? { value: entry.version, ...state('proven', ev) }
          : { value: null, ...state('unverified') },
        presence: state('present', ev),
        installation: state('installed', ev),
        evidence: ev,
      });
    });
  return sourceResult('dpkg', 'checked', surfaces);
}

function invocationTokens(command, args = []) {
  return [command, ...(Array.isArray(args) ? args : [])]
    .map((value) => String(value || '').toLowerCase())
    .join(' ')
    .replace(/["'`]/g, ' ')
    .split(/[\s;&|=]+/)
    .filter(Boolean);
}

function dynamicRunnerDetails(command, args = []) {
  const tokens = invocationTokens(command, args);
  const definitions = [
    { runner: 'npx', sequence: ['npx'] },
    { runner: 'npm exec', sequence: ['npm', 'exec'] },
    { runner: 'pnpm dlx', sequence: ['pnpm', 'dlx'] },
    { runner: 'yarn dlx', sequence: ['yarn', 'dlx'] },
    { runner: 'bunx', sequence: ['bunx'] },
  ];
  for (const definition of definitions) {
    for (let index = 0; index <= tokens.length - definition.sequence.length; index += 1) {
      if (!definition.sequence.every((token, offset) => tokens[index + offset] === token)) continue;
      const packageReference = tokens
        .slice(index + definition.sequence.length)
        .find((token) => !token.startsWith('-') && /^(?:@[a-z0-9._-]+\/)?[a-z0-9][a-z0-9._-]*(?:@[a-z0-9._+-]+)?$/i.test(token));
      return {
        runner: definition.runner,
        package_reference: packageReference || null,
      };
    }
  }
  return null;
}

function packageReferenceIsFloating(value) {
  if (!value) return false;
  let version = null;
  if (value.startsWith('@')) {
    const separator = value.lastIndexOf('@');
    if (separator > value.indexOf('/')) version = value.slice(separator + 1);
  } else {
    const separator = value.lastIndexOf('@');
    if (separator > 0) version = value.slice(separator + 1);
  }
  if (!version) return true;
  return version.toLowerCase() === 'latest' || !/^v?\d+(?:\.\d+)+(?:[-+][0-9A-Za-z.-]+)?$/.test(version);
}

function commandIdentifier(value) {
  if (typeof value !== 'string' || value.length === 0) return null;
  const basename = path.basename(value.trim());
  return basename.length <= 128 && /^[A-Za-z0-9][A-Za-z0-9._ -]*$/.test(basename)
    ? basename
    : null;
}

function mcpBinding(config, hosted) {
  const safeConfig = config && typeof config === 'object' && !Array.isArray(config) ? config : {};
  const executableIdentifier = hosted ? null : commandIdentifier(safeConfig.command);
  const runner = hosted ? null : dynamicRunnerDetails(safeConfig.command, safeConfig.args);
  return {
    transport: hosted ? (safeConfig.type || 'http') : 'stdio',
    executable_identifier: executableIdentifier,
    ...(runner ? { dynamic_runner: runner.runner } : {}),
    ...(runner?.package_reference ? { package_reference: runner.package_reference } : {}),
    floating_package_reference: Boolean(runner?.package_reference && packageReferenceIsFloating(runner.package_reference)),
  };
}

function credentialReference(config) {
  if (!config || typeof config !== 'object') {
    return { present: false, mechanism: 'unverified', reference_names: [] };
  }
  const keys = Object.keys(config);
  const hasEnv = keys.some((key) => key === 'env') || keys.some((key) => /env/i.test(key));
  const hasCredentialKey = (function findSensitiveKey(value) {
    if (!value || typeof value !== 'object') return false;
    return Object.entries(value).some(
      ([key, child]) => SENSITIVE_KEY_PATTERN.test(key) || findSensitiveKey(child),
    );
  })(config);
  const references = new Set();
  if (config.env && typeof config.env === 'object' && !Array.isArray(config.env)) {
    Object.keys(config.env).forEach((key) => references.add(key));
  }
  if (Array.isArray(config.env_vars)) config.env_vars.forEach((name) => references.add(name));
  if (typeof config.bearer_token_env_var === 'string') references.add(config.bearer_token_env_var);
  if (config.env_http_headers && typeof config.env_http_headers === 'object') {
    Object.values(config.env_http_headers).forEach((name) => references.add(name));
  }
  const referenceNames = [...references]
    .filter((name) => /^[A-Z][A-Z0-9_]{0,127}$/.test(name))
    .sort();
  return {
    present: hasEnv || hasCredentialKey,
    mechanism: hasEnv ? 'environment_variable' : hasCredentialKey ? 'unverified' : 'unverified',
    reference_names: referenceNames,
  };
}

function surfacesFromMcpMap(mcpMap, source, runtime, scope, target) {
  const surfaces = [];
  for (const [name, config] of Object.entries(mcpMap || {})) {
    if (target && !matchesTarget(name, target)) continue;
    const hosted = Boolean(config && (Object.hasOwn(config, 'url') || ['http', 'sse'].includes(config.type)));
    const ev = [evidence(source, 'mcp_registered', source)];
    surfaces.push(
      makeSurface({
        system: target || name,
        type: 'mcp',
        runtime,
        scope: hosted ? 'hosted' : scope,
        identifier: name,
        provenance: source,
        presence: state('present', ev),
        installation: state(hosted ? 'not_applicable' : 'unverified', ev),
        configuration: state('configured', ev),
        authentication: state('unverified'),
        operation: state('unverified'),
        credential_reference: credentialReference(config),
        mcp_binding: mcpBinding(config, hosted),
        evidence: ev,
        warnings: ['configuration_does_not_prove_operation'],
      }),
    );
  }
  return surfaces;
}

function extractPluginIds(value, output = new Set()) {
  if (!value || typeof value !== 'object') return output;
  if (typeof value.id === 'string') output.add(value.id);
  for (const [key, child] of Object.entries(value)) {
    if (/^[a-z0-9._-]+@[a-z0-9._-]+$/i.test(key)) output.add(key);
    extractPluginIds(child, output);
  }
  return output;
}

function collectClaudeConfig(options, deps) {
  const file = deps.claudeConfigPath;
  if (!file || !safeExists(file, deps.fsApi)) {
    return sourceResult('claude_config', 'unsupported', [], ['claude_config_absent']);
  }
  let data;
  try {
    data = readJsonSanitized(file, deps.context, deps.fsApi);
  } catch {
    return sourceResult('claude_config', 'skipped', [], ['claude_config_invalid']);
  }

  const project = data.projects?.[deps.projectRoot] || {};
  const surfaces = [
    ...surfacesFromMcpMap(data.mcpServers, 'claude_config:global', 'claude-code', 'user', options.target),
    ...surfacesFromMcpMap(project.mcpServers, 'claude_config:project', 'claude-code', 'project', options.target),
  ];

  for (const bridge of data.claudeAiMcpEverConnected || []) {
    if (options.target && !matchesTarget(bridge, options.target)) continue;
    const ev = [evidence('claude_config', 'bridge_reference_present', '$HOME/.claude.json')];
    surfaces.push(
      makeSurface({
        system: options.target || bridge,
        type: 'bridge',
        runtime: 'claude-code',
        scope: 'hosted',
        identifier: bridge,
        provenance: 'claude_ai_bridge_history',
        presence: state('present', ev),
        installation: state('not_applicable', ev),
        configuration: state('not_applicable', ev),
        authentication: state('unverified'),
        operation: state('unverified'),
        compliance_state: 'not_applicable',
        update_candidate: false,
        drift: { ...state('aligned', ev), reason: 'managed_bridge_external' },
        handoff: 'operator-ui',
        evidence: ev,
        warnings: ['historical_bridge_reference_not_operational_probe'],
      }),
    );
  }

  const pluginFile = path.join(deps.homeDir, '.claude', 'plugins', 'installed_plugins.json');
  if (safeExists(pluginFile, deps.fsApi)) {
    try {
      const pluginData = readJsonSanitized(pluginFile, deps.context, deps.fsApi);
      for (const pluginId of extractPluginIds(pluginData)) {
        if (options.target && !matchesTarget(pluginId, options.target)) continue;
        const ev = [
          evidence('claude_config', 'plugin_inventory_entry_present', '$HOME/.claude/plugins'),
        ];
        surfaces.push(
          makeSurface({
            system: options.target || pluginId,
            type: 'plugin',
            runtime: 'claude-code',
            scope: 'user',
            identifier: pluginId,
            provenance: 'claude_plugin_inventory',
            presence: state('present', ev),
            installation: state('installed', ev),
            configuration: state('configured', ev),
            authentication: state('unverified'),
            operation: state('unverified'),
            evidence: ev,
          }),
        );
      }
    } catch {
      return sourceResult('claude_config', 'checked', surfaces, ['claude_plugin_inventory_invalid']);
    }
  }
  return sourceResult('claude_config', 'checked', surfaces);
}

function tomlValueForInventory(raw) {
  const value = String(raw).trim();
  try {
    return JSON.parse(value);
  } catch {
    const singleQuoted = value.match(/^'([^']*)'$/);
    return singleQuoted ? singleQuoted[1] : null;
  }
}

function stripTomlInventoryComment(raw) {
  let quoted = false;
  let escaped = false;
  for (let index = 0; index < raw.length; index += 1) {
    const char = raw[index];
    if (escaped) { escaped = false; continue; }
    if (char === '\\' && quoted) { escaped = true; continue; }
    if (char === '"') quoted = !quoted;
    if (char === '#' && !quoted) return raw.slice(0, index).trim();
  }
  return raw.trim();
}

function parseTomlStructure(content) {
  const sections = [];
  let current = null;
  for (const rawLine of String(content).split(/\r?\n/)) {
    const line = stripTomlInventoryComment(rawLine);
    if (!line || line.startsWith('#')) continue;
    const table = line.match(/^\[([^\]]+)\]$/);
    if (table) {
      current = { table: table[1], keys: new Set(), values: {} };
      sections.push(current);
      continue;
    }
    const key = line.match(/^([A-Za-z0-9_-]+)\s*=\s*(.+)$/);
    if (key && current) {
      current.keys.add(key[1]);
      current.values[key[1]] = tomlValueForInventory(key[2]);
    }
  }
  return sections;
}

function tomlIdentifier(table, prefix) {
  if (!table.startsWith(`${prefix}.`)) return null;
  return table
    .slice(prefix.length + 1)
    .replace(/^["']|["']$/g, '');
}

function surfacesFromCodexToml(content, source, scope, target) {
  const surfaces = [];
  for (const section of parseTomlStructure(content)) {
    const mcpName = tomlIdentifier(section.table, 'mcp_servers');
    const pluginName = tomlIdentifier(section.table, 'plugins');
    if (mcpName && (!target || matchesTarget(mcpName, target))) {
      const hosted = section.keys.has('url');
      const ev = [evidence(source, 'mcp_table_present', source)];
      const config = section.values;
      surfaces.push(
        makeSurface({
          system: target || mcpName,
          type: 'mcp',
          runtime: 'codex',
          scope: hosted ? 'hosted' : scope,
          identifier: mcpName,
          provenance: source,
          presence: state('present', ev),
          installation: state(hosted ? 'not_applicable' : 'unverified', ev),
          configuration: state('configured', ev),
          authentication: state('unverified'),
          operation: state('unverified'),
          credential_reference: credentialReference(config),
          mcp_binding: mcpBinding(config, hosted),
          evidence: ev,
        }),
      );
    }
    if (pluginName && (!target || matchesTarget(pluginName, target))) {
      const ev = [evidence(source, 'plugin_table_present', source)];
      surfaces.push(
        makeSurface({
          system: target || pluginName,
          type: 'plugin',
          runtime: 'codex',
          scope,
          identifier: pluginName,
          provenance: source,
          presence: state('present', ev),
          installation: state('unverified', ev),
          configuration: state('configured', ev),
          authentication: state('unverified'),
          operation: state('unverified'),
          evidence: ev,
        }),
      );
    }
  }
  return surfaces;
}

function collectCodexConfig(options, deps) {
  const file = deps.codexConfigPath;
  if (!file || !safeExists(file, deps.fsApi)) {
    return sourceResult('codex_config', 'unsupported', [], ['codex_config_absent']);
  }
  try {
    const content = deps.fsApi.readFileSync(file, 'utf8');
    return sourceResult(
      'codex_config',
      'checked',
      surfacesFromCodexToml(content, 'codex_config:user', 'user', options.target),
    );
  } catch {
    return sourceResult('codex_config', 'skipped', [], ['codex_config_unreadable']);
  }
}

function collectProjectClaude(options, deps) {
  const settingsFile = path.join(deps.projectRoot, '.claude', 'settings.json');
  const mcpFile = path.join(deps.projectRoot, '.mcp.json');
  const surfaces = [];
  let checked = false;
  for (const [file, source] of [
    [settingsFile, 'project_claude:settings'],
    [mcpFile, 'project_claude:mcp_json'],
  ]) {
    if (!safeExists(file, deps.fsApi)) continue;
    checked = true;
    try {
      const data = readJsonSanitized(file, deps.context, deps.fsApi);
      surfaces.push(
        ...surfacesFromMcpMap(data.mcpServers, source, 'claude-code', 'project', options.target),
      );
      for (const plugin of Object.keys(data.enabledPlugins || {})) {
        if (options.target && !matchesTarget(plugin, options.target)) continue;
        const ev = [evidence(source, 'plugin_enabled_in_project', logicalPath(file, deps.context))];
        surfaces.push(
          makeSurface({
            system: options.target || plugin,
            type: 'plugin',
            runtime: 'claude-code',
            scope: 'project',
            identifier: plugin,
            provenance: source,
            presence: state('present', ev),
            installation: state('unverified', ev),
            configuration: state('configured', ev),
            evidence: ev,
          }),
        );
      }
    } catch {
      return sourceResult('project_claude', 'skipped', surfaces, ['project_claude_config_invalid']);
    }
  }
  return checked
    ? sourceResult('project_claude', 'checked', surfaces)
    : sourceResult('project_claude', 'skipped', [], ['project_claude_config_absent']);
}

function collectProjectCodex(options, deps) {
  const file = path.join(deps.projectRoot, '.codex', 'config.toml');
  if (!safeExists(file, deps.fsApi)) {
    return sourceResult('project_codex', 'skipped', [], ['project_codex_config_absent']);
  }
  try {
    const content = deps.fsApi.readFileSync(file, 'utf8');
    return sourceResult(
      'project_codex',
      'checked',
      surfacesFromCodexToml(content, 'project_codex:config', 'project', options.target),
    );
  } catch {
    return sourceResult('project_codex', 'skipped', [], ['project_codex_config_unreadable']);
  }
}

function sanitizeProbeOutput(value, context) {
  return sanitizeString(String(value || '').replace(/[A-Za-z0-9_-]{48,}/g, '[REDACTED]'), context);
}

function defaultRunner(command, args, policy) {
  const safeEnv = {
    PATH: process.env.PATH || '',
    LANG: process.env.LANG || 'C',
    LC_ALL: process.env.LC_ALL || 'C',
    CI: '1',
    NO_UPDATE_NOTIFIER: '1',
    npm_config_update_notifier: 'false',
  };
  const result = spawnSync(command, args, {
    encoding: 'utf8',
    shell: false,
    timeout: policy.timeout,
    maxBuffer: 64 * 1024,
    env: safeEnv,
  });
  return {
    code: Number.isInteger(result.status) ? result.status : 1,
    stdout: result.stdout || '',
    stderr: result.stderr || '',
    sideEffectDetected: false,
  };
}

function runN1Probe(adapterName, deps) {
  if (REMOTE_RUNNERS.has(adapterName)) {
    return { status: 'skipped', warning: 'remote_runner_forbidden' };
  }
  const adapter = N1_ADAPTERS[adapterName];
  if (!adapter || !adapter.adapter_allowlisted) {
    return { status: 'skipped', warning: 'n1_adapter_not_allowlisted' };
  }
  if (adapter.network_expected || adapter.installation_possible) {
    return { status: 'skipped', warning: 'n1_adapter_policy_violation' };
  }
  if (!adapter.timeout_enforced || !adapter.stdout_sanitized || !adapter.stderr_sanitized) {
    return { status: 'skipped', warning: 'n1_adapter_incomplete_policy' };
  }
  if (typeof deps.runner !== 'function') {
    return { status: 'skipped', warning: 'n1_runner_unavailable' };
  }

  const result = deps.runner(adapter.command, adapter.args, {
    timeout: deps.timeoutMs,
    networkExpected: false,
    installationPossible: false,
  });
  if (result.sideEffectDetected) {
    return { status: 'skipped', warning: 'n1_side_effect_detected' };
  }
  return {
    status: result.code === 0 ? 'checked' : 'skipped',
    version: result.code === 0 ? sanitizeProbeOutput(result.stdout, deps.context) : null,
    warning: result.code === 0 ? null : 'n1_probe_failed',
    stdout_sanitized: true,
    stderr_sanitized: true,
    timeout_enforced: true,
  };
}

function mergeState(left, right, surface, field) {
  if (!left) return right;
  if (!right) return left;
  if (left.state === right.state) {
    return {
      ...left,
      evidence: [...(left.evidence || []), ...(right.evidence || [])],
    };
  }
  if (left.state === 'unverified') return right;
  if (right.state === 'unverified') return left;
  surface.warnings.push(`conflicting_${field}_evidence`);
  return state('unverified', [...(left.evidence || []), ...(right.evidence || [])]);
}

function mergeSurfaces(surfaces) {
  const byId = new Map();
  for (const candidate of surfaces) {
    if (!byId.has(candidate.surface_id)) {
      byId.set(candidate.surface_id, structuredClone(candidate));
      continue;
    }
    const current = byId.get(candidate.surface_id);
    for (const field of [
      'version',
      'presence',
      'installation',
      'configuration',
      'authentication',
      'operation',
      'drift',
    ]) {
      current[field] = mergeState(current[field], candidate[field], current, field);
    }
    current.evidence.push(...candidate.evidence);
    current.warnings.push(...candidate.warnings);
    current.probe_required = current.probe_required || candidate.probe_required;
  }
  return [...byId.values()]
    .map((surface) => ({
      ...surface,
      evidence: [...new Map(surface.evidence.map((item) => [canonicalStringify(item), item])).values()],
      warnings: [...new Set(surface.warnings)].sort(),
    }))
    .sort((a, b) => a.surface_id.localeCompare(b.surface_id));
}

function unverifiedDependencyEvidence(executableIdentifier) {
  return {
    state: 'installed_unverified',
    executable_identifier: executableIdentifier,
    exact_version: null,
    manager_or_origin: null,
    identity_digest: null,
    receipt_ref: null,
  };
}

function exactDependencyEvidence(value, executableIdentifier) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return null;
  if (value.state !== 'installed_exact') return null;
  if (value.executable_identifier !== executableIdentifier) return null;
  if (!/^v?\d+(?:\.\d+)+(?:[-+][0-9A-Za-z.-]+)?$/.test(value.exact_version || '')) return null;
  if (!SAFE_EVIDENCE_PATTERN.test(value.manager_or_origin || '')) return null;
  if (!IDENTITY_DIGEST_PATTERN.test(value.identity_digest || '')) return null;
  if (!SAFE_EVIDENCE_PATTERN.test(value.receipt_ref || '')) return null;
  return {
    state: 'installed_exact',
    executable_identifier: value.executable_identifier,
    exact_version: value.exact_version,
    manager_or_origin: value.manager_or_origin,
    identity_digest: value.identity_digest,
    receipt_ref: value.receipt_ref,
  };
}

function classifySurfaceCompliance(surface, deps) {
  if (surface.type === 'bridge') {
    surface.compliance_state = 'not_applicable';
    surface.update_candidate = false;
    surface.drift = { ...state('aligned', surface.drift.evidence || []), reason: 'managed_bridge_external' };
    surface.handoff = 'operator-ui';
    return surface;
  }
  if (surface.type !== 'mcp') return surface;
  if (surface.scope === 'hosted') {
    surface.compliance_state = 'unverified';
    surface.update_candidate = false;
    surface.drift = { ...state('unverified'), reason: 'remote_endpoint_compliance_unverified' };
    return surface;
  }
  if (surface.mcp_binding?.dynamic_runner) {
    surface.compliance_state = 'legacy_dynamic_runner';
    surface.update_candidate = true;
    surface.drift = { ...state('drifted'), reason: 'legacy_dynamic_runner' };
    surface.warnings.push('legacy_dynamic_runner');
    if (surface.mcp_binding.floating_package_reference) {
      surface.warnings.push('floating_package_reference');
    }
    return surface;
  }

  const executableIdentifier = surface.mcp_binding?.executable_identifier;
  let resolved = null;
  if (executableIdentifier && typeof deps.resolveDependencyEvidence === 'function') {
    try {
      resolved = exactDependencyEvidence(
        deps.resolveDependencyEvidence({
          system: surface.system,
          surface_id: surface.surface_id,
          executable_identifier: executableIdentifier,
          runtime: surface.runtime,
          scope: surface.scope,
        }),
        executableIdentifier,
      );
    } catch {
      resolved = null;
    }
  }
  surface.dependency_evidence = resolved || unverifiedDependencyEvidence(executableIdentifier);
  if (resolved) {
    surface.compliance_state = 'compliant';
    surface.update_candidate = false;
    surface.drift = { ...state('aligned'), reason: 'exact_dependency_evidence' };
  } else {
    surface.compliance_state = 'unverified';
    surface.update_candidate = true;
    surface.drift = { ...state('unverified'), reason: 'exact_dependency_evidence_missing' };
    surface.warnings.push('exact_dependency_evidence_missing');
  }
  return surface;
}

function deriveNpmGlobalRoot(execPath) {
  const binDirectory = path.dirname(execPath);
  return path.resolve(binDirectory, '..', 'lib', 'node_modules');
}

function buildDeps(options, overrides = {}) {
  const homeDir = overrides.homeDir || os.homedir();
  const projectRoot = path.resolve(overrides.projectRoot || options.projectRoot || process.cwd());
  const context = {
    homeDir,
    projectRoot,
    username: overrides.username ?? os.userInfo().username,
    hostname: overrides.hostname ?? os.hostname(),
  };
  return {
    fsApi: overrides.fsApi || fs,
    homeDir,
    projectRoot,
    context,
    pathValue: overrides.pathValue ?? process.env.PATH ?? '',
    npmGlobalRoot:
      overrides.npmGlobalRoot === null
        ? null
        : overrides.npmGlobalRoot || deriveNpmGlobalRoot(process.execPath),
    pipxRoot:
      overrides.pipxRoot === null
        ? null
        : overrides.pipxRoot || path.join(homeDir, '.local', 'share', 'pipx', 'venvs'),
    dpkgStatusPath:
      overrides.dpkgStatusPath === null
        ? null
        : overrides.dpkgStatusPath || '/var/lib/dpkg/status',
    claudeConfigPath:
      overrides.claudeConfigPath === null
        ? null
        : overrides.claudeConfigPath || path.join(homeDir, '.claude.json'),
    codexConfigPath:
      overrides.codexConfigPath === null
        ? null
        : overrides.codexConfigPath || path.join(homeDir, '.codex', 'config.toml'),
    runner: overrides.runner || defaultRunner,
    resolveDependencyEvidence: overrides.resolveDependencyEvidence,
    timeoutMs: options.timeoutMs,
    clock: overrides.clock || Date.now,
    now: overrides.now || (() => new Date().toISOString()),
    platform: overrides.platform || process.platform,
    arch: overrides.arch || process.arch,
  };
}

function runtimeVersion(binary, options, deps) {
  const resolved = resolveExecutable(binary, deps.pathValue, deps.fsApi);
  if (!resolved) return { value: null, ...state('not_applicable') };
  const ev = [evidence('path', 'runtime_binary_present', logicalPath(resolved, deps.context))];
  if (options.probeLevel === 'n0') return { value: null, ...state('unverified', ev) };
  const probe = runN1Probe(binary, deps);
  if (probe.status === 'checked') {
    return { value: probe.version, ...state('proven', ev) };
  }
  return { value: null, ...state('unverified', ev), warning: probe.warning };
}

function validateInventory(inventory, maxSurfaces) {
  const failures = [];
  if (inventory.surfaces.length > maxSurfaces) failures.push('max_surfaces_exceeded');
  const ids = inventory.surfaces.map((surface) => surface.surface_id);
  if (new Set(ids).size !== ids.length) failures.push('duplicate_surface_id');
  if (inventory.security.secret_values_read !== false) failures.push('secret_values_read');
  if (inventory.snapshot.persistence !== 'none') failures.push('snapshot_persistence_forbidden');
  if (!MODES.has(inventory.capture_mode)) failures.push('invalid_capture_mode');
  for (const surface of inventory.surfaces) {
    if (surface.surface_id !== createSurfaceId(surface)) failures.push('unstable_surface_id');
    if (!SURFACE_TYPES.has(surface.type)) failures.push('invalid_surface_type');
    if (!RUNTIMES.has(surface.runtime)) failures.push('invalid_runtime');
    if (!SCOPES.has(surface.scope)) failures.push('invalid_scope');
    if (!COMPLIANCE_STATES.has(surface.compliance_state)) failures.push('invalid_compliance_state');
    if (typeof surface.update_candidate !== 'boolean') failures.push('invalid_update_candidate');
    if (typeof surface.drift?.reason !== 'string' || !surface.drift.reason) failures.push('invalid_drift_reason');
    for (const [field, accepted] of Object.entries(STATE_ENUMS)) {
      if (!accepted.has(surface[field]?.state)) failures.push(`invalid_${field}_state`);
      if (!Array.isArray(surface[field]?.evidence)) failures.push(`invalid_${field}_evidence`);
    }
  }
  return [...new Set(failures)];
}

function collectInventory(rawOptions, overrides = {}) {
  const options = normalizeOptions(rawOptions);
  const deps = buildDeps(options, overrides);
  const collectors = [
    collectPath,
    collectProjectManifests,
    collectProjectBins,
    collectNpmGlobal,
    collectPipx,
    collectDpkg,
    collectClaudeConfig,
    collectCodexConfig,
    collectProjectClaude,
    collectProjectCodex,
  ];
  const results = [];
  const startedAt = deps.clock();

  for (const collector of collectors) {
    if (deps.clock() - startedAt >= options.timeoutMs) {
      results.push(
        sourceResult('inventory_deadline', 'skipped', [], ['inventory_timeout_reached']),
      );
      break;
    }
    try {
      results.push(collector(options, deps));
    } catch (error) {
      results.push(
        sourceResult(collector.name.replace(/^collect/, '').toLowerCase(), 'skipped', [], [
          `collector_failed:${error.name}`,
        ]),
      );
    }
  }

  let surfaces = mergeSurfaces(results.flatMap((result) => result.surfaces))
    .map((surface) => classifySurfaceCompliance(surface, deps));
  const sourcesSkipped = results
    .filter((result) => result.status !== 'checked')
    .map((result) => ({
      source: result.source,
      status: result.status,
      warnings: result.warnings,
    }));

  if (options.probeLevel === 'n1') {
    for (const surface of surfaces.filter((item) => item.type === 'cli')) {
      const probe = runN1Probe(surface.identifier, deps);
      if (probe.status === 'checked') {
        surface.version = {
          value: probe.version,
          ...state('proven', [
            evidence('n1', 'allowlisted_version_probe', surface.identifier),
          ]),
        };
      } else {
        surface.warnings.push(probe.warning);
        sourcesSkipped.push({
          source: `n1:${surface.surface_id}`,
          status: 'skipped',
          warnings: [probe.warning],
        });
      }
    }
  }

  if (surfaces.length > options.maxSurfaces) {
    surfaces = surfaces.slice(0, options.maxSurfaces);
    sourcesSkipped.push({
      source: 'surface_limit',
      status: 'skipped',
      warnings: ['max_surfaces_truncated'],
    });
  }

  const inventory = {
    schema_version: '2',
    snapshot: {
      source: 'recurring_inventory',
      captured_at: deps.now(),
      snapshot_ref: null,
      persistence: 'none',
    },
    capture_mode: options.mode,
    target: options.target,
    host: {
      os: deps.platform,
      architecture: deps.arch,
    },
    runtimes: {
      claude_code: {
        version: runtimeVersion('claude', options, deps),
      },
      codex: {
        version: runtimeVersion('codex', options, deps),
      },
    },
    sources_checked: results
      .filter((result) => result.status === 'checked')
      .map((result) => ({ source: result.source, status: 'checked' })),
    sources_skipped: sourcesSkipped,
    surfaces,
    facts: surfaces.map((surface) => ({
      surface_id: surface.surface_id,
      claim: 'surface_recorded_with_bounded_evidence',
    })),
    inferences: [],
    unverified: surfaces
      .filter(
        (surface) =>
          surface.authentication.state === 'unverified' ||
          surface.operation.state === 'unverified',
      )
      .map((surface) => {
        const fields = ['authentication', 'operation'].filter(
          (field) => surface[field].state === 'unverified',
        );
        return { surface_id: surface.surface_id, fields };
      }),
    security: {
      secret_values_read: false,
      sensitive_sources_accessed: [],
    },
    quality_gate: {
      passed: false,
      failures: [],
    },
  };

  inventory.quality_gate.failures = validateInventory(inventory, options.maxSurfaces);
  inventory.quality_gate.passed = inventory.quality_gate.failures.length === 0;
  inventory.snapshot.snapshot_ref = computeSnapshotRef(inventory, deps.context);
  let output = sanitizeForOutput({ surface_inventory: inventory }, deps.context);
  const serialized = JSON.stringify(output);
  const leakedIdentity = [
    deps.context.homeDir,
    deps.context.projectRoot,
    deps.context.username,
    deps.context.hostname,
  ]
    .filter((value) => value && String(value).length >= 3)
    .some((value) => serialized.includes(String(value)));
  if (leakedIdentity) {
    output.surface_inventory.quality_gate.failures.push('personal_identifier_not_sanitized');
  }
  if (serialized.includes('[CIRCULAR]')) {
    output.surface_inventory.quality_gate.failures.push('circular_value_in_output');
  }
  output.surface_inventory.quality_gate.failures = [
    ...new Set(output.surface_inventory.quality_gate.failures),
  ];
  output.surface_inventory.quality_gate.passed =
    output.surface_inventory.quality_gate.failures.length === 0;
  output.surface_inventory.snapshot.snapshot_ref = computeSnapshotRef(
    output.surface_inventory,
    deps.context,
  );
  return sanitizeForOutput(output, deps.context);
}

function normalizeOptions(options = {}) {
  const candidateIdentifiers = normalizeCandidateIdentifiers(
    options.candidateIdentifiers || options.candidate_identifiers || {},
  );
  const normalized = {
    target: options.target ? normalizeComponent(options.target) : null,
    mode: options.mode || 'target_specific',
    probeLevel: options.probeLevel || options.probe_level || 'n0',
    format: options.format || 'json',
    projectRoot: options.projectRoot || options.project_root || process.cwd(),
    timeoutMs: Number(options.timeoutMs || options.timeout_ms || DEFAULT_TIMEOUT_MS),
    maxSurfaces: Number(options.maxSurfaces || options.max_surfaces || DEFAULT_MAX_SURFACES),
    candidateIdentifiers,
  };
  const errors = [];
  if (!MODES.has(normalized.mode)) errors.push('invalid mode');
  if (!PROBE_LEVELS.has(normalized.probeLevel)) errors.push('invalid probe level');
  if (!FORMATS.has(normalized.format)) errors.push('invalid format');
  if (normalized.mode === 'target_specific' && !normalized.target) {
    errors.push('target is required for target_specific mode');
  }
  if (!Number.isInteger(normalized.timeoutMs) || normalized.timeoutMs < 50) {
    errors.push('timeout_ms must be an integer >= 50');
  }
  if (!Number.isInteger(normalized.maxSurfaces) || normalized.maxSurfaces < 1) {
    errors.push('max_surfaces must be an integer >= 1');
  }
  if (errors.length > 0) {
    const error = new Error(errors.join('; '));
    error.code = 'INVALID_ARGUMENTS';
    throw error;
  }
  return normalized;
}

function parseArgs(argv) {
  const options = {
    candidateIdentifiers: {
      canonical_name: null,
      binary_names: [],
      package_names: { npm: [], pipx: [] },
    },
  };
  for (let index = 0; index < argv.length; index += 1) {
    const flag = argv[index];
    if (!flag.startsWith('--')) throw new Error(`unexpected argument: ${flag}`);
    const key = flag.slice(2);
    const value = argv[index + 1];
    if (!value || value.startsWith('--')) throw new Error(`missing value for --${key}`);
    index += 1;
    if (key === 'target') options.target = value;
    else if (key === 'candidate-name') {
      if (
        options.candidateIdentifiers.canonical_name &&
        options.candidateIdentifiers.canonical_name !== value
      ) {
        throw new Error('candidate-name may not change within one invocation');
      }
      options.candidateIdentifiers.canonical_name = value;
    } else if (key === 'candidate-bin') {
      options.candidateIdentifiers.binary_names.push(value);
    } else if (key === 'candidate-package') {
      const separator = value.indexOf(':');
      if (separator <= 0 || separator === value.length - 1) {
        throw new Error('candidate-package must use manager:package');
      }
      const manager = value.slice(0, separator);
      const packageName = value.slice(separator + 1);
      if (!CANDIDATE_MANAGERS.has(manager)) {
        throw new Error(`unsupported candidate package manager: ${manager}`);
      }
      options.candidateIdentifiers.package_names[manager].push(packageName);
    }
    else if (key === 'mode') options.mode = value;
    else if (key === 'probe-level') options.probeLevel = value;
    else if (key === 'format') options.format = value;
    else if (key === 'project-root') options.projectRoot = value;
    else if (key === 'timeout-ms') options.timeoutMs = value;
    else if (key === 'max-surfaces') options.maxSurfaces = value;
    else throw new Error(`unknown option: --${key}`);
  }
  return normalizeOptions(options);
}

function sanitizedCliError(error) {
  const code = error.code || 'INVALID_REQUEST';
  return JSON.stringify({ error: code, message: sanitizeString(error.message, {
    homeDir: os.homedir(),
    projectRoot: process.cwd(),
    username: os.userInfo().username,
    hostname: os.hostname(),
  }) });
}

function main(argv = process.argv.slice(2)) {
  try {
    const options = parseArgs(argv);
    const output = collectInventory(options);
    process.stdout.write(`${JSON.stringify(output, null, 2)}\n`);
    return 0;
  } catch (error) {
    process.stderr.write(`${sanitizedCliError(error)}\n`);
    return 2;
  }
}

if (require.main === module) {
  process.exitCode = main();
}

module.exports = {
  N1_ADAPTERS,
  REMOTE_RUNNERS,
  canonicalStringify,
  collectInventory,
  computeSnapshotRef,
  createSurfaceId,
  main,
  matchesTarget,
  matchesCandidate,
  normalizeCandidateIdentifiers,
  normalizeComponent,
  normalizeOptions,
  parseArgs,
  parseDpkgStatus,
  runN1Probe,
  sanitizeForOutput,
};
