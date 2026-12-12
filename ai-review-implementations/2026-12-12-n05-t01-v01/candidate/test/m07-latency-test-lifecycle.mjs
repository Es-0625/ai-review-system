import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from './support/phase-observer.mjs';
// Latency tests only. Test cancellation is never an operational time budget.
import nodeTest from 'node:test';
import {AsyncLocalStorage} from 'node:async_hooks';
import {setTimeout as pause} from 'node:timers/promises';
import {syncBuiltinESMExports} from 'node:module';
import fs from 'node:fs';
import {resolve,relative,isAbsolute,join} from 'node:path';
const contexts=new AsyncLocalStorage(),ROOT=resolve(import.meta.dirname,'../..');
const METHODS=['writeFileSync','readFileSync','unlinkSync'],base=Object.fromEntries(METHODS.map(name=>[name,fs[name]])),faults=[];
let poisoned=null;
export const currentSignal=()=>contexts.getStore()?.controller.signal;
export function checkActive(){currentSignal()?.throwIfAborted();}
export function own(cleanup){
 const scope=contexts.getStore();let promise;
 const close=()=>promise??=Promise.resolve().then(()=>phaseAsync('cleanup.resource',cleanup));close.safely=()=>{close().catch(()=>{});};
 phaseEvent('cleanup.register',{scope_present:!!scope});
 if(scope){scope.cleanups.push(close);scope.controller.signal.addEventListener('abort',close.safely,{once:true});if(scope.controller.signal.aborted)close.safely();}
 return close;
}
export function ownMonitor(monitor){own(()=>monitor.dispose());return monitor;}
export function ownWorker(worker){
 const scope=contexts.getStore(),row={thread_id:worker.threadId,created_ms:performance.now(),exit_ms:null,exit_code:null};
 if(scope){scope.workers.push(row);worker.once('exit',code=>{row.exit_ms=performance.now();row.exit_code=code;});}
 own(()=>phaseAsync('worker.terminate',()=>worker.terminate()));return worker;
}
// Staged T01 uses the very same owner as the native test, including preparation.
// quiesce() covers resources only; the staged caller also waits for its pending body.
export function ownedScope(){
 const scope=contexts.getStore();if(!scope)throw new Error('Owned latency context required');
 return {signal:scope.controller.signal,abort:reason=>scope.controller.abort(reason),
  async quiesce(){let seen=-1;while(seen!==scope.cleanups.length){seen=scope.cleanups.length;const rows=await Promise.allSettled(scope.cleanups.map(close=>close()));const bad=rows.find(r=>r.status==='rejected');if(bad)throw bad.reason;}},
  poison:error=>{poisoned=error;},
  snapshot:()=>({pid:process.pid,resources:scope.cleanups.length,workers:structuredClone(scope.workers)})};
}
export default function latencyTest(name,options,body){
 if(typeof options==='function'){body=options;options={};}
 return nodeTest(name,options,async t=>phaseContext(name,async()=>{
  phaseEvent('test.enter',{timeout_ms:options.timeout??null});
  if(poisoned)throw new Error('Prior latency test did not quiesce; refusing another body: '+poisoned.message);
  const scope={controller:new AbortController(),cleanups:[],workers:[]};
  const abort=()=>phaseContext(name,()=>{phaseEvent('test.signal_abort',{code:t.signal.reason?.code,cleanup_count:scope.cleanups.length});return scope.controller.abort(t.signal.reason??new Error('Local test cancelled'));});t.signal.addEventListener('abort',abort,{once:true});
  let settled;const operation=contexts.run(scope,()=>Promise.resolve().then(()=>phaseAsync('test.body',()=>body(t),{timeout_ms:options.timeout??null})));settled=operation.then(()=>{},()=>{});
  t.after(async()=>phaseContext(name,()=>phaseAsync('test.cleanup',async()=>{
   phaseEvent('test.cleanup_enter',{cleanup_count:scope.cleanups.length});
   scope.controller.abort(new Error('Local latency test cleanup'));let timer;
   try{
    // Resource disposal makes pending gates settle. Wait for the body as well:
    // a node:test timeout alone does not stop its old finally from running.
    await Promise.race([(async()=>{await settled;const results=await Promise.allSettled(scope.cleanups.map(close=>close()));const bad=results.find(r=>r.status==='rejected');if(bad)throw bad.reason;})(),new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error('Local test cleanup/quiescence guard exceeded 5000ms')),5000);})]);
   }catch(error){poisoned=error;throw error;}finally{clearTimeout(timer);t.signal.removeEventListener('abort',abort);phaseEvent('test.cleanup_finally',{cleanup_count:scope.cleanups.length});}
  })));
  return operation;
 }));
}
const inside=(root,file)=>{const path=relative(root,file);return path===''||!path.startsWith('..')&&!isAbsolute(path);};
const dispatch=Object.fromEntries(METHODS.map(name=>[name,function(path,...args){
 const file=typeof path==='string'?resolve(path):null;
 const fault=file&&[...faults].reverse().find(row=>row.handlers[name]&&inside(row.root,file));
 return fault?fault.handlers[name](base[name],path,...args):base[name](path,...args);
}]));
function refresh(){for(const name of METHODS)fs[name]=faults.some(row=>row.handlers[name])?dispatch[name]:base[name];syncBuiltinESMExports();}
export function fsFault(directory,handlers,{signal=currentSignal()}={}){
 checkActive();signal?.throwIfAborted();const root=resolve(directory);
 if(!inside(join(ROOT,'records'),root))throw new Error('Latency fault must stay inside an explicit local records fixture');
 if(!Object.keys(handlers).length||Object.keys(handlers).some(name=>!METHODS.includes(name)||typeof handlers[name]!=='function'))throw new Error('Unsupported latency filesystem fault');
 const row={root,handlers};faults.push(row);refresh();let active=true;
 const restore=()=>{if(!active)return;active=false;faults.splice(faults.indexOf(row),1);signal?.removeEventListener('abort',restore);refresh();};
 signal?.addEventListener('abort',restore,{once:true});own(restore);return restore;
}
export async function observe(predicate,{signal=currentSignal(),timeout=10000,label='local observation'}={}){
 const deadline=performance.now()+timeout;
 for(;;){signal?.throwIfAborted();const value=predicate();if(value)return value;if(performance.now()>=deadline)throw new Error('Local test observation guard exceeded: '+label);await pause(5,undefined,{signal});}
}
