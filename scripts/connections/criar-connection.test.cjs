'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const repoRoot = path.resolve(__dirname, '..', '..');

function read(relativePath) {
  return fs.readFileSync(path.join(repoRoot, relativePath), 'utf8');
}

const workflow = read('workflows/connections/criar-connection.yaml');
const define = read('workflows/connections/define/DEFINE_criar-connection.md');
const command = read('.claude/commands/connections/criar-connection.md');
const assessment = read('tasks/connections/avaliar-connection.md');
const validationTask = read('tasks/connections/validar-connection.md');
const validationScript = read('scripts/connections/validar-connection.cjs');
const ark = read('.claude/agents/elpisArk.md');
const spencer = read('.claude/agents/elpisSpencer.md');

function position(source, needle) {
  const index = source.indexOf(needle);
  assert.notEqual(index, -1, `missing ${needle}`);
  return index;
}

function topLevelList(source, key, nextKey) {
  const start = position(source, `${key}:\n`) + key.length + 2;
  const end = position(source.slice(start), `\n${nextKey}:`) + start;
  return source.slice(start, end)
    .split('\n')
    .map((line) => line.match(/^  - (.+)$/)?.[1])
    .filter(Boolean);
}

test('C1 command aponta para lifecycle completo', () => {
  assert.match(command, /lifecycle governado de criacao/);
  assert.match(command, /workflows\/connections\/criar-connection\.yaml/);
  assert.match(command, /valida, assimila/);
});

test('C2 elicitacao adaptativa permanece explicita', () => {
  assert.match(workflow, /mode: adaptive/);
  assert.match(workflow, /extract_all_explicit_inputs: true/);
  assert.match(workflow, /ask_only_missing_or_ambiguous: true/);
});

test('C3 avaliacao precede qualquer plan ou execute', () => {
  const evaluate = position(workflow, 'id: "executar-avaliacao"');
  assert.ok(evaluate < position(workflow, 'id: "planejar-cli"'));
  assert.ok(evaluate < position(workflow, 'id: "planejar-mcp"'));
  assert.ok(evaluate < position(workflow, 'id: "executar-cli"'));
});

test('C4 inventario da avaliacao e reutilizado sem scan sequencial duplicado', () => {
  assert.match(workflow, /owner_step: "executar-avaliacao"/);
  assert.match(workflow, /consume_assessment_snapshot: true/);
  assert.match(workflow, /duplicate_scan_for_sequence_forbidden: true/);
  assert.match(workflow, /execute_inventariar_connections_again: false/);
  assert.match(workflow, /execute_only_after: operator-ui-completed/);
});

test('C5 CLI possui plan, approval e execute separados', () => {
  assert.ok(position(workflow, 'id: "planejar-cli"') < position(workflow, 'id: "executar-cli"'));
  assert.match(workflow, /explicit_installation_approval/);
  assert.match(workflow, /installation_approval\.plan_ref == approved_plan_ref/);
});

test('C6 MCP possui plan, approval e execute separados', () => {
  assert.ok(position(workflow, 'id: "planejar-mcp"') < position(workflow, 'id: "executar-mcp"'));
  assert.match(workflow, /explicit_configuration_approval/);
  assert.match(workflow, /configuration_approval\.plan_ref == approved_plan_ref/);
});

test('C7 managed bridge termina em operator-ui', () => {
  assert.match(workflow, /on_managed_bridge:[\s\S]*terminal: operator_action_required[\s\S]*next_artifact: operator-ui/);
});

test('C8 wrapper termina em decision_required', () => {
  assert.match(workflow, /on_wrapper:\n\s+terminal: decision_required/);
});

test('C9 blocked e pending nao avancam automaticamente', () => {
  assert.match(workflow, /on_pending:\n\s+terminal: decision_required/);
  assert.match(workflow, /on_blocked:\n\s+terminal: blocked/);
});

test('C10 ausencia de approval nunca autoriza mutacao', () => {
  assert.match(workflow, /eligible_for_plan_is_authorized_to_execute: false/);
  assert.match(workflow, /explicit_approval_matches_plan_ref/);
  assert.match(workflow, /on_approval_missing:\n\s+terminal: decision_required/g);
});

test('C11 login e OAuth sao exclusivos do operador', () => {
  assert.match(workflow, /performed_by: operator/);
  assert.match(workflow, /execute_login: false/);
  assert.match(workflow, /operator_confirmation_proves_authentication: false/);
});

test('C12 standard create produz validation_summary', () => {
  assert.match(validationTask, /lifecycle_context=create/);
  assert.match(validationScript, /function createValidationSummary/);
  assert.match(validationScript, /output\.validation_summary = createValidationSummary\(output\)/);
});

