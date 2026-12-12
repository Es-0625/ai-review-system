import {phaseAsync,phaseSync,phaseEvent} from './support/phase-observer.mjs';
import {caseGuardMs} from '../acceptance-v03/policy.mjs';
const CASE_CONTAINMENT_MS=caseGuardMs(process.env.N05_ACCEPTANCE_EXECUTION_CONTEXT?JSON.parse(process.env.N05_ACCEPTANCE_EXECUTION_CONTEXT):null);
import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {fsFault} from './m07-latency-test-lifecycle.mjs';
import {sha256} from '../src/artifacts.mjs';
import {fixture,api,ROOT,fs,join,resolve,readPath,jsonBytes} from './m07-latency-fixtures.mjs';

async function prepared(){
 const f=fixture(),n=await api('transport-latency-v01/n05.mjs');f.calls=[];
 f.options.transportFactory=({slot,directory})=>n.createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:f.directory,runner:async args=>{
  await args.beforeDispatch();args.finalCheck();f.calls.push(slot.slot_id);await args.onEvent({type:'turn_started',dispatch_count:1});
  const bytes=fs.readFileSync(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json'));
  return {outputBytes:bytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(bytes),automatic_retries:0}};
 }});return f;
}
const inspect=(e,f,binding)=>phaseSync('diagnostic.independent_read',()=>e.readBatch({directory:f.directory,batch:f.plan.batches[0],plan:f.plan,binding,executionMode:'simulation'}));
// Synthetic fault boundary is the main process filesystem only. All gates use
// the real production Worker, and the normal six-slot evidence remains real.
function fault({directory,mode='exact',denyDiagnostics=false}){
 const write=fs.writeFileSync,read=fs.readFileSync;let file=null,writes=0,reads=0,expected=null,stored=null;
 const restoreFault1=fsFault(directory,{writeFileSync:function(write,p,value,...args){
  if(String(p).endsWith('finalized.json')){
   file=resolve(String(p));writes++;expected=Buffer.from(value);
   stored=mode==='missing'?null:mode==='partial'?expected.subarray(0,19):mode==='mismatch'?Buffer.concat([expected.subarray(0,-1),Buffer.from(' ')]):expected;
   if(stored)write.call(this,p,stored,...args);
   throw Object.assign(new Error('Synthetic receipt EIO after attempted write'),{code:'EIO'});
  }
  if(denyDiagnostics&&/batch-halted\.json$|-live18-batch-(?:cleanup|publication)-failure\.|-live18-finalization-write-observation\./.test(String(p)))throw Object.assign(new Error('Synthetic diagnostic storage EIO'),{code:'EIO'});
  return write.call(this,p,value,...args);
 }});
 const restoreFault2=fsFault(directory,{readFileSync:function(read,p,...args){
  if(file&&resolve(String(p))===file){reads++;if(mode==='unreadable')throw Object.assign(new Error('Synthetic receipt read-back EIO'),{code:'EIO'});}
  return read.call(this,p,...args);
 }});
 return {restore(){restoreFault1();restoreFault2();},snapshot(){return {mode,file,writes,reads,expected_sha256:expected&&sha256(expected),expected_bytes:expected?.length??null,stored_sha256:stored&&sha256(stored),stored_bytes:stored?.length??null};}};
}

