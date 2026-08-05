#!/usr/bin/env node
'use strict';

const core = require('./validar-connection.cjs');

const NTN_ADAPTER_ID = 'ntn-cli-read-v1';
const NTN_DEFINITION_REF = 'ntn-current-user-read-v1';
const NTN_EXECUTABLE = 'ntn';
const NTN_ARGUMENTS = Object.freeze([
  'api',
  'v1/users/me',
  '--notion-version',
  '2026-03-11',
]);

const NTN_READ_DEFINITION = Object.freeze({
  definition_ref: NTN_DEFINITION_REF,
  adapter_family: 'cli',
  level: 'n2',
  mutation: 'none',
  operation_id: 'retrieve-token-user',
  schema_or_admin: false,
  timeout_ms: 5000,
  output_limit: 2048,
  expected_result_contract: Object.freeze({
    contract: 'adapter_status',
    success_states: Object.freeze(['success']),
  }),
  cleanup_definition_ref: null,
  execution: Object.freeze({
    arguments: NTN_ARGUMENTS,
  }),
});

const NTN_DEFINITION_HASH = core.computeDefinitionHash(NTN_READ_DEFINITION);
const NTN_DEFINITIONS = Object.freeze({
  [NTN_DEFINITION_REF]: NTN_READ_DEFINITION,
});

const NTN_ADAPTER_CONTRACT = Object.freeze({
  adapter_id: NTN_ADAPTER_ID,
  executable_identifier: NTN_EXECUTABLE,
  network: 'expected',
  mutation: 'none',
  authentication_error_code: 'unauthorized',
  raw_output_suppressed: true,
});

const EXTERNAL_VALIDATION = Object.freeze({
  status: 'unverified_candidate',
  real_ntn_execution_required: true,
});

function parseJsonObject(value) {
  if (typeof value !== 'string' || value.trim() === '') return null;
  try {
    const parsed = JSON.parse(value);
    return parsed && typeof parsed === 'object' && !Array.isArray(parsed)
      ? parsed
      : null;
  } catch {
    return null;
  }
}

function validUserEnvelope(value) {
  return (
    value?.object === 'user' &&
    typeof value.id === 'string' &&
    value.id.trim() !== '' &&
    (value.type === 'person' || value.type === 'bot')
  );
}

function structuredUnauthorized(value) {
  return (
    value?.object === 'error' &&
    value.code === 'unauthorized' &&
    value.status === 401
  );
}

function suppressedResult(state, evidence, scopes = {}) {
  return {
    state,
    evidence: [...evidence, 'raw_output_suppressed'],
    authentication_scope: scopes.authentication_scope || 'unverified',
    permission_scope: scopes.permission_scope || 'unverified',
  };
}

function classifyNtnResponse(baseResult) {
  const stdout = parseJsonObject(baseResult?.stdout);
  const stderr = parseJsonObject(baseResult?.stderr);

  if (structuredUnauthorized(stdout) || structuredUnauthorized(stderr)) {
    return suppressedResult('auth_failure', ['structured_unauthorized']);
  }

  if (baseResult?.state === 'success' && validUserEnvelope(stdout)) {
    return suppressedResult(
      'success',
      ['response_contract_valid'],
      {
        authentication_scope: 'retrieve-token-user',
        permission_scope: 'read-current-token-user',
      },
    );
  }

  return suppressedResult('ambiguous_error', ['response_contract_unverified']);
}

function definitionMatchesContract(definition) {
  try {
    return (
      core.computeDefinitionHash(definition) === NTN_DEFINITION_HASH &&
      definition.definition_ref === NTN_DEFINITION_REF &&
      definition.operation_id === NTN_READ_DEFINITION.operation_id &&
      definition.level === 'n2' &&
      definition.mutation === 'none' &&
      definition.schema_or_admin === false &&
      core.canonicalStringify(definition.execution.arguments) ===
        core.canonicalStringify(NTN_ARGUMENTS)
    );
  } catch {
    return false;
  }
}

function createNtnAdapter(deps = {}) {
  const baseCliAdapter = core.adapterRegistry({
    ...deps,
    adapters: {},
  })['cli-local'];

  return {
    family: 'cli',
    execute({ definition, surface, ...input }) {
      if (
        !definitionMatchesContract(definition) ||
        surface?.identifier !== NTN_EXECUTABLE
      ) {
        return suppressedResult('ambiguous_error', ['adapter_contract_mismatch']);
      }

      const baseResult = baseCliAdapter.execute({
        ...input,
        definition,
        surface,
      });
      return classifyNtnResponse(baseResult);
    },
  };
}

function composeDependencies(deps = {}) {
  return {
    ...deps,
    definitions: {
      ...(deps.definitions || {}),
      ...NTN_DEFINITIONS,
    },
    adapters: {
      ...(deps.adapters || {}),
      [NTN_ADAPTER_ID]: createNtnAdapter(deps),
    },
  };
}

function planValidation(request, deps = {}) {
  return core.planValidation(request, composeDependencies(deps));
}

function executeValidation(request, approval, deps = {}) {
  return core.executeValidation(request, approval, composeDependencies(deps));
}

function main(argv = process.argv.slice(2), deps = {}) {
  return core.main(argv, composeDependencies(deps));
}

if (require.main === module) {
  process.exitCode = main();
}

module.exports = {
  EXTERNAL_VALIDATION,
  NTN_ADAPTER_CONTRACT,
  NTN_ADAPTER_ID,
  NTN_ARGUMENTS,
  NTN_DEFINITIONS,
  NTN_DEFINITION_HASH,
  NTN_DEFINITION_REF,
  NTN_READ_DEFINITION,
  classifyNtnResponse,
  composeDependencies,
  createNtnAdapter,
  executeValidation,
  main,
  planValidation,
};
