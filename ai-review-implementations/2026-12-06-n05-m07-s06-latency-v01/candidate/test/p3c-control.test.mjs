import {makeM07Assessment} from './m07-fixtures.mjs';
import test from 'node:test';
import assert from 'node:assert/strict';
import {getEventListeners} from 'node:events';
import {mkdirSync,mkdtempSync,readFileSync,readdirSync,unlinkSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {EXAMPLES,clone} from './fixtures.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../src/artifacts.mjs';
import {runEvaluation} from '../evaluation/runner.mjs';

const root=resolve(import.meta.dirname,'../..'),planDirectory=join(root,'plan');
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function setup(){
 const base=join(root,'records/p3c-control');mkdirSync(base,{recursive:true});
 const directory=mkdtempSync(join(base,'run-')),controlFile=join(directory,'control.json'),source=new AbortController();
 writeFileSync(controlFile,jsonBytes({control:'none'}));
 return {directory,controlFile,source,calls:[],signals:[],aborts:0,guardExpired:false,lateBytes:null,
  setControl:value=>writeFileSync(controlFile,jsonBytes(value))};
}
function synthetic(s,{blockedRole='review',change,afterAbort,duplicates=false,reject=false,healthyWait=0}={}){
 return ({directory,role})=>{
  const store=new ArtifactStore(directory);
  return {kind:'local_simulation',async invoke(a){
   s.calls.push(role);s.signals.push(a.signal);
   await a.onEvent?.({type:'turn_started',dispatch_count:1});
   if(duplicates)await a.onEvent?.({type:'turn_started',dispatch_count:1});
   if(role===blockedRole&&change){
    // Mutate only after the awaited event and its inflight gate have returned.
    await new Promise((resolve,rejectWait)=>{
     let settled=false;
     const finish=()=>{if(settled)return;settled=true;clearTimeout(guard);clearTimeout(mutation);a.signal?.removeEventListener('abort',aborted);resolve();};
     const aborted=()=>{s.aborts++;try{afterAbort?.();finish();}catch(e){clearTimeout(guard);clearTimeout(mutation);a.signal?.removeEventListener('abort',aborted);rejectWait(e);}};
     const guard=setTimeout(()=>{s.guardExpired=true;finish();},350);
     const mutation=setTimeout(()=>{try{change();}catch(e){clearTimeout(guard);a.signal?.removeEventListener('abort',aborted);rejectWait(e);}},5);
     a.signal?.addEventListener('abort',aborted,{once:true});
     if(a.signal?.aborted)aborted();
    });
    await delay(5); // Deliberately deliver bytes after cancellation, as a late transport may.
   }else if(healthyWait)await delay(healthyWait);
   const input=JSON.parse(a.inputBytes);let answer;
   if(role==='meaning')answer={m07_assessment:makeM07Assessment(JSON.parse(a.inputBytes).n05_input,JSON.parse(a.inputBytes).actual_response),verdicts:Array.from({length:8},(_,i)=>({check_id:'N05-M0'+(i+1),status:'aligned',reason:'가상 제어 전달 시험이며 실제 의미 평가 아님',source_refs:[]}))};
   else{answer=clone(EXAMPLES['EX-OUTPUT']);answer.request_identity=input.request_identity;answer.input_sha256=a.input_sha256;}
   const bytes=jsonBytes(answer);
   if(role===blockedRole)s.lateBytes=bytes;
   const wire=store.append('wire',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,output_sha256:sha256(bytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});
   const response={status:'completed',outputBytes:bytes,transport:'synthetic_app_server_transport',received_input_sha256:a.input_sha256,actual_model_calls:0,simulated_model_calls:1,transport_record:wire};
   if(reject&&role===blockedRole){const error=new Error('synthetic interrupted transport');error.response=response;throw error;}
   return response;
  }};
 };
}
async function run(s,factory,extra={}){
 const result=await runEvaluation({planDirectory,directory:s.directory,executionMode:'simulation',signal:s.source.signal,controlFile:s.controlFile,transportFactory:factory,semanticTransportFactory:factory,slotIds:['D01-R1-C','D01-R1-B'],controlIds:[],...extra});
 assert.equal(result.preflight.status,'passed');
 assert.equal(result.actual_model_calls,0);
 assert.equal(getEventListeners(s.source.signal,'abort').length,0,'source abort listener leaked');
 for(const signal of s.signals)assert.equal(getEventListeners(signal,'abort').length,0,'transport abort listener leaked');
 return result;
}
function blocked(result,{status,code}){
 const row=result.rows[0];
 assert.equal(row.run?.execution_status,status,JSON.stringify(row));
 assert.equal(row.run.notice.reason_code,code);
 assert.equal(row.run.adopted_review,null);assert.equal(row.run.published_report,null);assert.equal(row.run.effective_disposition,null);
 assert.equal(row.run.notice_validation.status,'passed');
 return row;
}
function interrupted(s,role){
 assert.equal(s.guardExpired,false,'pending transport never received control abort');
 assert.equal(s.aborts,1,'one interrupt is required despite repeated observations');
 assert.deepEqual(s.calls,role==='review'?['review']:['review','meaning'],'no following review or meaning dispatch');
}
function assertRaw(s,row,role){
 if(role==='review')assert.deepEqual(readFileSync(row.run.provenance.raw_model_output.record_ref),s.lateBytes);
 else{
  const directory=join(s.directory,'execution/slots/D01-R1-C/meaning');
  const outputs=readdirSync(directory).filter(x=>x.includes('meaning-output')&&x.endsWith('.bin'));
  assert.equal(outputs.length,1);assert.deepEqual(readFileSync(join(directory,outputs[0])),s.lateBytes);
 }
}
async function bounded(promise,ms,message){
 let timer;
 try{return await Promise.race([promise,new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error(message)),ms);})]);}
 finally{clearTimeout(timer);}
}
function stalledProviderRun(s,factory){
 let release,rejectRead,entered,reads=0,inflightReads=0;
 const pending=new Promise((resolve,reject)=>{release=resolve;rejectRead=reject;}),started=new Promise(resolve=>{entered=resolve;});
 const running=run(s,factory,{controlProvider:async({checkpoint})=>{
  reads++;
  if(checkpoint==='inflight'&&++inflightReads===2){entered();return pending;}
  return {};
 }});
 return {running,started,release,rejectRead,get reads(){return reads;}};
}

