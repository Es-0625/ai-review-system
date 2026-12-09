import {join,resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readPath} from '../src/artifacts.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {createControlMonitor} from '../evaluation/control-monitor.mjs';
import {runSchedule} from '../evaluation/controller.mjs';
import {readSavedComparison} from '../evaluation/comparison-cache.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {ROOT,requireValue,loadControllerPlan} from './plan.mjs';
import {preflightController,inspectControlFile,inspectLiveAuthorization,inspectLocalProof,inspectCurrentEnvironmentProof} from './preflight.mjs';
import {evaluateControllerSource} from './provider.mjs';
import {inspectControllerEvidence} from './evidence.mjs';
import {controllerReport,renderControllerReport} from './report.mjs';

function monitorFor({options,plan,roots,store,binding}){
 let last={action:'none',authorized:true},readinessFailure=null;
 const priority=()=>{
  if(options.signal?.aborted)return {...last,action:'cancel'};
  last=inspectControlFile({file:options.controlFile,plan,roots});return last;
 };
 const readiness=full=>{
  inspectLocalProof(options.localCheckRef,binding.candidate_sha256,roots);
  inspectCurrentEnvironmentProof(options.environmentEvidenceRef,{runDirectory:options.directory,planHash:binding.plan_sha256,codeHash:binding.candidate_sha256,roots,full});
 };
 const read=()=>{
  const c=priority();
  // A current user stop has priority over missing/changed readiness evidence.
  if(c.action!=='none'||!c.authorized)return c;
  if(readinessFailure)throw readinessFailure;
  if(options.executionMode==='live'){
   inspectLiveAuthorization({...options,plan,codeHash:binding.candidate_sha256,roots});
   readiness(false);
  }
  return c;
 };
 const inspect=c=>({row:{status:c.action==='none'&&c.authorized?'passed':'unavailable'},reason_code:c.action==='cancel'?'user_cancelled':c.action!=='none'?'user_'+c.action:'authorization_revoked'});
 const m=createControlMonitor({signal:options.signal,enabled:!!options.controlFile,readCurrent:read,readPriority:priority,updateCurrent:async()=>null,applyUpdate:()=>{},inspect});
 return {signal:m.signal,track:m.track,dispose:m.dispose,get interrupted(){return m.interrupted;},terminal(){try{if(priority().action==='cancel')return 'cancelled';return m.snapshot().action==='cancel'?'cancelled':'on_hold';}catch{return 'on_hold';}},gate(checkpoint){
  let c=m.snapshot(),ok=inspect(c).row.status==='passed';
  if(ok)try{
   requireValue(candidateSnapshot().sha256===binding.candidate_sha256,'Controller code changed after preflight');requireValue(loadControllerPlan(plan.directory).plan_sha256===binding.plan_sha256,'Controller plan changed after preflight');
   if(options.executionMode==='live')readiness(true);
   // Re-observe control after the potentially slower full environment check.
   c=m.snapshot();ok=inspect(c).row.status==='passed';
  }catch(error){
   readinessFailure??=error;
   // Feed the failure through the existing monitor so pending transport aborts
   // and later gates cannot resume after the file is silently repaired.
   try{m.snapshot();}catch{}
   let current=null;try{current=priority();}catch{/* Preserve the primary readiness error. */}
   if(current?.action==='cancel'){c=current;ok=false;}else throw error;
  }
  store.append('controller-control',{checkpoint,control:c,status:ok?'passed':'unavailable'});
  return ok;
 }};
}
function count(rows,key,mode){
 if(key===(mode==='simulation'?'actual_model_calls':'simulated_model_calls'))return 0;
 if(rows.some(r=>r[key]===null||r.status!=='not_run'&&!Number.isSafeInteger(r[key])))return null;
 return rows.reduce((n,r)=>n+(r[key]??0),0);
}
function inspectRow({row,source,plan,executionMode,roots}){
 const checked=inspectControllerEvidence({evidence:row.evidence,source,plan,executionMode,roots});
 if(checked.status==='passed'&&(!equal(row.assessment,checked.assessment)||!equal(row.scoped_decisions,checked.scoped_decisions)||!equal(row.subjects,{input:source.inputRef,output:source.outputRef})||row.actual_model_calls!==checked.transport.wire.actual_model_calls||row.simulated_model_calls!==checked.transport.wire.simulated_model_calls)){
  checked.status='failed';checked.errors=['Saved controller row assessment/approval/subjects/counts contradict rechecked raw and wire evidence'];
  row.actual_model_calls=checked.transport.wire.actual_model_calls;row.simulated_model_calls=checked.transport.wire.simulated_model_calls;
 }
 return checked;
}
export async function runControllerV03(options){
 if(options.bundleDirectory&&resolve(options.bundleDirectory)!==ROOT)throw new TypeError('Controller must use its loaded code bundle');
 if(options.protocol!=='m07-0.3')throw new TypeError('Explicit m07-0.3 protocol required');
 if(!['simulation','live'].includes(options.executionMode))throw new TypeError('Explicit simulation/live execution mode required');
 if(['slotIds','sourceIds','repetitions'].some(k=>Object.hasOwn(options,k)))throw new TypeError('Fixed controller schedule cannot be filtered');
 if(options.executionMode==='simulation'&&typeof options.transportFactory!=='function')throw new TypeError('Simulation requires explicit local transport factory');
 const directory=resolve(options.directory),store=new ArtifactStore(join(directory,'records'));
 const result={schema_version:'N05-M07-CONTROLLER-RUN-0.3',execution_mode:options.executionMode,status:'on_hold',preflight:null,rows:[],actual_model_calls:0,simulated_model_calls:0,generation_model_calls:0,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run',report:null,report_markdown:null,artifact:null,persistence_error:null,automatic_retry:false};
 let monitor;
 try{
  const pre=preflightController(options);result.preflight=pre.record;result.preflight_record=pre.artifact;
  if(pre.record.status!=='passed')return persist();
  const {plan,roots}=pre,binding={protocol:'m07-0.3',plan_sha256:plan.plan_sha256,candidate_sha256:pre.record.candidate_sha256,execution_mode:options.executionMode,authorization:options.authorizationRef??null,local_proof:options.localCheckRef??null,environment:options.environmentEvidenceRef??null,control:options.controlFile?readPath(options.controlFile,{roots}).descriptor:null,transport_contract:'N05-M07-CONTROLLER-WIRE-0.3'};
  monitor=monitorFor({options,plan,roots,store,binding});
  const saved=()=>readSavedComparison({schedule:plan.schedule,directory:join(directory,'execution'),binding,roots,store,executionMode:options.executionMode});
  const cache=saved();let rows=cache.rows;
  // Inspect cached evidence before runSchedule is allowed to start an unstarted slot.
  for(const row of rows)if(row.status==='completed'){
   const checked=inspectRow({row,source:plan.sources.find(s=>s.source_id===row.source_id),plan,executionMode:options.executionMode,roots});
   if(checked.status!=='passed'){cache.issues.push({slot_id:row.slot_id,status:checked.status,errors:checked.errors});Object.assign(row,{status:'failed',original_validity:row.validity,validity:checked.status,error:checked.errors.join(' | '),assessment:null,scoped_decisions:null});}
  }
  if(cache.issues.length)result.cache_failures=cache.issues;
  else if(!monitor.gate('before_schedule'))result.status=monitor.terminal();
  else try{
   rows=await runSchedule({slots:plan.schedule,directory:join(directory,'execution'),binding,signal:monitor.signal,execute:async(slot,slotDirectory)=>{
    const source=plan.sources.find(s=>s.source_id===slot.source_id),row={...slot,subjects:{input:source.inputRef,output:source.outputRef},user_final:'not_run',status:'failed',validity:'failed',assessment:null,scoped_decisions:null,actual_model_calls:0,simulated_model_calls:0};
    try{
     requireValue(monitor.gate('before_evaluator'),'Current control blocks evaluator','unavailable');
     const transport=options.executionMode==='simulation'?options.transportFactory({slot,role:'meaning',directory:join(slotDirectory,'transport'),executionMode:'simulation'}):createN05Transport({executionMode:'live',artifactDirectory:join(slotDirectory,'transport'),workingDirectory:directory,runtimeSelection:pre.environment.runtime_selection,liveAuthorized:true});
     Object.assign(row,await evaluateControllerSource({source,plan,executionMode:options.executionMode,transport,directory:join(slotDirectory,'meaning'),roots,monitor,approvalBinding:options.approvalBinding,onEvent:event=>options.onEvent?.({...event,slot})}));
    }catch(error){row.error=error.message;row.validity=error.status??'failed';}
    if(monitor.interrupted){row.status=monitor.terminal();row.validity='unavailable';row.halt_remaining=true;row.halt_reason='Current controller control stopped execution';}
    return row;
   }});
  }catch(error){result.controller_failure={status:error.status??'unavailable',error:error.message,automatic_retry:false};const preserved=saved();rows=preserved.rows;result.cache_failures=preserved.issues;}
  for(const row of rows){
   if(row.status==='not_run'){row.validity='not_run';row.actual_model_calls=0;row.simulated_model_calls=0;}
   if(row.status==='unknown'){row.actual_model_calls=options.executionMode==='live'?(row.actual_model_calls??null):0;row.simulated_model_calls=options.executionMode==='simulation'?(row.simulated_model_calls??null):0;}
   if(row.status==='completed'){
    const inspected=inspectRow({row,source:plan.sources.find(s=>s.source_id===row.source_id),plan,executionMode:options.executionMode,roots});
    if(inspected.status==='passed'){row.assessment=inspected.assessment;row.scoped_decisions=inspected.scoped_decisions;}
    else Object.assign(row,{status:'failed',original_validity:row.validity,validity:inspected.status,error:inspected.errors.join(' | '),assessment:null,scoped_decisions:null});
   }
  }
  result.rows=rows;result.actual_model_calls=count(rows,'actual_model_calls',options.executionMode);result.simulated_model_calls=count(rows,'simulated_model_calls',options.executionMode);
  result.status=rows.every(r=>r.status==='completed'&&r.validity==='passed')?'finished':rows.some(r=>['unknown','not_run','on_hold','cancelled'].includes(r.status))?'incomplete':'failed';
  await options.onEvent?.({type:'before_publication'});
  if(!monitor.gate('before_publication'))result.status=monitor.terminal();
  else if(result.status==='finished'){
   // No asynchronous work between final dependency/control barrier and publication.
   for(const row of rows){const c=inspectControllerEvidence({evidence:row.evidence,source:plan.sources.find(s=>s.source_id===row.source_id),plan,executionMode:options.executionMode,roots});requireValue(c.status==='passed',c.errors?.join(' | ')??'Final handoff failed',c.status);}
   requireValue(monitor.gate('publish'),'Final current control blocks publication','unavailable');
   const report=controllerReport(result);result.report=store.append('controller-report',report);result.report_markdown=store.writeBytes('controller-report',renderControllerReport(report),'md');
  }
 }catch(error){
  result.error=error.message;result.status=monitor?.interrupted?monitor.terminal():'failed';
  result.unadopted_report??=result.report;result.unadopted_report_markdown??=result.report_markdown;
  result.report=null;result.report_markdown=null;
 }
 finally{monitor?.dispose();}
 return persist();
 function persist(){
  try{result.artifact=store.append('controller-result',result);}catch(error){
   result.persistence_error={status:'unavailable',message:error.message};
   // Successive storage failures must retain every earlier saved report ref.
   result.unadopted_report??=result.report;result.unadopted_report_markdown??=result.report_markdown;
   result.report=null;result.report_markdown=null;result.status='failed';
  }
  return result;
 }
}
