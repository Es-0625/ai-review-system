// Ported QUALITY-01/02 controls. Real local workflows and real stores run;
// only explicitly selected controller persistence calls fail synthetically.
import test from 'node:test';
import assert from 'node:assert/strict';
import {ROOT,IDS,api,directory,put,read,join,fs,ArtifactStore} from './m07-observation-v06-fixtures.mjs';
import {EvidenceError} from '../src/artifacts.mjs';
const slots=()=>IDS.map(sourceId=>({sourceId,batch:1,answerFile:join(ROOT,'plan-v06/samples',sourceId+'.meaning.json')}));
const unavailable=message=>new EvidenceError(message,'unavailable','STORAGE_UNAVAILABLE');

for(const answer of ['passed','failed'])test('B13 QUALITY-01 completed '+answer+' slot remains observed after controller append failure',async t=>{
 const m=await api(['local-controller']),dir=directory(),plan=slots();if(answer==='failed')plan[0].answerFile=put(Buffer.from('{invalid authored JSON')).record_ref;
 const append=ArtifactStore.prototype.append;let completed=null;
 t.mock.method(ArtifactStore.prototype,'append',function(kind,value){if(kind==='v06-local-slot'){completed=structuredClone(value);throw unavailable('Authored slot-summary storage failure');}return append.call(this,kind,value);});
 const r=m.runLocalBatch({slots:plan,directory:dir});
 assert.equal(completed.result.status,answer);assert.equal(r.executed,1,'Completed validation is observed before persistence');assert.equal(r.slots[0].attempts,1);assert.notEqual(r.slots[0].status,'not_run');assert.equal(r.not_run,5);
 assert.equal(r.status,answer==='failed'?'failed':'unavailable');assert.equal(r.slots[0].persistence_status,'unavailable');assert.equal(r.slots[0].continuation_status,'unavailable');
 assert.equal(r.slots[0].evidence,null);assert.deepEqual(r.slots[0].unadopted_outcome,completed);assert.equal(read(r.slots[0].unadopted_outcome_ref).result.status,answer);
 assert.ok(fs.existsSync(completed.result.raw_response.record_ref));assert.ok(fs.existsSync(completed.result.validation.record_ref));assert.equal(fs.existsSync(join(dir,'slot-02')),false);
 assert.equal(r.actual_model_calls,0);assert.equal(r.currently_valid,0);assert.equal(r.next_slot_allowed,false);assert.equal(r.next_batch_allowed,false);
 assert.equal(r.failed,answer==='failed'?1:0);assert.equal(r.valid,answer==='passed'?1:0);
});

test('B13 QUALITY-01/02 fallback storage failures preserve completed refs without crashing or replay',async t=>{
 const m=await api(['local-controller']),dir=directory(),append=ArtifactStore.prototype.append,write=ArtifactStore.prototype.writeBytes;let completed=null;
 t.mock.method(ArtifactStore.prototype,'append',function(kind,value){
  if(kind==='v06-local-slot'){completed=structuredClone(value);throw unavailable('Authored controller persistence unavailable');}
  if(['v06-unadopted-local-slot','v06-local-batch-result','v06-local-batch-failure'].includes(kind))throw unavailable('Authored fallback persistence unavailable');
  return append.call(this,kind,value);
 });
 t.mock.method(ArtifactStore.prototype,'writeBytes',function(kind,value,ext){if(kind==='v06-local-batch-failure')throw unavailable('Authored failure display unavailable');return write.call(this,kind,value,ext);});
 let r;assert.doesNotThrow(()=>{r=m.runLocalBatch({slots:slots(),directory:dir});});
 assert.equal(r.status,'unavailable');assert.equal(r.executed,1);assert.equal(r.not_run,5);assert.equal(r.report,null);assert.equal(r.report_markdown,null);assert.equal(r.failure,null);assert.equal(r.failure_markdown,null);
 assert.deepEqual(r.slots[0].unadopted_outcome,completed);assert.equal(r.slots[0].unadopted_outcome_ref,null);assert.ok(r.slots[0].unadopted_persistence_error);assert.ok(r.failure_persistence_error);assert.ok(r.failure_markdown_persistence_error);
 assert.ok(fs.existsSync(r.slots[0].unadopted_outcome.result.raw_response.record_ref));assert.equal(fs.existsSync(join(dir,'slot-02')),false);
 const replay=m.runLocalBatch({slots:slots(),directory:dir});assert.equal(replay.status,'failed');assert.equal(replay.executed,0);assert.equal(r.automatic_retries,0);assert.equal(r.actual_model_calls,0);
});

for(const fallback of ['available','unavailable'])test('B13 QUALITY-02 failed batch display withdraws passed JSON; failure persistence '+fallback,async t=>{
 const m=await api(['local-controller']),dir=directory(),write=ArtifactStore.prototype.writeBytes;let intermediate=null,triggered=false;
 t.mock.method(ArtifactStore.prototype,'writeBytes',function(kind,value,ext){
  if(kind==='v06-local-batch-result'&&ext==='md'){triggered=true;throw unavailable('Authored batch Markdown publication failure');}
  if(fallback==='unavailable'&&kind==='v06-local-batch-failure')throw unavailable('Authored independent failure storage unavailable');
  const descriptor=write.call(this,kind,value,ext);if(kind==='v06-local-batch-result'&&ext==='json')intermediate=descriptor;return descriptor;
 });
 let r;assert.doesNotThrow(()=>{r=m.runLocalBatch({slots:slots(),directory:dir});});
 assert.equal(triggered,true);assert.equal(r.executed,6);assert.equal(r.valid,6);assert.equal(r.not_run,0);assert.equal(r.status,'unavailable');assert.equal(r.report,null);assert.equal(r.report_markdown,null);
 assert.deepEqual(r.unadopted_report,intermediate);assert.equal(read(r.unadopted_report).status,'passed','Intermediate original JSON remains unchanged but unadopted');assert.equal(r.publication_status,'unavailable');
 if(fallback==='available'){const failure=read(r.failure);assert.equal(failure.status,'unavailable');assert.equal(failure.report,null);assert.deepEqual(failure.unadopted_report,intermediate);assert.equal(failure.executed,6);}
 else{assert.equal(r.failure,null);assert.ok(r.failure_persistence_error);assert.ok(r.failure_markdown_persistence_error);}
 assert.equal(r.actual_model_calls,0);assert.equal(r.automatic_retries,0);assert.equal(r.next_batch_allowed,false);
});