for(const role of ['review','meaning'])for(const [name,patch,status,code] of [
 ['pause',{control:'pause'},'on_hold','user_paused'],
 ['cancel',{control:'cancel'},'cancelled','user_cancelled'],
 ['change',{pending_change:true},'on_hold','request_changed']
])test('late file '+name+' aborts pending '+role+' and preserves late bytes',async()=>{
 const s=setup(),factory=synthetic(s,{blockedRole:role,change:()=>s.setControl(patch),duplicates:true});
 const result=await run(s,factory),row=blocked(result,{status,code});
 interrupted(s,role);assertRaw(s,row,role);assert.equal(result.rows[1].status,'not_run');
});

test('observed pause remains on hold after the file is reset and does not start another slot',async()=>{
 const s=setup(),factory=synthetic(s,{change:()=>s.setControl({control:'pause'}),afterAbort:()=>s.setControl({control:'none'})});
 const result=await run(s,factory);blocked(result,{status:'on_hold',code:'user_paused'});interrupted(s,'review');
 assert.equal(result.rows[1].status,'not_run');
});

test('source abort takes precedence over file control none',async()=>{
 const s=setup(),factory=synthetic(s,{change:()=>s.source.abort('explicit source cancel')});
 const result=await run(s,factory),row=blocked(result,{status:'cancelled',code:'user_cancelled'});
 interrupted(s,'review');assertRaw(s,row,'review');
 const latest=row.run.provenance.current_control_records.at(-1);
 assert.equal(JSON.parse(readFileSync(latest.record_ref)).control.control,'cancel');
});

test('source cancellation during final synchronous observation still blocks adoption',async()=>{
 const s=setup();let publishing=false,publicationReads=0;
 const result=await run(s,synthetic(s),{slotIds:['D01-R1-C'],
  controlProvider:async({checkpoint})=>{if(checkpoint==='before_publication')publishing=true;return {};},
  finalControlProvider:()=>{if(publishing&&++publicationReads===2)s.source.abort('cancel during final observation');return {control:'none'};}});
 blocked(result,{status:'cancelled',code:'user_cancelled'});assert.equal(publicationReads,2);
});

for(const [name,change,status,code] of [
 ['missing',s=>unlinkSync(s.controlFile),'on_hold','verification_unavailable'],
 ['malformed',s=>writeFileSync(s.controlFile,'{'),'on_hold','verification_unavailable'],
 ['non-object',s=>s.setControl([]),'on_hold','verification_unavailable'],
 ['invalid',s=>s.setControl({control:'resume-automatically'}),'failed','input_invalid']
])test('late '+name+' control fails closed and interrupts pending transport',async()=>{
 const s=setup(),result=await run(s,synthetic(s,{change:()=>change(s)}));
 blocked(result,{status,code});interrupted(s,'review');assert.equal(result.rows[1].status,'not_run');
});

