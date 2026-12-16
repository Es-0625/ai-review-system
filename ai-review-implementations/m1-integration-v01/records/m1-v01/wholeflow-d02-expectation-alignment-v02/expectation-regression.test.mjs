import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join, resolve} from 'node:path';
import {compareCheckpointExpectations} from '../wholeflow-report-proposal-v04/expectations.mjs';
import {readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

const r = resolve(import.meta.dirname, '..'), roots = [resolve(r, '../../../..')];
const rawPath = join(r, 'wholeflow-policy05-actual-v01/execution/D02-R1-candidate/transports/role-0001-f01_generation/output.raw.json');
const raw = JSON.parse(fs.readFileSync(rawPath));
const descriptor = file => readPath(file, {roots}).descriptor;
const source = process.env.ALIGNMENT_REGRESSION_SOURCE ?? import.meta.dirname;
for (const id of ['D02', 'P02']) {
  test(id + ' next initial scope matches the unchanged recorded unclear output', () => {
    const file = join(source, 'cases', id + '.json'), caseData = JSON.parse(fs.readFileSync(file));
    const comparison = compareCheckpointExpectations({arm: 'candidate', caseData, checkpointIds: ['initial'],
      input: {sources: caseData.initial_sources}, output: raw, aiRows: [], caseRef: descriptor(file),
      inputRef: null, outputRef: descriptor(rawPath), meaningRef: null});
    const scope = comparison.explicit_field_comparisons.find(row => row.key === 'scope');
    assert.equal(scope.status, 'passed', JSON.stringify(scope));
    assert.equal(scope.expected, 'unclear');
    assert.equal(scope.actual, 'unclear');
    assert.equal(comparison.user_final, 'not_run');
    assert.equal(comparison.approval_expanded, false);
    assert.equal(comparison.semantic_accuracy_verified, false);
  });
}
