import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from './support/phase-observer.mjs';
import test from './support/phase-native-test.mjs';
import assert from 'node:assert/strict';
import {Worker} from 'node:worker_threads';
import {performance} from 'node:perf_hooks';
import {TransportError} from '../transport/codex.mjs';
import {sha256} from '../src/artifacts.mjs';
import {fixture,api,ROOT,fs,join,resolve,pathToFileURL,delay} from './m07-latency-fixtures.mjs';
let sequence=0;
async function heldMonitor(f,mode='invalid'){
 const shared=new SharedArrayBuffer(8),state=new Int32Array(shared),worker=phaseMakeWorker(()=>new Worker(new URL('./support/latency-track-worker.mjs',import.meta.url),{workerData:{state:shared,mode}}));
 const key='__latency_track_test_worker_'+(++sequence);globalThis[key]=worker;
 let source=fs.readFileSync(join(ROOT,'candidate/controller-latency-v01/monitor.mjs'),'utf8').replace("import {newVerifier} from './worker-host.mjs';",`const newVerifier=()=>globalThis[${JSON.stringify(key)}];`);
 source=source.replace(/from '([^']+)'/g,(all,path)=>path.startsWith('.')?`from '${pathToFileURL(resolve(ROOT,'candidate/controller-latency-v01',path)).href}'`:all);
 const module=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
 const monitor=module.monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store});delete globalThis[key];
 return {monitor,state,release:()=>Atomics.store(state,1,1)};
}
async function periodicReady(state){const start=performance.now();while(!Atomics.load(state,0)){assert.ok(performance.now()-start<10000,'Local test deadline: real periodic checker must reach reply barrier');await delay(5);}}
const usage={input_tokens:11,output_tokens:7,total_tokens:18};
for(const rejected of [false,true])test('latency QUALITY01 track preserves '+(rejected?'original TransportError response':'fulfilled response')+' when pending Worker verification fails',{timeout:15000},async()=>{
 const f=fixture(),{monitor:m,state,release}=await heldMonitor(f),response={outputBytes:Buffer.from('Authored raw bytes, not a model result'),transport_record:f.store.append('synthetic-unit-wire',{origin:'synthetic_unit_only',dispatch_count:1}),simulated_model_calls:1,usage};
 const original=new TransportError('Synthetic original transport error',{origin:'synthetic_unit_record'},response);original.status='unavailable';original.code='SYNTHETIC_TRANSPORT';let caught;
 try{
  await m.gate('before_track');try{await m.track(async()=>{await periodicReady(state);setTimeout(release,0);if(rejected)throw original;return response;});}catch(error){caught=error;}
  f.store.append('track-settlement-test',{operation:rejected?'rejected':'fulfilled',response_retained:caught?.response===response,original_error_retained:caught?.operation_error===original,verification_status:caught?.verification_error?.status,monitor_status:m.audit().status});
  assert.ok(caught);assert.equal(caught.response,response);assert.equal(caught.response.outputBytes,response.outputBytes);assert.equal(caught.usage,usage);assert.equal(caught.operation_outcome,rejected?'rejected':'fulfilled');assert.equal(caught.operation_error,rejected?original:null);assert.equal(caught.verification_error.status,'failed');assert.equal(caught.status,'failed');assert.equal(m.audit().status,'failed');await assert.rejects(m.gate('must_remain_blocked'));
 }finally{release();await m.dispose();}
});
test('latency QUALITY01 successful track still waits for existing periodic drain and reports separate measurement boundaries',{timeout:15000},async()=>{
 const f=fixture(),{monitor:m,state,release}=await heldMonitor(f,'valid');let operationEnd=null,settled=false,releasedAt=null;const response={outputBytes:Buffer.from('synthetic local I/O')};
 try{
  await m.gate('before_track');const start=performance.now(),pending=m.track(async()=>{await periodicReady(state);operationEnd=performance.now();return response;});pending.then(()=>{settled=true;},()=>{settled=true;});
  await periodicReady(state);await delay(30);assert.equal(settled,false,'Transport settlement must not skip an existing worker drain');releasedAt=performance.now();release();assert.equal(await pending,response);const end=performance.now();
  const row={track_start_ms:start,operation_end_ms:operationEnd,track_end_ms:end,track_elapsed_ms:end-start,track_drain_ms:end-operationEnd,worker_released_ms:releasedAt,scope:'local synthetic unit; not fixed L01 measurement'};f.store.append('track-drain-boundaries',row);assert.ok(end>=releasedAt);assert.ok(row.track_drain_ms>=releasedAt-operationEnd);assert.equal(m.interrupted,false);
 }finally{release();await m.dispose();}
});

