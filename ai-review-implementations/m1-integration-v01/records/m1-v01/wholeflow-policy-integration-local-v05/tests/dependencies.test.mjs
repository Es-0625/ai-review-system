import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {createHash} from 'node:crypto';
const records=resolve(import.meta.dirname,'../..'),workspace=resolve(records,'../../../..');
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');

test('actual test helper imports and both fixed MT03 result/output pairs are in the pre-execution proof bindings',()=>{
 const directory=process.env.M1_LOCAL_PROOF_DIRECTORY;assert.ok(directory,'An immutable local test plan must exist before this suite starts');
 const plan=JSON.parse(readFileSync(join(directory,'plan.json')));
 const required=[join(records,'general-m07-candidate-proposal-v02/candidate/test/m07-fixtures.mjs'),
  join(records,'general-m07-candidate-proposal-v02/candidate/test/m07-general-fixtures.mjs'),join(records,'wholeflow-chain-proposal-v01/authored-review.mjs')];
 const base=join(workspace,'ai-review-evaluations/2026-12-01-basis-mt03-live-v01/execution/slots/MT03-R1');
 for(const id of ['E001','E002']){const file=join(base,id+'.result.json'),result=JSON.parse(readFileSync(file));required.push(file,result.artifacts.output.record_ref);}
 assert.equal(new Set(required).size,7);
 for(const file of required)assert.equal(plan.source_sha256[resolve(file)],hash(readFileSync(file)),'Missing or mismatched executed test dependency: '+file);
});
