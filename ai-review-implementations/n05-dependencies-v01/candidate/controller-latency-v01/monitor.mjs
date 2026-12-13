import {throwIfCancelled} from './cancellation.mjs';
import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '../observability/phase-observer.mjs';
import {performance} from 'node:perf_hooks';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact,EvidenceError} from '../src/artifacts.mjs';
import {statusOf} from '../v05/diagnostics.mjs';
import {inspectControl} from '../controller-v06/conditions.mjs';
import {ROOT} from '../controller-v06/plan.mjs';
import {newVerifier} from './worker-host.mjs';
import {VERSION,closed,jobTuple,tupleHash} from './job.mjs';
const CADENCE_MS=25; // Observation cadence, never an operational timeout.
function trackedVerificationFailure(outcome,verification){
 const original=outcome.status==='rejected'?outcome.reason:null;
 const response=outcome.status==='fulfilled'?outcome.value:original?.response??null;
 const status=verification.status==='failed'||outcome.status==='rejected'&&statusOf(original)==='failed'?'failed':'unavailable';
 const error=new EvidenceError(original?.message??verification.message,status,'TRACK_VERIFICATION_FAILED');error.name='TrackVerificationError';
 // A drain/control error is distinct from the already settled operation. Keep
 // the existing TransportError.response evidence contract without mutating the
 // original error, the response, or the monitor's shared latched failure.
 Object.assign(error,{operation_outcome:outcome.status,operation_error:original,verification_error:verification,response,cause:original??verification,record:original?.record??null,outputBytes:response?.outputBytes??original?.outputBytes??null,transport:response?.transport??original?.transport??null,usage:response?.usage??original?.usage??null,errors:[...new Set([...(original?.errors??[]),...(original?.preparation_errors??[]),...(outcome.status==='rejected'?[String(original?.message??original)]:[]),verification.message])],diagnostics:original?.diagnostics??[]});
 return error;
}
export function monitorFor({options,plan,binding,store}){
 throwIfCancelled(options.signal);
 const immutableOptions={...options},immutableBinding=structuredClone(binding),tuple=jobTuple(options,binding),aborter=new AbortController();
 const generations=[],mainSections=[],waiters=new Set();
 let failure=null,stopAction=null,disposed=false,flight=null,generation=0,requiredBusy=false,active=0,fastTimer=null,heavyTimer=null,lastValue=null,maxInFlight=0,maxPending=0;
 const measured=(stage,fn)=>{const start_ms=performance.now();try{return fn();}finally{const end_ms=performance.now();mainSections.push({stage,start_ms,end_ms,elapsed_ms:end_ms-start_ms});}};
 const worker=measured('worker_creation',()=>newVerifier());
 function latch(error){
  phaseEvent('monitor.latch',{status:error?.status??'unavailable',waiters:waiters.size,inflight:!!flight,disposed});
  const next=error instanceof Error?error:new EvidenceError(String(error),'unavailable');next.status??='unavailable';
  if(!failure||failure.status!=='failed'&&next.status==='failed')failure=next;
  aborter.abort(failure);for(const reject of [...waiters])reject(failure);clearTimeout(heavyTimer);heavyTimer=null;return failure;
 }
 function fast(){return measured('quick_check',()=>{
  if(options.signal?.aborted){stopAction='cancel';throw latch(new EvidenceError('Explicit cancellation','unavailable'));}
  if(failure)throw failure;if(disposed)throw latch(new EvidenceError('Monitor disposed','unavailable'));
  try{
   const observed=inspectControl({...immutableOptions,plan,codeHash:immutableBinding.candidate_sha256});
   if(observed.control.action!=='none'||!observed.control.authorized){stopAction=observed.control.action;throw new EvidenceError('Current control stops execution: '+(observed.control.authorized?stopAction:'revoked'),'unavailable');}
   if(!equal(observed.ref,immutableBinding.control))throw new EvidenceError('Control bytes changed after binding','unavailable');
   if(immutableBinding.permission)readArtifact(immutableBinding.permission,{roots:[ROOT]});
   return true;
  }catch(error){throw latch(error);}
 });}
 const externalAbort=()=>{phaseEvent('monitor.external_abort');stopAction='cancel';latch(new EvidenceError('Explicit cancellation','unavailable'));};
 options.signal?.addEventListener('abort',externalAbort,{once:true});if(options.signal?.aborted)externalAbort();
 function scheduleFast(){if(disposed||failure||fastTimer)return;fastTimer=setTimeout(()=>{fastTimer=null;try{fast();}catch{}scheduleFast();},CADENCE_MS);}
 function waitFor(promise){
  if(failure||disposed)return Promise.reject(failure??new EvidenceError('Monitor disposed','unavailable'));
  return new Promise((resolve,reject)=>{let settled=false;const finish=(fn,v)=>{if(settled)return;settled=true;waiters.delete(detach);fn(v);};const detach=e=>finish(reject,e);waiters.add(detach);promise.then(v=>finish(resolve,v),e=>finish(reject,e));});
 }
 function record(row){generations.push(row);try{store?.append('latency-worker-check',row);}catch(error){throw latch(error);}}
 worker.on('message',reply=>{
  phaseEvent('monitor.reply',{worker_thread_id:worker.threadId,generation:reply?.generation,checkpoint:reply?.checkpoint,inspection_kind:reply?.inspection_kind,status:reply?.status});
  const current=flight;
  if(!current){if(!disposed&&!failure)latch(new EvidenceError('Unsolicited worker result'));return;}
  flight=null;
  try{
   const matched=closed(reply,['schema_version','generation','checkpoint','inspection_kind','tuple','tuple_sha256','status','error','value','timing'])&&reply.schema_version===VERSION&&reply.generation===current.job.generation&&reply.checkpoint===current.job.checkpoint&&reply.inspection_kind===current.job.inspection_kind&&equal(reply.tuple,current.job.tuple)&&reply.tuple_sha256===current.job.tuple_sha256&&tupleHash(reply.tuple)===reply.tuple_sha256&&['passed','failed','unavailable'].includes(reply.status)&&reply.timing&&Number.isFinite(reply.timing.start_ms)&&Number.isFinite(reply.timing.end_ms)&&Number.isFinite(reply.timing.elapsed_ms)&&reply.timing.end_ms>=reply.timing.start_ms&&reply.timing.elapsed_ms===reply.timing.end_ms-reply.timing.start_ms;
   if(!matched)throw new EvidenceError('Worker result has malformed or stale generation/bindings');
   if(reply.status!=='passed')throw Object.assign(new EvidenceError(reply.error?.message??'Worker verification failed',reply.status),{code:reply.error?.code});
   if(reply.error!==null||!reply.value||!closed(reply.value,['plan','environment']))throw new EvidenceError('Malformed passed worker payload');
   fast(); // Includes a latched halt; late success is never adopted.
   lastValue=reply.value;record({generation:reply.generation,checkpoint:reply.checkpoint,inspection_kind:reply.inspection_kind,tuple_sha256:reply.tuple_sha256,status:'passed',worker_timing:reply.timing});current.resolve(reply.value);
  }catch(error){const failed=latch(error);try{record({generation:current.job.generation,checkpoint:current.job.checkpoint,inspection_kind:current.job.inspection_kind,tuple_sha256:current.job.tuple_sha256,status:failed.status,error:failed.message,late:disposed||aborter.signal.aborted});}catch{}current.reject(failed);}
  scheduleHeavy();
 });
 const workerFailure=error=>{const e=latch(new EvidenceError('Worker lifecycle failure: '+String(error.message??error),'unavailable'));if(flight){flight.reject(e);flight=null;}};
 worker.on('error',workerFailure);worker.on('messageerror',workerFailure);worker.on('exit',code=>{if(!disposed)workerFailure(new Error('Unexpected exit '+code));});
 function issue(checkpoint,inspection_kind){
  phaseEvent('monitor.issue',{worker_thread_id:worker.threadId,generation:generation+1,checkpoint,inspection_kind});
  fast();if(flight)throw latch(new EvidenceError('Heavy verification already in flight','unavailable'));
  const job={schema_version:VERSION,generation:++generation,checkpoint,inspection_kind,tuple:structuredClone(tuple),tuple_sha256:tupleHash(tuple)};
  let resolve,reject;const promise=new Promise((r,j)=>{resolve=r;reject=j;});promise.catch(()=>{});flight={job,promise,resolve,reject};maxInFlight=Math.max(maxInFlight,1);
  try{measured('worker_post',()=>worker.postMessage(job));}catch(error){flight=null;reject(latch(error));}
  return promise;
 }
 function scheduleHeavy(){
  if(disposed||failure||active===0||flight||requiredBusy||heavyTimer)return;
  heavyTimer=setTimeout(()=>{heavyTimer=null;if(disposed||failure||active===0||requiredBusy)return;try{issue('inflight','periodic').catch(()=>{});}catch(error){latch(error);}},CADENCE_MS);
 }
 async function gatePhaseBody(checkpoint){
  fast();if(checkpoint==='inflight')throw latch(new EvidenceError('Reserved periodic checkpoint cannot be a required gate'));
  if(requiredBusy)throw latch(new EvidenceError('Concurrent required gate refused; bounded pending verification','unavailable'));
  requiredBusy=true;maxPending=Math.max(maxPending,1);clearTimeout(heavyTimer);heavyTimer=null;
  try{if(flight)await waitFor(flight.promise);fast();await waitFor(issue(checkpoint,'required'));fast();return true;}finally{requiredBusy=false;scheduleHeavy();}
 }
 async function trackPhaseBody(invoke){
  active++;scheduleHeavy();let outcome;
  try{outcome={status:'fulfilled',value:await invoke()};}catch(reason){outcome={status:'rejected',reason};}
  active--;clearTimeout(heavyTimer);heavyTimer=null;let verification=failure;
  // The measured track still includes the same pending periodic drain. Stop
  // detaches its wait promptly, while late Worker settlement stays consumed.
  if(flight&&!verification&&!disposed)try{await waitFor(flight.promise);}catch(error){verification=error;}
  verification=failure??verification;
  if(verification)throw trackedVerificationFailure(outcome,verification);
  if(outcome.status==='rejected')throw outcome.reason;
  return outcome.value;
 }
 async function disposePhaseBody(){
  if(disposed)return;disposed=true;clearTimeout(fastTimer);clearTimeout(heavyTimer);options.signal?.removeEventListener('abort',externalAbort);
  const error=latch(new EvidenceError('Monitor disposed','unavailable'));if(flight){flight.reject(error);flight=null;}
  // terminate() is cleanup only. All late settlements are already consumed.
  try{await phaseAsync('worker.terminate',()=>worker.terminate());}catch{}
 }

 async function gate(...args){return phaseAsync('monitor.gate',()=>gatePhaseBody(...args),{checkpoint:args[0]});}
 async function track(...args){return phaseAsync('monitor.track',()=>trackPhaseBody(...args),{});}
 async function dispose(...args){return phaseAsync('monitor.dispose',()=>disposePhaseBody(...args),{});}
 scheduleFast();
 return {signal:aborter.signal,gate,quickCheck:fast,track,dispose,get interrupted(){return !!failure;},get value(){return lastValue;},terminal(){return options.signal?.aborted||stopAction==='cancel'?'cancelled':'on_hold';},audit(){return structuredClone({schema_version:'N05-M07-LATENCY-MONITOR-AUDIT-0.1',generations,main_sections:mainSections,max_in_flight:maxInFlight,max_pending_required:maxPending,status:failure?.status??'passed'});}};
}