for(const config of [
 {label:'fulfilled_one_worker_failed',rejected:false,count:1,stop:'invalid',expected:'failed'},
 {label:'transport_error_one_worker_failed',rejected:true,count:1,stop:'invalid',expected:'failed'},
 {label:'known_transport_failure_then_cancel',rejected:true,count:1,stop:'cancel',expected:'failed'},
 {label:'known_zero_then_cancel',rejected:false,count:0,stop:'cancel',expected:'unavailable'},
 {label:'unknown_count_then_cancel',rejected:true,count:null,stop:'cancel',expected:'unavailable',originalStatus:'unavailable'}
])test('latency QUALITY01 real provider and N05 retain raw usage and accounting for '+config.label,{timeout:20000},async()=>{
 const f=fixture(),ac=new AbortController();f.options.signal=ac.signal;const {monitor:m,state,release}=await heldMonitor(f,config.stop==='invalid'?'invalid':'valid'),source=f.plan.base.sources[0],n=await api('transport-latency-v01/n05.mjs'),provider=await api('controller-latency-v01/provider.mjs');let observedResponse=null,original=null,invocations=0;
 const bytes=fs.readFileSync(join(ROOT,'plan-v05/samples',source.source_id+'.meaning.json'));
 const base=n.createN05Transport({executionMode:'simulation',artifactDirectory:join(f.directory,'transport'),workingDirectory:f.directory,runner:async args=>{
  await args.beforeDispatch();args.finalCheck();if(config.count===1)await args.onEvent({type:'turn_started',dispatch_count:1});await periodicReady(state);
  return {outputBytes:bytes,usage,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:config.count,turn_start_acknowledged_count:config.count,terminal_event_observed:config.count!==null,start_uncertain:config.count===null,output_present:true,output_sha256:sha256(bytes),automatic_retries:0}};
 }});
 const transport={kind:base.kind,invoke:async args=>{
  invocations++;observedResponse=await base.invoke(args);setTimeout(()=>config.stop==='cancel'?ac.abort('Synthetic local cancellation after settled transport'):release(),0);
  if(config.rejected){original=new TransportError('Synthetic original transport error with durable raw',observedResponse,observedResponse);original.code='SYNTHETIC_TRANSPORT';original.status=config.originalStatus??'failed';throw original;}return observedResponse;
 }};
 try{
  const result=await provider.evaluateControllerSource({source,plan:f.plan.base,executionMode:'simulation',transport,directory:join(f.directory,'meaning'),roots:[ROOT],monitor:m});
  f.store.append('integrated-track-settlement-observation',{config,result,observed_response:{transport_record:observedResponse?.transport_record,bytes:observedResponse?.outputBytes?.length,sha256:observedResponse?.outputBytes&&sha256(observedResponse.outputBytes),usage:observedResponse?.usage,simulated_model_calls:observedResponse?.simulated_model_calls},invocations,monitor_audit:m.audit()});
  assert.ok(result.evidence.raw_response);assert.deepEqual(fs.readFileSync(result.evidence.raw_response.record_ref),bytes);assert.deepEqual(result.evidence.transport_record,observedResponse.transport_record);assert.deepEqual(result.usage,usage);assert.equal(result.simulated_model_calls,config.count);assert.equal(result.actual_model_calls,0);assert.equal(result.transport_terminal_unknown,config.count===null);assert.equal(result.validity,config.expected);assert.equal(result.status,config.stop==='cancel'?'cancelled':'on_hold');assert.equal(result.assessment,null);assert.equal(result.scoped_decisions,null);assert.equal(result.evidence.validation,null);assert.equal(invocations,1);
  assert.equal(result.transport_settlement.status,config.rejected?'rejected':'fulfilled');assert.equal(result.verification_failure.status,config.stop==='invalid'?'failed':'unavailable');if(config.rejected){assert.equal(result.transport_settlement.error.code,'SYNTHETIC_TRANSPORT');assert.match(result.errors.join(' | '),/Synthetic original transport error/);}
  const persisted=JSON.parse(fs.readFileSync(result.failure.record_ref));assert.deepEqual(persisted.evidence.raw_response,result.evidence.raw_response);assert.deepEqual(persisted.usage,usage);assert.deepEqual(persisted.transport_settlement,result.transport_settlement);assert.deepEqual(persisted.verification_failure,result.verification_failure);await assert.rejects(m.gate('no_adoption_after_settlement'));
 }finally{release();await m.dispose();}
});