for(const denyDiagnostics of [false,true])test('latency SPEC02 exact receipt after EIO confirms once with diagnostic storage '+(denyDiagnostics?'unavailable':'available'),{timeout:CASE_CONTAINMENT_MS},async()=>{
 const f=await phaseAsync('diagnostic.prepare',()=>prepared()),r=await api('controller-latency-v01/runner.mjs'),e=await api('controller-latency-v01/evidence.mjs'),injected=fault({directory:f.directory,denyDiagnostics});let result,observed;
 try{result=await phaseAsync('diagnostic.first_batch',()=>r.runLive18Batch(f.options));observed=injected.snapshot();}finally{injected.restore();}
 f.store.append('receipt-write-observation-test',{observed,result_status:result.status,validity:result.validity,commit_observation:result.finalization_commit_observation??null,synthetic_calls:f.calls.length});
 assert.equal(result.status,'finished');assert.equal(result.validity,'passed');assert.equal(result.simulated_model_calls,6);assert.equal(result.current_invocation.simulated_model_calls,6);assert.equal(result.actual_model_calls,0);assert.equal(f.calls.length,6);
 assert.equal(observed.writes,1);assert.equal(observed.reads,1,'Exactly one recovery read; no write, checker or model retry');
 const observation=result.finalization_commit_observation;
 assert.equal(observation.status,'confirmed');assert.equal(observation.write_error.code,'EIO');assert.equal(observation.read_back.attempts,1);assert.equal(observation.read_back.status,'exact');assert.deepEqual(observation.read_back.observed,result.finalization_receipt);assert.equal(observation.expected.sha256,observed.expected_sha256);assert.equal(observation.expected.bytes,observed.expected_bytes);
 if(denyDiagnostics){assert.equal(result.finalization_commit_observation_artifact,null);assert.match(result.finalization_commit_observation_persistence_error.message,/diagnostic storage EIO/);}
 else{assert.ok(result.finalization_commit_observation_artifact);assert.deepEqual(JSON.parse(fs.readFileSync(result.finalization_commit_observation_artifact.record_ref)),observation);}
 assert.equal(fs.existsSync(join(f.directory,'batches/EP01/batch-halted.json')),false);assert.equal(inspect(e,f,result.binding).complete,true);
 const cached=await phaseAsync('diagnostic.cached_batch',()=>r.runLive18Batch(f.options));assert.equal(cached.status,'finished');assert.equal(cached.cache_reverified,true);assert.equal(cached.current_invocation.simulated_model_calls,0);assert.equal(f.calls.length,6);
 const next=await phaseAsync('diagnostic.next_batch',()=>r.runLive18Batch({...f.options,batchId:'EP02'}));assert.equal(next.status,'finished');assert.equal(next.simulated_model_calls,6);assert.equal(f.calls.length,12,'Only explicit next-batch invocation adds calls');
 phaseEvent('diagnostic.assertions_complete',{status:'passed'});
});

