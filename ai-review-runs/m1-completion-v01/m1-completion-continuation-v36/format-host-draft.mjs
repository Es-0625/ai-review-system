/** Format an explicitly authored host judgment; never derives a semantic decision or reads gold. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {inspectAssessmentRequest} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/host-assessment.mjs';
import {descriptor,read,bytes} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/core.mjs';
const D=import.meta.dirname,id=process.argv[2];assert.match(id??'',/^(AC|AG)\d{2}-R[123]$/u);
const options=read(path.join(D,'evaluation-options-v01.json')),prepared=read(options.preparationRef.record_ref);
const ref=descriptor(path.join(prepared.run_directory,'observations',id,'assessment-request.json'));
const c=inspectAssessmentRequest(ref),decisionFile=path.join(D,'host-decisions',id+'.json'),j=read(decisionFile);
assert.equal(j.observation_id,id);assert.deepEqual(j.reviewed_request,ref);
assert.equal(j.author,'current_primary_host');assert.equal(j.status,'determined');assert.equal(typeof j.material_issue,'boolean');
assert.equal(typeof j.public_reason,'string');assert.equal(j.rows.length,8);
assert.deepEqual(j.rows.map(r=>r.criterion_id).sort(),Array.from({length:8},(_,i)=>'M0'+(i+1)));
const rows=j.rows.map(r=>{
 assert.ok(['supported','disagreement','undetermined'].includes(r.status));assert.ok(r.public_reason?.trim());
 const i=c.meaningResponse.ai_rows.findIndex(m=>m.criterion_id===r.criterion_id),m=c.meaningResponse.ai_rows[i];
 assert.ok(i>=0);
 const source_refs=r.source_refs??(r.use_inspected_model_refs===true?m.source_refs:null);
 const output_refs=r.output_refs??(r.use_inspected_model_refs===true?m.output_refs:null);
 assert.ok(source_refs&&output_refs);
 return {criterion_id:r.criterion_id,status:r.status,public_reason:r.public_reason,source_refs,output_refs,meaning_refs:['/ai_rows/'+i+'/reason']};
});
let checks;
if(c.q.binding.phase==='calibration'){
 assert.equal(j.observed_attributes,null);const m=rows.find(r=>r.criterion_id==='M06');
 const single={status:m.status,public_reason:m.public_reason,source_refs:m.source_refs,output_refs:m.output_refs,meaning_refs:m.meaning_refs};
 checks={meaning_reason_source:single,calibration_reason:JSON.parse(JSON.stringify(single))};
}else{assert.ok(j.checks);checks=j.checks;}
const draft={assessment:{schema_version:'F01-ATTRIBUTION-ASSESSMENT-0.2',attribute_policy_version:'F01-ATTRIBUTION-STATES-0.2',authority:'AI-provisional',origin:'live_host_ai',
 status:j.status,material_issue:j.material_issue,public_reason:j.public_reason,observed_attributes:j.observed_attributes,checks,
 ...(j.expectation_issue_pending?{expectation_issue_pending:j.expectation_issue_pending}:{})},meaningRows:rows};
const dir=path.join(D,'host-drafts');fs.mkdirSync(dir,{recursive:true});const file=path.join(dir,id+'.json');fs.writeFileSync(file,bytes(draft),{flag:'wx'});
const receipt=path.join(D,'host-decisions',id+'-formatting.json');
fs.writeFileSync(receipt,bytes({decision:descriptor(decisionFile),request:ref,draft:descriptor(file),automatic_semantic_decisions:false,model_calls:0}),{flag:'wx'});
console.log(JSON.stringify({status:'formatted_explicit_host_decision',observation_id:id,model_calls:0}));

