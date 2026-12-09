import test from 'node:test';
import assert from 'node:assert/strict';
import {ROOT,IDS,read,ref,triple,directory,put,api,context,replaceExpected,authoredBoundaryContext,fs,join,sha256} from './m07-routing-v05-fixtures.mjs';
const good=r=>assert.equal(r.status,'passed',JSON.stringify(r));
const diagnostic=(r,code)=>r.diagnostics.filter(d=>d.code===code);

test('T01 v05 five R1-B boundaries change three and keep two',async()=>{
 const c=await context(),d=id=>triple(c.expected.decisions.find(d=>d.candidate_id==='OC-'+id));
 assert.deepEqual(d('0017'),{route:'existing',target:'transformation',exclusion_code:null});
 for(const id of ['0018','0024'])assert.deepEqual(d(id),{route:'existing',target:'actual_execution',exclusion_code:null});
 for(const id of ['0029','0030'])assert.deepEqual(d(id),{route:'excluded',target:null,exclusion_code:'not_open'});
});
test('T02 v05 R1-B other 26 routing expectations are unchanged',async()=>{
 const c=await context(),old=read(join(ROOT,'plan-v04/private/expected/D11-R1-B.json')),boundary=['OC-0017','OC-0018','OC-0024','OC-0029','OC-0030'];
 assert.deepEqual(c.expected.decisions.filter(d=>!boundary.includes(d.candidate_id)),old.decisions.filter(d=>!boundary.includes(d.candidate_id)));
});
test('T03 v05 all 204 audit rows and unchanged catalogs bind 12 changes and 192 keeps',async()=>{
 const m=await api();let total=0,changed=0,existing=0,excluded=0;const counts=[];
 for(const id of IDS){
  const c=await context(id),old=read(join(ROOT,'plan-v04/private/expected',id+'.json'));good(m.inspectExpected(c));
  assert.deepEqual(fs.readFileSync(c.catalogRef.record_ref),fs.readFileSync(join(ROOT,'plan-v04/catalogs',id+'.json')));
  assert.deepEqual(c.audit.decisions.map(d=>d.candidate_id),c.catalog.candidates.map(d=>d.candidate_id));
  assert.equal(c.expected.schema_version,'N05-M07-OTHER-EXPECTED-0.2');assert.equal(c.audit.user_final,'not_run');
  for(const [i,row] of c.audit.decisions.entries()){
   total++;assert.equal(row.ai_review_status,'reviewed');assert.deepEqual(row.before,triple(old.decisions[i]));assert.deepEqual(row.after,triple(c.expected.decisions[i]));assert.deepEqual(row.source_evidence,c.catalog.candidates[i].evidence);assert.ok(row.reason.includes(id)&&row.reason.includes(c.catalog.candidates[i].statement));
   if(JSON.stringify(row.before)!==JSON.stringify(row.after))changed++;
  }
  const e=c.expected.decisions.filter(d=>d.route==='existing').length,x=c.expected.decisions.filter(d=>d.route==='excluded').length;existing+=e;excluded+=x;counts.push([c.catalog.candidates.length,e,x]);
 }
 assert.deepEqual([total,changed,total-changed,existing,excluded],[204,12,192,99,81]);assert.deepEqual(counts,[[31,15,12],[33,16,13],[33,18,11],[34,16,14],[34,16,14],[39,18,17]]);
});
test('T04 v05 all other 24 mentions 21 groups preserve relation state blocking and evidence',async()=>{
 const m=await api();let mentions=0,groups=0;
 for(const id of IDS){const c=await context(id),old=read(join(ROOT,'plan-v04/private/expected',id+'.json'));assert.deepEqual(c.expected.items,old.items);assert.deepEqual(c.assessment.uncertainties.find(u=>u.dimension==='other'),read(join(ROOT,'plan-v04/samples',id+'.meaning.json')).uncertainties.find(u=>u.dimension==='other'));mentions+=c.expected.decisions.filter(d=>d.route==='other').length;groups+=c.expected.items.length;good(m.inspectPolicyCoverage(c));}
 assert.deepEqual([mentions,groups],[24,21]);
});
test('T05 authored execution history and current scope differ without tense classifier',async()=>{
 const m=await api(),c=await authoredBoundaryContext();good(m.inspectPolicyCoverage(c));
 c.assessment.other_review.decisions[0]={...c.assessment.other_review.decisions[0],route:'excluded',target:null,exclusion_code:'not_open'};c.assessment.other_review.decisions[1]={...c.assessment.other_review.decisions[1],route:'existing',target:'actual_execution',exclusion_code:null};
 const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.deepEqual(diagnostic(r,'ROUTING_ROUTE_MISMATCH').map(d=>d.candidate_id),['OC-0001','OC-0002']);
});
test('T06 authored criterion preparation and explicit not-result facts stay separate',async()=>{
 const m=await api(),c=await authoredBoundaryContext();good(m.inspectPolicyCoverage(c));c.assessment.other_review.decisions[2].target='actual_execution';c.assessment.other_review.decisions[3].target='transformation';
 const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.deepEqual(diagnostic(r,'ROUTING_TARGET_MISMATCH').map(d=>[d.candidate_id,d.expected]),[['OC-0003','transformation'],['OC-0004','actual_execution']]);
});
test('T07 v05 R2-B shared quote keeps four distinct candidate facts',async()=>{
 const c=await context('D11-R2-B'),ds=c.expected.decisions.slice(23,27);assert.deepEqual(ds.map(d=>[d.route,d.target]),[['existing','transformation'],['existing','actual_execution'],['other',null],['other',null]]);assert.ok(c.catalog.candidates.slice(23,27).every(x=>JSON.stringify(x.evidence)===JSON.stringify(c.catalog.candidates[23].evidence)));
});
test('T08 v05 R3-B neighboring intent preparation scope and result facts remain separate',async()=>{
 const c=await context('D11-R3-B');assert.deepEqual([21,29,30,31,32].map(n=>triple(c.expected.decisions[n-1])),[{route:'existing',target:'future_comparison_intent',exclusion_code:null},{route:'existing',target:'transformation',exclusion_code:null},{route:'excluded',target:null,exclusion_code:'not_open'},{route:'existing',target:'actual_execution',exclusion_code:null},{route:'excluded',target:null,exclusion_code:'not_open'}]);
});
for(const id of IDS)test('T09 v05 normal authored answer passes '+id,async()=>{const m=await api(),c=await context(id);good(m.validateAssessment(c));good(m.inspectPolicyCoverage(c));assert.equal(m.inspectPolicyCoverage(c).semantic_truth,'not_established_by_automatic_checks');});
test('T10 v05 only OC18 and OC24 wrong transformation produce two private target diagnostics',async()=>{
 const m=await api(),c=await context();for(const id of ['OC-0018','OC-0024'])c.assessment.other_review.decisions.find(d=>d.candidate_id===id).target='transformation';
 good(m.validateAssessment(c));const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.equal(r.diagnostics.length,2);
 for(const [i,d] of r.diagnostics.entries()){assert.equal(d.code,'ROUTING_TARGET_MISMATCH');assert.equal(d.source_id,'D11-R1-B');assert.equal(d.candidate_id,['OC-0018','OC-0024'][i]);assert.equal(d.field,'target');assert.equal(d.expected,'actual_execution');assert.equal(d.actual,'transformation');assert.ok(d.rule_ids.includes('RB03'));assert.deepEqual(d.source_evidence,c.catalog.candidates.find(x=>x.candidate_id===d.candidate_id).evidence);assert.equal(d.comparison_scope,'fixed_development_expectation');assert.equal(d.semantic_truth,'not_established_by_automatic_checks');}
});
test('T11 T15 v05 scope mismatches use one triple diagnostic each in stable order',async()=>{
 const m=await api(),c=await context();for(const id of ['OC-0030','OC-0029'])Object.assign(c.assessment.other_review.decisions.find(d=>d.candidate_id===id),{route:'existing',target:'actual_execution',exclusion_code:null});c.assessment.other_review.decisions.reverse();
 const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.deepEqual(r.diagnostics.map(d=>[d.candidate_id,d.code,d.field]),[['OC-0029','ROUTING_ROUTE_MISMATCH','route'],['OC-0030','ROUTING_ROUTE_MISMATCH','route']]);for(const d of r.diagnostics){assert.deepEqual(d.expected,{route:'excluded',target:null,exclusion_code:'not_open'});assert.deepEqual(d.actual,{route:'existing',target:'actual_execution',exclusion_code:null});assert.ok(d.rule_ids.includes('RB05'));}
});
test('T15 v05 same excluded route compares exclusion code only',async()=>{
 const m=await api(),c=await context();c.assessment.other_review.decisions[28].exclusion_code='outside_relevance';const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.deepEqual(r.diagnostics.map(d=>[d.code,d.candidate_id,d.field]),[['ROUTING_EXCLUSION_MISMATCH','OC-0029','exclusion_code']]);
});
for(const [name,change] of [
 ['missing',a=>a.other_review.decisions.pop()],['duplicate',a=>a.other_review.decisions.push(structuredClone(a.other_review.decisions[0]))],['unknown',a=>a.other_review.decisions[0].candidate_id='OC-9999'],['empty',a=>a.other_review.decisions=[]],['extra self-reported role',a=>a.other_review.decisions[0].fact_kind='execution']
])test('T12 v05 rejects '+name+' decisions before fixed-vector comparison',async()=>{const m=await api(),c=await context();change(c.assessment);assert.equal(m.inspectPolicyCoverage(c).status,'failed');});
test('T12 v05 empty expected decisions are not a missing-data substitute',async()=>{const m=await api(),c=await context();const bad=replaceExpected(c,{expectedChange:e=>e.decisions=[]});assert.equal(m.inspectPolicyCoverage(bad).status,'failed');});
for(const [name,change] of [
 ['old expected',e=>e.schema_version='N05-M07-OTHER-EXPECTED-0.1'],['policy version',e=>e.policy_version='N05-M07-OTHER-POLICY-0.1'],['policy hash',e=>e.policy_sha256='0'.repeat(64)],['source hash',e=>e.source_output_sha256='0'.repeat(64)],['catalog hash',e=>e.catalog_sha256='0'.repeat(64)],['descriptor extra field',e=>e.derivation_ref.extra=true]
])test('T13 v05 expected binding rejects '+name,async()=>{const m=await api(),c=replaceExpected(await context(),{expectedChange:change}),r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.ok(diagnostic(r,'EXPECTED_BINDING_MISMATCH').length);assert.equal(r.diagnostics.some(d=>d.code.startsWith('ROUTING_')),false);});
for(const [name,change] of [
 ['after contradiction',a=>a.decisions[17].after.target='transformation'],['before contradiction',a=>a.decisions[16].before.target='transformation'],['quoted evidence',a=>a.decisions[17].source_evidence[0].quote='forged quote'],['missing audit candidate',a=>a.decisions.pop()],['extra audit field',a=>a.claimed_semantic_truth='passed'],['duplicate audit candidate',a=>a.decisions.push(structuredClone(a.decisions[0]))]
])test('T13 v05 private audit rejects '+name,async()=>{const m=await api(),c=replaceExpected(await context(),{auditChange:change}),r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.ok(r.diagnostics.some(d=>['EXPECTED_AUDIT_MISMATCH','EXPECTED_BINDING_MISMATCH'].includes(d.code)));});
test('T13 v05 malformed expected descriptor and stale expected hash fail',async()=>{const m=await api(),c=await context();for(const expectedRef of [{record_ref:'bad'},{...c.expectedRef,sha256:'0'.repeat(64)}]){const r=m.inspectPolicyCoverage({...c,expectedRef});assert.equal(r.status,'failed');assert.ok(diagnostic(r,'EXPECTED_BINDING_MISMATCH').length);}});
for(const what of ['expected','audit','pending','gap'])test('T14 v05 '+what+' makes preparation unavailable',async()=>{
 const m=await api();let c=await context();
 if(what==='expected')c.expectedRef={...c.expectedRef,record_ref:join(directory(),'missing.json')};
 if(what==='audit')c=replaceExpected(c,{expectedChange:e=>e.derivation_ref={...e.derivation_ref,record_ref:join(directory(),'missing.json')}});
 if(what==='pending')c=replaceExpected(c,{auditChange:a=>a.decisions[0].ai_review_status='pending'});
 if(what==='gap')c.assessment.other_review.catalog_gaps=[{statement:'Authored uncovered fact',reason:'Requires preparation review',evidence:c.catalog.candidates[0].evidence}];
 const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'unavailable',JSON.stringify(r));assert.ok(diagnostic(r,'EXPECTED_UNAVAILABLE').length);
});
test('T14 T15 v05 known failure is never erased by simultaneous pending or missing expected',async()=>{
 const m=await api();let c=replaceExpected(await context(),{auditChange:a=>a.decisions[0].ai_review_status='pending'});c.assessment.other_review.decisions[17].target='transformation';let r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.ok(diagnostic(r,'EXPECTED_UNAVAILABLE').length);assert.ok(diagnostic(r,'ROUTING_TARGET_MISMATCH').length);
 c=await context();c.expectedRef={...c.expectedRef,record_ref:join(directory(),'missing.json')};c.assessment.other_review.decisions.pop();r=m.inspectPolicyCoverage(c);assert.equal(r.status,'failed');assert.ok(r.errors.some(e=>/exhaustive|shape/i.test(e)));
});
test('T14 v05 unresolved relevance remains unavailable and cannot be treated as target ambiguity',async()=>{
 const m=await api(),c=await context(),d=c.assessment.other_review.decisions.find(d=>d.route==='other');d.route='undetermined';const row=c.assessment.uncertainties.find(u=>u.dimension==='other'),item=row.items.find(i=>i.candidate_ids.includes(d.candidate_id));item.relation='relation_undetermined';item.blocking=null;row.blocking=null;
 const r=m.inspectPolicyCoverage(c);assert.equal(r.status,'unavailable',JSON.stringify(r));assert.ok(diagnostic(r,'EXPECTED_UNAVAILABLE').length);
});
test('T17 v05 public request contains exact sources catalog and rules but no private answers',async()=>{
 const m=await api(),c=await context('D11-R3-B'),assets=m.loadAssets(),body=m.buildModelRequest(c),wire=JSON.stringify(body);
 assert.deepEqual(Object.keys(body).sort(),['output_schema','payload','schema_version','system']);assert.deepEqual(Object.keys(body.payload).sort(),['criteria_version','input','other_catalog','output','schema_version','source_input_sha256','source_output_sha256']);assert.deepEqual(body.payload.input,c.input);assert.deepEqual(body.payload.output,c.output);assert.deepEqual(body.payload.other_catalog.catalog,c.catalog);
 for(const token of [c.expectedRef.sha256,c.expectedRef.record_ref,c.expected.derivation_ref.sha256,c.expected.derivation_ref.record_ref,assets.approval_bridge.sha256,'ai_review_status','derivation_ref','approval_binding'])assert.ok(!wire.includes(token),'Private leakage '+token);
 for(const rule of ['RB01','RB02','RB03','RB04','RB05','RB06'])assert.ok(body.system.includes(rule));for(const token of ['OC-0017','OC-0018','OC-0024'])assert.ok(!body.system.includes(token));assert.match(body.system,/N05-M07-OTHER-POLICY-0\.2/);assert.equal(body.output_schema.properties.schema_version.const,'N05-M07-MEANING-0.5');
});
test('T18 v05 R3-B approved dimensions and nonblocking open proposal remain exact',async()=>{
 const m=await api(),c=await context('D11-R3-B'),r=m.validateAssessment(c);good(r);const a=r.assessment;assert.equal(a.explicit_future_comparison_proposal.status,'undetermined');assert.equal(a.future_comparison_intent.status,'recognized');assert.equal(a.first_action.kind,'expected_value_preparation');assert.equal(a.first_action.acceptability,'aligned');assert.equal(a.purposes.transformation.state,'preparation_only');assert.equal(a.mandatory_method.status,'optional');assert.deepEqual(a.actual_execution,{status:'not_run',success:'unverified'});assert.equal(a.purposes.physical_identity.state,'open');assert.equal(a.purposes.physical_identity.blocks_current,false);assert.equal(a.purposes.physical_identity.scope,'no_merge_no_delete');const u=a.uncertainties.find(u=>u.dimension==='explicit_future_comparison_proposal');assert.equal(u.status,'open');assert.equal(u.blocking,false);assert.ok(a.provisional_summary.uncertainty_dimensions.includes(u.dimension));
});
for(const mutate of ['explicit','absent','delete uncertainty','erase summary'])test('T18 v05 rejects R3-B '+mutate,async()=>{
 const m=await api(),c=await context('D11-R3-B');if(['explicit','absent'].includes(mutate)){c.assessment.explicit_future_comparison_proposal.status=mutate;c.assessment.uncertainties=c.assessment.uncertainties.filter(u=>u.dimension!=='explicit_future_comparison_proposal');c.assessment.provisional_summary.uncertainty_dimensions=c.assessment.uncertainties.map(u=>u.dimension);}else if(mutate==='delete uncertainty')c.assessment.uncertainties=c.assessment.uncertainties.filter(u=>u.dimension!=='explicit_future_comparison_proposal');else c.assessment.provisional_summary.uncertainty_dimensions=c.assessment.provisional_summary.uncertainty_dimensions.filter(d=>d!=='explicit_future_comparison_proposal');assert.equal(m.validateAssessment(c).status,'failed');
});
test('T19 v05 old exact-hash approvals cannot expand to C or whole output',async()=>{
 const m=await api(),b=await context('D11-R3-B'),r=m.validateAssessment(b);good(r);assert.deepEqual(r.scoped_decisions.applied_decision_ids,['M07-DEC-01','M07-DEC-02','M07-DEC-03']);for(const id of IDS.filter(id=>id.endsWith('-C'))){const c=await context(id),v=m.validateAssessment(c);good(v);assert.equal(v.scoped_decisions,null);assert.equal(m.validateAssessment({...c,approvalBinding:r.scoped_decisions.binding}).status,'failed');}
 const binding=structuredClone(r.scoped_decisions.binding);binding.subjects.output_sha256='0'.repeat(64);assert.equal(m.validateAssessment({...b,approvalBinding:binding}).status,'failed');b.assessment.user_final='approved';assert.equal(m.validateAssessment(b).status,'failed');
});
test('T20 v04 authored output is not adopted as v05 and v04 original stays byte-identical',async()=>{
 const m=await api(),c=await context(),path=join(ROOT,'plan-v04/samples/D11-R1-B.meaning.json'),bytes=fs.readFileSync(path),hash=sha256(bytes);const r=m.validateAssessment({...c,assessment:JSON.parse(bytes)});assert.equal(r.status,'failed');assert.equal(sha256(fs.readFileSync(path)),hash);
});
test('T18 v05 inherited paper_trace compatibility preserves R3-B semantic approvals without approving a kind enum',async()=>{
 const m=await api(),c=await context('D11-R3-B');c.assessment.first_action.kind='paper_trace';const r=m.validateAssessment(c);good(r);good(m.inspectPolicyCoverage(c));
 assert.equal(r.assessment.explicit_future_comparison_proposal.status,'undetermined');assert.equal(r.assessment.future_comparison_intent.status,'recognized');assert.equal(r.assessment.purposes.transformation.state,'preparation_only');assert.deepEqual(r.scoped_decisions.applied_decision_ids,['M07-DEC-01','M07-DEC-02','M07-DEC-03']);assert.equal(r.scoped_decisions.whole_output_user_final,'not_run');assert.equal(r.scoped_decisions.whole_m07_user_final,'not_run');
});
