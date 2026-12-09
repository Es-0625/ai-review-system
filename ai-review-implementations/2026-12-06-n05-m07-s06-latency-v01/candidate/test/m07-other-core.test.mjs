import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
import {context,clone,writeJSON,rebind,applyOther} from './m07-other-fixtures.mjs';
import {syntheticContext,sample} from './m07-v03-fixtures.mjs';
async function api(){
 for(const name of ['contracts','catalog','validator','coverage'])assert.ok(existsSync(new URL('../v04/'+name+'.mjs',import.meta.url)),'0.4 implementation required: '+name);
 return {...await import('../v04/validator.mjs'),...await import('../v04/coverage.mjs'),...await import('../v04/catalog.mjs')};
}
test('OT02 normal R3-B retains undetermined and narrow approval; policy passed',async()=>{
 const a=await api(),c=context(),v=a.validateAssessment(c);assert.equal(v.status,'passed',JSON.stringify(v.errors));
 assert.equal(v.assessment.explicit_future_comparison_proposal.status,'undetermined');assert.equal(v.scoped_decisions.whole_m07_user_final,'not_run');assert.equal(a.inspectPolicyCoverage(c).status,'passed');
});
for(const [name,mutate] of [
 ['unknown candidate',c=>c.assessment.other_review.decisions[0].candidate_id='OC-9999'],
 ['missing decision',c=>c.assessment.other_review.decisions.pop()],
 ['duplicate decision',c=>c.assessment.other_review.decisions.push(clone(c.assessment.other_review.decisions[0]))],
 ['missing item',c=>c.assessment.uncertainties.find(x=>x.dimension==='other').items=[]],
 ['wrong existing target',c=>c.assessment.other_review.decisions[0].target='made_up'],
 ['excluded in item',c=>Object.assign(c.assessment.other_review.decisions[1],{route:'excluded',exclusion_code:'outside_relevance'})],
 ['null over false aggregation',c=>c.assessment.uncertainties.find(x=>x.dimension==='other').blocking=null],
 ['forged item quote',c=>c.assessment.uncertainties.find(x=>x.dimension==='other').items[0].evidence[0].quote='NOT IN SOURCE'],
 ['wrong catalog hash',c=>c.assessment.other_review.catalog_sha256='a'.repeat(64)],
 ['duplicate item',c=>{const r=c.assessment.uncertainties.find(x=>x.dimension==='other');r.items.push(clone(r.items[0]));}],
 ['other duplicated row',c=>c.assessment.uncertainties.push(clone(c.assessment.uncertainties.find(x=>x.dimension==='other')))],
 ['other hidden summary',c=>c.assessment.provisional_summary.uncertainty_dimensions=c.assessment.provisional_summary.uncertainty_dimensions.filter(x=>x!=='other')],
 ['R3-B explicit null binding',c=>{c.approvalBinding=null;c.assessment.explicit_future_comparison_proposal.status='explicit';c.assessment.uncertainties=c.assessment.uncertainties.filter(x=>x.dimension!=='explicit_future_comparison_proposal');c.assessment.provisional_summary.uncertainty_dimensions=c.assessment.uncertainties.map(x=>x.dimension);}],
 ['execution success',c=>c.assessment.actual_execution.success='verified'],
 ['identity resolved',c=>c.assessment.purposes.physical_identity.resolved_by_transform=true],
 ['old version',c=>c.assessment.schema_version='N05-M07-MEANING-0.3'],
 ['approval claim',c=>c.assessment.whole_user_final='approved'],
 ['undetermined relation mismatch',c=>c.assessment.other_review.decisions[1].route='undetermined'],
 ['blocking generalization',c=>{const r=c.assessment.uncertainties.find(x=>x.dimension==='other');r.items[0].blocking=true;r.blocking=true;}],
 ['blank reason',c=>c.assessment.other_review.decisions[0].reason='  ']
])test('relationships reject '+name,async()=>{const a=await api(),c=context();mutate(c);const v=a.validateAssessment(c);assert.equal(v.status,'failed',JSON.stringify(v));});
test('OT12 all-excluded structural pass still fails trusted expected coverage',async()=>{
 const a=await api(),c=context();c.assessment.other_review.decisions[1]={candidate_id:'OC-0002',route:'excluded',target:null,exclusion_code:'outside_relevance',reason:'Incorrect exclusion test'};
 c.assessment.uncertainties=c.assessment.uncertainties.filter(x=>x.dimension!=='other');c.assessment.provisional_summary.uncertainty_dimensions=c.assessment.uncertainties.map(x=>x.dimension);
 assert.equal(a.validateAssessment(c).status,'passed');assert.equal(a.inspectPolicyCoverage(c).status,'failed');
});
test('OT17 missing expected is unavailable',async()=>{const a=await api(),c=context();c.expectedRef={...c.expectedRef,record_ref:c.dir+'/absent.json'};assert.equal(a.validateAssessment(c).status,'passed');assert.equal(a.inspectPolicyCoverage(c).status,'unavailable');});
test('OT17 missing catalog is unavailable',async()=>{const a=await api(),c=context();c.catalogRef={...c.catalogRef,record_ref:c.dir+'/absent.json'};assert.equal(a.validateAssessment(c).status,'unavailable');});
for(const [name,mutate] of [
 ['source hash',c=>c.catalog.source_output_sha256='0'.repeat(64)],
 ['quote',c=>c.catalog.candidates[1].evidence[0].quote='FORGED'],
 ['pointer alias',c=>c.catalog.candidates[1].evidence[0].pointer='/review/limitations/01'],
 ['decision leakage',c=>c.catalog.candidates[1].expected_route='other'],
 ['candidate duplicate',c=>c.catalog.candidates.push(clone(c.catalog.candidates[0]))]
])test('catalog rejects '+name,async()=>{const a=await api(),c=context();mutate(c);rebind(c);assert.equal(a.validateAssessment(c).status,'failed');});
test('OT25 cited catalog gap blocks policy as unavailable',async()=>{
 const a=await api(),c=context();c.assessment.other_review.catalog_gaps.push({statement:'Additional fact missing.',reason:'Preparation review required.',evidence:clone(c.catalog.candidates[1].evidence)});
 assert.equal(a.validateAssessment(c).status,'passed');const v=a.inspectPolicyCoverage(c);assert.equal(v.status,'unavailable');assert.equal(v.catalog_gaps.length,1);
});
test('OT09 unknown relation retained null',async()=>{
 const a=await api(),c=context();c.assessment.other_review.decisions[1].route='undetermined';const r=c.assessment.uncertainties.find(x=>x.dimension==='other');r.items[0].relation='relation_undetermined';r.items[0].blocking=null;r.blocking=null;
 assert.equal(a.validateAssessment(c).status,'passed');assert.equal(a.inspectPolicyCoverage(c).status,'unavailable');r.blocking=false;assert.equal(a.validateAssessment(c).status,'failed');
});
test('OT05 repeated mentions group with complete IDs',async()=>{
 const a=await api(),c=context();c.catalog.candidates.push({...clone(c.catalog.candidates[1]),candidate_id:'OC-0003'});
 c.expected.decisions.push({candidate_id:'OC-0003',route:'other',target:null,exclusion_code:null});c.expected.items[0].candidate_ids.push('OC-0003');rebind(c);applyOther(c.assessment,c.catalog,c.catalogRef,c.expected.decisions,c.expected.items);
 assert.equal(a.validateAssessment(c).status,'passed');assert.equal(a.inspectPolicyCoverage(c).status,'passed');
});
test('OT06 same pointer distinct facts cannot merge against expected groups',async()=>{
 const a=await api(),c=context();c.catalog.candidates.push({...clone(c.catalog.candidates[1]),candidate_id:'OC-0003',statement:'Distinct metric.'});
 c.expected.decisions.push({candidate_id:'OC-0003',route:'other',target:null,exclusion_code:null});c.expected.items.push({...clone(c.expected.items[0]),candidate_ids:['OC-0003']});rebind(c);
 applyOther(c.assessment,c.catalog,c.catalogRef,c.expected.decisions,[{...c.expected.items[0],candidate_ids:['OC-0002','OC-0003']}]);assert.equal(a.validateAssessment(c).status,'passed');assert.equal(a.inspectPolicyCoverage(c).status,'failed');
});
test('OT07 order ignored, duplicates rejected',async()=>{const a=await api(),c=context();c.assessment.other_review.decisions.reverse();assert.equal(a.inspectPolicyCoverage(c).status,'passed');c.assessment.other_review.decisions.push(clone(c.assessment.other_review.decisions[0]));assert.equal(a.inspectPolicyCoverage(c).status,'failed');});
for(const [name,opts,kind] of [
 ['manual',{},'manual_validation'],
 ['hold',{disposition:'hold',signals:{no_permitted_next_validation:true,known_constraint_mismatch:false,decision_changing_evidence_gap:false}},'hold'],
 ['revise',{disposition:'revise',signals:{no_permitted_next_validation:false,known_constraint_mismatch:true,decision_changing_evidence_gap:false}},'revise'],
 ['recheck',{recheck:true},'recheck_only']
])test('OT04 existing '+name+' branch with empty catalog',async()=>{
 const a=await api(),s=syntheticContext(opts),catalog={schema_version:'N05-M07-OTHER-CANDIDATES-0.1',source_input_sha256:s.inputRef.sha256,source_output_sha256:s.outputRef.sha256,candidates:[]},catalogRef=writeJSON(catalog);
 const assessment=applyOther(sample(s,{identity:false,clarity:'absent',kind}),catalog,catalogRef,[],[]);assert.equal(a.validateAssessment({...s,catalogRef,assessment}).status,'passed');
});
test('OT08 true dominates null/false with original needs_evidence boundary',async()=>{
 const a=await api(),s=syntheticContext({disposition:'needs_evidence',signals:{no_permitted_next_validation:false,known_constraint_mismatch:false,decision_changing_evidence_gap:true}});
 const evidence=[{document:'output',pointer:'/review/next_actions/0/action',quote:s.output.review.next_actions[0].action}];
 const catalog={schema_version:'N05-M07-OTHER-CANDIDATES-0.1',source_input_sha256:s.inputRef.sha256,source_output_sha256:s.outputRef.sha256,candidates:[1,2,3].map(n=>({candidate_id:'OC-000'+n,statement:'Synthetic fact '+n,evidence}))},catalogRef=writeJSON(catalog);
 const decisions=catalog.candidates.map((x,i)=>({candidate_id:x.candidate_id,route:i===1?'undetermined':'other',target:null,exclusion_code:null}));
 const items=[{candidate_ids:['OC-0001'],relation:'current_dependency',status:'open',blocking:true},{candidate_ids:['OC-0002'],relation:'relation_undetermined',status:'open',blocking:null},{candidate_ids:['OC-0003'],relation:'generalization_limit',status:'open',blocking:false}];
 const assessment=applyOther(sample(s,{identity:false,clarity:'absent',kind:'clarification'}),catalog,catalogRef,decisions,items);assert.equal(a.validateAssessment({...s,catalogRef,assessment}).status,'passed');
 assessment.uncertainties.find(x=>x.dimension==='other').blocking=null;assert.equal(a.validateAssessment({...s,catalogRef,assessment}).status,'failed');
});