test('synchronous external control updates are monitored without a control file',async()=>{
 const s=setup();let patch={};
 const result=await run(s,synthetic(s,{blockedRole:'meaning',change:()=>{patch={pending_change:true};}}),{controlFile:null,finalControlProvider:()=>patch});
 blocked(result,{status:'on_hold',code:'request_changed'});interrupted(s,'meaning');
});

test('asynchronous current control polling is serialized and drained before later gates',async()=>{
 const s=setup();let changed=false,active=0,maxActive=0,reads=0;
 const controlProvider=async()=>{reads++;active++;maxActive=Math.max(active,maxActive);await delay(8);active--;return {pending_change:changed};};
 const result=await run(s,synthetic(s,{change:()=>{changed=true;}}),{controlFile:null,controlProvider});
 blocked(result,{status:'on_hold',code:'request_changed'});interrupted(s,'review');assert.equal(maxActive,1);assert.equal(active,0);
 const completedReads=reads;await delay(80);assert.equal(reads,completedReads,'control polling leaked after completion');
});

test('control provider failures interrupt transport and preserve unavailable control outcome',async()=>{
 const s=setup();let unavailable=false;
 const result=await run(s,synthetic(s,{change:()=>{unavailable=true;}}),{controlFile:null,controlProvider:async()=>{if(unavailable)throw new Error('synthetic control unavailable');return {};}});
 blocked(result,{status:'on_hold',code:'verification_unavailable'});interrupted(s,'review');
});

test('rejected asynchronous final provider is rejected without an unhandled rejection',async()=>{
 const s=setup(),result=await run(s,synthetic(s),{finalControlProvider:async()=>{throw new Error('invalid asynchronous final provider');}});
 blocked(result,{status:'on_hold',code:'verification_unavailable'});assert.deepEqual(s.calls,[]);
});

test('response completion drains a pending asynchronous control observation',async()=>{
 const s=setup();let inflightReads=0,completedRead=false;
 const result=await run(s,synthetic(s,{healthyWait:40}),{controlFile:null,controlProvider:async({checkpoint})=>{
  if(checkpoint==='inflight'&&++inflightReads===2){await delay(80);completedRead=true;return {pending_change:true};}
  return {};
 }});
 blocked(result,{status:'on_hold',code:'request_changed'});assert.equal(completedRead,true);assert.deepEqual(s.calls,['review']);
});

for(const role of ['review','meaning'])test('error-carried late '+role+' bytes survive a pause interrupt',async()=>{
 const s=setup(),result=await run(s,synthetic(s,{blockedRole:role,change:()=>s.setControl({control:'pause'}),reject:true}));
 const row=blocked(result,{status:'on_hold',code:'user_paused'});interrupted(s,role);assertRaw(s,row,role);
});

test('healthy external control keeps both transports running and polling ends on success',async()=>{
 const s=setup();let reads=0;
 const result=await run(s,synthetic(s,{healthyWait:60}),{slotIds:['D01-R1-C'],finalControlProvider:()=>{reads++;return {};}});
 assert.equal(result.rows[0].run.execution_status,'completed');assert.deepEqual(s.calls,['review','meaning']);assert.ok(s.signals.every(signal=>!signal.aborted));
 const completedReads=reads;await delay(80);assert.equal(reads,completedReads,'polling continued after success');
});

test('early control rejection starts no transport or lingering monitor',async()=>{
 const s=setup();s.setControl({control:'pause'});let reads=0;
 const result=await run(s,synthetic(s),{finalControlProvider:()=>{reads++;return {};}});
 blocked(result,{status:'on_hold',code:'user_paused'});assert.deepEqual(s.calls,[]);
 const completedReads=reads;await delay(80);assert.equal(reads,completedReads);
});

test('factory errors clean up any linked signal before schedule records failure',async()=>{
 const s=setup();const result=await run(s,()=>{throw new Error('synthetic factory error');},{slotIds:['D01-R1-C']});
 assert.equal(result.rows[0].status,'failed');assert.match(result.rows[0].error,/synthetic factory error/);
});

test('event callback failure clears monitoring after transport rejection',async()=>{
 const s=setup();let reads=0;
 const result=await run(s,synthetic(s),{finalControlProvider:()=>{reads++;return {};},onEvent:()=>{throw new Error('synthetic event failure');}});
 assert.equal(result.rows[0].run.execution_status,'failed');assert.deepEqual(s.calls,['review']);
 const completedReads=reads;await delay(80);assert.equal(reads,completedReads);
});

