/** Read-only verification of the completed proof. This does not run any test. */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {HOME,readBoundArtifact,sha256} from '../evidence.mjs';
const manifest=JSON.parse(fs.readFileSync(path.join(HOME,'proof-manifest.json')));
assert.equal(manifest.schema_version,'D07-ADJUDICATION-PROOF-MANIFEST-0.1');
for(const ref of manifest.files)readBoundArtifact(ref);
const summary=JSON.parse(fs.readFileSync(path.join(HOME,'proof/final-001/summary.json')));
const plan=JSON.parse(fs.readFileSync(path.join(HOME,'fixed-suite-plan.json')));
assert.equal(summary.status,'passed');assert.equal(summary.complete_fixed_suite,true);
assert.equal(summary.launch.kind,'node_test_runner');assert.equal(summary.launch.exit_code,0);
assert.equal(summary.launch.signal,null);assert.equal(summary.launch.error,null);assert.equal(summary.launch.normal_exit,true);
assert.deepEqual(summary.counts,{tests:27,suites:0,pass:27,fail:0,cancelled:0,skipped:0,todo:0});
const tap=fs.readFileSync(path.join(HOME,'proof/final-001/stdout.tap'),'utf8');
const results=tap.split(/\r?\n/).filter(l=>/^(?:not )?ok(?:\s|$)/.test(l));
assert.deepEqual(results,plan.scenarios.map((name,i)=>`ok ${i+1} - ${name}`));
for(const [key,value] of Object.entries(summary.counts))assert.deepEqual(tap.split(/\r?\n/).filter(l=>new RegExp(`^# ${key}(?:\\s|$)`).test(l)),[`# ${key} ${value}`]);
assert.equal(summary.preservation.before,'passed');assert.equal(summary.preservation.after,'passed');
for(const ref of plan.sources) {
  const current=fs.readFileSync(path.join(HOME,ref.path));
  assert.equal(current.length,ref.bytes);assert.equal(sha256(current),ref.sha256);
  const snapshot=fs.readFileSync(path.join(HOME,'proof/final-001/source-snapshot',ref.path));
  assert.deepEqual(snapshot,current);
}
console.log(JSON.stringify({status:'passed',mode:'readonly_completed_proof_revalidation',tests_rerun:0,actual_model_calls:0,
  evidence_files_checked:manifest.files.length,tests:27,source_files:plan.sources.length,protected_files:summary.preservation.files,actual18_files:408}));
