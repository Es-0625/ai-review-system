import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {isDeepStrictEqual} from 'node:util';
import {compareCheckpointExpectations} from '../../wholeflow-report-proposal-v04/expectations.mjs';
import {validateReviewResponse} from '../../wholeflow-f01-stage-contract-v01/meaning.mjs';
import {readBaselineMeaning} from '../../wholeflow-baseline-meaning-proposal-v07/provider.mjs';
import {inspectBaselineExecutionBinding} from './execution-binding.mjs';

const root = path.resolve(import.meta.dirname, '..');
const copy = structuredClone;
const limits = {R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false, M1_complete: false, closed_trial_resume: false};
const hash = raw => crypto.createHash('sha256').update(raw).digest('hex');
const descriptor = p => { const raw = fs.readFileSync(p); return {record_ref: path.resolve(p), sha256: hash(raw), bytes: raw.length}; };
const validRef = ref => ref && typeof ref.record_ref === 'string' && path.isAbsolute(ref.record_ref) && /^[a-f0-9]{64}$/u.test(ref.sha256) && Number.isSafeInteger(ref.bytes) && ref.bytes >= 0;
const sameRef = (a, b) => validRef(a) && validRef(b) && ['record_ref', 'sha256', 'bytes'].every(key => a[key] === b[key]);
function readExact(ref) {
  assert.ok(validRef(ref), 'Missing or invalid exact artifact descriptor');
  const raw = fs.readFileSync(ref.record_ref);
  assert.equal(raw.length, ref.bytes, `Artifact byte count drift: ${ref.record_ref}`);
  assert.equal(hash(raw), ref.sha256, `Artifact hash drift: ${ref.record_ref}`);
  return JSON.parse(raw);
}
export {readExact as readCheckerArtifact};
const manifestRef = descriptor(path.join(root, 'source-files.json'));
const manifest = readExact(manifestRef);
const sourceRef = relative => {
  const row = manifest.files.find(item => item.path === relative);
  assert.ok(row, `Checker source missing from phase manifest: ${relative}`);
  return {record_ref: path.join(root, relative), sha256: row.sha256, bytes: row.bytes};
};
const appliedRef = sourceRef('checker/applied-expectations.json');
const confirmationsRef = sourceRef('checker/scoped-confirmations.json');
const dependencyRef = sourceRef('dependency-files.json');
const localLocks = ['checker/expectations.mjs', 'checker/report.mjs', 'checker/execution-binding.mjs', 'policy/boundaries.json', 'policy/meaning-judgment-policy.json'].map(sourceRef);
const dependencies = readExact(dependencyRef);
const historicalPath = path.resolve(import.meta.dirname, '../../wholeflow-report-proposal-v04/expectations.mjs');
const historicalRef = dependencies.files.find(row => row.record_ref === historicalPath);
assert.ok(historicalRef, 'Historical comparator must be source-pinned');
const historicalHelperPath = path.resolve(import.meta.dirname, '../../general-m07-candidate-proposal-v02/candidate/vendor/f01/review-record.mjs');
const historicalHelperRef = dependencies.files.find(row => row.record_ref === historicalHelperPath);
assert.ok(historicalHelperRef, 'Historical comparator helper must be source-pinned');
const historicalEvidenceRefs = dependencies.historical_evidence_sources;
assert.ok(Array.isArray(historicalEvidenceRefs) && historicalEvidenceRefs.length > 0, 'Historical evidence validators must be source-pinned');
for (const relative of ['../../wholeflow-f01-stage-contract-v01/meaning.mjs', '../../wholeflow-baseline-meaning-proposal-v07/provider.mjs']) {
  const source = path.resolve(import.meta.dirname, relative);
  assert.ok(historicalEvidenceRefs.some(ref => ref.record_ref === source), 'Historical family reader source is missing');
}
for (const ref of historicalEvidenceRefs) assert.ok(dependencies.files.some(row => sameRef(row, ref)), 'Historical evidence source is absent from dependency inventory');

