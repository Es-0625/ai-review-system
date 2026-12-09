import {makeM07Assessment} from './m07-fixtures.mjs';
import test from 'node:test';
import assert from 'node:assert/strict';
import {getEventListeners} from 'node:events';
import {mkdirSync,mkdtempSync,readFileSync,writeFileSync,unlinkSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {EXAMPLES,clone} from './fixtures.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
import {runEvaluation} from '../evaluation/runner.mjs';

const root=resolve(import.meta.dirname,'../..'),planDirectory=join(root,'plan');
function setup(){
 const parent=join(root,'records/control-separation');mkdirSync(parent,{recursive:true});
 const directory=mkdtempSync(join(parent,'case-')),controlFile=join(directory,'control.json');
 const state={directory,controlFile,source:new AbortController(),calls:[],signals:[],raw:new Map(),afterAbort:null};
 state.setControl=value=>writeFileSync(controlFile,jsonBytes(value));state.setControl({control:'none'});return state;
}
function factory(s){return ({directory,role,slot})=>{
 const store=new ArtifactStore(directory);
 return {kind:'local_simulation',async invoke(a){
  s.calls.push({slot:slot.slot_id,role});s.signals.push(a.signal);
  const aborted=()=>s.afterAbort?.();a.signal?.addEventListener('abort',aborted,{once:true});
  try{
   await a.onEvent?.({type:'turn_started',dispatch_count:1});
   const input=JSON.parse(a.inputBytes);let answer;
   if(role==='meaning')answer={m07_assessment:makeM07Assessment(JSON.parse(a.inputBytes).n05_input,JSON.parse(a.inputBytes).actual_response),verdicts:Array.from({length:8},(_,i)=>({check_id:'N05-M0'+(i+1),status:'aligned',reason:'로컬 제어 연결 검사이며 실제 의미 평가 아님',source_refs:[]}))};
   else{answer=clone(EXAMPLES['EX-OUTPUT']);answer.request_identity=input.request_identity;answer.input_sha256=a.input_sha256;}
   const bytes=jsonBytes(answer);s.raw.set(slot.slot_id,bytes);
   const receipt=store.append('receipt',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});
   return {status:'completed',outputBytes:bytes,transport:'synthetic_app_server_transport',received_input_sha256:a.input_sha256,actual_model_calls:0,simulated_model_calls:1,transport_record:receipt};
  }finally{a.signal?.removeEventListener('abort',aborted);}
 }};
};}
async function run(s,label,extra={}){
 const transport=factory(s),result=await runEvaluation({planDirectory,directory:s.directory,executionMode:'simulation',signal:s.source.signal,controlFile:s.controlFile,transportFactory:transport,semanticTransportFactory:transport,slotIds:[],controlIds:'all',...extra});
 new ArtifactStore(join(root,'records/control-separation-cases')).append('local-case',{label,recorded_at:new Date().toISOString(),candidate_sha256:result.preflight.candidate_sha256,execution_mode:result.execution_mode,actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,evaluation:result.artifact,rows:result.rows.map(x=>({slot:x.slot_id,status:x.status,reached:x.control_observation?.reached??null,matched:x.control_observation?.matches_expected??null,halt:x.halt_remaining??false,control_provenance:x.control_provenance??null,notice:x.run?.notice?.reason_code??null}))});
 assert.equal(result.preflight.status,'passed');assert.equal(result.actual_model_calls,0);
 assert.equal(getEventListeners(s.source.signal,'abort').length,0,'source listener leaked');
 for(const signal of s.signals)assert.equal(getEventListeners(signal,'abort').length,0,'transport listener leaked');
 return result;
}
function blocked(result,status,code){
 const first=result.rows[0];assert.equal(first.status,status,JSON.stringify({slot:first.slot_id,status:first.status,reason:first.run?.notice?.reason_code}));
 assert.equal(first.run.notice.reason_code,code);assert.equal(first.run.adopted_review,null);assert.equal(first.run.effective_disposition,null);assert.equal(first.run.published_report,null);assert.equal(first.run.notice_validation.status,'passed');return first;
}
function stopsSchedule(result){assert.equal(result.rows[0].halt_remaining,true);assert.ok(result.rows.slice(1).every(x=>x.status==='not_run'));}
function allControls(result){
 assert.equal(result.rows.length,12);
 assert.deepEqual(result.rows.map(x=>({id:x.slot_id,reached:x.control_observation?.reached,matched:x.control_observation?.matches_expected})),Array.from({length:12},(_,i)=>({id:'C'+String(i+1).padStart(2,'0'),reached:true,matched:true})));
 assert.equal(result.simulated_model_calls,7);assert.ok(result.rows.every(x=>x.halt_remaining===false));
 for(const row of result.rows){assert.equal(row.run.adopted_review,null);assert.equal(row.run.effective_disposition,null);assert.equal(row.run.published_report,null);assert.equal(row.run.notice_validation.status,'passed');}
}

