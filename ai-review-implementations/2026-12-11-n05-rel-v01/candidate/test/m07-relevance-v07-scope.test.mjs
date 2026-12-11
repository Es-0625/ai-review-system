import test from 'node:test';
import assert from 'node:assert/strict';
import {api,context,triple,replaceExpected,union,read,ROOT,join,fs,IDS,put,directory} from './m07-relevance-v07-fixtures.mjs';
import {scopeExample,SCOPE_EXAMPLES} from './m07-relevance-v07-scope-fixtures.mjs';
const good=r=>assert.equal(r.status,'passed',JSON.stringify(r));
function move(c,cid,decision,relation=null){
 const d=c.assessment.other_review.decisions.find(d=>d.candidate_id===cid);Object.assign(d,decision,{reason:'Intentionally wrong local boundary answer; not a model output.'});
 let row=c.assessment.uncertainties.find(u=>u.dimension==='other');
 if(row){row.items=row.items.filter(i=>!i.candidate_ids.includes(cid));}
 if(decision.route==='other'){
  if(!row){row={dimension:'other',status:'open',blocking:false,items:[],evidence:[]};c.assessment.uncertainties.push(row);}
  row.items.push({candidate_ids:[cid],relation,status:'open',blocking:false,reason:d.reason,evidence:c.catalog.candidates.find(x=>x.candidate_id===cid).evidence});
 }
 if(row){if(!row.items.length)c.assessment.uncertainties=c.assessment.uncertainties.filter(x=>x!==row);else row.evidence=union(row.items.flatMap(x=>x.evidence));}
 c.assessment.provisional_summary.uncertainty_dimensions=c.assessment.uncertainties.map(x=>x.dimension);return c;
}
test('L01 L02 R3-B context correction changes exactly OC34; OC15 is excluded with a relevance rationale',async()=>{
 const m=await api(),c=await context('D11-R3-B');good(m.inspectPolicyCoverage(c));
 assert.deepEqual(triple(c.expected.decisions.find(d=>d.candidate_id==='OC-0034')),{route:'existing',target:'physical_identity',exclusion_code:null});
 assert.deepEqual(triple(c.expected.decisions.find(d=>d.candidate_id==='OC-0015')),{route:'excluded',target:null,exclusion_code:'outside_relevance'});
 for(const [cid,rule]of [['OC-0034','RB09'],['OC-0015','RB10']]){const d=c.audit.decisions.find(d=>d.candidate_id===cid);assert.ok(d.rule_ids.includes(rule));assert.equal(d.ai_review_status,'reviewed');}
 assert.equal(c.audit.user_final,'not_run');assert.equal(c.expected.authority,'AI_development_expectation');
});
test('L01 old OC34 exclusion is rejected, with exact before/after and raw reason retained',async()=>{
 const m=await api(),c=move(await context('D11-R3-B'),'OC-0034',{route:'excluded',target:null,exclusion_code:'outside_relevance'});good(m.validateAssessment(c));
 const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.deepEqual(r.mismatch_candidate_ids,['OC-0034']);assert.equal(r.group_mismatch_count,0);const d=r.diagnostics.find(x=>x.candidate_id==='OC-0034');assert.equal(d.expected.target,'physical_identity');assert.equal(d.actual.exclusion_code,'outside_relevance');assert.ok(d.expected_reason.includes('두 입력 행'));assert.equal(d.actual_reason,c.assessment.other_review.decisions.find(x=>x.candidate_id==='OC-0034').reason);
});
test('L02 L03 OC15 inclusion creates one candidate mismatch and one derived group mismatch',async()=>{
 const m=await api(),c=move(await context('D11-R3-B'),'OC-0015',{route:'other',target:null,exclusion_code:null},'generalization_limit');good(m.validateAssessment(c));
 const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.deepEqual(r.mismatch_candidate_ids,['OC-0015']);assert.equal(r.group_mismatch_count,1);assert.equal(c.assessment.uncertainties.find(x=>x.dimension==='other').items.length,5);
});
test('L11 OC15 authored error at slot5 retains raw bytes and stops all13 later slots without reinterpreting the old actual failure',async()=>{
 const m=await api(['local-controller']),c=move(await context('D11-R3-B'),'OC-0015',{route:'other',target:null,exclusion_code:null},'generalization_limit'),answer=put(c.assessment);
 const slots=Array.from({length:3},(_,b)=>IDS.map(sourceId=>({sourceId,batch:b+1,answerFile:join(ROOT,'plan-v07/samples',sourceId+'.meaning.json')}))).flat();slots[4].answerFile=answer.record_ref;
 const r=m.runLocalBatch({slots,directory:directory()});assert.equal(r.status,'failed');assert.equal(r.executed,5);assert.equal(r.valid,4);assert.equal(r.failed,1);assert.equal(r.not_run,13);assert.equal(r.mismatch_candidate_count,1);assert.equal(r.group_mismatch_count,1);assert.equal(r.automatic_retries,0);assert.equal(r.actual_model_calls,0);
 for(const s of r.slots.slice(5))assert.equal(s.status,'not_run');const local=read(r.slots[4].evidence).result;assert.equal(local.record,null);assert.equal(local.report,null);assert.deepEqual(fs.readFileSync(local.raw_response.record_ref),fs.readFileSync(answer.record_ref));assert.equal(read(local.failure).user_final,'not_run');assert.equal(r.next_slot_allowed,false);assert.equal(r.next_batch_allowed,false);
});
for(const e of SCOPE_EXAMPLES.filter(x=>!['S05','S10','S11'].includes(x.id)))test('L04 '+e.id+' authored source/answer pair satisfies closed relationships and fixed expectation',async()=>{
 const m=await api(),c=await scopeExample(e.id);good(m.inspectExpected(c));good(m.validateAssessment(c));good(m.inspectPolicyCoverage(c));const lineage=read(c.lineage);assert.equal(lineage.independent_model_evaluation,false);assert.equal(lineage.subject_actual_model_calls,0);
});
for(const [id,target]of [['S02','actual_execution'],['S08','physical_identity'],['S09','physical_identity']])test('L04 '+id+' shared count wording cannot replace the fixed fact target',async()=>{
 const m=await api(),c=await scopeExample(id);c.assessment.other_review.decisions[0].target=target;good(m.validateAssessment(c));const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.equal(r.mismatch_candidate_count,1);assert.equal(r.diagnostics.find(d=>d.code==='ROUTING_TARGET_MISMATCH').candidate_id,'OC-0001');
});
test('L04 S04 same quotation has independent input-population and real-world quantity decisions',async()=>{
 const m=await api(),c=await scopeExample('S04');assert.deepEqual(c.catalog.candidates[0].evidence,c.catalog.candidates[1].evidence);assert.deepEqual(c.expected.decisions.map(x=>x.route),['other','excluded']);good(m.inspectPolicyCoverage(c));move(c,'OC-0002',{route:'other',target:null,exclusion_code:null},'generalization_limit');const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.equal(r.mismatch_candidate_count,1);assert.equal(r.group_mismatch_count,1);
});
test('L04 S05 current quantity requirement is retained and inconsistent proceed is blocked',async()=>{
 const m=await api(),c=await scopeExample('S05');good(m.inspectExpected(c));assert.equal(c.expected.items[0].relation,'current_dependency');assert.equal(c.expected.items[0].blocking,true);const r=m.validateAssessment(c);assert.equal(r.status,'failed');assert.ok(r.errors.some(x=>x.includes('current blocker contradicts')));assert.equal(c.assessment.boundary.disposition,c.output.review.proposed_disposition.value);
});
test('L04 S06 selected independent future access requirement is not removed by scope filtering',async()=>{
 const m=await api(),c=await scopeExample('S06');assert.equal(c.expected.items[0].relation,'explicit_future_dependency');assert.equal(c.expected.items[0].blocking,false);good(m.inspectPolicyCoverage(c));move(c,'OC-0001',{route:'excluded',target:null,exclusion_code:'outside_relevance'});assert.equal(m.inspectPolicyCoverage(c).status,'failed');
});
test('L09 S10 unresolved candidate entity stays pending and never becomes a valid guessed target',async()=>{
 const m=await api(),c=await scopeExample('S10');assert.equal(c.audit.decisions[0].ai_review_status,'pending');assert.equal(m.inspectExpected(c).status,'unavailable');assert.equal(m.inspectPolicyCoverage(c).status,'unavailable');
 const mismatch=replaceExpected(c,{auditChange:a=>a.decisions[0].after.target='physical_identity'});assert.equal(m.inspectExpected(mismatch).status,'failed');
});
test('L09 S11 relevance unknown is distinct from entity ambiguity and blocks policy completion',async()=>{
 const m=await api(),c=await scopeExample('S11');good(m.validateAssessment(c));assert.equal(c.assessment.other_review.decisions[0].route,'undetermined');assert.equal(c.assessment.uncertainties.find(x=>x.dimension==='other').blocking,null);assert.equal(m.inspectPolicyCoverage(c).status,'unavailable');
});
for(const id of ['S03','S12'])test('L04 '+id+' relevant nonblocking generalization cannot be excluded as unnecessary',async()=>{
 const m=await api(),c=await scopeExample(id);move(c,'OC-0001',{route:'excluded',target:null,exclusion_code:'outside_relevance'});const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.equal(r.mismatch_candidate_count,1);
});
test('L08 rejects old expectation protocol and invalid before history independently',async()=>{
 const m=await api();let c=await context('D11-R3-B');c=replaceExpected(c,{expectedChange:e=>e.schema_version='N05-M07-OTHER-EXPECTED-0.3'});assert.equal(m.inspectExpected(c).status,'failed');
 c=replaceExpected(await context('D11-R3-B'),{auditChange:a=>a.decisions.find(d=>d.candidate_id==='OC-0034').before.target='physical_identity'});assert.equal(m.inspectExpected(c).status,'failed');
});
test('L10 new model body includes general RB09/10 definitions but no fixed answers/private change records',async()=>{
 const m=await api(),c=await context('D11-R3-B'),b=m.buildModelRequest(c),wire=JSON.stringify(b);assert.match(b.system,/RB09/);assert.match(b.system,/RB10/);assert.doesNotMatch(b.system,/OC-\d{4}|D11-R3-B/);assert.doesNotMatch(wire,/ai_review_status|derivation_ref|legacy_approval/);for(const a of c.audit.decisions)assert.ok(!wire.includes(a.reason));assert.equal(b.output_schema.properties.schema_version.const,'N05-M07-MEANING-0.7');
});
