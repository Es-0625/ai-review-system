import {renderDiagnostics,mergeDiagnostics,failureDetails,combineStatus,requirePassed} from '../v05/diagnostics.mjs';
import {join,resolve} from 'node:path';
import {existsSync} from 'node:fs';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readPath} from '../src/artifacts.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {createControlMonitor} from '../evaluation/control-monitor.mjs';
import {runSchedule} from '../evaluation/controller.mjs';
import {readSavedComparison} from '../evaluation/comparison-cache.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {ROOT,requireValue,loadControllerPlan,subjectsOf} from './plan.mjs';
import {preflightController,inspectControlFile,inspectLiveAuthorization,inspectLocalProof,inspectCurrentEnvironmentProof} from './preflight.mjs';
import {evaluateControllerSource,persistSourceFailure} from './provider.mjs';
import {inspectControllerEvidence,inspectControllerAccounting} from './evidence.mjs';
import {controllerReport,renderControllerReport,validateControllerReport} from './report.mjs';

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
/** Cached row counters are declarations, never dispatch observations. Re-read
 * the exact transport/source chain even when raw validation has already failed. */
function inspectCachedAccounting({row,executionMode,roots}){
 const active=executionMode==='live'?'actual_model_calls':'simulated_model_calls',inactive=executionMode==='live'?'simulated_model_calls':'actual_model_calls',declared={active:row[active],inactive:row[inactive]};
 let dispatch=null,terminalUnknown=true,error=null;
 try{
  const observed=inspectControllerAccounting({transportRef:row.evidence?.transport_record,executionMode,roots});
  dispatch=observed.dispatch_count;terminalUnknown=observed.terminal_unknown;
 }catch(e){error=e.message;}
 row[active]=dispatch;row[inactive]=0;row.transport_terminal_unknown=terminalUnknown;row.accounting_status=dispatch===null?'unknown':'observed';
 if(error)row.accounting_error=error;
 if(terminalUnknown){row.halt_remaining=true;row.halt_reason??='Cached dispatch/terminal evidence unavailable; no automatic continuation';}
 const changed=declared.active!==dispatch||declared.inactive!==0;
 return {status:dispatch===null||terminalUnknown?'unavailable':changed?'failed':'passed',errors:error?[error]:changed?['Cached row call counts contradict independently observed dispatch evidence']:terminalUnknown?['Cached transport terminal remains unknown']:[]};
}
function inspectRow({row,source,plan,executionMode,roots}){
 const accounting=inspectCachedAccounting({row,executionMode,roots});
 const checked=inspectControllerEvidence({evidence:row.evidence,source,plan,executionMode,roots});
 if(checked.status==='passed'&&(accounting.status!=='passed'||row.status!=='completed'||row.validity!=='passed'||row.protocol!=='m07-0.5'||row.source_kind!==(executionMode==='live'?'model_transport':'local_transport')||!['user_final','m07_user_final','other_checks_status'].every(k=>row[k]==='not_run')||!equal(row.assessment,checked.assessment)||!equal(row.scoped_decisions,checked.scoped_decisions)||!equal(row.subjects,subjectsOf(source))||!['relationship_validation','policy_coverage','catalog_gaps','semantic_truth','candidates','source_checks'].every(k=>equal(row[k],checked[k]))||row.actual_model_calls!==checked.transport.wire.actual_model_calls||row.simulated_model_calls!==checked.transport.wire.simulated_model_calls)){
  checked.status='failed';checked.errors=['Saved controller row assessment/approval/subjects/counts contradict rechecked raw and wire evidence'];
  row.actual_model_calls=checked.transport.wire.actual_model_calls;row.simulated_model_calls=checked.transport.wire.simulated_model_calls;
 }
 if(accounting.status!=='passed'){checked.status=combineStatus([checked.status,accounting.status]);checked.errors=[...new Set([...checked.errors,...accounting.errors])];}
 return checked;
}
function retainRowFailure(row,checked){
 row.original_validity??=row.validity;
 row.validity=combineStatus([row.validity,checked.status]);row.status='failed';row.assessment=null;row.scoped_decisions=null;
 row.errors=[...new Set([...(row.errors??[]),...(checked.errors??[])])];row.error=row.errors.join(' | ');
 row.diagnostics=mergeDiagnostics(row.diagnostics,row.policy_coverage?.diagnostics,checked.diagnostics);
}
export async function runControllerV05(options){
 if(Object.keys(options).some(k=>!['protocol','executionMode','directory','planDirectory','localCheckRef','environmentEvidenceRef','controlFile','authorizationRef','transportFactory','signal','onEvent'].includes(k)))throw new TypeError('Unsupported controller option; fixed schedule/policy overrides forbidden');
 if(options.bundleDirectory&&resolve(options.bundleDirectory)!==ROOT)throw new TypeError('Controller must use its loaded code bundle');
 if(options.protocol!=='m07-0.5')throw new TypeError('Explicit m07-0.5 protocol required');
 if(!['simulation','live'].includes(options.executionMode))throw new TypeError('Explicit simulation/live execution mode required');
 if(['slotIds','sourceIds','repetitions'].some(k=>Object.hasOwn(options,k)))throw new TypeError('Fixed controller schedule cannot be filtered');
 if(options.executionMode==='simulation'&&typeof options.transportFactory!=='function')throw new TypeError('Simulation requires explicit local transport factory');
 const directory=resolve(options.directory),store=new ArtifactStore(join(directory,'records'));
 const result={schema_version:'N05-M07-CONTROLLER-RUN-0.5',protocol:'m07-0.5',source_kind:options.executionMode==='live'?'model_transport':'local_transport',execution_mode:options.executionMode,status:'on_hold',validity:'unavailable',preflight:null,rows:[],actual_model_calls:0,simulated_model_calls:0,generation_model_calls:0,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run',report:null,report_markdown:null,failure:null,failure_markdown:null,errors:[],diagnostics:[],artifact:null,persistence_error:null,cache_persistence_errors:[],automatic_retry:false};
 let monitor;
 try{
  const pre=preflightController(options);result.preflight=pre.record;result.preflight_record=pre.artifact;
  if(pre.record.status!=='passed')return persist();
  const {plan,roots}=pre,binding={protocol:'m07-0.5',plan_sha256:plan.plan_sha256,candidate_sha256:pre.record.candidate_sha256,execution_mode:options.executionMode,authorization:options.authorizationRef??null,local_proof:options.localCheckRef??null,environment:options.environmentEvidenceRef??null,control:options.controlFile?readPath(options.controlFile,{roots}).descriptor:null,transport_contract:'N05-M07-CONTROLLER-WIRE-0.5'};
  monitor=monitorFor({options,plan,roots,store,binding});
  // Failure-record storage is secondary to inspecting existing started slots.
  // Preserve its original content in memory so the shared reader can still
  // produce all rows and unknown counters instead of abandoning the scan.
  const cacheStore={append(kind,value){try{return store.append(kind,value);}catch(error){
   const unavailable={record:null,artifact_kind:kind,unpersisted_record:value,persistence_error:{status:'unavailable',message:String(error.message??error)}};
   result.cache_persistence_errors.push(unavailable);return unavailable;
  }}};
  const saved=()=>readSavedComparison({schedule:plan.schedule,directory:join(directory,'execution'),binding,roots,store:cacheStore,executionMode:options.executionMode});
  const cache=saved();let rows=cache.rows;
  // Only absence of a persisted start permits not_run. A stored terminal cannot
  // erase an already-started attempt by changing its own status declaration.
  for(const row of rows)if(row.status==='not_run'&&existsSync(join(directory,'execution/slots',row.slot_id,'started.json'))){
   Object.assign(row,{status:'failed',original_validity:row.validity,validity:'failed',error:'Started cache contradicts not_run declaration',halt_remaining:true,halt_reason:'Started cache identity/status is invalid; remaining slots blocked'});
   cache.issues.push({slot_id:row.slot_id,status:'failed',errors:[row.error]});
  }
  // Inspect cached evidence before runSchedule is allowed to start an unstarted slot.
  for(const row of rows)if(row.status==='completed'){
   const checked=inspectRow({row,source:plan.sources.find(s=>s.source_id===row.source_id),plan,executionMode:options.executionMode,roots});
   if(checked.status!=='passed'){cache.issues.push({slot_id:row.slot_id,status:checked.status,errors:checked.errors});retainRowFailure(row,checked);}
  }else if(row.status!=='not_run'){
   const checked=inspectCachedAccounting({row,executionMode:options.executionMode,roots});if(checked.status!=='passed')cache.issues.push({slot_id:row.slot_id,status:checked.status,errors:checked.errors});
  }
  if(rows.some(r=>!['completed','not_run'].includes(r.status)))cache.issues.push({status:'unavailable',errors:['A previous failed, unknown or interrupted slot prevents automatic continuation']});
  if(cache.issues.length)result.cache_failures=cache.issues;
  else if(!monitor.gate('before_schedule'))result.status=monitor.terminal();
  else try{
   rows=await runSchedule({slots:plan.schedule,directory:join(directory,'execution'),binding,signal:monitor.signal,execute:async(slot,slotDirectory)=>{
    const source=plan.sources.find(s=>s.source_id===slot.source_id),row={...slot,source_kind:result.source_kind,protocol:'m07-0.5',subjects:subjectsOf(source),user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run',status:'failed',validity:'failed',assessment:null,scoped_decisions:null,actual_model_calls:0,simulated_model_calls:0};
    try{
     requireValue(monitor.gate('before_evaluator'),'Current control blocks evaluator','unavailable');
     const transport=options.executionMode==='simulation'?options.transportFactory({slot,role:'meaning',directory:join(slotDirectory,'transport'),executionMode:'simulation'}):createN05Transport({executionMode:'live',artifactDirectory:join(slotDirectory,'transport'),workingDirectory:directory,runtimeSelection:pre.environment.runtime_selection,liveAuthorized:true});
     Object.assign(row,await evaluateControllerSource({source,plan,executionMode:options.executionMode,transport,directory:join(slotDirectory,'meaning'),roots,monitor,onEvent:event=>options.onEvent?.({...event,slot})}));
    }catch(error){
     const failure=failureDetails(error,{sourceId:source.source_id});row.error=error.message;row.errors=failure.errors;row.diagnostics=failure.diagnostics;row.validity=failure.status;row.halt_remaining=true;row.halt_reason='Controller setup or gate failed; no automatic continuation';
     try{persistSourceFailure({result:row,store:new ArtifactStore(join(slotDirectory,'meaning')),executionMode:options.executionMode,sourceId:source.source_id});}catch(storageError){row.failure_persistence_error={status:'unavailable',message:storageError.message};}
    }
    if(monitor.interrupted){row.status=monitor.terminal();if(row.validity!=='failed')row.validity='unavailable';row.halt_remaining=true;row.halt_reason='Current controller control stopped execution';}
    return row;
   }});
  }catch(error){result.controller_failure={...failureDetails(error),error:error.message,automatic_retry:false};result.diagnostics=mergeDiagnostics(result.diagnostics,result.controller_failure.diagnostics);const preserved=saved();rows=preserved.rows;result.cache_failures=preserved.issues;for(const row of rows)if(row.status!=='not_run')inspectCachedAccounting({row,executionMode:options.executionMode,roots});}
  for(const row of rows){
   if(row.status==='not_run'){row.validity='not_run';row.actual_model_calls=0;row.simulated_model_calls=0;}
   if(row.status==='unknown'){row.actual_model_calls=options.executionMode==='live'?(row.actual_model_calls??null):0;row.simulated_model_calls=options.executionMode==='simulation'?(row.simulated_model_calls??null):0;}
   if(row.status==='completed'){
    const inspected=inspectRow({row,source:plan.sources.find(s=>s.source_id===row.source_id),plan,executionMode:options.executionMode,roots});
    if(inspected.status==='passed'){row.assessment=inspected.assessment;row.scoped_decisions=inspected.scoped_decisions;}
    else retainRowFailure(row,inspected);
   }
  }
  result.rows=rows;result.actual_model_calls=count(rows,'actual_model_calls',options.executionMode);result.simulated_model_calls=count(rows,'simulated_model_calls',options.executionMode);
  result.status=rows.every(r=>r.status==='completed'&&r.validity==='passed')?'finished':rows.some(r=>['unknown','not_run','on_hold','cancelled'].includes(r.status))?'incomplete':'failed';
  await options.onEvent?.({type:'before_publication'});
  if(!monitor.gate('before_publication'))result.status=monitor.terminal();
  else if(result.status==='finished'){
   // No asynchronous work between final dependency/control barrier and publication.
   for(const row of rows){const c=inspectControllerEvidence({evidence:row.evidence,source:plan.sources.find(s=>s.source_id===row.source_id),plan,executionMode:options.executionMode,roots});requirePassed(c,'Final handoff failed');}
   requireValue(monitor.gate('publish'),'Final current control blocks publication','unavailable');
   const report=controllerReport(result),markdown=renderControllerReport(report),display=validateControllerReport(report,markdown);requirePassed(display);requireValue(monitor.gate('publish_validated_report'),'Current control blocks report publication','unavailable');result.report=store.append('controller-report',report);result.report_markdown=store.writeBytes('controller-report',markdown,'md');
  }
 }catch(error){
  result.runtime_failure=failureDetails(error);result.error=error.message;result.errors=[...new Set([...result.errors,...result.runtime_failure.errors])];result.diagnostics=mergeDiagnostics(result.diagnostics,result.runtime_failure.diagnostics);result.status=monitor?.interrupted?monitor.terminal():'failed';
  result.unadopted_report??=result.report;result.unadopted_report_markdown??=result.report_markdown;
  result.report=null;result.report_markdown=null;
 }
 finally{monitor?.dispose();}
 return persist();
 function persist(){
  const statuses=[result.preflight?.status,...result.rows.map(row=>row.validity),result.runtime_failure?.status,result.controller_failure?.status,...(result.cache_failures??[]).map(failure=>failure.status)].filter(status=>status&&status!=='not_run');
  result.validity=result.status==='finished'?'passed':statuses.includes('failed')?'failed':'unavailable';
  if(result.status!=='finished'){
   result.diagnostics=mergeDiagnostics(result.diagnostics,result.preflight?.diagnostics,result.controller_failure?.diagnostics,...result.rows.flatMap(row=>[row.diagnostics,row.policy_coverage?.diagnostics]));
   result.errors=[...new Set([...result.errors,...(result.preflight?.errors??[]),...(result.controller_failure?.errors??[]),...(result.cache_failures??[]).flatMap(failure=>failure.errors??[]),...result.rows.flatMap(row=>row.errors??(row.error?[row.error]:[])),...(result.error?[result.error]:[])])];
   try{result.failure=store.append('controller-failure',{schema_version:'N05-M07-CONTROLLER-FAILURE-0.5',status:result.status,validity:result.validity,preflight_status:result.preflight?.status??null,errors:result.errors,diagnostics:result.diagnostics,preflight:result.preflight_record??null,source_kind:result.source_kind,actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,report_ready:false,whole_m07_verdict:null,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run'});}catch(error){result.failure_persistence_error={status:'unavailable',message:error.message};}
   try{result.failure_markdown=store.writeBytes('controller-failure-diagnostics',renderDiagnostics({status:result.validity,errors:result.errors,diagnostics:result.diagnostics}),'md');}catch(error){result.failure_markdown_persistence_error={status:'unavailable',message:error.message};}
  }
  try{result.artifact=store.append('controller-result',result);}catch(error){
   result.persistence_error={status:'unavailable',message:error.message};
   // Successive storage failures must retain every earlier saved report ref.
   result.unadopted_report??=result.report;result.unadopted_report_markdown??=result.report_markdown;
   result.report=null;result.report_markdown=null;result.status='failed';
  }
  return result;
 }
}
