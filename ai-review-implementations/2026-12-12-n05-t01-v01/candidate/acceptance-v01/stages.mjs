// Local test acceptance only. No model dispatch, user deadline or full proof.
import {performance} from 'node:perf_hooks';
export const LIMITS=Object.freeze({preparation:30000,verification:20000,cleanup:5000,native_case_watchdog:60000,external_case_containment:70000});
const errorText=e=>String(e?.message??e);
export async function runStages({owner,prepare,verify,limits=LIMITS,runId,caseId='T01',bindings={},record=()=>{}}){
 if(!owner?.signal||typeof runId!=='string'||!runId)throw new Error('Owner and run identity required');
 for(const key of ['preparation','verification','cleanup'])if(!(Number.isFinite(limits[key])&&limits[key]>0))throw new Error('Positive phase limits required');
 const events=[],pending=[];let seq=0,cleanupBegun=false;
 const report={schema_version:'N05-STAGED-CASE-0.1',run_id:runId,case_id:caseId,pid:process.pid,parent_pid:process.ppid,bindings,phases:{},events,errors:[],native_result:'not_collected_here',accepted:false};
 const emit=(event,phase,fields={})=>{const row={seq:++seq,run_id:runId,case_id:caseId,pid:process.pid,parent_pid:process.ppid,event,phase,t_ms:performance.now(),...fields};events.push(row);try{record(row);}catch(e){report.errors.push({code:'RECORD_UNAVAILABLE',message:errorText(e)});}};
 for(const name of ['preparation','verification','cleanup'])report.phases[name]={status:'not_run',start_ms:null,end_ms:null,elapsed_ms:null,limit_ms:limits[name],failure_detected_ms:null,cancellation_sent_ms:null,errors:[]};
 async function stage(name,fn,{cleanup=false}={}){
  const p=report.phases[name];p.start_ms=performance.now();emit('start',name);
  let timer,abortListener,ended=false;
  const operation=Promise.resolve().then(()=>{if(!cleanup)owner.signal.throwIfAborted();return fn();}).then(value=>{ended=true;p.end_ms=performance.now();p.elapsed_ms=p.end_ms-p.start_ms;emit('settled',name,{outcome:'returned'});return value;},error=>{ended=true;p.end_ms=performance.now();p.elapsed_ms=p.end_ms-p.start_ms;emit('settled',name,{outcome:'threw'});throw error;});
  pending.push(operation.then(()=>{},()=>{}));
  try{
   const value=await Promise.race([operation,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Object.assign(new Error(name+' deadline detected'),{code:'PHASE_DEADLINE'})),p.limit_ms);}),...(!cleanup?[new Promise((_,reject)=>{abortListener=()=>reject(Object.assign(new Error('Owner cancelled'),{code:'OWNER_CANCELLED'}));owner.signal.addEventListener('abort',abortListener,{once:true});if(owner.signal.aborted)abortListener();})]:[])]);
   if(p.elapsed_ms>p.limit_ms)throw Object.assign(new Error(name+' returned after limit'),{code:'ELAPSED_OVER_LIMIT'});
   if(!cleanup)owner.signal.throwIfAborted();
   p.status='passed';return {ok:true,value};
  }catch(error){
   p.failure_detected_ms=performance.now();p.status=error?.status==='unavailable'?'unavailable':cleanup&&!ended?'unavailable':'failed';
   p.errors.push({code:error?.code??'PHASE_ERROR',message:errorText(error)});emit('failure',name,{code:error?.code??'PHASE_ERROR'});
   if(!cleanup&&!owner.signal.aborted){p.cancellation_sent_ms=performance.now();owner.abort(error);emit('cancel_sent',name);}
   return {ok:false};
  }finally{clearTimeout(timer);if(abortListener)owner.signal.removeEventListener('abort',abortListener);emit('decision',name,{status:p.status});}
 }
 const prepared=await stage('preparation',prepare);
 if(prepared.ok&&!owner.signal.aborted){const verified=await stage('verification',()=>verify(prepared.value));report.verification_observed=verified.ok?verified.value??null:null;}
 cleanupBegun=true;const bodySettlements=[...pending];
 const cleanup=await stage('cleanup',async()=>{
  owner.abort(new Error('Normal staged cleanup'));
  // Disposal starts immediately and may unblock the pending body. Drain again
  // after the body settles to include resources registered during cancellation.
  await Promise.all([owner.quiesce(),...bodySettlements]);await owner.quiesce();
  const resources=owner.snapshot();
  if(!Array.isArray(resources?.workers)||!Number.isInteger(resources?.pid))throw Object.assign(new Error('Resource observation missing'),{status:'unavailable'});
  if(resources.workers.some(w=>!Number.isInteger(w.thread_id)||w.exit_ms===null))throw Object.assign(new Error('Observed Worker exit missing'),{status:'unavailable'});
  return resources;
 },{cleanup:true});
 if(!cleanup.ok)owner.poison(new Error('Staged cleanup not proven quiescent'));
 report.resources=cleanup.value??owner.snapshot();
 // A deadline is a known failure even if the body has not produced an end time.
 for(const p of Object.values(report.phases))if(p.end_ms!==null&&p.elapsed_ms>p.limit_ms&&p.status==='passed'){p.status='failed';p.errors.push({code:'ELAPSED_OVER_LIMIT',message:'Late return exceeded phase limit'});}
 const states=Object.values(report.phases).map(p=>p.status);
 report.status=states.includes('failed')?'failed':states.every(s=>s==='passed')&&!report.errors.length?'passed':'unavailable';
 report.accepted=report.status==='passed';report.cleanup_started=cleanupBegun;
 emit('case_decision',null,{status:report.status});
 if(report.errors.length){report.accepted=false;if(report.status==='passed')report.status='unavailable';}
 return structuredClone(report);
}
