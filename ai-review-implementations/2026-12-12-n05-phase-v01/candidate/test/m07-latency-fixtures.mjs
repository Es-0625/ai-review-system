import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from './support/phase-observer.mjs';
// Explicitly authored local fixtures. No fixture is user consent or live evidence.
import fs from 'node:fs';
import {join,resolve,dirname} from 'node:path';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
import {Worker} from 'node:worker_threads';
import {checkActive,currentSignal,ownMonitor,ownWorker} from './m07-latency-test-lifecycle.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {loadLive18Plan} from '../controller-v06/plan.mjs';
import {currentBindings} from '../controller-v06/conditions.mjs';
import {readPath,jsonBytes,ArtifactStore} from '../src/artifacts.mjs';
export {fs,join,resolve,dirname,pathToFileURL,readPath,jsonBytes,ArtifactStore,candidateSnapshot};
export const ROOT=resolve(import.meta.dirname,'../..');
export const ORIGIN='authored_synthetic_latency_fixture_not_authority';
export const delay=ms=>new Promise(r=>setTimeout(r,ms));
export async function api(path){checkActive();const file=join(ROOT,'candidate',path);assert.ok(fs.existsSync(file),'Missing latency implementation '+path);const module=await import(pathToFileURL(file));checkActive();return path==='controller-latency-v01/monitor.mjs'?{...module,monitorFor:args=>ownMonitor(module.monitorFor(args))}:module;}
function fixturePhaseBody(){
 checkActive();
 const base=join(ROOT,'records/live-connection-v01/latency-tests');fs.mkdirSync(base,{recursive:true});const directory=fs.mkdtempSync(join(base,'case-'));
 const plan=loadLive18Plan(),code=candidateSnapshot().sha256,store=new ArtifactStore(directory);
 const requestRef=store.writeBytes('synthetic-local-request','Local synthetic test only; no model, probe, authentication or network permission.','md');
 store.append('synthetic-origin',{origin:ORIGIN,actual_model_calls:0});
 const controlFile=join(directory,'control.json'),control={schema_version:'N05-M07-LIVE18-CONTROL-0.6',action:'none',authorized:true,revision:1,plan_sha256:plan.plan_sha256,candidate_sha256:code,directory,request:requestRef};fs.writeFileSync(controlFile,jsonBytes(control));
 const options={executionMode:'simulation',directory,controlFile,requestRef,batchId:'EP01',signal:currentSignal(),transportFactory:()=>{throw new Error('Fixture transport not provided');}};
 const binding=currentBindings(options,plan,code);
 return {plan,directory,store,controlFile,control,options,binding};
}
export function change(f,patch){fs.writeFileSync(f.controlFile,jsonBytes({...f.control,...patch}));}
export async function monitorFixture(f,mode='normal'){
 await api('controller-latency-v01/monitor.mjs');
 const file='candidate/controller-latency-v01/monitor.mjs';let source=fs.readFileSync(join(ROOT,file),'utf8');
 const state=new Int32Array(new SharedArrayBuffer(16)),worker=ownWorker(new Worker(pathToFileURL(join(ROOT,'candidate/test/support/latency-worker.mjs')),{workerData:{mode,state:state.buffer}})),key='__latency_fixture_worker_'+f.directory;
 globalThis[key]=worker;source=source.replace("import {newVerifier} from './worker-host.mjs';",`const newVerifier=()=>globalThis[${JSON.stringify(key)}];`);
 source=source.replace(/from '([^']+)'/g,(all,s)=>s.startsWith('.')?`from '${pathToFileURL(resolve(ROOT,dirname(file),s)).href}'`:all);
 try{const module=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));checkActive();const m=ownMonitor(module.monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store}));m.testing={worker,state,release:()=>Atomics.store(state,2,1)};if(mode==='messageerror')setImmediate(()=>worker.emit('messageerror',new Error('Synthetic deserialization failure')));return m;}catch(error){await worker.terminate();throw error;}finally{delete globalThis[key];}
}

export function fixture(...args){return phaseSync('fixture.create',()=>fixturePhaseBody(...args),{});}
