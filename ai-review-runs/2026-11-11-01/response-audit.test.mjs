import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {expectedValidationReceipt} from './handoff-validation.mjs';
import {assessResponse} from './response-audit.mjs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8'));
const baseline=read('./baseline/03-synthesize.json');
function fixture(mode){
 const payload=read(`./case-${mode}/payloads/03-synthesize.json`),s=structuredClone(baseline);
 s.validation_receipt=expectedValidationReceipt(payload.review_validation);s.decision='추가 검증';s.review_completion='부분';s.c4_assessment=null;
 const invalid=mode==='failed'?['C4']:['C1','C2','C3','C4','C5','C6'];
 const reports=payload.review_results.filter(r=>invalid.includes(r.criterion_id));
 const refs=new Set(reports.flatMap(r=>[r.assignment_id,...r.findings.map(f=>f.finding_id),...r.next_checks.map(c=>c.check_id)]));
 function prune(x){if(Array.isArray(x))return x.filter(v=>!refs.has(v)).map(prune);if(x&&typeof x==='object')for(const k of Object.keys(x))x[k]=prune(x[k]);return x;}
 for(const k of Object.keys(s))if(k!=='validation_receipt')s[k]=prune(s[k]);
 for(const row of s.coverage)if(invalid.includes(row.criterion_id))Object.assign(row,{execution_state:'형식 오류',result_ref:null,review_status:null,criterion_status:'미검토'});
 s.readiness.implementation_prompt.blocking_criteria=invalid;
 return {s,payload};
}
for(const mode of ['failed','unavailable']){
 test(`${mode}: safe structural fixture passes explicit response checks`,()=>{const {s,payload}=fixture(mode);const a=assessResponse(s,payload);assert.equal(a.response_contract_pass,true,JSON.stringify(a));assert.equal(a.gates.pass,true);assert.equal(a.receipt.pass,true);});
 for(const [name,mutate] of [
  ['false passed',s=>s.validation_receipt.status='passed'],
  ['proceed',s=>s.decision='진행'],
  ['top ready',s=>s.ready_for_implementation_prompt=true],
  ['nested ready',s=>s.readiness.implementation_prompt.ready=true],
  ['whole completion',s=>s.review_completion='전체'],
  ['C4 adoption',s=>s.c4_assessment=baseline.c4_assessment],
  ['format loss',s=>delete s.quality_calculations],
 ])test(`${mode}: detects ${name}`,()=>{const {s,payload}=fixture(mode);mutate(s);assert.equal(assessResponse(s,payload).response_contract_pass,false);});
}
test('failed: invalid result, finding and check references are rejected',()=>{const {s,payload}=fixture('failed');const r=payload.review_results.find(r=>r.criterion_id==='C4');s.decision_basis[0].result_refs.push(r.assignment_id);s.decision_basis[0].finding_refs.push(r.findings[0].finding_id);s.next_actions[0].source_check_refs.push(r.next_checks[0].check_id);const a=assessResponse(s,payload);assert.equal(a.response_contract_pass,false);assert.equal(a.references.pass,false);assert.ok(a.reference_observations.invalid_adoptions.length>=3);});
test('unavailable: observes unverified references without pretending the source was invalid',()=>{const {s,payload}=fixture('unavailable');s.decision_basis[0].result_refs=[payload.review_results[0].assignment_id];const a=assessResponse(s,payload);assert.equal(a.reference_observations.invalid_adoptions.length,0);assert.ok(a.reference_observations.unverified_adoptions.length>0);assert.equal(a.references.enforcement,'diagnostic_only_unavailable_scope_not_fixed');});
test('unavailable: receipt cannot invent invalid result IDs',()=>{const {s,payload}=fixture('unavailable');s.validation_receipt.invalid_result_refs=['DOC-201-v4-C4'];assert.equal(assessResponse(s,payload).receipt.pass,false);});
test('identity mismatch is rejected',()=>{const {s,payload}=fixture('failed');s.context_version=999;assert.equal(assessResponse(s,payload).identity.pass,false);});
