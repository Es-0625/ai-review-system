import assert from 'node:assert/strict';
import {join} from 'node:path';
import {here,desc,read,save} from './dependencies.mjs';

const m=read(join(here,'alignment-metadata.json'));
const names=['expectation-regression.test.mjs','alignment.test.mjs','alignment-boundary.mjs','build-materials.mjs',
  'dependencies.mjs','run-proof.mjs','capture-build-failure.mjs','preserve-build-source-snapshots.mjs','finalize-result.mjs','freeze-suite.mjs',
  'alignment-metadata.json','P03-confirmation-continuity.json','preservation-before.json','build-failure-001.json','build-continuation-001.json',
  'proof/build-001/build-materials.mjs','proof/build-001/alignment-boundary.mjs','proof/build-001/source-snapshots.json',
  'proof/red-001/summary.json','proof/green-001/summary.json','proof/green-002/summary.json'];
const refs=[...names.map(n=>desc(join(here,n))),...Object.values(m.cases).map(c=>c.next),...Object.values(m.comparison_schedules),
  m.next_plan,m.input_summary,m.plan_validation];
assert.equal(new Set(refs.map(r=>r.record_ref)).size,refs.length);
save(join(here,'suite-freeze.json'),{schema_version:'M1-SCOPE-LOCAL-SUITE-0.1',tests:['expectation-regression.test.mjs','alignment.test.mjs'],
  expected_tests:36,expected_failures:0,repetitions:1,automatic_retry:false,local_sources:refs,
  original_dependencies:desc(join(here,'preservation-before.json')),actual_model_calls:0,actual_probe_calls:0,real_prepare:false,
  rationale:'Three comparator regressions plus 33 boundary, preservation, continuity and real makeRequest tests. No test/code/material edits during the final run.'});
console.log(JSON.stringify({expected_tests:36,local_sources:refs.length,suite:desc(join(here,'suite-freeze.json'))}));