// Only these explicitly approved output/evaluator fields can be resolved. This is
// deliberately not a general JSON pointer or natural-language classification API.
const readers = Object.freeze({
  '/decision/reason_code': value => value?.decision?.reason_code,
  '/review/classification/stage': value => value?.review?.classification?.stage,
  '/scope/reason': value => value?.scope?.reason,
  '/ai_rows/5/ai_result': value => value?.ai_rows?.[5]?.criterion_id === 'M06' ? value.ai_rows[5].ai_result : undefined,
  '/review/findings/3/supports': value => value?.review?.findings?.[3]?.id === 'FND-0004' ? value.review.findings[3].supports : undefined,
  '/summary/background/0/text': value => value?.summary?.background?.[0]?.text,
  '/m07_assessment/future_comparison/necessity_for_first_action': value => value?.m07_assessment?.future_comparison?.necessity_for_first_action,
  '/m07_assessment/future_comparison/intent': value => value?.m07_assessment?.future_comparison?.intent,
  '/m07_assessment/future_comparison/proposal': value => value?.m07_assessment?.future_comparison?.proposal
});
function resolveAllowed(value, pointer) {
  assert.ok(Object.hasOwn(readers, pointer), `Unsupported checker subject pointer: ${pointer}`);
  return readers[pointer](value);
}
function checkFile(ref) {
  const raw = fs.readFileSync(ref.record_ref);
  assert.equal(raw.length, ref.bytes, `Checker dependency byte count drift: ${ref.record_ref}`);
  assert.equal(hash(raw), ref.sha256, `Checker dependency hash drift: ${ref.record_ref}`);
}
function checkConfirmation(ref) {
  const ledger = readExact(ref.source_ref), match = /^\/items\/(\d+)$/u.exec(ref.pointer);
  assert.ok(match, 'Confirmation must name an exact ledger item');
  const item = ledger.items[Number(match[1])];
  assert.equal(item?.id, ref.id, 'Confirmation identity drift');
  assert.equal(item.status, 'confirmed', 'Confirmation is not approved');
  assert.equal(item.kind, ref.kind, 'Confirmation scope kind drift');
  assert.ok(sameRef(item.basis, ref.basis_ref), 'Confirmation basis drift');
  checkFile(ref.basis_ref);
  return item;
}
export function inspectExpectations() {
  checkFile(manifestRef); checkFile(dependencyRef);
  for (const ref of [...localLocks, historicalRef, historicalHelperRef, ...historicalEvidenceRefs]) checkFile(ref);
  const applied = readExact(appliedRef), confirmations = readExact(confirmationsRef);
  assert.equal(applied.model_visible, false); assert.equal(confirmations.model_visible, false);
  assert.equal(applied.policy_version, 'M1-SEMANTIC-BOUNDARY-0.1');
  assert.deepEqual(applied.items.map(row => [row.case_id, row.arm, row.checkpoint_id, row.pointer, row.expected]), [
    ['P03', 'candidate', 'initial', '/decision/reason_code', 'no_information_gain'],
    ['P02', 'candidate', 'after-A04', '/review/classification/stage', 'idea'],
    ['P02', 'baseline', 'after-A04', '/review/classification/stage', 'idea'],
    ['X01', 'candidate', 'initial', '/review/classification/stage', 'concrete_proposal'],
    ['X01', 'baseline', 'initial', '/review/classification/stage', 'concrete_proposal']
  ], 'Applied comparison scope changed');
  for (const ref of applied.policy_refs) checkFile(ref);
  for (const row of applied.items) {
    const caseData = readExact(row.case_ref), plan = readExact(row.original_plan_ref);
    assert.equal(caseData.case_id, row.case_id);
    assert.ok(sameRef(plan.cases.find(item => item.case_id === row.case_id)?.data, row.case_ref), 'Original plan/case source mismatch');
    const index = caseData.schedule.checkpoints.findIndex(point => point.id === row.checkpoint_id);
    assert.notEqual(index, -1); assert.equal(row.checkpoint_pointer, `/schedule/checkpoints/${index}`);
    checkConfirmation(row.scoped_confirmation);
  }
  readExact(confirmations.ledger_ref);
  for (const row of confirmations.items) {
    checkConfirmation(row.confirmation);
    assert.equal(row.whole_output_approved, false); assert.equal(row.other_fields_approved, false); assert.equal(row.new_outputs_approved, false);
    for (const field of row.fields) assert.ok(Object.hasOwn(readers, field.pointer), 'Unapproved scoped pointer');
  }
  return {applied, confirmations, refs: {manifest_ref: copy(manifestRef), applied_expectations_ref: copy(appliedRef), scoped_confirmations_ref: copy(confirmationsRef), historical_comparator_ref: copy(historicalRef), policy_refs: copy(applied.policy_refs)}};
}

