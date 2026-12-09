import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,writeFileSync,readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {runEvaluation} from '../evaluation/runner.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
import {EXAMPLES,clone} from './fixtures.mjs';
const root=resolve(import.meta.dirname,'../..');
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function probe(label,{scenario='C07',provider=async()=>({}),providerCheckpoint='inflight',onStart,onAbort}={}){
 const base=join(root,'records/async-control');mkdirSync(base,{recursive:true});
 const directory=mkdtempSync(join(base,'case-')),controlFile=join(directory,'control.json');
 const state={calls:[],reads:[],setControl:value=>writeFileSync(controlFile,jsonBytes(value))};state.setControl({control:'none'});
 const factory=({directory,slot})=>{
  const store=new ArtifactStore(directory);
  return {kind:'local_simulation',async invoke(a){
   state.calls.push(slot.slot_id);const aborted=()=>onAbort?.(state);
   a.signal?.addEventListener('abort',aborted,{once:true});
   try{
    await a.onEvent?.({type:'turn_started',dispatch_count:1});
    const input=JSON.parse(a.inputBytes),answer=clone(EXAMPLES['EX-OUTPUT']);answer.request_identity=input.request_identity;answer.input_sha256=a.input_sha256;
    const bytes=jsonBytes(answer),record=store.append('receipt',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});
    return {status:'completed',outputBytes:bytes,transport:'synthetic_app_server_transport',received_input_sha256:a.input_sha256,actual_model_calls:0,simulated_model_calls:1,transport_record:record};
   }finally{a.signal?.removeEventListener('abort',aborted);}
  }};
 };
 const result=await runEvaluation({planDirectory:join(root,'plan'),directory,executionMode:'simulation',controlFile,transportFactory:factory,slotIds:[],controlIds:[scenario,'C12'],
  onEvent:({slot,event})=>{if(slot.slot_id===scenario&&event.type==='turn_started')onStart?.(state);},
  controlProvider:async({slot,checkpoint})=>{state.reads.push({slot:slot.slot_id,checkpoint});return slot.slot_id===scenario&&checkpoint===providerCheckpoint?await provider(state):{};}
 });
 new ArtifactStore(join(root,'records/control-separation-cases')).append('async-case',{label,candidate_sha256:result.preflight.candidate_sha256,actual_model_calls:result.actual_model_calls,calls:state.calls,reads:state.reads,evaluation:result.artifact});
 assert.equal(result.preflight.status,'passed');assert.equal(result.actual_model_calls,0);return {result,state};
}
function globallyBlocked(r,status,code){
 assert.equal(r.rows[0].status,status);assert.equal(r.rows[0].run.notice.reason_code,code);assert.equal(r.rows[0].halt_remaining,true);assert.equal(r.rows[1].status,'not_run');
 assert.equal(r.rows[0].run.adopted_review,null);assert.equal(r.rows[0].run.published_report,null);assert.equal(r.rows[0].run.notice_validation.status,'passed');
 assert.equal(r.rows[0].control_provenance.halt_scope,'evaluation');
}
for(const scenario of ['C06','C07','C08'])test('async cancellation is observed despite '+scenario+' test injection',async()=>{
 const {result,state}=await probe('async-cancel-'+scenario,{scenario,provider:async()=>({control:'cancel'})});
 assert.ok(state.reads.some(x=>x.slot===scenario&&x.checkpoint==='inflight'),'external provider was skipped');globallyBlocked(result,'cancelled','user_cancelled');assert.deepEqual(state.calls,[scenario]);
});
test('async rejection during a test pause is global unavailable, not a test-only stop',async()=>{
 const {result,state}=await probe('async-reject-after-test',{provider:async()=>{throw new Error('local external observation unavailable');}});
 globallyBlocked(result,'on_hold','verification_unavailable');assert.deepEqual(state.calls,['C07']);
});
test('a delayed external cancellation settles independently of a test pause',async()=>{
 const {result,state}=await probe('delayed-external-cancel',{provider:async()=>{await delay(60);return {control:'cancel'};}});
 globallyBlocked(result,'cancelled','user_cancelled');assert.deepEqual(state.calls,['C07']);
});
test('a delayed neutral external observation leaves only the planned slot blocked',async()=>{
 let settled=false;const {result,state}=await probe('delayed-external-neutral',{provider:async()=>{await delay(60);settled=true;return {};}});
 assert.equal(settled,true);assert.equal(result.rows[0].control_observation.matches_expected,true);assert.equal(result.rows[0].halt_remaining,false);assert.equal(result.rows[0].control_provenance.halt_scope,'slot');assert.equal(result.rows[1].control_observation.matches_expected,true);assert.deepEqual(state.calls,['C07','C12']);
});
test('an observed external cancel cannot be downgraded by a later pause',async()=>{
 const {result}=await probe('external-cancel-not-downgraded',{onStart:s=>s.setControl({control:'cancel'}),onAbort:s=>s.setControl({control:'pause'})});globallyBlocked(result,'cancelled','user_cancelled');
});
test('a later external cancel upgrades an observed external pause',async()=>{
 const {result}=await probe('external-pause-upgraded-to-cancel',{onStart:s=>s.setControl({control:'pause'}),onAbort:s=>s.setControl({control:'cancel'})});globallyBlocked(result,'cancelled','user_cancelled');
});
test('async user cancellation is still checked after a test aborts the slot transport',async()=>{
 let aborted=false;const {result,state}=await probe('async-cancel-after-slot-abort',{onAbort:()=>{aborted=true;},providerCheckpoint:'before_adoption',provider:async()=>{assert.equal(aborted,true);return {control:'cancel'};}});
 assert.ok(state.reads.some(x=>x.slot==='C07'&&x.checkpoint==='before_adoption'));globallyBlocked(result,'cancelled','user_cancelled');assert.deepEqual(state.calls,['C07']);
});
test('file cancellation remains observable while a test and async read are pending',{timeout:5000},async()=>{
 let release,entered=false;const pending=new Promise(resolve=>{release=resolve;});
 const {result,state}=await probe('pending-test-external-file-cancel',{provider:async s=>{entered=true;setTimeout(()=>s.setControl({control:'cancel'}),5);return pending;}});
 assert.equal(entered,true);globallyBlocked(result,'cancelled','user_cancelled');assert.deepEqual(state.calls,['C07']);
 const before=readFileSync(result.artifact.record_ref);release({control:'none'});await delay(40);assert.deepEqual(readFileSync(result.artifact.record_ref),before);
});
