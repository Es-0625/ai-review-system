import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join, resolve} from 'node:path';
import {compareCheckpointExpectations} from '../wholeflow-report-proposal-v04/expectations.mjs';
import {readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

const here = import.meta.dirname, r = resolve(here, '..'), roots = [resolve(r, '../../../..')];
const source = process.env.ALIGNMENT_REGRESSION_SOURCE ?? here;
const read = file => JSON.parse(fs.readFileSync(file));
const descriptor = file => readPath(file, {roots}).descriptor;
const rawPath = join(r, 'wholeflow-policy05-actual-v01/execution/D02-R1-candidate/transports/role-0001-f01_generation/output.raw.json');
const output = read(rawPath);

for (const id of ['D02', 'P02']) {
  test(id + ' actual comparator publishes consistent current unclear STATE rows for scheduled and fallback expectations', () => {
    const file = join(source, 'cases', id + '.json'), caseData = read(file), caseRef = descriptor(file);
    const scheduleFile = join(here, 'comparison-fixtures', id + '-schedule.json');
    const schedule = read(scheduleFile), scheduleRef = descriptor(scheduleFile);
    assert.deepEqual(schedule, caseData.schedule);
    for (const scheduled of [true, false]) {
      const result = compareCheckpointExpectations({arm: 'candidate', caseData, checkpointIds: ['initial'],
        input: {sources: caseData.initial_sources}, output, aiRows: [], caseRef,
        schedule: scheduled ? schedule : undefined, scheduleRef: scheduled ? scheduleRef : null,
        inputRef: null, outputRef: descriptor(rawPath), meaningRef: null});
      const row = result.rows.find(row => row.item_id === id + '-initial-STATE');
      assert.ok(row, 'The real comparator must expose the STATE item');
      assert.equal(result.explicit_field_comparisons.find(row => row.key === 'scope').expected, 'unclear');
      assert.match(row.expectation.description, /^이 단계의 현재 검사 기대:/);
      assert.ok(row.expectation.description.includes('"scope": "unclear"'));
      assert.ok(!row.expectation.description.includes('"scope": "supported"'));
      assert.equal(row.model_received_this_expectation, false); assert.equal(row.user_final, 'not_run');
      assert.equal(result.semantic_accuracy_verified, false); assert.equal(result.approval_expanded, false);
      assert.deepEqual(row.expectation_source, scheduled ? scheduleRef : caseRef);
      const referenced = read(row.expectation_source.record_ref);
      const pointed = row.expectation_pointer.slice(1).split('/').reduce((value, key) => value[key], referenced);
      assert.deepEqual(pointed, row.expectation, 'Published expectation pointer resolves to the actual current STATE item');
    }
    // supported remains exact historical evidence in original/v01 references, never the current STATE row.
    for (const directory of ['wholeflow-materials-v01', 'wholeflow-d02-expectation-alignment-v01']) {
      const historical = read(join(r, directory, 'cases', id + '.json'));
      const state = historical.mandatory_semantics.find(item => item.item_id === id + '-initial-STATE');
      assert.ok(state.description.includes('"scope": "supported"'));
    }
  });
}
