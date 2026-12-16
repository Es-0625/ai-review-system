import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {join, resolve} from 'node:path';
import {randomUUID} from 'node:crypto';
import * as api from '../driver.mjs';
import * as core from '../core.mjs';
import * as checker from '../../d07-meaning-policy-v03/checker.mjs';

const approvalRoot = resolve(core.WORKSPACE, 'ai-review-runs/m1-completion-v01/d07-u04-confirmation-v01');
const read = file => JSON.parse(readFileSync(file, 'utf8'));
const scope = () => read(join(approvalRoot, 'scoped-expectations.json'));
const subjects = () => read(join(approvalRoot, 'meaning-repeat-subjects.json'));
const count = s => {assert.equal(typeof checker.inspectScopeCounts, 'function');return checker.inspectScopeCounts(s, subjects());};
async function completed(simulation) {
  const run = await api.prepareRun({name: 'test-scope-' + randomUUID(), executionMode: 'simulation'});
  await api.preflightRun({runDirectory: run.directory});
  return {run, summary: await api.executeRun({runDirectory: run.directory, simulation})};
}

test('the successful fixed schedule matches all 27 approved comparisons', async () => {
  const {run, summary} = await completed();
  assert.equal(summary.counts.valid, 18);
  assert.deepEqual(summary.field_comparison_counts, {expected: 27, observed: 27, matched: 27, mismatched: 0, not_evaluated: 0});
  assert.equal(summary.exact_approved_field_match, true);
  assert.equal(read(join(run.directory, 'plan.json')).expectation_counts.unique_approved_field_positions, 9);
  assert.equal((await api.collectRun({runDirectory: run.directory})).exact_approved_field_match, true);
});

test('a new U04 mismatch records three failures while all 18 observations continue', async () => {
  const index = subjects().slots.findIndex(x => x.original_slot_id === 'D07-R3-candidate');
  const {summary} = await completed({faultAt: index + 1, fault: 'semantic_u04'});
  assert.equal(summary.counts.valid, 18); assert.equal(summary.actual_model_calls, 0);
  assert.equal(summary.field_checks.filter(x => x.confirmation_id === 'D07-U04' && x.status === 'mismatch').length, 3);
  assert.equal(summary.field_comparison_counts.matched, 24); assert.equal(summary.exact_approved_field_match, false);
});

test('stale six-field expectations cannot pass the new scoped inventory gate', () => {
  const s = scope(); s.rows.forEach(r => {r.approved_field_expectations = r.approved_field_expectations.filter(e => e.confirmation_id !== 'D07-U04');});
  assert.throws(() => count(s), /position|comparison|count/);
});

test('the inventory gate rejects an incorrect declared comparison count', () => {
  const s = scope(); s.comparisons_for_six_originals_times_three = 18;
  assert.throws(() => count(s), /comparison|count/);
});

test('new U04 approval cannot transfer to different bytes with the same action ID', () => {
  const row = scope().rows.find(r => r.slot_id === 'D07-R3-candidate');
  const raw = read(resolve(core.WORKSPACE, row.source_refs.meaning_raw.path));
  const result = checker.checkScopedExpectations({slot_id: row.slot_id, arm: 'candidate',
    inputBytes: readFileSync(resolve(core.WORKSPACE, row.source_refs.input.path)),
    outputBytes: Buffer.concat([readFileSync(resolve(core.WORKSPACE, row.source_refs.output.path)), Buffer.from('\n')]), response: raw});
  assert.equal(result.binding.status, 'not_applicable'); assert.deepEqual(result.field_checks, []);
});

test('source pins cannot omit the newly bound applicability material', () => {
  assert.equal(typeof core.inspectSourcePins, 'function');
  const pins = read(join(core.HOME, 'source-pins.json'));
  const omitted = pins.files.filter(r => !r.record_ref.endsWith(join('d07-meaning-policy-v03', 'materials', 'classification-policy.txt')));
  assert.equal(omitted.length, pins.files.length - 1);
  assert.throws(() => core.inspectSourcePins({...pins, files: omitted}), /missing|dependency|source|closure/i);
});

test('an owned changed copy of an old source fails its preserved byte receipt', () => {
  const pins = read(join(core.HOME, 'source-pins.json'));
  const old = pins.files.find(r => r.record_ref.includes('general-m07-candidate-proposal-v02') && r.record_ref.endsWith('contracts.mjs'));
  assert.ok(old);
  const dir = core.claim(join(core.HOME, 'runs'), 'test-old-source-' + randomUUID());
  const file = join(dir, 'old-source-owned-copy.mjs'); writeFileSync(file, readFileSync(old.record_ref));
  const receipt = {...old, record_ref: file}; core.readRef(receipt);
  writeFileSync(file, '\n', {flag: 'a'});
  assert.throws(() => core.readRef(receipt), /binding|hash/);
  core.readRef(old); // The real previous source remains untouched.
});
