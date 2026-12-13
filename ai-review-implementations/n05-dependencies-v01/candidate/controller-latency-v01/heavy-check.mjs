import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '../observability/phase-observer.mjs';
// Pure inspection only. The fixed imports intentionally retain every old code,
// plan, proof, permission and environment validator. No runtime is invoked here.
import {performance} from 'node:perf_hooks';
import {isDeepStrictEqual as equal} from 'node:util';
import {checkCurrent,currentBindings} from '../controller-v06/conditions.mjs';
import {loadLive18Plan,requireValue} from '../controller-v06/plan.mjs';
import {inspectJob,jobTuple,optionsFromTuple,VERSION} from './job.mjs';
let fixedPlan; // Same immutable plan object as the old monitor; never caches a check result.
function performJobPhaseBody(input){
 const started=performance.now(),job=structuredClone(input);
 let status='passed',error=null,value=null;
 try{
  inspectJob(job);const options=optionsFromTuple(job.tuple),plan=fixedPlan??=loadLive18Plan(),binding=currentBindings(options,plan,job.tuple.candidate_sha256);
  requireValue(equal(jobTuple(options,binding),job.tuple),'Worker immutable bindings differ');
  const environment=checkCurrent(options,plan,job.tuple.candidate_sha256,{full:job.inspection_kind==='required'});
  value={plan:job.checkpoint==='initial_preparation'?plan:null,environment};
 }catch(e){status=e.status==='unavailable'||e.code==='ENOENT'?'unavailable':'failed';error={message:String(e.message),status,code:e.code??null};}
 const ended=performance.now();return {schema_version:VERSION,generation:job.generation,checkpoint:job.checkpoint,inspection_kind:job.inspection_kind,tuple:job.tuple,tuple_sha256:job.tuple_sha256,status,error,value,timing:{start_ms:started,end_ms:ended,elapsed_ms:ended-started}};
}

export function performJob(input){return phaseSync('worker.perform',()=>performJobPhaseBody(input),{generation:input.generation,checkpoint:input.checkpoint,inspection_kind:input.inspection_kind});}
