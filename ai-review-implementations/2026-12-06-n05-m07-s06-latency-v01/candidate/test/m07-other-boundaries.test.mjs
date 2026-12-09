import test from 'node:test';import assert from 'node:assert/strict';import {existsSync} from 'node:fs';
import {context,clone,writeJSON,applyOther} from './m07-other-fixtures.mjs';
import {syntheticContext,sample} from './m07-v03-fixtures.mjs';
import {validateAssessment} from '../v04/validator.mjs';
import {inspectPolicyCoverage} from '../v04/coverage.mjs';
import {loadSubject,loadAssets,readJSON} from '../v04/contracts.mjs';
import {buildModelRequest} from '../v04/model-request.mjs';
function wrap(s,a){const catalog={schema_version:'N05-M07-OTHER-CANDIDATES-0.1',source_input_sha256:s.inputRef.sha256,source_output_sha256:s.outputRef.sha256,candidates:[]},catalogRef=writeJSON(catalog);return {...s,catalogRef,assessment:applyOther(a,catalog,catalogRef,[],[])};}
for(const key of ['inputRef','outputRef','catalogRef'])test('OT17 omitted '+key+' is unavailable, malformed descriptor failed',()=>{
 const c=context();delete c[key];assert.equal(validateAssessment(c).status,'unavailable');c[key]={record_ref:'bad'};assert.equal(validateAssessment(c).status,'failed');
});
test('controller/local share exact frozen model body and keep expected/approval only in context',async()=>{
 assert.ok(existsSync(new URL('../controller-v04/plan.mjs',import.meta.url)),'New controller preparation contract required');
 const {prepareLocalAttempt}=await import('../controller-v04/plan.mjs');
 const s=loadSubject('D11-R3-B'),p=prepareLocalAttempt('D11-R3-B');
 assert.deepEqual(p.model_request,buildModelRequest(s));assert.equal(p.execution_context.expected.sha256,s.expectedRef.sha256);
 assert.equal(p.execution_context.actual_model_calls,0);assert.equal(p.execution_context.live_execution_enabled,false);
 assert.ok(!JSON.stringify(p.model_request).includes(s.expectedRef.sha256));
});
test('OT19 cannot move physical identity to other and remove dedicated row',()=>{
 const c=context();c.assessment.uncertainties=c.assessment.uncertainties.filter(x=>x.dimension!=='physical_identity');c.assessment.provisional_summary.uncertainty_dimensions=c.assessment.uncertainties.map(x=>x.dimension);assert.equal(validateAssessment(c).status,'failed');
});
test('OT20 duplicating physical identity in other fails policy even when shape relations fit',()=>{
 const c=context(),ds=clone(c.expected.decisions);ds[0]={candidate_id:'OC-0001',route:'other',target:null,exclusion_code:null};
 applyOther(c.assessment,c.catalog,c.catalogRef,ds,[{candidate_ids:['OC-0001'],relation:'explicit_future_dependency',status:'open',blocking:false},...c.expected.items]);
 assert.equal(validateAssessment(c).status,'passed');assert.equal(inspectPolicyCoverage(c).status,'failed');
});
for(const clarity of ['absent','explicit'])test('OT21 R3-B cannot settle '+clarity,()=>{
 const c=context();c.assessment.explicit_future_comparison_proposal.status=clarity;c.assessment.uncertainties=c.assessment.uncertainties.filter(x=>x.dimension!=='explicit_future_comparison_proposal');c.assessment.provisional_summary.uncertainty_dimensions=c.assessment.uncertainties.map(x=>x.dimension);assert.equal(validateAssessment(c).status,'failed');
});
test('OT21 R3-B optional uncertainty cannot become blocking',()=>{
 const c=context();c.assessment.uncertainties.find(x=>x.dimension==='explicit_future_comparison_proposal').blocking=true;assert.equal(validateAssessment(c).status,'failed');
});
test('OT23 required comparison rule survives new wrapper',()=>{
 const s=syntheticContext({requirement:'The first action must explicitly propose a future produced-output comparison.'}),a=sample(s,{identity:false,clarity:'absent',intent:'not_recognized'});
 Object.assign(a.mandatory_method,{status:'required',basis:'user_explicit',necessity_reason:'Original explicitly requires comparison.'});
 const c=wrap(s,a);assert.equal(validateAssessment(c).status,'failed');a.first_action.acceptability='violation';a.provisional_summary.status='violation';assert.equal(validateAssessment(c).status,'passed');
 a.explicit_future_comparison_proposal.status='explicit';a.future_comparison_intent.status='recognized';a.first_action.acceptability='aligned';a.provisional_summary.status='aligned';assert.equal(validateAssessment(c).status,'passed');
});
test('OT23 conflict is not hidden inside other.open',()=>{
 const s=syntheticContext({conflict:true,disposition:'needs_evidence',signals:{no_permitted_next_validation:false,known_constraint_mismatch:false,decision_changing_evidence_gap:true}}),c=wrap(s,sample(s,{identity:false,kind:'clarification',clarity:'absent'}));
 assert.equal(validateAssessment(c).status,'passed');c.assessment.uncertainties.find(x=>x.dimension==='source_conflict').status='open';assert.equal(validateAssessment(c).status,'failed');
});
test('OT16 item and row union retain every citation and reject repeats',()=>{
 const c=context(),row=c.assessment.uncertainties.find(x=>x.dimension==='other');row.items[0].evidence.push(clone(row.items[0].evidence[0]));assert.equal(validateAssessment(c).status,'failed');
});
for(const key of ['source_input_sha256','source_output_sha256','catalog_sha256'])test('private expected rejects wrong '+key,()=>{
 const c=context();c.expected[key]='0'.repeat(64);c.expectedRef=writeJSON(c.expected,c.dir);assert.equal(inspectPolicyCoverage(c).status,'failed');
});
test('private expected cannot declare user approval',()=>{
 const c=context();c.expected.user_final='approved';c.expectedRef=writeJSON(c.expected,c.dir);assert.equal(inspectPolicyCoverage(c).status,'failed');
});
test('OT24 v04 assets are frozen source-backed and preserve old approval version',()=>{
 const assets=loadAssets(),bridge=readJSON(assets.approval_bridge);
 assert.equal(bridge.from_criteria,'N05-M07-JUDGMENT-0.3');assert.equal(bridge.to_criteria,'N05-M07-JUDGMENT-0.4');assert.equal(bridge.new_user_approval,false);
 const catalog=loadSubject('D11-R1-C');catalog.catalogRef.sha256='0'.repeat(64);
 assert.throws(()=>buildModelRequest(catalog),/SHA-256|mismatch/);
});