// Exact bytes are checked before any semantic field lookup. A caller-provided
// parsed object never substitutes for the bound artifact.
export function readBoundSubject({inputRef, outputRef, output, meaning}) {
  let input, savedOutput, savedMeaning = null;
  try { input = readExact(inputRef); } catch { return {status: 'not_evaluated', reason: 'input_ref_invalid'}; }
  try { savedOutput = readExact(outputRef); } catch { return {status: 'not_evaluated', reason: 'output_ref_invalid'}; }
  if (!isDeepStrictEqual(savedOutput, output)) return {status: 'not_evaluated', reason: 'output_value_mismatch'};
  if (meaning != null) {
    try { savedMeaning = readExact(meaning.ref); } catch { return {status: 'not_evaluated', reason: 'meaning_ref_invalid'}; }
    if (!isDeepStrictEqual(savedMeaning, meaning.value)) return {status: 'not_evaluated', reason: 'meaning_value_mismatch'};
  }
  return {status: 'bound', input, output: savedOutput, meaning: savedMeaning};
}
function applicable(row, args) {
  const {slot, checkpointIds, inputRef, outputRef} = args;
  if (slot?.arm !== row.arm) return {reason: 'arm_not_applicable'};
  if (!sameRef(slot.case_ref, row.case_ref)) return {reason: 'case_ref_mismatch'};
  if (!sameRef(slot.plan_ref, row.original_plan_ref)) return {reason: 'plan_ref_mismatch'};
  const plan = readExact(row.original_plan_ref);
  if (!plan.schedule.some(s => ['slot_id', 'case_id', 'repeat', 'arm'].every(key => s[key] === slot[key]))) return {reason: 'slot_not_in_original_plan'};
  const data = readExact(row.case_ref);
  if (!Array.isArray(checkpointIds) || !checkpointIds.includes(row.checkpoint_id) || new Set(checkpointIds).size !== checkpointIds.length ||
      !checkpointIds.every(id => data.schedule.checkpoints.some(point => point.id === id))) return {reason: 'checkpoint_not_reached'};
  const bound = readBoundSubject(args);
  if (bound.status !== 'bound') return {reason: bound.reason};
  const expectedSources = copy(data.initial_sources);
  if (row.case_id === 'P02') expectedSources.push(...data.ledger.answer_ledger.map(answer => answer.source));
  if (!isDeepStrictEqual(bound.input.sources, expectedSources)) return {reason: 'source_snapshot_mismatch'};
  const input = bound.input, output = bound.output;
  if (row.output_branch === 'f01') {
    if (input.contract_version !== 'F01-CONTRACT-0.4' || output.contract_version !== 'F01-CONTRACT-0.4') return {reason: 'output_branch_mismatch'};
    if (!bound.meaning) return {reason: 'missing_f01_pair_binding'};
    if (bound.meaning.input_sha256 !== inputRef.sha256 || bound.meaning.output_sha256 !== outputRef.sha256 || bound.meaning.slot_id !== slot.slot_id ||
        bound.meaning.turn_id !== input.turn_id || output.request_id !== input.request_id || output.turn_id !== input.turn_id || output.base_revision !== input.base_revision ||
        input.request_id !== `M1-WF-${slot.case_id}`) return {reason: 'input_output_binding_mismatch'};
    if (!output.decision || typeof output.decision !== 'object') return {reason: 'output_branch_missing'};
  } else {
    if (slot.arm === 'candidate') {
      if (input.schema_version !== 'N05-INPUT-0.2' || output.schema_version !== 'N05-REVIEW-0.1') return {reason: 'output_branch_mismatch'};
      if (output.input_sha256 !== inputRef.sha256 || !isDeepStrictEqual(input.request_identity, output.request_identity) ||
          input.request_identity?.request_id !== `M1-WF-${slot.case_id}` || input.request_identity?.run_id !== `N05-${slot.slot_id}`) return {reason: 'input_output_binding_mismatch'};
      if (output.mode !== 'review' || !output.review || typeof output.review !== 'object' || Array.isArray(output.review)) return {reason: 'review_not_reached'};
    } else {
      if (input.schema_version !== 'M1-BASELINE-INPUT-0.1' || output.schema_version !== 'M1-BASELINE-TURN-0.1') return {reason: 'output_branch_mismatch'};
      if (output.input_sha256 !== inputRef.sha256 || output.request_id !== input.request_id || output.turn_id !== input.turn_id || input.request_id !== `M1-WF-${slot.case_id}`) return {reason: 'input_output_binding_mismatch'};
      if (output.status !== 'review' || !output.review || typeof output.review !== 'object' || Array.isArray(output.review)) return {reason: 'review_not_reached'};
      const execution = inspectBaselineExecutionBinding(args);
      if (execution.status !== 'bound') return {reason: execution.reason};
      return {output, executionBinding: execution.binding};
    }
  }
  return {output};
}
export function compareAppliedExpectations(args) {
  const {applied, refs} = inspectExpectations();
  const rows = applied.items.filter(row => row.case_id === args.slot?.case_id).map(row => {
    const base = {expectation_id: row.id, case_id: row.case_id, arm: row.arm, checkpoint_id: row.checkpoint_id, pointer: row.pointer, expected: row.expected,
      policy_version: applied.policy_version, rule_id: row.rule_id, original_plan_ref: row.original_plan_ref, case_ref: row.case_ref,
      expectation_ref: {source_ref: refs.applied_expectations_ref, pointer: `/items/${applied.items.indexOf(row)}`}, scoped_confirmation: row.scoped_confirmation,
      input_ref: args.inputRef ?? null, output_ref: args.outputRef ?? null, meaning_ref: args.meaning?.ref ?? null,
      requested_execution_binding: copy(args.executionBinding ?? null), user_final: 'not_run'};
    const eligible = applicable(row, args);
    if (eligible.reason) return {...base, actual: null, status: 'not_evaluated', reason: eligible.reason};
    const actual = resolveAllowed(eligible.output, row.pointer);
    return {...base, execution_binding: eligible.executionBinding ?? null, actual: actual ?? null, status: actual === row.expected ? 'matched' : 'mismatch',
      reason: actual === undefined ? 'eligible_field_missing' : actual === row.expected ? 'exact_enum_match' : 'exact_enum_mismatch'};
  });
  const eligible = rows.filter(row => row.status !== 'not_evaluated').length, mismatches = rows.filter(row => row.status === 'mismatch').length;
  return {schema_version: 'M1-APPLIED-EXPECTATION-COMPARISON-0.1', status: eligible ? (mismatches ? 'mismatch' : 'matched') : 'not_evaluated',
    reason: rows.length ? null : 'no_applied_expectation_for_case', field_comparisons: rows, expected_fields: rows.length, eligible_fields: eligible,
    matched_fields: eligible - mismatches, mismatches, excluded_fields: rows.length - eligible, mismatch_rate: eligible ? mismatches / eligible : null,
    refs, policy_version: applied.policy_version, model_visible: false, semantic_accuracy_verified: false, ...limits};
}