// Narrow storage-unit fixtures have real exact files but are not complete batch
// evidence and are never submitted to the evidence adapter as passing batches.
async function commitFixture(){
 const f=fixture(),m=await api('controller-latency-v01/finalization.mjs');fs.mkdirSync(join(f.directory,'records'),{recursive:true});
 const transaction=m.reserveFinalization({directory:f.directory,batchId:'EP01',binding:f.binding,cacheReverified:false,expectedCompletion:null});
 const resultRef=f.store.append('unit-finalization-result',{status:'finished',validity:'passed',binding:f.binding,finalization_start:transaction.start});
 const file=join(f.directory,'batches/EP01/batch-completed.json');fs.writeFileSync(file,jsonBytes({schema_version:'N05-M07-LIVE18-COMPLETION-0.6',batch_id:'EP01',binding:f.binding,result:resultRef}));
 const expectedCompletion=readPath(file,{roots:[ROOT]}).descriptor;
 return {...f,m,args:{transaction,directory:f.directory,batchId:'EP01',binding:f.binding,resultRef,lockReleased:true,expectedCompletion}};
}
for(const mode of ['partial','missing','mismatch','unreadable'])test('latency SPEC02 single read-back never confirms '+mode+' receipt',{timeout:15000},async()=>{
 const f=await commitFixture(),injected=fault({directory:f.directory,mode,denyDiagnostics:true});let error,observed;
 try{f.m.commitFinalization(f.args);}catch(cause){error=cause;}finally{observed=injected.snapshot();injected.restore();}
 f.store.append('unit-receipt-write-observation',{observed,error:error?.message,commit_observation:error?.finalization_observation??null,actual_model_calls:0,simulated_model_calls:0});
 assert.ok(error);assert.equal(error.status,'unavailable');assert.equal(observed.writes,1);assert.equal(observed.reads,1);assert.equal(error.finalization_observation.status,'unconfirmed');assert.equal(error.finalization_observation.write_error.code,'EIO');assert.equal(error.finalization_observation.read_back.attempts,1);
 assert.equal(error.finalization_observation.read_back.status,['partial','mismatch'].includes(mode)?'mismatch':mode==='missing'?'missing':'unavailable');
 if(mode==='unreadable')assert.equal(error.finalization_observation.read_back.error.code,'EIO');
});
test('latency SPEC02 read-back unavailability keeps current call on hold without claiming persisted observations',{timeout:45000},async()=>{
 const f=await prepared(),r=await api('controller-latency-v01/runner.mjs'),e=await api('controller-latency-v01/evidence.mjs'),injected=fault({directory:f.directory,mode:'unreadable',denyDiagnostics:true});let result,observed;
 try{result=await r.runLive18Batch(f.options);observed=injected.snapshot();}finally{injected.restore();}
 f.store.append('receipt-read-unavailable-test',{observed,status:result.status,validity:result.validity,commit_observation:result.finalization_commit_observation??null});
 assert.equal(result.status,'on_hold');assert.equal(result.validity,'unavailable');assert.equal(result.artifact,null);assert.equal(result.simulated_model_calls,6);assert.equal(f.calls.length,6);assert.equal(observed.reads,1);assert.equal(observed.writes,1);assert.equal(result.finalization_receipt,undefined);assert.equal(result.finalization_commit_observation.status,'unconfirmed');assert.match(result.secondary_persistence_error,/diagnostic storage EIO/);
 // With all diagnostic writes denied, a later independent read can verify the
 // exact bytes but cannot recover or retroactively confirm this call's error.
 const later=inspect(e,f,result.binding);assert.equal(later.complete,true);assert.equal(result.status,'on_hold');assert.equal(result.finalization_commit_observation.read_back.status,'unavailable');
});
test('latency SPEC03 known receipt failure stays failed for cached and predecessor gates even with storage errors',{timeout:45000},async()=>{
 const f=await prepared(),r=await api('controller-latency-v01/runner.mjs'),e=await api('controller-latency-v01/evidence.mjs'),first=await r.runLive18Batch(f.options);assert.equal(first.status,'finished');
 const ref=first.finalization_receipt,before=fs.readFileSync(ref.record_ref),value=JSON.parse(before);value.result.sha256='0'.repeat(64);const after=jsonBytes(value);fs.writeFileSync(ref.record_ref,after);
 const checked=inspect(e,f,first.binding);assert.equal(checked.complete,false);assert.equal(checked.finalization.status,'failed');const write=fs.writeFileSync;let factories=0;
 const restoreFault3=fsFault(f.directory,{writeFileSync:function(write,p,...args){if(/-live18-batch-result\.|batch-halted\.json$|-live18-batch-publication-failure\./.test(String(p)))throw Object.assign(new Error('Synthetic post-failure storage EIO'),{code:'EIO'});return write.call(this,p,...args);}});let same,next;
 try{const options={...f.options,transportFactory:()=>{factories++;throw new Error('Synthetic sentinel: known failed must stop');}};same=await r.runLive18Batch(options);next=await r.runLive18Batch({...options,batchId:'EP02'});}finally{restoreFault3();}
 f.store.append('known-receipt-failure-priority',{before_sha256:sha256(before),after_sha256:sha256(after),record_ref:ref.record_ref,same,next,factories});
 for(const result of [same,next]){assert.equal(result.status,'on_hold');assert.equal(result.validity,'failed');assert.equal(result.current_invocation.simulated_model_calls,0);assert.equal(result.actual_model_calls,0);assert.match(result.secondary_persistence_error,/post-failure storage EIO/);}
 assert.equal(factories,0);assert.equal(f.calls.length,6);assert.equal(same.simulated_model_calls,6);assert.equal(next.simulated_model_calls,0);assert.equal(fs.existsSync(join(f.directory,'batches/EP02/attempt-start.json')),false);
});
