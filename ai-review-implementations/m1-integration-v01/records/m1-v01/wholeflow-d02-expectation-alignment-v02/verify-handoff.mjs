// Supplementary read-only root pre-execution check. Does not grant execution or review approval.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join, resolve} from 'node:path';
import {readPath, readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectCheckerAlignment} from './alignment-boundary.mjs';

const here = import.meta.dirname, r = resolve(here, '..'), roots = [resolve(r, '../../../..')];
const descriptor = file => readPath(file, {roots}).descriptor;
const decoded = ref => JSON.parse(readArtifact(ref, {roots}));
const resultPath = join(here, 'result.json'), handoff = JSON.parse(fs.readFileSync(resultPath));
const proof = decoded(handoff.fresh_local_proof.summary), plan = decoded(handoff.fresh_local_proof.plan);
assert.equal(proof.status, 'passed'); assert.equal(proof.exit_code, 0);
assert.equal(proof.source_unchanged, true); assert.equal(proof.complete_fixed_suite, true);
assert.deepEqual(proof.counts, {tests: 42, suites: 0, pass: 42, fail: 0, cancelled: 0, skipped: 0, todo: 0});
assert.equal(plan.expected_tests, 42); assert.equal(plan.repetitions, 1); assert.equal(plan.automatic_retry, false);
assert.equal(plan.real_prepare, false); assert.equal(plan.real_environment, false); assert.equal(plan.test_timeout, null);
assert.deepEqual(proof.artifacts['plan.json'], handoff.fresh_local_proof.plan);
assert.deepEqual(proof.artifacts['stdout.tap'], handoff.fresh_local_proof.stdout);
for (const ref of Object.values(proof.artifacts)) readArtifact(ref, {roots});
for (const ref of plan.source_bindings) readArtifact(ref, {roots});
const tap = readArtifact(handoff.fresh_local_proof.stdout, {roots}).toString('utf8').replaceAll('\r\n', '\n');
assert.deepEqual([...tap.matchAll(/^1\.\.(\d+)\s*$/gm)].map(m => Number(m[1])), [42]);
for (const [key, count] of Object.entries(proof.counts)) assert.deepEqual(
  [...tap.matchAll(new RegExp('^# ' + key + ' (\\d+)\\s*$', 'gm'))].map(m => Number(m[1])), [count]);
const recorded = [...tap.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)];
assert.equal(recorded.length, 42); assert.ok(recorded.every((m, i) => m[1] === 'ok' && Number(m[2]) === i + 1));
for (const ref of handoff.fresh_proof_bound_entrypoints_and_gate) {
  assert.deepEqual(descriptor(ref.record_ref), ref);
  assert.deepEqual(plan.source_bindings.find(p => p.record_ref === ref.record_ref), ref,
    'New wrapper/gate must be covered by the fresh focused proof, not old runtime proof');
}
const alignment = inspectCheckerAlignment(), planned = inspectPlan(alignment.planRef, roots);
assert.deepEqual(alignment.planRef, handoff.next_run.plan);
assert.equal(planned.cases.length, 26); assert.equal(planned.schedule.length, 156);
for (const ref of decoded(handoff.preservation.before).files) readArtifact(ref, {roots});
for (const name of ['wholeflow-baseline-contract-actual-v01', 'wholeflow-baseline-contract-actual-v02', 'wholeflow-baseline-contract-actual-v03']) {
  assert.equal(fs.existsSync(join(r, name)), false, 'Read-only pre-prepare verification requires the actual folders to be absent');
}
console.log(JSON.stringify({status: 'passed', scope: 'supplementary_readonly_pre_prepare_verification',
  handoff: descriptor(resultPath), fresh_proof: handoff.fresh_local_proof.summary,
  verified_focused_tests: 42, checked_source_bindings: plan.source_bindings.length,
  entrypoints_and_gate: handoff.fresh_proof_bound_entrypoints_and_gate, alignment,
  requires_root_spec_then_quality_pass: true, execution_authority: false,
  actual_model_calls: 0, actual_probe_calls: 0, real_prepare: false,
  M1_complete: false, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false}));
