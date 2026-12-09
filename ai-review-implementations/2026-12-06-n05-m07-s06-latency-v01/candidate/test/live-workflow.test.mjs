import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,mkdirSync,readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {fixture,clone} from './fixtures.mjs';
import {jsonBytes,sha256,ArtifactStore} from '../src/artifacts.mjs';
import {runLocalReview} from '../src/workflow.mjs';
import {validateNotice,renderNotice,renderReview} from '../src/render.mjs';
const root=resolve(import.meta.dirname,'../..');
const materializer=await import('../evaluation/materialize.mjs').catch(e=>{if(e.code==='ERR_MODULE_NOT_FOUND')return {};throw e;});
const live=await import('../src/live-workflow.mjs').catch(e=>{if(e.code==='ERR_MODULE_NOT_FOUND')return {};throw e;});
const runLive=live.runLiveReview??runLocalReview;
function directory(tag){const base=join(root,'records/new-cases');mkdirSync(base,{recursive:true});return mkdtempSync(join(base,tag+'-'));}
function changeAuth(f,mode,source='local_fixture'){
 const auth=f.sourceStore.append('authorization',{schema_version:'N05-AUTHORIZATION-0.1',request_id:f.manifest.request_identity.request_id,revision:1,next_review:true,mode,source});
 f.current_control.authorization_ref=auth;f.manifest.current_control=clone(f.current_control);
}
function simulation(f,{after,onStart,fail=false,badReceipt=false}={}){
 return {kind:'local_simulation',async invoke(args){
  await args.onEvent?.({type:'turn_started',dispatch_count:1,acknowledged:false});
  await onStart?.(args);
  const old=await f.transport.invoke(args);
  const record=f.sourceStore.append('transport',{kind:'synthetic_app_server_transport',status:fail?'failed':'completed',turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1,output_sha256:sha256(old.outputBytes),input_sha256:args.input_sha256,automatic_retries:0});
  const response={...old,status:fail?'failed':'completed',received_input_sha256:badReceipt?'0'.repeat(64):args.input_sha256,actual_model_calls:0,simulated_model_calls:1,transport:'synthetic_app_server_transport',transport_record:record,usage:{input_tokens:null,output_tokens:null,cost:null}};
  await after?.(args,response);if(fail){const e=new Error('synthetic failure after raw response');e.response=response;throw e;}return response;
 }};
}
function opts(f,extra={}){return {manifest:f.manifest,roots:f.roots,runDirectory:join(f.root,'live'),executionMode:'simulation',controlProvider:async()=>clone(f.current_control),finalControlProvider:()=>clone(f.current_control),transport:simulation(f),...extra};}

