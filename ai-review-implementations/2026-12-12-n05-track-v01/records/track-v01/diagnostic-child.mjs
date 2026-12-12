import fs from 'node:fs';
import assert from 'node:assert/strict';
import nodeTest from 'node:test';
import {Worker} from 'node:worker_threads';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {performance} from 'node:perf_hooks';
const [root,kind,out]=process.argv.slice(2),load=p=>import(pathToFileURL(join(root,p))),events=[];
const event=(name,extra={})=>events.push({name,t_ms:performance.now(),...extra});
const delay=ms=>new Promise(r=>setTimeout(r,ms));
async function until(fn){const start=performance.now();while(!fn()){if(performance.now()-start>10000)throw new Error('Diagnostic observation guard');await delay(5);}}
const {fixture}=await load('candidate/test/m07-latency-fixtures.mjs'),{candidateSnapshot}=await load('candidate/evaluation/preflight.mjs');
const before=candidateSnapshot().sha256,f=fixture(),ac=new AbortController();f.options.signal=ac.signal;
const state=new Int32Array(new SharedArrayBuffer(8));
const worker=new Worker(pathToFileURL(join(root,'candidate/test/support/latency-track-worker.mjs')),{workerData:{state:state.buffer,mode:'valid'}});worker.once('exit',code=>event('worker_exit',{code}));
const key='__track_diagnostic_worker';globalThis[key]=worker;
let source=fs.readFileSync(join(root,'candidate/controller-latency-v01/monitor.mjs'),'utf8').replace("import {newVerifier} from './worker-host.mjs';",`const newVerifier=()=>globalThis[${JSON.stringify(key)}];`);
source=source.replace(/from '([^']+)'/g,(all,p)=>p.startsWith('.')?`from '${pathToFileURL(resolve(root,'candidate/controller-latency-v01',p)).href}'`:all);
const {monitorFor}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const m=monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store});delete globalThis[key];
let pending,settled=false,gateEntered=false,dispatches=0,observed=null;
await m.gate('before_track');event('initial_gate_passed');
function begin(){
 pending=m.track(async()=>{event('transport_entered');await until(()=>Atomics.load(state,0));event('periodic_reply_held');gateEntered=true;event('required_gate_entered');try{await m.gate('before_actual_dispatch');dispatches++;event('dispatch');}finally{event('body_finally');}});
 pending.then(()=>{settled=true;},()=>{settled=true;});return pending;
}
async function finish(){event('external_diagnostic_cleanup');ac.abort('Diagnostic cleanup after observation');Atomics.store(state,1,1);await m.dispose();await worker.terminate();await pending?.catch(()=>{});event('cleanup_complete',{worker_thread_id:worker.threadId,settled});}
function save(){const after=candidateSnapshot().sha256;fs.writeFileSync(join(out,'observation.json'),JSON.stringify({kind,candidate_sha256:before,candidate_sha256_after:after,observed,events,dispatches,worker_thread_id:worker.threadId,actual_model_calls:0,actual_environment_or_transport_probes:0,historical_failure_cause_proven:false},null,2)+'\n',{flag:'wx'});}
if(kind==='H1'){
 try{begin();await until(()=>gateEntered);await delay(100);observed={periodic_reply_held:Atomics.load(state,0)===1,required_gate_pending:!settled,release_not_scheduled:true,monitor_aborted:m.signal.aborted,worker_alive:worker.threadId>0,dispatches};assert.equal(observed.required_gate_pending,true);assert.equal(observed.monitor_aborted,false);assert.equal(dispatches,0);event('cycle_observed');}
 finally{await finish();save();}
 assert.equal(worker.threadId,-1);assert.equal(settled,true);
}else if(kind==='H2'){
 nodeTest('intentional native timeout exposes unowned held Worker',{timeout:3000},async t=>{
  t.signal.addEventListener('abort',()=>event('native_timeout_abort'),{once:true});
  t.after(async()=>{await delay(100);observed={native_signal_aborted:t.signal.aborted,required_gate_entered:gateEntered,body_pending:!settled,monitor_aborted:m.signal.aborted,worker_alive:worker.threadId>0,dispatches};event('post_timeout_observation',observed);try{assert.equal(observed.native_signal_aborted,true);assert.equal(observed.required_gate_entered,true);assert.equal(observed.body_pending,true);assert.equal(observed.monitor_aborted,false);assert.equal(observed.worker_alive,true);}finally{await finish();save();}});
  return begin();
 });
}else{await finish();throw new Error('Unknown diagnostic');}