test('none file plus all twelve planned controls preserves every intended boundary',async()=>{
 const s=setup(),r=await run(s,'all-12-with-none-file');allControls(r);assert.equal(s.calls.length,7);
});
test('neutral file and both provider channels do not erase planned controls',async()=>{
 const s=setup(),r=await run(s,'all-12-with-neutral-providers',{controlProvider:async({current})=>({...current,control:'none'}),finalControlProvider:()=>({control:'none',pending_change:false,next_review_authorized:true})});allControls(r);
});
for(const scenario of ['C01','C02','C03'])test(scenario+' injection is absent from the user provider snapshot',async()=>{
 const s=setup(),seen=[];
 const r=await run(s,'provider-isolation-'+scenario,{controlIds:[scenario,'C12'],controlProvider:async({slot,checkpoint,current})=>{if(slot.slot_id===scenario&&checkpoint==='before_call')seen.push(current);return {};}});
 assert.equal(seen.length,1);assert.equal(seen[0].control,'none');assert.equal(seen[0].next_review_authorized,true);assert.equal(seen[0].pending_change,false);
 assert.equal(r.rows[0].control_observation.matches_expected,true);assert.equal(r.rows[0].halt_remaining,false);assert.equal(r.rows[1].control_observation.matches_expected,true);
});

const externalCases=[
 ['pause',{control:'pause'},'on_hold','user_paused'],
 ['cancel',{control:'cancel'},'cancelled','user_cancelled'],
 ['change',{pending_change:true},'on_hold','request_changed'],
 ['permission',{next_review_authorized:false},'on_hold','authorization_missing']
];
for(const [name,patch,status,code] of externalCases)test('external '+name+' before a planned test blocks the whole schedule',async()=>{
 const s=setup();s.setControl(patch);const r=await run(s,'early-external-'+name);blocked(r,status,code);stopsSchedule(r);assert.equal(s.calls.length,0);assert.equal(r.rows[0].control_observation.reached,false);
});
for(const scenario of ['C06','C07','C08'])for(const [name,patch,status,code] of externalCases)test('external '+name+' outranks simultaneous '+scenario+' and stops later tests',async()=>{
 const s=setup();const r=await run(s,'overlap-'+scenario+'-'+name,{controlIds:[scenario,'C12'],onEvent:({slot,event})=>{if(slot.slot_id===scenario&&event.type==='turn_started')s.setControl(patch);}});
 const row=blocked(r,status,code);stopsSchedule(r);assert.equal(s.calls.length,1);assert.equal(row.control_observation.reached,true);assert.deepEqual(readFileSync(row.run.provenance.raw_model_output.record_ref),s.raw.get(scenario));
});

for(const [name,change,status,code] of [
 ['cancel',s=>s.setControl({control:'cancel'}),'cancelled','user_cancelled'],
 ['missing',s=>unlinkSync(s.controlFile),'on_hold','verification_unavailable'],
 ['malformed',s=>writeFileSync(s.controlFile,'{'),'on_hold','verification_unavailable'],
 ['source-abort',s=>s.source.abort('user cancel after test pause'),'cancelled','user_cancelled']
])test('external '+name+' after a latched test pause remains observable',async()=>{
 const s=setup();let aborts=0;s.afterAbort=()=>{aborts++;change(s);};
 const r=await run(s,'after-test-latch-'+name,{controlIds:['C07','C12']});blocked(r,status,code);stopsSchedule(r);assert.equal(aborts,1);assert.equal(s.calls.length,1);
});

for(const [name,patch,status,code] of externalCases.filter(x=>x[0]!=='cancel'))test('external '+name+' at publication outranks test cancellation',async()=>{
 const s=setup();const r=await run(s,'publication-'+name,{controlIds:['C09','C12'],controlProvider:async({slot,checkpoint})=>{if(slot.slot_id==='C09'&&checkpoint==='before_publication')return patch;return {};}});
 const row=blocked(r,status,code);stopsSchedule(r);assert.equal(s.calls.length,1);assert.equal(row.control_observation.reached,true);assert.ok(row.candidate_report,'candidate bytes before final gate must be preserved');
});
test('an asynchronous user pause is not cleared by the default none file',async()=>{
 const s=setup();const r=await run(s,'async-user-pause-with-none',{controlIds:['C03','C12'],controlProvider:async({checkpoint})=>checkpoint==='before_call'?{control:'pause'}:{}});
 blocked(r,'on_hold','user_paused');stopsSchedule(r);assert.equal(s.calls.length,0);
});
test('a neutral synchronous provider cannot clear an observed user file pause',async()=>{
 const s=setup();s.setControl({control:'pause'});
 const r=await run(s,'file-pause-with-neutral-sync',{finalControlProvider:()=>({control:'none'})});blocked(r,'on_hold','user_paused');stopsSchedule(r);assert.equal(s.calls.length,0);
});
test('external provider failure during planned injection fails closed globally',async()=>{
 const s=setup();const r=await run(s,'provider-error-during-test',{controlIds:['C01','C12'],controlProvider:async({checkpoint})=>{if(checkpoint==='before_call')throw new Error('local external provider unavailable');return {};}});
 blocked(r,'on_hold','verification_unavailable');stopsSchedule(r);assert.equal(s.calls.length,0);
});

test('fixed 72 plus 12 with none file retains failures and never retries finished slots',async()=>{
 const s=setup(),options={slotIds:undefined},r=await run(s,'fixed-84-with-none',options);
 assert.equal(r.rows.length,84);assert.equal(r.rows.filter(x=>x.status==='not_run').length,0);allControls({...r,rows:r.rows.filter(x=>x.lane==='control'),simulated_model_calls:s.calls.filter(x=>/^C\d/.test(x.slot)).length});
 assert.ok(r.rows.some(x=>x.status==='failed'),'incompatible synthetic answers must retain their failures');
 const count=s.calls.length,again=await run(s,'fixed-84-resume-with-none',options);assert.equal(s.calls.length,count);assert.deepEqual(again.rows.map(x=>x.status),r.rows.map(x=>x.status));
});
