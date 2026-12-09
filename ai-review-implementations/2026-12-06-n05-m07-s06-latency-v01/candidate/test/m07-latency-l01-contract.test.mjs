import test from 'node:test';
import assert from 'node:assert/strict';
import {ROOT,fs,join} from './m07-latency-fixtures.mjs';
import {compareL01} from '../../records/latency-v01/l01-contract.mjs';
const plan=JSON.parse(fs.readFileSync(join(ROOT,'records/latency-v01/l01-plan.json')));
const rows=()=>plan.order.map((arm,i)=>({arm,index:i+1,status:'observed',timeout_fired:false,fixture_matches:true,read_elapsed_ms:2,main_sync_sections:[{elapsed_ms:1}]}));
test('latency L01 fixed plan keeps six arms pairs workload and threshold without execution',()=>{
 assert.deepEqual(plan.order,['no_monitor','old_monitor','new_monitor','new_monitor','old_monitor','no_monitor']);assert.deepEqual(plan.pairs,[{new_index:3,baseline_index:1},{new_index:4,baseline_index:6}]);assert.equal(plan.fixture_bytes,4*1024*1024);assert.equal(plan.fixture_fill_byte,0x5a);assert.equal(plan.prime_delay_ms,40);assert.equal(compareL01(plan,rows(),true).status,'passed');
});
test('latency L01 refuses unmatched missing reordered slow or synchronous-blocking comparisons',()=>{
 assert.equal(compareL01(plan,rows(),false).status,'failed');const cases=[r=>r.pop(),r=>r.reverse(),r=>r[2].read_elapsed_ms=501,r=>r[3].main_sync_sections[0].elapsed_ms=51,r=>r[3].main_sync_sections=[],r=>r[2].read_elapsed_ms=null];for(const mutate of cases){const r=rows();mutate(r);assert.equal(compareL01(plan,r,true).status,'failed');}
});
test('latency L01 harness exists but tests never execute fixed final experiment',()=>{assert.ok(fs.existsSync(join(ROOT,'records/latency-v01/l01-harness.mjs')),'Missing fixed comparison harness');});