test('materialize API processes fixed fixture bytes through actual local F01 acceptance',async()=>{
 assert.equal(typeof materializer.materializeCase,'function','missing materializeCase');
 const dir=directory('materialize'),planDirectory=join(root,'plan');
 for(let n=1;n<=12;n++){
  const caseId='D'+String(n).padStart(2,'0'),m=await materializer.materializeCase({caseId,planDirectory,directory:join(dir,caseId)});
  assert.equal(m.original.report.adoption.accepted,true);
  assert.equal(m.original.report.semantic.status,'not_run');
  assert.equal(m.actual_model_calls,0);
  assert.equal(m.fixture_origin,'hand_authored_development_not_model_results');
  assert.deepEqual(JSON.parse(readFileSync(m.manifest.f01_artifacts.output.record_ref,'utf8')),JSON.parse(readFileSync(join(planDirectory,'cases',caseId+'.f01-fixture.json'),'utf8')).output);
 }
});
test('simulation connects actual gates to original byte checks and report without live calls',async()=>{
 const f=await fixture();changeAuth(f,'simulation');const w=await runLive(opts(f));
 assert.equal(w.result.execution_status,'completed',JSON.stringify(w.result.failures));
 assert.equal(w.actual_model_calls,0);assert.equal(w.simulated_model_calls,1);
 assert.equal(w.result.semantic_review.user_final.status,'not_run');
 assert.ok(w.result.published_report);assert.equal(w.result.notice_validation.status,'not_run');
});
test('live flow rejects a local fixture permission before invoking any transport',async()=>{
 const f=await fixture();changeAuth(f,'live');let calls=0;
 const w=await runLive(opts(f,{executionMode:'live',transport:{kind:'live_model',async invoke(){calls++;}}}));
 assert.equal(calls,0);assert.equal(w.result.adopted_review,null);assert.notEqual(w.result.gate_check.status,'passed');
});
for(const control of ['cancel','pause','change'])test('inflight '+control+' keeps raw reply and blocks adoption',async()=>{
 const f=await fixture();changeAuth(f,'simulation');
 const transport=simulation(f,{onStart:()=>{if(control==='change')f.current_control.pending_change=true;else f.current_control.control=control;}});
 const w=await runLive(opts(f,{transport}));
 assert.equal(w.result.execution_status,control==='cancel'?'cancelled':'on_hold',JSON.stringify(w.result.failures));
 assert.ok(w.result.provenance.raw_model_output);assert.equal(w.result.adopted_review,null);assert.equal(w.simulated_model_calls,1);
});
test('transport error after output preserves bytes and never retries',async()=>{
 const f=await fixture();changeAuth(f,'simulation');const w=await runLive(opts(f,{transport:simulation(f,{fail:true})}));
 assert.equal(w.result.execution_status,'failed');assert.ok(w.result.provenance.raw_model_output);assert.equal(f.invocations,1);assert.equal(w.actual_model_calls,0);
});
test('bad transport receipt cannot adopt even valid output',async()=>{
 const f=await fixture();changeAuth(f,'simulation');const w=await runLive(opts(f,{transport:simulation(f,{badReceipt:true})}));
 assert.equal(w.result.execution_status,'failed');assert.ok(w.result.provenance.raw_model_output);assert.equal(w.result.adopted_review,null);
});
test('publication barrier observes withdrawn permission after candidate storage',async()=>{
 const f=await fixture();changeAuth(f,'simulation');const w=await runLive(opts(f,{hooks:{afterRender:async()=>{f.current_control.next_review_authorized=false;}}}));
 assert.equal(w.result.execution_status,'on_hold');assert.ok(w.candidate_report);assert.equal(w.result.published_report,null);assert.equal(w.result.notice_validation.status,'passed');
});
test('safe notice accepts observed nonnegative live call counts, not just replay zero',async()=>{
 const f=await fixture();f.manifest.f01_artifacts.output.sha256='0'.repeat(64);
 const w=await runLocalReview({...opts(f),transport:f.transport});
 const run=clone(w.result);run.usage.model_calls=1; // synthetic notice-validator input, not a measured call
 const rows=validateNotice({run,markdown:renderNotice(run)});
 assert.equal(rows.find(x=>x.check_id==='N05-S04').status,'passed');
});
test('report reflects simulation mode rather than replay and live counts are not fixed zero',async()=>{
 const f=await fixture();changeAuth(f,'simulation');const w=await runLive(opts(f));
 assert.match(readFileSync(w.result.published_report.record_ref,'utf8'),/시뮬레이션/);
 const read=d=>JSON.parse(readFileSync(d.record_ref,'utf8')),r=w.result;
 const md=renderReview({input:read(r.provenance.model_input),output:read(r.provenance.raw_model_output),gate:r.gate_check,validation:r.review_validation,semantic:r.semantic_review,usage:{...r.usage,model_calls:1},records:[],mode:'live'});
 assert.match(md,/실제 모델 호출[^\n]*1회/);assert.doesNotMatch(md,/실제 모델 평가 미실시|호출은 0회/);
});
test('live notice does not claim real evaluation was not attempted',async()=>{
 const f=await fixture();f.manifest.f01_artifacts.output.sha256='0'.repeat(64);const w=await runLocalReview({...opts(f),transport:f.transport});
 const md=renderNotice({...w.result,usage:{...w.result.usage,model_calls:1,unmeasured_reasons:['비용 미측정']}},{mode:'live'});
 assert.doesNotMatch(md,/실제 모델 평가 미실시/);
});
test('observed start count survives failure to persist its event',async()=>{
 const f=await fixture();changeAuth(f,'simulation');
 const w=await runLive(opts(f,{storeFactory:dir=>{const store=new ArtifactStore(dir),append=store.append.bind(store);store.append=(kind,value)=>{if(kind==='transport-event')throw new Error('synthetic event store failure');return append(kind,value);};return store;}}));
 assert.equal(w.simulated_model_calls,1);assert.equal(w.result.adopted_review,null);
});
test('failed bound wire record overrides a completed receipt',async()=>{
 const f=await fixture();changeAuth(f,'simulation');
 const transport=simulation(f,{after:(args,response)=>{response.transport_record=f.sourceStore.append('failed-wire',{kind:'synthetic_app_server_transport',status:'failed',turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1,output_sha256:sha256(response.outputBytes),input_sha256:args.input_sha256,automatic_retries:0});}});
 const w=await runLive(opts(f,{transport}));assert.equal(w.result.execution_status,'failed');assert.equal(w.result.adopted_review,null);
});
test('microtask cancellation after async publication observation still prevents commit',async()=>{
 const f=await fixture();changeAuth(f,'simulation');
 const w=await runLive(opts(f,{controlProvider:async({checkpoint})=>{const value=clone(f.current_control);if(checkpoint==='before_publication')queueMicrotask(()=>{f.current_control.control='cancel';});return value;}}));
 assert.equal(w.result.execution_status,'cancelled');assert.equal(w.result.published_report,null);
});
test('unobservable transport start is not reported as a definite zero',async()=>{
 const f=await fixture();changeAuth(f,'simulation');
 const transport={kind:'local_simulation',async invoke(){throw new Error('synthetic unobservable start');}};
 const w=await runLive(opts(f,{transport}));
 assert.equal(w.simulated_model_calls,null);assert.equal(w.actual_model_calls,0);assert.equal(w.result.adopted_review,null);
});
test('cancellation before meaning inspection prevents a followup model request',async()=>{
 const f=await fixture();changeAuth(f,'simulation');let meanings=0;
 const w=await runLive(opts(f,{transport:simulation(f,{onStart:()=>{f.current_control.control='cancel';}}),semanticProvider:async()=>{meanings++;return null;}}));
 assert.equal(meanings,0);assert.equal(w.result.execution_status,'cancelled');
});

test('microtask cancellation after before_call observation prevents any dispatch',async()=>{
 const f=await fixture();changeAuth(f,'simulation');
 const w=await runLive(opts(f,{controlProvider:async({checkpoint})=>{const value=clone(f.current_control);if(checkpoint==='before_call')queueMicrotask(()=>{f.current_control.control='cancel';});return value;}}));
 assert.equal(w.result.execution_status,'cancelled');assert.equal(w.simulated_model_calls,0);assert.equal(f.invocations,0);
});

