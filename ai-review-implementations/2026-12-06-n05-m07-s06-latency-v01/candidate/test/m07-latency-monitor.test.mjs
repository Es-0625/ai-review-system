import test from './m07-latency-test-lifecycle.mjs';
import assert from 'node:assert/strict';
import {performance} from 'node:perf_hooks';
import {fixture,monitorFixture,api,change,fs,join,jsonBytes,readPath,delay} from './m07-latency-fixtures.mjs';
import {observe} from './m07-latency-test-lifecycle.mjs';
test('latency real worker checks current complete code and plan at every fresh gate',async()=>{
 const f=fixture(),m=(await api('controller-latency-v01/monitor.mjs')).monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store});
 try{await m.gate('first');await m.gate('second');const a=m.audit();assert.equal(a.max_in_flight,1);assert.ok(a.generations.filter(g=>g.status==='passed').length>=2);assert.ok(a.generations.some(g=>g.checkpoint==='second'));assert.equal(m.interrupted,false);}finally{await m.dispose();}
});
for(const mode of ['pause','cancel','change','revoked','missing','malformed','permission'])for(const workerMode of ['slow','stuck'])test('latency '+mode+' stays responsive and latched during '+workerMode+' worker',{timeout:10000},async()=>{
 const f=fixture();if(mode==='permission'){const path=join(f.directory,'direct-permission.json');fs.writeFileSync(path,jsonBytes({origin:'synthetic',value:1}));f.options.authorizationRef=readPath(path,{roots:[f.directory]}).descriptor;f.binding.permission=f.options.authorizationRef;}
 const m=await monitorFixture(f,workerMode==='slow'?'held':'stuck'),pending=m.gate('pending');pending.catch(()=>{});
 try{
  await observe(()=>Atomics.load(m.testing.state,1)>0,{label:'real check completed before controlled pending reply'});const started=performance.now();
  if(mode==='missing')fs.unlinkSync(f.controlFile);else if(mode==='malformed')fs.writeFileSync(f.controlFile,'{');else if(mode==='permission')fs.appendFileSync(f.options.authorizationRef.record_ref,' ');else change(f,mode==='revoked'?{authorized:false}:{action:mode});
  await assert.rejects(pending);const response_ms=performance.now()-started;f.store.append('synthetic-control-response',{mode,worker_mode:workerMode,response_ms,operational_deadline:null,scheduling:'observed checker completion then held reply'});assert.ok(m.signal.aborted);change(f,{});await assert.rejects(m.gate('restored'));
  if(workerMode==='slow'){m.testing.release();await observe(()=>m.audit().generations.some(g=>g.checkpoint==='pending'),{label:'late rejected reply audit'});}assert.ok(m.interrupted);
 }finally{m.testing.release();await m.dispose();}
});
for(const mode of ['stale','mixed','malformed','infinite_timing','throw','exit','messageerror'])test('latency worker '+mode+' result cannot authorize',async()=>{
 const f=fixture(),m=await monitorFixture(f,mode);try{await assert.rejects(m.gate('invalid_worker'));assert.ok(m.interrupted);await assert.rejects(m.gate('again'));}finally{await m.dispose();}
});
test('latency required gates have bounded pending work and dispose detaches stuck verification',{timeout:10000},async()=>{
 const f=fixture(),m=await monitorFixture(f,'stuck');try{const first=m.gate('one');first.catch(()=>{});const calls=Array.from({length:40},(_,i)=>m.gate('concurrent_'+i));await Promise.allSettled(calls);await m.dispose();await assert.rejects(first);assert.equal(m.audit().max_in_flight,1);assert.ok(m.audit().max_pending_required<=1);}finally{await m.dispose();}
});
test('latency direct request mutation is refused before heavy result adoption',async()=>{
 const f=fixture(),m=await monitorFixture(f,'slow'),p=m.gate('request');p.catch(()=>{});fs.appendFileSync(f.options.requestRef.record_ref,' ');try{await assert.rejects(p);assert.ok(m.interrupted);}finally{await m.dispose();}
});

test('latency known failed outranks later unavailable cleanup and cancellation',async()=>{
 const f=fixture(),m=await monitorFixture(f,'mixed');try{await assert.rejects(m.gate('failed'));assert.equal(m.audit().status,'failed');change(f,{action:'cancel'});await assert.rejects(m.gate('later'));await m.dispose();assert.equal(m.audit().status,'failed');}finally{await m.dispose();}
});
test('latency late actual worker success is recorded rejected after halt',{timeout:10000},async()=>{
 const f=fixture(),m=await monitorFixture(f,'held'),p=m.gate('late');p.catch(()=>{});
 try{await observe(()=>Atomics.load(m.testing.state,1)>0,{label:'actual passed check is waiting at test barrier'});change(f,{action:'pause'});await assert.rejects(p);change(f,{});m.testing.release();await observe(()=>m.audit().generations.some(g=>g.checkpoint==='late'),{label:'late reply was handled and audited'});assert.ok(m.audit().generations.some(g=>g.checkpoint==='late'&&g.status!=='passed'));assert.ok(!m.audit().generations.some(g=>g.status==='passed'));}finally{m.testing.release();await m.dispose();}
});
