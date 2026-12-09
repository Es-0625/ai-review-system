import test from 'node:test';
import assert from 'node:assert/strict';
import {ROOT,IDS,api,read,directory,join,fs,ArtifactStore} from './m07-observation-v06-fixtures.mjs';
import {inside} from '../src/artifacts.mjs';

// The I/O wrapper invokes the real writer and validators throughout. Only a
// newly authored, already accepted report file is then corrupted or relocated.
// Its exact prior bytes are preserved. No historical artifact or raw is touched.
for(const alteration of ['corrupt','missing'])test('B13 gate every earlier slot before next batch when non-last proof becomes '+alteration,async t=>{
 const m=await api(['local-controller']),dir=directory();
 const slots=Array.from({length:3},(_,batch)=>IDS.map(sourceId=>({sourceId,batch:batch+1,answerFile:join(ROOT,'plan-v06/samples',sourceId+'.meaning.json')}))).flat();
 // Bound the pre-fix counterexample: slot7 must never start; if it wrongly does,
 // the authored slot8 stop prevents the rest of the batch from being evaluated.
 slots[7].control='stop';
 const append=ArtifactStore.prototype.append;let first=null,altered=false;
 t.mock.method(ArtifactStore.prototype,'append',function(kind,value){
  const descriptor=append.call(this,kind,value);
  if(kind==='v06-local-slot'&&value.slot===1)first=descriptor;
  if(kind==='v06-local-slot'&&value.slot===6){
   const saved=read(first),file=saved.result.report_markdown.record_ref;
   assert.equal(saved.result.status,'passed');assert.ok(inside(file,dir));
   const bytes=fs.readFileSync(file);fs.writeFileSync(file+'.original-for-fixture',bytes,{flag:'wx'});
   if(alteration==='corrupt')fs.writeFileSync(file,Buffer.from('Authored post-acceptance report corruption.'));
   else fs.renameSync(file,file+'.relocated-by-fixture');
   altered=true;
  }
  return descriptor;
 });
 const r=m.runLocalBatch({slots,directory:dir});
 assert.equal(altered,true,'Actual slot6 persistence must trigger the fixture mutation');
 assert.equal(r.executed,6,'All previous-batch proofs must be valid before slot7 is started');
 assert.equal(r.status,alteration==='corrupt'?'failed':'unavailable');
 assert.equal(r.slots[6].status,'not_run');assert.equal(r.slots[12].status,'not_run');
 assert.equal(fs.existsSync(join(dir,'slot-07')),false);
 assert.equal(r.actual_model_calls,0);assert.equal(r.automatic_retries,0);
 assert.equal(r.next_slot_allowed,false);assert.equal(r.next_batch_allowed,false);
 assert.equal(r.not_run,12);
 assert.equal(r.gate_failure_count,1);assert.equal(r.continuation_checks.at(-1).before_slot,7);
 assert.deepEqual(r.continuation_checks.at(-1).required_slots,[1,2,3,4,5,6]);
 assert.deepEqual(r.continuation_checks.at(-1).failures.map(x=>x.slot),[1]);
 assert.equal(r.batches[0].status,alteration==='corrupt'?'failed':'unavailable');
});
