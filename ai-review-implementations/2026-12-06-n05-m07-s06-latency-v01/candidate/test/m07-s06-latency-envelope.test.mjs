import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {api,prepared,ROOT,join,read,readPath,jsonBytes,fs} from './m07-s06-latency-fixtures.mjs';

test('s06 latency independently reread finalized envelope requires every new version marker even after coherent descriptor rebinding',async()=>{
 const f=await prepared(),r=await api('runner'),e=await api('evidence'),first=await r.runLive18Batch(f.options);
 assert.equal(first.status,'finished',first.errors.join('; '));assert.equal(f.calls.length,6);
 const options={directory:f.directory,batch:f.plan.batches[0],plan:f.plan,binding:first.binding,executionMode:'simulation'};
 assert.equal(e.readBatch(options).complete,true,'Unmodified compatible flow0.6 receipt must pass');
 const paths={result:first.artifact.record_ref,completion:join(f.directory,'batches/EP01/batch-completed.json'),receipt:first.finalization_receipt.record_ref};
 const original=Object.fromEntries(Object.entries(paths).map(([key,file])=>[key,fs.readFileSync(file)]));
 const expected={controller_version:'N05-M07-S06-LATENCY-0.1',flow_version:'0.6',semantic_criteria_version:'N05-M07-JUDGMENT-0.6',meaning_version:'N05-M07-MEANING-0.6',other_policy_version:'N05-M07-OTHER-POLICY-0.3'};
 for(const [field,value] of Object.entries(expected))for(const mutation of ['missing','mixed']){
  const result=JSON.parse(original.result);assert.equal(result[field],value);if(mutation==='missing')delete result[field];else result[field]='old-or-foreign-version';
  const completion=JSON.parse(original.completion),receipt=JSON.parse(original.receipt);
  try{
   fs.writeFileSync(paths.result,jsonBytes(result));completion.result=readPath(paths.result,{roots:[ROOT]}).descriptor;receipt.result=completion.result;
   fs.writeFileSync(paths.completion,jsonBytes(completion));receipt.completion=readPath(paths.completion,{roots:[ROOT]}).descriptor;
   fs.writeFileSync(paths.receipt,jsonBytes(receipt));
   const checked=e.readBatch(options);f.store.append('authored-envelope-mutation',{field,mutation,result,completion,receipt,complete:checked.complete,errors:checked.errors,actual_model_calls:0});
   assert.equal(checked.complete,false,field+' '+mutation+' must be rejected independently of rebound hashes');assert.ok(checked.errors.some(error=>/version|marker|semantic/i.test(error.error)));
  }finally{for(const [key,file] of Object.entries(paths))fs.writeFileSync(file,original[key]);}
 }
 assert.equal(e.readBatch(options).complete,true);assert.equal(f.calls.length,6);
});
