import test,{fsFault,observe} from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {fixture,monitorFixture,fs,join,ROOT} from './m07-latency-fixtures.mjs';
import {LOCAL_TEST_PROFILE,countsOf,completePass} from '../scripts/test-run-profile-latency-v01.mjs';
test('latency test faults stay fixture scoped and old restore cannot remove another owner',()=>{
 const a=fixture(),b=fixture(),ac=new AbortController();let first=0,second=0;
 const offA=fsFault(a.directory,{writeFileSync:(write,p,...args)=>{first++;return write(p,...args);}},{signal:ac.signal});
 const offB=fsFault(b.directory,{writeFileSync:(write,p,...args)=>{second++;return write(p,...args);}});
 try{ac.abort();offA();fs.writeFileSync(join(a.directory,'finalized.json'),'A');fs.writeFileSync(join(b.directory,'finalized.json'),'B');assert.equal(first,0);assert.equal(second,1);offA();fs.writeFileSync(join(b.directory,'second.json'),'B');assert.equal(second,2);assert.throws(()=>fsFault(a.directory,{writeFileSync:()=>{}},{signal:ac.signal}));}finally{offA();offB();}
});
test('latency test timeout quiesces old body late resources and fs faults before next body',{timeout:15000},()=>{
 const f=fixture(),directory=join(f.directory,'timeout-child');fs.mkdirSync(directory);
 const run=spawnSync(process.execPath,[join(ROOT,'candidate/test/support/latency-lifecycle-fixture.mjs'),directory],{encoding:'utf8',timeout:10000,maxBuffer:1024*1024});
 f.store.writeBytes('timeout-child-stdout',run.stdout??'','txt');f.store.writeBytes('timeout-child-stderr',run.stderr??'','txt');f.store.append('timeout-child-exit',{exit_code:run.status,signal:run.signal,error:run.error?.message??null,expected_intentional_timeout:true});
 assert.equal(run.status,1);assert.equal(run.signal,null);assert.equal(run.error,undefined);const row=JSON.parse(fs.readFileSync(join(directory,'observations.json')));assert.deepEqual(row.worker_thread_ids,[-1,-1]);assert.ok(row.events.indexOf('A finally completed')<row.events.indexOf('B started'));assert.ok(row.events.includes('late fault refused'));assert.ok(row.events.includes('B isolated hit 1'));assert.match(run.stdout,/next test starts only after old body and resources quiesce/);
});
test('latency observed Worker barrier is disposed even when an assertion path throws',{timeout:15000},async()=>{
 const f=fixture(),m=await monitorFixture(f,'held'),pending=m.gate('cleanup_assertion');pending.catch(()=>{});
 try{await observe(()=>Atomics.load(m.testing.state,1)>0,{label:'actual check reached barrier'});assert.throws(()=>{throw new Error('Synthetic assertion path');},/Synthetic assertion/);}
 finally{m.testing.release();await m.dispose();}
 await assert.rejects(pending);assert.equal(m.testing.worker.threadId,-1);
});
test('latency explicit profile preserves complete-pass evidence and rejects cancelled skipped incomplete runs',()=>{
 assert.equal(LOCAL_TEST_PROFILE.file_concurrency,4);assert.equal(LOCAL_TEST_PROFILE.product_deadline_ms,null);
 const ok={...countsOf('ℹ tests 3\nℹ pass 3\nℹ fail 0\nℹ cancelled 0\nℹ skipped 0\nℹ todo 0\n'),exit_code:0,signal:null,error:null,candidate_sha256:'same',candidate_sha256_after:'same'};assert.equal(completePass(ok),true);
 for(const key of ['failed','cancelled','skipped','todo'])assert.equal(completePass({...ok,[key]:1}),false);
 for(const change of [{passed:2},{test_count:null},{exit_code:1},{candidate_sha256_after:'changed'},{signal:'SIGTERM'},{error:'test child failed'}])assert.equal(completePass({...ok,...change}),false);
});
