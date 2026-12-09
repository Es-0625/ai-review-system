import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {fsFault} from './m07-latency-test-lifecycle.mjs';
import {sha256} from '../src/artifacts.mjs';
import {fixture,api,ROOT,fs,join,jsonBytes} from './m07-latency-fixtures.mjs';
test('latency SPEC03 predecessor diagnostic failure cannot erase an already observed receipt failure',{timeout:45000},async()=>{
 const f=fixture(),n=await api('transport-latency-v01/n05.mjs'),r=await api('controller-latency-v01/runner.mjs');let calls=0,factories=0;
 f.options.transportFactory=({slot,directory})=>n.createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:f.directory,runner:async args=>{
  await args.beforeDispatch();args.finalCheck();calls++;await args.onEvent({type:'turn_started',dispatch_count:1});const bytes=fs.readFileSync(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json'));
  return {outputBytes:bytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(bytes),automatic_retries:0}};
 }});
 const first=await r.runLive18Batch(f.options);assert.equal(first.status,'finished');const path=first.finalization_receipt.record_ref,before=fs.readFileSync(path),value=JSON.parse(before);value.result.sha256='0'.repeat(64);const after=jsonBytes(value);fs.writeFileSync(path,after);
 const write=fs.writeFileSync;const restoreFault1=fsFault(f.directory,{writeFileSync:function(write,p,...args){if(/-live18-predecessor-check\./.test(String(p)))throw Object.assign(new Error('Synthetic predecessor observation storage EIO'),{code:'EIO'});return write.call(this,p,...args);}});let next;
 try{next=await r.runLive18Batch({...f.options,batchId:'EP02',transportFactory:()=>{factories++;throw new Error('Synthetic sentinel: failed predecessor must stop');}});}finally{restoreFault1();}
 f.store.append('predecessor-storage-priority-observation',{record_ref:path,before_sha256:sha256(before),after_sha256:sha256(after),next,factories,calls});
 assert.equal(next.status,'on_hold');assert.equal(next.validity,'failed');assert.match(next.errors.join(' | '),/predecessor observation storage EIO/);assert.equal(factories,0);assert.equal(calls,6);assert.equal(next.current_invocation.simulated_model_calls,0);assert.equal(next.actual_model_calls,0);assert.equal(fs.existsSync(join(f.directory,'batches/EP02/attempt-start.json')),false);
});
test('latency SPEC02 syntactically valid receipt byte mismatch cannot authorize a later independent read',{timeout:45000},async()=>{
 const f=fixture(),n=await api('transport-latency-v01/n05.mjs'),r=await api('controller-latency-v01/runner.mjs'),e=await api('controller-latency-v01/evidence.mjs');let calls=0,factories=0,mutation,intended;
 f.options.transportFactory=({slot,directory})=>n.createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:f.directory,runner:async args=>{
  await args.beforeDispatch();args.finalCheck();calls++;await args.onEvent({type:'turn_started',dispatch_count:1});const bytes=fs.readFileSync(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json'));
  return {outputBytes:bytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(bytes),automatic_retries:0}};
 }});
 const write=fs.writeFileSync;const restoreFault2=fsFault(f.directory,{writeFileSync:function(write,p,value,...args){
  if(String(p).endsWith('finalized.json')){const before=Buffer.from(value),after=Buffer.concat([before.subarray(0,-1),Buffer.from(' ')]);intended=before;write.call(this,p,after,...args);mutation={record_ref:String(p),before_sha256:sha256(before),after_sha256:sha256(after),bytes:after.length};throw Object.assign(new Error('Synthetic valid JSON byte mismatch and EIO'),{code:'EIO'});}
  if(/batch-halted\.json$|-live18-batch-publication-failure\.|-live18-finalization-write-observation\./.test(String(p)))throw Object.assign(new Error('Synthetic diagnostic storage EIO'),{code:'EIO'});
  return write.call(this,p,value,...args);
 }});let result;
 try{result=await r.runLive18Batch(f.options);}finally{restoreFault2();}
 const checked=e.readBatch({directory:f.directory,batch:f.plan.batches[0],plan:f.plan,binding:result.binding,executionMode:'simulation'});
 f.store.append('valid-json-receipt-byte-mismatch',{mutation,status:result.status,validity:result.validity,commit_observation:result.finalization_commit_observation,checked,calls});
 assert.equal(result.status,'on_hold');assert.equal(result.validity,'unavailable');assert.equal(result.finalization_commit_observation.read_back.status,'mismatch');assert.equal(checked.complete,false);assert.equal(checked.finalization.status,'failed');
 f.store.writeBytes('intended-receipt-before-byte-fault',intended,'json');const original=JSON.parse(intended),reverse=value=>Object.fromEntries(Object.entries(value).reverse());
 const variants=[['outer-order',jsonBytes(reverse(original))],['binding-order',jsonBytes({...original,binding:reverse(original.binding)})],['descriptor-order',jsonBytes({...original,result:reverse(original.result)})],['escaped-value',Buffer.from(intended.toString().replace('"status": "passed"','"status": "p\\u0061ssed"'))]];
 for(const [label,bytes] of variants){
  assert.deepEqual(JSON.parse(bytes),original,'The fault changes representation only');fs.writeFileSync(mutation.record_ref,bytes);
  const independent=e.readBatch({directory:f.directory,batch:f.plan.batches[0],plan:f.plan,binding:result.binding,executionMode:'simulation'});f.store.writeBytes('receipt-variant-'+label,bytes,'json');f.store.append('receipt-variant-observation',{label,before_sha256:sha256(intended),after_sha256:sha256(bytes),complete:independent.complete,status:independent.finalization.status});
  assert.equal(independent.complete,false,label+' must not become accepted by parsing and reserializing observed keys');assert.equal(independent.finalization.status,'failed');
 }
 const next=await r.runLive18Batch({...f.options,batchId:'EP02',transportFactory:()=>{factories++;throw new Error('Synthetic sentinel: mismatched receipt must stop');}});assert.equal(next.validity,'failed');assert.equal(factories,0);assert.equal(calls,6);assert.equal(next.current_invocation.simulated_model_calls,0);
});
