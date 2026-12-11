// Current controller boundary tests. Inputs are authored local samples, never model runs.
import test from 'node:test';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {ROOT,fs,ArtifactStore} from './m07-s07-live-fixtures.mjs';
import {loadLive18Plan} from '../controller-s07-live-v01/plan.mjs';
import {payloadBytes} from '../controller-s07-live-v01/base-plan.mjs';
import {controllerRequest,inspectControllerRequest,evaluateControllerAssessment} from '../controller-s07-live-v01/semantic-evidence.mjs';
import {buildModelRequest} from '../v07/model-request.mjs';
const plan=loadLive18Plan().base,read=path=>JSON.parse(fs.readFileSync(path,'utf8'));
function fixture(id='D11-R3-B'){
 const parent=join(ROOT,'records/connection-s07-v01/semantic-tests');fs.mkdirSync(parent,{recursive:true});
 const directory=fs.mkdtempSync(join(parent,'s-')),store=new ArtifactStore(directory),source=plan.sources.find(s=>s.source_id===id);
 const requestRef=store.append('public-request',buildModelRequest(source)),dataRef=store.writeBytes('public-data',payloadBytes(source),'json');
 const contextRef=store.append('private-context',controllerRequest({source,plan,executionMode:'simulation',dataRef,requestRef}));
 const args={requestRef,contextRef,source,plan,executionMode:'simulation'},inspected=inspectControllerRequest(args);
 const answer=read(join(ROOT,'plan-v07/samples',id+'.meaning.json'));
 return {directory,store,source,args,inspected,answer,evaluate:a=>evaluateControllerAssessment({inspected,rawRef:store.append('authored-answer',a)})};
}

test('s07 live connection current semantic request preserves public private split and source counts',()=>{
 let totals=[0,0,0,0,0];
 for(const source of plan.sources){
  const f=fixture(source.source_id),body=read(f.args.requestRef.record_ref),expected=read(source.expectedRef.record_ref),audit=read(expected.derivation_ref.record_ref),wire=JSON.stringify(body);
  assert.equal(f.inspected.context.protocol,'m07-0.7');assert.equal(f.inspected.context.schema_version,'N05-M07-CONTROLLER-CONTEXT-0.7');
  assert.equal(body.output_schema.properties.schema_version.const,'N05-M07-MEANING-0.7');assert.match(body.system,/RB09/);assert.match(body.system,/RB10/);
  assert.deepEqual(Object.keys(body.payload).sort(),['criteria_version','input','other_catalog','output','schema_version','source_input_sha256','source_output_sha256']);
  for(const token of [source.expectedRef.sha256,expected.derivation_ref.sha256,'approval_binding','ai_review_status',...audit.decisions.map(d=>d.reason)])assert.ok(!wire.includes(token));
  assert.equal(f.evaluate(f.answer).status,'passed');
  totals=totals.map((n,i)=>n+[expected.decisions.length,...['existing','excluded','other'].map(r=>expected.decisions.filter(d=>d.route===r).length),expected.items.length][i]);
 }
 assert.deepEqual(totals,[204,100,80,24,21]);
});

test('s07 live connection rejects old meaning and old OC34 exclusion without widening approval',()=>{
 const f=fixture(),old=read(join(ROOT,'plan-v06/samples/D11-R3-B.meaning.json'));
 const version=f.evaluate(old);assert.equal(version.status,'failed');assert.equal(version.assessment,null);
 const a=structuredClone(f.answer),d=a.other_review.decisions.find(x=>x.candidate_id==='OC-0034');
 Object.assign(d,{route:'excluded',target:null,exclusion_code:'outside_relevance'});
 const r=f.evaluate(a);assert.equal(r.status,'failed');assert.equal(r.relationship_validation.status,'passed');assert.equal(r.assessment,null);assert.equal(r.scoped_decisions,null);
 assert.deepEqual(r.policy_coverage.mismatch_candidate_ids,['OC-0034']);assert.equal(r.policy_coverage.group_mismatch_count,0);
});

test('s07 live connection incomplete raw and unresolved catalog stay unavailable',()=>{
 const f=fixture(),absent={...f.args.requestRef,record_ref:join(f.directory,'absent-answer.json')};
 const missing=evaluateControllerAssessment({inspected:f.inspected,rawRef:absent});assert.equal(missing.status,'unavailable');assert.equal(missing.assessment,null);
 const a=structuredClone(f.answer);a.other_review.catalog_gaps=[{statement:'Authored pending independent fact',reason:'Catalog review remains pending',evidence:f.inspected.catalog.candidates[0].evidence}];
 const gap=f.evaluate(a);assert.equal(gap.status,'unavailable');assert.equal(gap.assessment,null);assert.equal(gap.scoped_decisions,null);
});

test('s07 live connection rejects stale plan private substitution and public request tampering',()=>{
 const f=fixture(),body=read(f.args.requestRef.record_ref);body.payload.criteria_version='N05-M07-JUDGMENT-0.6';
 assert.throws(()=>inspectControllerRequest({...f.args,requestRef:f.store.append('tampered-request',body)}),/Public model request differs/);
 assert.throws(()=>inspectControllerRequest({...f.args,plan:{...plan,plan_sha256:'0'.repeat(64)}}),/Controller plan changed/);
 const context=read(f.args.contextRef.record_ref);context.subjects.expected_sha256='0'.repeat(64);
 assert.throws(()=>inspectControllerRequest({...f.args,contextRef:f.store.append('tampered-context',context)}),/Private context/);
});