test('C13 standard fora de create preserva handoff legado', () => {
  assert.match(validationScript, /if \(request\.lifecycle_context === 'create'\)/);
  assert.match(validationScript, /next_task:[\s\S]*'none'[\s\S]*'atualizar-connection'/);
  assert.match(validationTask, /Standard sem contexto continua usando/);
});

test('C14 prove_absence permanece separado e compativel', () => {
  const absence = validationScript.slice(
    position(validationScript, 'function validateAbsenceRequest'),
    position(validationScript, 'function validateRequest'),
  );
  assert.doesNotMatch(absence, /lifecycle_context/);
  assert.match(validationTask, /`prove_absence` rejeita o campo/);
});

test('C15 assimilacao usa initial', () => {
  assert.match(workflow, /id: "executar-assimilacao"[\s\S]*assimilation_mode: initial/);
});

test('C16 assimilacao exige catalogo e validation summary integros', () => {
  assert.match(workflow, /catalog_digest matches '\^sha256/);
  assert.match(workflow, /source_digest matches '\^sha256/);
  assert.match(workflow, /validation_summary\.validation_ref != null/);
  assert.match(workflow, /asset_scope\.types subset_of/);
});

test('C17 handoffs Ark permanecem proposed', () => {
  assert.match(workflow, /allowed_status: proposed/);
  assert.match(workflow, /authorization_required: true/);
  assert.match(define, /status: proposed/);
});

test('C18 nenhum meta-workflow e executado automaticamente', () => {
  assert.match(workflow, /automatic_meta_workflow_execution: false/);
  assert.match(workflow, /execute_meta_workflow: false/);
  assert.match(workflow, /forbidden_automatic_execution:/);
});

test('C19 status tecnico e assimilacao sao independentes', () => {
  assert.match(workflow, /technical_connection_status:/);
  assert.match(workflow, /assimilation_status:/);
  assert.match(workflow, /independent: true/);
});

test('C20 existem exatamente seis terminais', () => {
  assert.deepEqual(topLevelList(workflow, 'terminal', 'terminal_semantics'), [
    'success',
    'partial_success',
    'blocked',
    'decision_required',
    'operator_action_required',
    'failed',
  ]);
});

test('C21 maintenance handoff encerra o macro', () => {
  assert.match(workflow, /terminal_after_handoff: true/);
  assert.match(workflow, /status: proposed/);
  assert.match(workflow, /emit_maintenance_handoff_and_stop/);
});

test('C22 update e remove nao sao executados pelo sequence create', () => {
  const sequence = workflow.slice(position(workflow, 'sequence:'));
  assert.doesNotMatch(sequence, /task: "tasks\/connections\/(atualizar|remover)-connection\.md"/);
  assert.match(workflow, /execute_inside_create: false/);
});

test('C23 resume artifact e efemero', () => {
  assert.match(workflow, /resume_artifact:[\s\S]*persistence: none/);
  assert.match(workflow, /state_store: none/);
});

test('C24 workflow-state nao e dependencia ativa', () => {
  assert.doesNotMatch(`${workflow}\n${define}\n${command}`, /\.aiox\/workflow-state/);
});

test('C25 resume exige freshness antes de efeitos', () => {
  assert.match(workflow, /freshness_before_effect: required/);
  assert.match(workflow, /freshness_checks: \[\]/);
  assert.match(workflow, /plan_ref_recalculated_fresh == approved_plan_ref/);
});

test('C26 approval stale e rejeitado', () => {
  assert.match(workflow, /stale_approval_rejected: true/);
  assert.match(workflow, /approval_stale:[\s\S]*replan_and_request_new_approval/);
});

test('C27 N0 nao promove autenticacao ou operacao', () => {
  assert.match(workflow, /n0_bridge:[\s\S]*authentication: unverified[\s\S]*operation: unverified/);
  assert.match(assessment, /N0 nunca promove/);
});

test('C28 safety constitucional esta completo', () => {
  for (const key of [
    'install_without_explicit_authorization',
    'authentication_by_agent',
    'secret_reading',
    'automatic_meta_workflow_execution',
    'automatic_intelligence_mutation',
  ]) {
    assert.match(workflow, new RegExp(`${key}: false`));
  }
});

test('C29 Spencer e owner funcional e Ark e condutor', () => {
  assert.match(workflow, /functional_owner: "elpisSpencer"/);
  assert.match(workflow, /workflow_conductor: "elpisArk"/);
  assert.match(spencer, /owner funcional atual/);
  assert.match(ark, /meta-workflows que mudam inteligência/);
});

test('C30 nenhum contrato depende do parent ou sibling', () => {
  const sources = [workflow, define, command, assessment, validationTask, ark, spencer];
  for (const source of sources) {
    assert.doesNotMatch(source, /\/home\/[^\s]+\/Umbrella/);
    assert.doesNotMatch(source, /\.\.\/OrisonOs/);
  }
});
