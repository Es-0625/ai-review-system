import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join, resolve} from 'node:path';
import {readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {compareCheckpointExpectations} from '../wholeflow-report-proposal-v04/expectations.mjs';

const here = import.meta.dirname, r = resolve(here, '..'), roots = [resolve(r, '../../../..')];
const source = process.env.SCOPE_REGRESSION_SOURCE ?? here;
const rawFile = join(r, 'wholeflow-baseline-contract-actual-v03/execution/D10-R1-candidate/transports/role-0001-f01_generation/output.raw.json');
const raw = JSON.parse(fs.readFileSync(rawFile)), desc = file => readPath(file, {roots}).descriptor;
assert.equal(desc(rawFile).sha256, 'ba5cff5d8223980eb7da8fafa8d4bc3ac3164804f3b0d5699afed33cb254da68');
// D10: isolated historical raw reuse. D13/P03: LOCAL COUNTERFACTUAL scope-only fixtures.
// Reusing these bytes is neither their actual execution nor full semantic accuracy or user approval.
for (const id of ['D10', 'D13', 'P03']) {
  test(id + ' initial unclear scope passes the real isolated comparator', () => {
    const file = join(source, 'cases', id + '.json'), caseData = JSON.parse(fs.readFileSync(file));
    const result = compareCheckpointExpectations({arm: 'candidate', caseData, checkpointIds: ['initial'],
      input: {sources: caseData.initial_sources}, output: raw, aiRows: [], caseRef: desc(file),
      inputRef: null, outputRef: desc(rawFile), meaningRef: null});
    const scope = result.explicit_field_comparisons.find(row => row.key === 'scope');
    assert.equal(scope.status, 'passed', JSON.stringify(scope));
    assert.equal(scope.expected, 'unclear'); assert.equal(scope.actual, 'unclear');
    assert.equal(result.user_final, 'not_run'); assert.equal(result.semantic_accuracy_verified, false);
    assert.equal(result.approval_expanded, false); assert.equal(result.M1_complete, false);
  });
}
