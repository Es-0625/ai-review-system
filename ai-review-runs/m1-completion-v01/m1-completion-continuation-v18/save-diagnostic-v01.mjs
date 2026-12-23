import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {explainRecordedFailure,renderExplanation} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-intermediate-diagnostic-v01/index-v02.mjs';
const H=import.meta.dirname,W=path.resolve(H,'../../..');
const prior=JSON.parse(fs.readFileSync(path.join(H,'../m1-completion-continuation-v17/terminal-result-v01.json')));
const validationRef=prior.actual_slots.find(s=>s.slot==='D13-R1-candidate').validation;
const r=explainRecordedFailure({validationRef,roots:[W]});
assert.equal(r.diagnostic.status,'verified_recorded_cause');assert.equal(r.original_observation.observation_status,'invalid');
assert.deepEqual(r.diagnostic.findings.map(x=>x.id),['M03','M05']);
const o=r.original_observation;
const publicSummary={...r,original_observation:{observation_status:o.observation_status,quality_status:o.quality_status,product_adoption:o.product_adoption,next_independent_case:o.next_independent_case,errors:o.errors},
 original_observation_pointer:'/validity/observation',public_summary_omits_repeated_raw_observation:true};
fs.writeFileSync(path.join(H,'d13-diagnostic-explanation-v01.json'),JSON.stringify(publicSummary,null,2)+'\n',{flag:'wx'});
fs.writeFileSync(path.join(H,'d13-diagnostic-explanation-v01.md'),renderExplanation(r),{flag:'wx'});
console.log(JSON.stringify({status:r.diagnostic.status,primary_code:r.diagnostic.primary_code,criteria:r.diagnostic.findings.map(x=>x.id),original_status:o.observation_status,new_model_calls:0}));
