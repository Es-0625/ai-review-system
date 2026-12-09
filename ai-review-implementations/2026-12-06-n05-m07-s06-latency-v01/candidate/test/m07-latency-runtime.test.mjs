import test from 'node:test';
import assert from 'node:assert/strict';
import {sha256} from '../src/artifacts.mjs';
import {fixture,fs,join,api,change,delay} from './m07-latency-fixtures.mjs';
import {syntheticRuntime} from './m07-latency-runtime-fixtures.mjs';
function options(f){const executable=join(f.directory,'synthetic-runtime.bin'),bytes=Buffer.alloc(4096,0x5a);fs.writeFileSync(executable,bytes);return {runtimeSelection:{executable,sha256:sha256(bytes),version:'synthetic-runtime-v1'},authSource:f.directory,artifactDirectory:join(f.directory,'app'),inputBytes:Buffer.from('{"local":true}'),instructions:'Synthetic fixture only',beforeDispatch:async()=>true,finalCheck:()=>true};}
test('latency full synthetic runtime path records every preparation dispatch and raw stage',{timeout:10000},async()=>{
 const f=fixture(),r=await syntheticRuntime(),o=options(f),n=await api('transport-latency-v01/n05.mjs');let gates=0,fast=0;
 const transport=n.createN05Transport({executionMode:'simulation',artifactDirectory:join(f.directory,'transport'),workingDirectory:f.directory,runtimeSelection:o.runtimeSelection,runner:args=>r.runIsolatedAppServer({...args,authSource:f.directory})});
 const response=await transport.invoke({inputBytes:Buffer.from('{}'),input_sha256:sha256('{}'),system:'SYNTHETIC_SECRET_USER_TEXT',outputSchema:{type:'object'},beforeDispatch:async()=>{gates++;return true;},finalCheck:()=>{fast++;return true;}});
 assert.equal(gates,1);assert.equal(fast,1);assert.equal(response.simulated_model_calls,1);assert.equal(response.actual_model_calls,0);
 const record=JSON.parse(fs.readFileSync(response.transport_record.record_ref));assert.ok(record.timing,'N05 must preserve measured runtime timing');for(const s of record.timing.stages){assert.equal(s.status,'passed',s.stage);assert.equal(s.elapsed_ms,s.end_ms-s.start_ms);}assert.ok(!JSON.stringify(record.timing).includes('SYNTHETIC_SECRET'));
});
for(const mode of ['hash','isolation'])test('latency partial synthetic '+mode+' failure retains honest stage states',{timeout:10000},async()=>{
 const f=fixture(),r=await syntheticRuntime({isolationFail:mode==='isolation'}),o=options(f);if(mode==='hash')o.runtimeSelection.sha256='0'.repeat(64);
 await assert.rejects(r.runIsolatedAppServer(o),e=>{const stages=e.timing.stages;assert.equal(stages.find(s=>s.stage==='runtime_read').status,'passed');assert.equal(stages.find(s=>s.stage===(mode==='hash'?'runtime_hash':'isolation_prepare')).status,'failed');assert.equal(stages.find(s=>s.stage==='actual_dispatch').status,'not_run');assert.equal(stages.find(s=>s.stage==='actual_dispatch').elapsed_ms,null);assert.equal(e.response.transport.turn_start_dispatch_count,0);return true;});
});
test('latency synthetic raw write failure preserves bytes accounting and failed timing',{timeout:10000},async()=>{
 const f=fixture(),r=await syntheticRuntime(),o=options(f);o.beforeDispatch=async()=>{fs.mkdirSync(join(o.artifactDirectory,'output.raw.json'));return true;};
 await assert.rejects(r.runIsolatedAppServer(o),e=>{assert.equal(e.response.transport.turn_start_dispatch_count,1);assert.ok(e.response.outputBytes.length);assert.equal(e.response.timing.stages.find(s=>s.stage==='raw_persistence').status,'failed');return true;});
});
for(const when of ['preparation','after_dispatch'])test('latency real control '+when+' propagates across N05 runtime and synthetic child',{timeout:15000},async()=>{
 const f=fixture(),r=await syntheticRuntime({inflight:when==='after_dispatch'}),o=options(f),n=await api('transport-latency-v01/n05.mjs'),m=(await api('controller-latency-v01/monitor.mjs')).monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store});
 await m.gate('initial_preparation');
 const transport=n.createN05Transport({executionMode:'simulation',artifactDirectory:join(f.directory,'transport'),workingDirectory:f.directory,runtimeSelection:o.runtimeSelection,runner:args=>r.runIsolatedAppServer({...args,authSource:f.directory})});
 try{
  await assert.rejects(m.track(()=>transport.invoke({inputBytes:Buffer.from('{}'),input_sha256:sha256('{}'),system:'Synthetic local fixture',outputSchema:{type:'object'},signal:m.signal,beforeDispatch:async()=>{if(when==='preparation')change(f,{action:'pause'});return m.gate('before_actual_dispatch');},finalCheck:()=>m.quickCheck(),onEvent:async()=>{if(when==='after_dispatch'){await delay(40);change(f,{action:'pause'});await m.gate('transport_event');}}})),e=>{
   assert.equal(e.response.actual_model_calls,0);assert.equal(e.response.simulated_model_calls,when==='preparation'?0:1);const wire=JSON.parse(fs.readFileSync(e.response.transport_record.record_ref)),stdin=fs.readFileSync(join(f.directory,'transport/app-server/stdin.raw.jsonl'),'utf8');assert.equal(stdin.includes('turn/start'),when==='after_dispatch');if(when==='after_dispatch'){assert.ok(e.response.outputBytes.length);assert.equal(wire.output_persisted,true);}return true;
  });
  change(f,{});await assert.rejects(m.gate('restored'));
 }finally{await m.dispose();}
});
