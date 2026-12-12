import test from 'node:test';
import assert from 'node:assert/strict';
import {api,context,triple,replaceExpected,read,ROOT,join,fs,IDS,put,directory} from './m07-identity-v08-fixtures.mjs';
import {identityExample,IDENTITY_EXAMPLES} from './m07-identity-v08-boundary-fixtures.mjs';
const good=r=>assert.equal(r.status,'passed',JSON.stringify(r));
const CHANGES=[['D11-R2-B','OC-0031'],['D11-R2-B','OC-0033'],['D11-R2-C','OC-0033'],['D11-R3-C','OC-0038']];
const existing={route:'existing',target:'physical_identity',exclusion_code:null};
const excluded={route:'excluded',target:null,exclusion_code:'not_open'};

test('LC01 v08 changes exactly four source-scoped triples and preserves all204 source quotes',async()=>{
 const m=await api(),changes=[];let unchanged=0,identity=0,notOpen=0;
 for(const sid of IDS){
  const c=await context(sid),old=read(join(ROOT,'plan-v07/private/expected',sid+'.json'));
  good(m.inspectExpected(c));assert.deepEqual(c.expected.items,old.items);
  assert.deepEqual(fs.readFileSync(c.catalogRef.record_ref),fs.readFileSync(join(ROOT,'plan-v07/catalogs',sid+'.json')));
  for(const [i,d]of c.expected.decisions.entries()){
   const before=triple(old.decisions[i]),after=triple(d),a=c.audit.decisions[i];
   assert.deepEqual(a.before,before);assert.deepEqual(a.after,after);assert.deepEqual(a.source_evidence,c.catalog.candidates[i].evidence);
   if(JSON.stringify(before)!==JSON.stringify(after)){changes.push([sid,d.candidate_id]);assert.deepEqual(before,existing);assert.deepEqual(after,excluded);assert.ok(a.rule_ids.includes('RB11'));}else unchanged++;
   identity+=d.target==='physical_identity';notOpen+=d.exclusion_code==='not_open';
  }
 }
 assert.deepEqual(changes,CHANGES);assert.equal(unchanged,200);assert.equal(identity,51);assert.equal(notOpen,64);
});
test('LC01 candidate IDs are source-scoped and direct open-state neighbors remain existing',async()=>{
 for(const [sid,ids]of [['D11-R2-B',['OC-0021','OC-0022','OC-0028','OC-0032']],['D11-R2-C',['OC-0023','OC-0034']],['D11-R3-C',['OC-0022','OC-0039']],['D11-R1-B',['OC-0031']],['D11-R3-B',['OC-0034']]]){
  const c=await context(sid);for(const cid of ids)assert.deepEqual(triple(c.expected.decisions.find(d=>d.candidate_id===cid)),existing);
 }
 const c=await context('D11-R3-C');assert.deepEqual(triple(c.expected.decisions.find(d=>d.candidate_id==='OC-0031')),{route:'excluded',target:null,exclusion_code:'outside_relevance'});
});
for(const [sid,cid]of CHANGES)test('LC02 frozen old route rejected for '+sid+' '+cid+' as one candidate mismatch',async()=>{
 const m=await api(),c=await context(sid),d=c.assessment.other_review.decisions.find(d=>d.candidate_id===cid);
 Object.assign(d,existing,{reason:'Authored old route counterexample; raw reason retained.'});good(m.validateAssessment(c));
 const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.equal(r.mismatch_candidate_count,1);assert.equal(r.group_mismatch_count,0);assert.deepEqual(r.mismatch_candidate_ids,[cid]);
 const detail=r.diagnostics.find(x=>x.code==='ROUTING_ROUTE_MISMATCH');assert.equal(detail.source_id,sid);assert.deepEqual(detail.expected,excluded);assert.deepEqual(detail.actual,existing);assert.equal(detail.actual_reason,d.reason);assert.deepEqual(detail.source_evidence,c.catalog.candidates.find(x=>x.candidate_id===cid).evidence);
});
for(const e of IDENTITY_EXAMPLES)test('LC02 '+e.id+' authored expectation/relationship '+(e.pending?'unavailable':'passed'),async()=>{
 const m=await api(),c=await identityExample(e.id);
 if(e.pending){assert.equal(m.inspectExpected(c).status,'unavailable');assert.equal(m.inspectPolicyCoverage(c).status,'unavailable');}
 else {good(m.inspectExpected(c));good(m.validateAssessment(c));good(m.inspectPolicyCoverage(c));}
 const lineage=read(c.lineage);assert.equal(lineage.independent_model_evaluation,false);assert.equal(lineage.subject_actual_model_calls,0);
 assert.deepEqual(c.expected.decisions.map(triple),e.claims.map(([,d])=>d));assert.equal(c.audit.user_final,'not_run');
});
for(const id of ['BC01','BC02','BC03','BC08','BC10','BC13'])test('LC02 '+id+' direct status/evidence cannot be discarded as action scope',async()=>{
 const m=await api(),c=await identityExample(id);Object.assign(c.assessment.other_review.decisions[0],excluded);good(m.validateAssessment(c));const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.equal(r.mismatch_candidate_count,1);
});
for(const id of ['BC04','BC05','BC06','BC07','BC09'])test('LC02 '+id+' current action rule cannot import neighboring open identity',async()=>{
 const m=await api(),c=await identityExample(id);Object.assign(c.assessment.other_review.decisions[0],existing);good(m.validateAssessment(c));assert.equal(m.inspectPolicyCoverage(c).status,'failed');
});
test('LC02 BC16 shared citation keeps status and action rule distinct',async()=>{
 const m=await api(),c=await identityExample('BC16');assert.deepEqual(c.catalog.candidates[0].evidence,c.catalog.candidates[1].evidence);assert.deepEqual(c.expected.decisions.map(triple),[existing,excluded]);good(m.inspectPolicyCoverage(c));
 Object.assign(c.assessment.other_review.decisions[1],existing);const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.deepEqual(r.mismatch_candidate_ids,['OC-0002']);
});
test('LC03 BC15 pending preparation blocks adoption; known mismatch outranks pending',async()=>{
 const m=await api(),c=await identityExample('BC15');assert.equal(c.audit.decisions[0].ai_review_status,'pending');assert.equal(m.inspectPolicyCoverage(c).status,'unavailable');
 Object.assign(c.assessment.other_review.decisions[0],excluded);assert.equal(m.inspectPolicyCoverage(c).status,'failed');
});
test('LC03 invalid before-history and old policy cannot be hidden by a reviewed marker',async()=>{
 const m=await api();let c=replaceExpected(await context('D11-R2-B'),{auditChange:a=>a.decisions.find(d=>d.candidate_id==='OC-0031').before=excluded});assert.equal(m.inspectExpected(c).status,'failed');
 c=replaceExpected(await context('D11-R2-B'),{expectedChange:e=>e.policy_version='N05-M07-OTHER-POLICY-0.4'});assert.equal(m.inspectExpected(c).status,'failed');
});
test('LC03 mixed role cannot escape through undetermined without its unresolved-relevance relationships',async()=>{
 const m=await api(),c=await identityExample('BC04');Object.assign(c.assessment.other_review.decisions[0],{route:'undetermined',target:null,exclusion_code:null});assert.equal(m.validateAssessment(c).status,'failed');
});
test('LC04 new policy cannot resolve R3-B identity or approve its future proposal',async()=>{
 const m=await api(),c=await context('D11-R3-B');good(m.validateAssessment(c));
 assert.equal(c.assessment.explicit_future_comparison_proposal.status,'undetermined');assert.equal(c.assessment.future_comparison_intent.status,'recognized');assert.equal(c.assessment.purposes.transformation.state,'preparation_only');
 c.assessment.purposes.physical_identity.resolved_by_transform=true;assert.equal(m.validateAssessment(c).status,'failed');
});
test('LC05 binding constraints and independent open identity survive exclusion and literal report display',async()=>{
 const m=await api(['workflow','report']);
 for(const sid of [...new Set(CHANGES.map(([s])=>s))]){
  const c=await context(sid),r=m.runLocalV08({sourceId:sid,answerFile:join(ROOT,'plan-v08/samples',sid+'.meaning.json'),directory:directory()});good(r);
  const report=read(r.report),md=fs.readFileSync(r.report_markdown.record_ref,'utf8');good(m.validateReport(report,md));
  assert.equal(report.assessment.purposes.physical_identity.state,'open');assert.equal(report.assessment.purposes.physical_identity.blocks_current,false);assert.equal(report.assessment.purposes.physical_identity.scope,'no_merge_no_delete');
  for(const [,cid]of CHANGES.filter(([s])=>s===sid)){
   const candidate=c.catalog.candidates.find(x=>x.candidate_id===cid),d=report.assessment.other_review.decisions.find(x=>x.candidate_id===cid);
   assert.deepEqual(triple(d),excluded);assert.ok(md.includes(candidate.statement));assert.ok(md.includes(d.reason));
   for(const e of candidate.evidence)assert.ok(md.includes(e.quote));assert.equal(report.user_final,'not_run');
  }
 }
});
test('LC06 authored OC31 error at slot3 blocks remaining15 and preserves exact failed raw without approval',async()=>{
 const m=await api(['local-controller']),c=await context('D11-R2-B');Object.assign(c.assessment.other_review.decisions.find(d=>d.candidate_id==='OC-0031'),existing);
 const answer=put(c.assessment),slots=Array.from({length:3},(_,b)=>IDS.map(sourceId=>({sourceId,batch:b+1,answerFile:join(ROOT,'plan-v08/samples',sourceId+'.meaning.json')}))).flat();slots[2].answerFile=answer.record_ref;
 const dir=directory(),r=m.runLocalBatch({slots,directory:dir});assert.equal(r.status,'failed');assert.equal(r.executed,3);assert.equal(r.valid,2);assert.equal(r.failed,1);assert.equal(r.not_run,15);assert.equal(r.automatic_retries,0);assert.equal(r.actual_model_calls,0);
 const local=read(r.slots[2].evidence).result,v=read(local.validation);assert.equal(v.assessment,null);assert.equal(v.scoped_decisions,null);assert.equal(local.record,null);assert.equal(local.report,null);assert.deepEqual(fs.readFileSync(local.raw_response.record_ref),fs.readFileSync(answer.record_ref));
 assert.equal(r.slots[3].status,'not_run');assert.equal(r.slots[6].status,'not_run');assert.equal(r.slots[12].status,'not_run');
 assert.equal(m.runLocalBatch({slots,directory:dir}).executed,0);
});
test('LC01 RB11 prompt is shared and output shape changes only version/descriptions',async()=>{
 const m=await api(),assets=m.loadAssets(),p=fs.readFileSync(assets.policy.record_ref,'utf8');
 assert.equal((p.match(/^RB11\b/gm)??[]).length,1);assert.match(p,/An action constraint remains binding/);assert.match(p,/keeps that state explicitly open/);assert.doesNotMatch(p,/OC-\d{4}|D11-R\d/);
 for(const key of ['meaning_prompt','rubric'])assert.match(fs.readFileSync(assets[key].record_ref,'utf8'),/RB11/);
 function strip(x){if(Array.isArray(x))return x.map(strip);if(x&&typeof x==='object')return Object.fromEntries(Object.entries(x).filter(([k])=>!['description','title'].includes(k)).map(([k,v])=>[k,strip(v)]));return typeof x==='string'?x.replace(/N05-M07-(MEANING|JUDGMENT)-0\.[78]/g,'VERSION'):x;}
 assert.deepEqual(strip(m.readJSON(assets.output_schema)),strip(read(join(ROOT,'plan-v07/schemas/meaning-output.schema.json'))));
 for(const sid of IDS){const c=await context(sid),wire=JSON.stringify(m.buildModelRequest(c));for(const token of [c.expectedRef.sha256,c.expected.derivation_ref.sha256,...c.audit.decisions.map(d=>d.reason)])assert.ok(!wire.includes(token));}
});