for(const role of ['review','meaning'])for(const [name,patch,status,code] of [
 ['pause',{control:'pause'},'on_hold','user_paused'],
 ['cancel',{control:'cancel'},'cancelled','user_cancelled'],
 ['change',{pending_change:true},'on_hold','request_changed']
])test('file '+name+' finishes pending '+role+' while asynchronous control never resolves',async()=>{
 const s=setup(),stalled=stalledProviderRun(s,synthetic(s,{blockedRole:role,change:()=>{}}));
 try{
  await bounded(stalled.started,5000,'asynchronous control read did not begin');s.setControl(patch);
  const result=await bounded(stalled.running,700,'file '+name+' stayed blocked behind unresolved provider');
  const row=blocked(result,{status,code});interrupted(s,role);assertRaw(s,row,role);assert.equal(result.rows[1].status,'not_run');
 }finally{stalled.release({});await stalled.running;}
});

test('source abort finishes and retains transport error bytes while asynchronous control never resolves',async()=>{
 const s=setup(),stalled=stalledProviderRun(s,synthetic(s,{change:()=>{},reject:true}));
 try{
  await bounded(stalled.started,5000,'asynchronous control read did not begin');s.source.abort('explicit source cancel');
  const result=await bounded(stalled.running,700,'source cancellation stayed blocked behind unresolved provider');
  const row=blocked(result,{status:'cancelled',code:'user_cancelled'});interrupted(s,'review');assertRaw(s,row,'review');
  assert.ok(row.run.failures.some(x=>x.code==='TRANSPORT_ERROR'&&x.reason==='synthetic interrupted transport'));assert.equal(row.simulated_model_calls,1);
 }finally{stalled.release({});await stalled.running;}
});

for(const completion of ['resolution','rejection'])test('late asynchronous control '+completion+' is ignored after cancellation and cleanup',async()=>{
 const s=setup(),stalled=stalledProviderRun(s,synthetic(s,{change:()=>{}}));let applied=0;
 try{
  await bounded(stalled.started,5000,'asynchronous control read did not begin');s.source.abort('cancel before late update');
  const result=await bounded(stalled.running,700,'cancelled run waited for late control update'),row=blocked(result,{status:'cancelled',code:'user_cancelled'});
  const rawResult=readFileSync(row.run_artifact.record_ref),reads=stalled.reads;
  if(completion==='resolution')stalled.release(Object.defineProperty({},'control',{enumerable:true,get(){applied++;return 'none';}}));
  else stalled.rejectRead(new Error('late ignored control rejection'));
  await delay(80);
  assert.equal(applied,0,'late control object was applied');assert.equal(stalled.reads,reads,'control reads restarted after cancellation');
  assert.deepEqual(readFileSync(row.run_artifact.record_ref),rawResult);assert.equal(getEventListeners(s.source.signal,'abort').length,0);
 }finally{stalled.release({});await stalled.running;}
});

test('transport rejection detaches unresolved control while preserving raw bytes and original failure',async()=>{
 const s=setup(),stalled=stalledProviderRun(s,synthetic(s,{healthyWait:60,reject:true}));
 try{
  await bounded(stalled.started,5000,'asynchronous control read did not begin');
  const result=await bounded(stalled.running,700,'transport failure stayed blocked behind unresolved provider');
  const row=blocked(result,{status:'on_hold',code:'verification_unavailable'});assertRaw(s,row,'review');assert.deepEqual(s.calls,['review']);
  assert.ok(row.run.failures.some(x=>x.code==='TRANSPORT_ERROR'&&x.reason==='synthetic interrupted transport'));assert.equal(row.simulated_model_calls,1);assert.equal(result.rows[1].status,'not_run');
 }finally{stalled.release({});await stalled.running;}
});

test('malformed file detaches unresolved asynchronous control and fails closed',async()=>{
 const s=setup(),stalled=stalledProviderRun(s,synthetic(s,{change:()=>{}}));
 try{
  await bounded(stalled.started,5000,'asynchronous control read did not begin');writeFileSync(s.controlFile,'{');
  const result=await bounded(stalled.running,700,'malformed file stayed blocked behind unresolved provider');
  const row=blocked(result,{status:'on_hold',code:'verification_unavailable'});interrupted(s,'review');assertRaw(s,row,'review');
 }finally{stalled.release({});await stalled.running;}
});
