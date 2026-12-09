import test from 'node:test';
import assert from 'node:assert/strict';
import {ROOT,IDS,api,directory,put,join,ArtifactStore,read} from './m07-observation-v06-fixtures.mjs';
import {EvidenceError} from '../src/artifacts.mjs';
test('B13 known failed slot outranks later unavailable storage in batch summary too',async t=>{
 const m=await api(['local-controller']),slots=IDS.map(sourceId=>({sourceId,batch:1,answerFile:join(ROOT,'plan-v06/samples',sourceId+'.meaning.json')}));
 slots[0].answerFile=put(Buffer.from('{invalid authored JSON')).record_ref;
 const append=ArtifactStore.prototype.append;
 t.mock.method(ArtifactStore.prototype,'append',function(kind,value){if(kind==='v06-local-slot')throw new EvidenceError('Authored summary unavailable after known invalid answer','unavailable','STORAGE_UNAVAILABLE');return append.call(this,kind,value);});
 const r=m.runLocalBatch({slots,directory:directory()});assert.equal(r.status,'failed');assert.equal(r.executed,1);assert.equal(r.failed,1);assert.equal(r.slots[0].status,'failed');assert.equal(r.slots[0].continuation_status,'unavailable');
 assert.equal(r.batches[0].status,'failed','Later storage unavailability cannot erase a known failed validation in the batch summary');
 assert.equal(read(r.report).batches[0].status,'failed');assert.equal(r.actual_model_calls,0);
});
