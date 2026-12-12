// Authored scheduling only. The Worker always runs the real pure checker.
import assert from 'node:assert/strict';
import {Worker} from 'node:worker_threads';
import {phaseMakeWorker,phaseEvent} from './phase-observer.mjs';
import {own,ownWorker,ownMonitor,checkActive,observe,currentSignal} from '../m07-latency-test-lifecycle.mjs';
import {ROOT,fs,join,resolve,pathToFileURL} from '../m07-latency-fixtures.mjs';
let sequence=0;
export async function heldMonitor(f,mode='invalid',{armed=true}={}){
 checkActive();f.options.signal?.throwIfAborted();
 const state=new Int32Array(new SharedArrayBuffer(16));Atomics.store(state,2,armed?1:0);
 const worker=ownWorker(phaseMakeWorker(()=>new Worker(new URL('./latency-track-worker.mjs',import.meta.url),{workerData:{state:state.buffer,mode}})));
 const release=()=>{Atomics.store(state,1,1);phaseEvent('track_fixture.release');};own(release);
 const key='__latency_track_test_worker_'+(++sequence);globalThis[key]=worker;let monitor;
 try{
  let source=fs.readFileSync(join(ROOT,'candidate/controller-latency-v01/monitor.mjs'),'utf8').replace("import {newVerifier} from './worker-host.mjs';",`const newVerifier=()=>globalThis[${JSON.stringify(key)}];`);
  source=source.replace(/from '([^']+)'/g,(all,path)=>path.startsWith('.')?`from '${pathToFileURL(resolve(ROOT,'candidate/controller-latency-v01',path)).href}'`:all);
  const module=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));checkActive();
  monitor=ownMonitor(module.monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store}));
  own(async()=>{release();await monitor.dispose();await worker.terminate();assert.equal(worker.threadId,-1);f.store.append('track-fixture-cleanup',{worker_thread_id:worker.threadId,monitor_aborted:monitor.signal.aborted,actual_model_calls:0});});
  return {monitor,state,worker,release,arm:()=>{checkActive();Atomics.store(state,2,1);phaseEvent('track_fixture.arm');}};
 }catch(error){release();await monitor?.dispose();await worker.terminate();throw error;}
 finally{delete globalThis[key];}
}
export const periodicReady=state=>observe(()=>Atomics.load(state,0),{label:'armed real periodic checker reply barrier'});
export function afterTurn(fn){checkActive();const signal=currentSignal(),timer=setTimeout(()=>{if(!signal?.aborted)fn();},0);return own(()=>clearTimeout(timer));}