function historicalMeaningEvidence(args) {
  assert.ok(validRef(args.meaningRef), 'Historical meaning evidence is required; missing evidence must be recorded as a historical exclusion');
  const meaning = readExact(args.meaningRef);
  let rows, family, sourceRows, consumed = [args.inputRef, args.outputRef, args.meaningRef];
  if (args.arm === 'candidate') {
    assert.ok(Array.isArray(meaning.ai_rows), 'Historical F01 meaning family mismatch');
    assert.ok(meaning.input_sha256 === args.inputRef.sha256 && meaning.output_sha256 === args.outputRef.sha256, 'Historical F01 meaning pair mismatch');
    assert.ok(validRef(args.meaningRequestRef), 'Historical F01 meaning request descriptor is required');
    const request = readExact(args.meaningRequestRef);
    assert.ok(request.input_sha256 === args.inputRef.sha256 && request.output_sha256 === args.outputRef.sha256 &&
      isDeepStrictEqual(request.input, args.input) && isDeepStrictEqual(request.output, args.output), 'Historical F01 request pair mismatch');
    // This is the original family validator. Current-policy replay remains a
    // separate Task5 responsibility and is not imposed on saved old requests.
    validateReviewResponse(request, meaning);
    rows = meaning.ai_rows; family = 'F01-M01-M08'; sourceRows = 'ai_rows';
    consumed.push(args.meaningRequestRef);
  } else {
    assert.equal(args.arm, 'baseline', 'Unsupported historical meaning arm');
    assert.equal(meaning.schema_version, 'M1-BASELINE-MEANING-RESULT-0.1', 'Historical baseline meaning family mismatch');
    assert.ok(sameRef(meaning.input_ref, args.inputRef) && sameRef(meaning.output_ref, args.outputRef), 'Historical baseline meaning pair mismatch');
    assert.ok(Array.isArray(args.roots) && args.roots.length > 0 && args.roots.every(value => typeof value === 'string' && path.isAbsolute(value)), 'Historical baseline artifact roots are required');
    assert.ok(['live', 'simulation'].includes(args.executionMode), 'Historical baseline execution mode is required');
    const validated = readBaselineMeaning({artifact: args.meaningRef, inputRef: args.inputRef, outputRef: args.outputRef, roots: args.roots, executionMode: args.executionMode});
    rows = validated.assessment.understanding; family = 'B-M01-M08'; sourceRows = 'assessment.understanding';
    const bridge = readExact(validated.result.transport_ref);
    consumed.push(validated.result.request_ref, validated.result.raw_ref, validated.result.validation_ref, validated.result.transport_ref, bridge.transport_record, ...bridge.events);
  }
  assert.deepEqual(args.aiRows, rows, 'Historical AI rows differ from validated meaning evidence');
  return {status: 'validated', family, source_rows: sourceRows, input_ref: copy(args.inputRef), output_ref: copy(args.outputRef), meaning_ref: copy(args.meaningRef),
    consumed_refs: copy(consumed), semantic_approval: 'not_run', execution_authority: false};
}

