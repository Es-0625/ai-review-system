import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {fsFault} from './m07-latency-test-lifecycle.mjs';
import {sha256} from '../src/artifacts.mjs';
import {fixture,api,ROOT,fs,join,resolve,readPath,jsonBytes} from './m07-latency-fixtures.mjs';
async function prepared(){
 const f=fixture(),n=await api('transport-latency-v01/n05.mjs');f.calls=[];
 f.options.transportFactory=({slot,directory})=>n.createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:f.directory,runner:async args=>{await args.beforeDispatch();args.finalCheck();f.calls.push(slot.slot_id);await args.onEvent({type:'turn_started',dispatch_count:1});const bytes=fs.readFileSync(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json'));return {outputBytes:bytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(bytes),automatic_retries:0}};}});
 return f;
}
function preserveLock(f){const p=join(f.directory,'.live18.lock');if(fs.existsSync(p))fs.renameSync(p,p+'.preserved-finalization-test');}
async function assertNoNextBatch(f,r){
 let factories=0;const next=await r.runLive18Batch({...f.options,batchId:'EP02',transportFactory:()=>{factories++;throw new Error('Synthetic sentinel: predecessor must be blocked');}});
 assert.equal(factories,0,'Uncommitted predecessor must stop before transport factory');assert.notEqual(next.status,'finished');assert.equal(next.actual_model_calls,0);assert.equal(fs.existsSync(join(f.directory,'batches/EP02/attempt-start.json')),false);return next;
}
for(const denyFailureMarkers of [false,true])test('latency SPEC01 cleanup failure remains blocked without lock even when failure markers '+(denyFailureMarkers?'cannot persist':'persist'),{timeout:45000},async()=>{
 const f=await prepared(),r=await api('controller-latency-v01/runner.mjs'),unlink=fs.unlinkSync,write=fs.writeFileSync;
 const restoreFault1=fsFault(f.directory,{unlinkSync:function(unlink,p,...a){if(resolve(String(p))===join(f.directory,'.live18.lock'))throw Object.assign(new Error('Synthetic final unlock EIO'),{code:'EIO'});return unlink.call(this,p,...a);}});
 const restoreFault2=fsFault(f.directory,{writeFileSync:function(write,p,...a){if(denyFailureMarkers&&(/batch-halted\.json$|-live18-batch-(?:cleanup|publication)-failure\./.test(String(p))))throw Object.assign(new Error('Synthetic failure marker EIO'),{code:'EIO'});return write.call(this,p,...a);}});
 let result;try{result=await r.runLive18Batch(f.options);}finally{restoreFault1();restoreFault2();}
 assert.equal(result.status,'on_hold');assert.equal(result.simulated_model_calls,6);assert.equal(f.calls.length,6);assert.ok(result.rows.every(x=>x.evidence.raw_response));preserveLock(f);await assertNoNextBatch(f,r);
 const e=await api('controller-latency-v01/evidence.mjs');assert.equal(e.readBatch({directory:f.directory,batch:f.plan.batches[0],plan:f.plan,binding:result.binding,executionMode:'simulation'}).complete,false);
});
test('latency SPEC01 final receipt failure cannot adopt earlier completion or report',{timeout:45000},async()=>{
 const f=await prepared(),r=await api('controller-latency-v01/runner.mjs'),write=fs.writeFileSync;
 const restoreFault3=fsFault(f.directory,{writeFileSync:function(write,p,...a){if(String(p).endsWith('finalized.json')||/batch-halted\.json$|-live18-batch-(?:cleanup|publication)-failure\./.test(String(p)))throw Object.assign(new Error('Synthetic final receipt and failure markers EIO'),{code:'EIO'});return write.call(this,p,...a);}});let result;
 try{result=await r.runLive18Batch(f.options);}finally{restoreFault3();}
 assert.equal(result.status,'on_hold');assert.equal(result.simulated_model_calls,6);assert.equal(result.artifact,null);assert.ok(result.prior_artifact);await assertNoNextBatch(f,r);
});
test('latency SPEC01 older successful receipt cannot cover failed cached finalization',{timeout:45000},async()=>{
 const f=await prepared(),r=await api('controller-latency-v01/runner.mjs'),first=await r.runLive18Batch(f.options);assert.equal(first.status,'finished');const unlink=fs.unlinkSync,write=fs.writeFileSync;
 const restoreFault4=fsFault(f.directory,{unlinkSync:function(unlink,p,...a){if(resolve(String(p))===join(f.directory,'.live18.lock'))throw Object.assign(new Error('Synthetic cached unlock EIO'),{code:'EIO'});return unlink.call(this,p,...a);}});
 const restoreFault5=fsFault(f.directory,{writeFileSync:function(write,p,...a){if(/batch-halted\.json$|-live18-batch-(?:cleanup|publication)-failure\./.test(String(p)))throw Object.assign(new Error('Synthetic failure marker EIO'),{code:'EIO'});return write.call(this,p,...a);}});let cached;
 try{cached=await r.runLive18Batch(f.options);}finally{restoreFault4();restoreFault5();}
 assert.equal(cached.cache_reverified,true);assert.equal(cached.status,'on_hold');assert.equal(f.calls.length,6);assert.equal(cached.current_invocation.simulated_model_calls,0);preserveLock(f);await assertNoNextBatch(f,r);
});
test('latency SPEC01 unlock before receipt is incomplete and exact finalized receipts allow normal recheck',{timeout:45000},async()=>{
 const f=await prepared(),r=await api('controller-latency-v01/runner.mjs'),e=await api('controller-latency-v01/evidence.mjs'),unlink=fs.unlinkSync;let observed=null;
 const restoreFault6=fsFault(f.directory,{unlinkSync:function(unlink,p,...a){const value=unlink.call(this,p,...a);if(resolve(String(p))===join(f.directory,'.live18.lock'))observed=e.readBatch({directory:f.directory,batch:f.plan.batches[0],plan:f.plan,binding:f.binding,executionMode:'simulation'});return value;}});let result;
 try{result=await r.runLive18Batch(f.options);}finally{restoreFault6();}
 assert.equal(observed.complete,false);assert.equal(result.status,'finished');let checked=e.readBatch({directory:f.directory,batch:f.plan.batches[0],plan:f.plan,binding:result.binding,executionMode:'simulation'});assert.equal(checked.complete,true);
 const cached=await r.runLive18Batch(f.options);assert.equal(cached.status,'finished');assert.equal(cached.cache_reverified,true);assert.equal(f.calls.length,6);
 checked=e.readBatch({directory:f.directory,batch:f.plan.batches[0],plan:f.plan,binding:result.binding,executionMode:'simulation'});assert.equal(checked.complete,true);assert.equal(checked.finalization.receipts.length,2);
 const receipt=checked.finalization.receipts[1],original=fs.readFileSync(receipt.record_ref),value=JSON.parse(original);value.result.sha256='0'.repeat(64);fs.writeFileSync(receipt.record_ref,jsonBytes(value));assert.equal(e.readBatch({directory:f.directory,batch:f.plan.batches[0],plan:f.plan,binding:result.binding,executionMode:'simulation'}).complete,false);fs.writeFileSync(receipt.record_ref,original);
});