// The imported historical algorithm and its original_checkpoints axis remain
// unchanged. Reject inconsistent caller evidence before invoking it; never
// replace or normalize caller rows to make them fit a declared artifact.
export function compareHistoricalExpectations(args) {
  inspectExpectations();
  assert.deepEqual(readExact(args.caseRef), args.caseData, 'Historical case differs from bound source');
  assert.deepEqual(readExact(args.inputRef), args.input, 'Historical input differs from bound source');
  assert.deepEqual(readExact(args.outputRef), args.output, 'Historical output differs from bound source');
  if (args.schedule != null) assert.deepEqual(readExact(args.scheduleRef), args.schedule, 'Historical schedule differs from bound source');
  const binding = historicalMeaningEvidence(args);
  return {...compareCheckpointExpectations(args), meaning_evidence_binding: binding};
}
export function compareScopedConfirmations(args) {
  const {confirmations, refs} = inspectExpectations();
  const items = confirmations.items.filter(item => item.subject.case_id === args.slot?.case_id).map(item => {
    const s = item.subject;
    const base = {id: item.id, confirmation: item.confirmation, original_subject: s, input_ref: args.inputRef ?? null, output_ref: args.outputRef ?? null,
      meaning_ref: args.meaning?.ref ?? null, whole_output_approved: false, other_fields_approved: false, new_outputs_approved: false, user_final: 'not_run'};
    if (s.arm !== args.slot.arm || s.slot_id !== args.slot.slot_id || !sameRef(s.input_ref, args.inputRef) || !sameRef(s.output_ref, args.outputRef) || !sameRef(s.meaning_ref, args.meaning?.ref)) {
      return {...base, fields: [], status: 'not_evaluated_missing_binding', reason: 'exact_prior_input_output_meaning_binding_required'};
    }
    const bound = readBoundSubject(args);
    if (bound.status !== 'bound') return {...base, fields: [], status: 'not_evaluated_missing_binding', reason: bound.reason};
    for (const ref of item.diagnostic_refs) checkFile(ref);
    const fields = item.fields.map(field => {
      const actual = resolveAllowed(field.subject === 'output' ? bound.output : bound.meaning, field.pointer);
      assert.deepEqual(actual, field.observed_value, 'Exact old scoped field no longer matches its descriptor');
      return {...copy(field), actual: copy(actual)};
    });
    return {...base, fields, status: 'confirmed_exact_prior_subject', reason: item.reason};
  });
  return {schema_version: 'M1-EXACT-SCOPED-COMPARISON-0.1', items, refs, ...limits};
}
