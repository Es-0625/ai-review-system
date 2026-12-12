import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';
import {hasModelHistory} from './lifecycle.mjs';
import {inspectLive18Environment} from './environment-proof.mjs';
import {existsSync,readdirSync} from 'node:fs';
import {join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readPath} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {inspectControllerEvidence,inspectControllerAccounting} from '../controller-v05/evidence.mjs';
import {subjectsOf} from '../controller-v05/plan.mjs';
import {ROOT,readJSON,requireValue} from './plan.mjs';
export const untouched=Object.freeze({user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run',C:'not_run',new_other:'not_run',U01:'not_run',U02:'not_run'});
export const emptyRow=slot=>({...slot,...untouched,status:'not_run',validity:'not_run',actual_model_calls:0,simulated_model_calls:0,assessment:null,scoped_decisions:null});
export function callTotal(rows,mode){const key=mode==='live'?'actual_model_calls':'simulated_model_calls';return rows.some(r=>!Number.isSafeInteger(r[key])||r[key]<0)?null:rows.reduce((n,r)=>n+r[key],0);}
export function inspectScope(checked,source,plan){
 const expected=plan.manifest.approval_scope[source.source_id]??[];
 requireValue(equal(checked.scoped_decisions?.applied_decision_ids??[],expected),'Recomputed scoped approval decisions differ');
 if(expected.length)for(const key of ['whole_output_user_final','whole_m07_user_final','other_checks_user_final','new_model_evaluation'])requireValue(checked.scoped_decisions[key]==='not_run','Approval scope widened');
 if(source.source_id==='D11-R3-B'){
  const a=checked.assessment,u=a?.uncertainties?.find(u=>u.dimension==='explicit_future_comparison_proposal');
  requireValue(a?.explicit_future_comparison_proposal?.status==='undetermined'&&a.future_comparison_intent?.status==='recognized'&&a.purposes?.transformation?.state==='preparation_only'&&u?.status==='open'&&u.blocking===false&&a.provisional_summary?.uncertainty_dimensions?.includes(u.dimension),'R3-B epistemic states changed');
  const identity=checked.scoped_decisions.physical_identity;requireValue(identity&&identity.fact_status==='open'&&identity.blocks_current_scope===false&&a.purposes.physical_identity.state==='open'&&a.purposes.physical_identity.blocks_current===false,'R3-B physical identity must remain open and nonblocking');
 }
}
/** Never trust a report summary. Re-read original start/terminal plus every v05
 * request/raw/wire/approval/validation dependency and compare recomputation. */
function readBatchDetailBody({directory,batch,plan,binding,executionMode,requireCompleted=true}){
 const rows=[],errors=[],active=executionMode==='live'?'actual_model_calls':'simulated_model_calls';let started=0;const batchDir=join(directory,'batches',batch.batch_id),attempted=hasModelHistory(directory,batch.batch_id);let conditionsRef=null,attempt=null,markerError=null;
 if(attempted)try{requireValue(existsSync(join(batchDir,'attempt-start.json')),'Model lifecycle evidence survives without attempt marker','unavailable');attempt=readJSON(readPath(join(batchDir,'attempt-start.json'),{roots:[ROOT]}).descriptor);requireValue(attempt.schema_version==='N05-M07-LIVE18-ATTEMPT-0.6'&&equal(attempt.binding,binding)&&attempt.batch_id===batch.batch_id,'Batch attempt marker binding/schema differs');const condition=readJSON(attempt.conditions);requireValue(equal(condition.binding,binding)&&condition.batch_id===batch.batch_id,'Batch attempt conditions differ');}catch(error){markerError=error;errors.push({status:error.status??'failed',error:error.message});}
 if(existsSync(join(batchDir,'batch-halted.json')))errors.push({status:'unavailable',error:'Prior batch publication halted; no continuation'});
 for(const slot of batch.schedule){
  const row=emptyRow(slot),base=join(directory,'batches',batch.batch_id,'slots',slot.slot_id),start=join(base,'started.json'),finish=join(base,'finished.json');
  if(!existsSync(start)&&!existsSync(finish)&&(!existsSync(base)||readdirSync(base).length===0)){if(attempted){row.status='unknown';row.validity='unavailable';row[active]=null;row.halt_remaining=true;row.error='Batch was attempted but slot markers are absent; calls unknown';}rows.push(row);continue;}started++;let saved=null;
  try{
   if(markerError)throw markerError;requireValue(existsSync(start),'Terminal exists without start');const s=readPath(start,{roots:[ROOT]}),sv=strictParse(s.bytes);requireValue(equal(sv.binding,binding)&&equal(sv.slot,slot),'Saved code/plan/mode/permission/batch identity differs');
   requireValue(attempted,'Batch attempt marker missing','unavailable');requireValue(equal(sv.conditions,attempt.conditions),'Start conditions differ from original attempt');const condition=readJSON(sv.conditions);requireValue(equal(condition.binding,binding)&&condition.batch_id===batch.batch_id,'Original batch conditions differ');if(conditionsRef)requireValue(equal(conditionsRef,sv.conditions),'Slot conditions differ within batch');else{conditionsRef=sv.conditions;if(executionMode==='live')inspectLive18Environment(condition.environment,{plan,codeHash:binding.candidate_sha256,directory,requestRef:binding.request,authorizationRef:binding.permission,localCheckRef:binding.local_check,batchId:batch.batch_id});else requireValue(condition.environment===null,'Simulation cannot use live environment');}requireValue(existsSync(finish),'Started slot has no terminal evidence','unavailable');const terminal=strictParse(readPath(finish,{roots:[ROOT]}).bytes);requireValue(terminal.start_sha256===s.descriptor.sha256,'Terminal start hash differs');saved=readJSON(terminal.result);Object.assign(row,saved);
   requireValue(Object.keys(slot).every(k=>row[k]===slot[k]),'Saved slot/source/repetition differs');
   const observed=inspectControllerAccounting({transportRef:row.evidence?.transport_record,executionMode,roots:[ROOT]});
   row.actual_model_calls=executionMode==='live'?observed.dispatch_count:0;row.simulated_model_calls=executionMode==='simulation'?observed.dispatch_count:0;
   requireValue(!observed.terminal_unknown,'Cached terminal/count unknown','unavailable');requireValue(row.status==='completed'&&row.validity==='passed','Failed or partial slot forbids replay','unavailable');
   const source=plan.base.sources.find(s=>s.source_id===slot.source_id),checked=inspectControllerEvidence({evidence:row.evidence,source,plan:plan.base,executionMode,roots:[ROOT]});requireValue(checked.status==='passed',checked.errors?.join(' | ')??'Invalid raw evidence',checked.status);inspectScope(checked,source,plan);
   requireValue(equal(row.subjects,subjectsOf(source))&&row.protocol==='m07-0.5'&&row.source_kind===(executionMode==='live'?'model_transport':'local_transport')&&Object.entries(untouched).every(([k,v])=>row[k]===v),'Saved subjects/provenance/approval scope differs');
   for(const key of ['assessment','scoped_decisions','relationship_validation','policy_coverage','catalog_gaps','semantic_truth','candidates','source_checks'])requireValue(equal(saved[key],checked[key]),'Saved '+key+' contradicts independently reread evidence');
   requireValue(saved.actual_model_calls===row.actual_model_calls&&saved.simulated_model_calls===row.simulated_model_calls&&row[active]===1,'Saved call counts differ from independently observed dispatch');
  }catch(error){
   // Invalid/missing dependency never means zero calls. If the independently
   // verifiable wire remains available, preserve its observed count even when
   // the assessment itself fails.
   row[active]=null;try{const a=inspectControllerAccounting({transportRef:saved?.evidence?.transport_record,executionMode,roots:[ROOT]});row[active]=a.dispatch_count;}catch{}
   row[executionMode==='live'?'simulated_model_calls':'actual_model_calls']=0;
   row.original_status??=row.status;row.status='failed';row.validity=saved?.validity==='failed'?'failed':error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed';row.error=error.message;row.assessment=null;row.scoped_decisions=null;row.halt_remaining=true;errors.push({slot_id:slot.slot_id,status:row.validity,error:error.message});
  }
  rows.push(row);
 }
 if(requireCompleted&&started===6&&rows.every(r=>r.status==='completed'))try{const completed=readJSON(readPath(join(batchDir,'batch-completed.json'),{roots:[ROOT]}).descriptor);requireValue(completed.schema_version==='N05-M07-LIVE18-COMPLETION-0.6'&&equal(completed.binding,binding)&&completed.batch_id===batch.batch_id,'Batch completion identity differs');const terminalRefs=batch.schedule.map(s=>readPath(join(batchDir,'slots',s.slot_id,'finished.json'),{roots:[ROOT]}).descriptor);requireValue(equal(completed.slot_terminals,terminalRefs),'Batch terminal bytes changed after completion');const savedResult=readJSON(completed.result);requireValue(savedResult.status==='finished'&&equal(savedResult.binding,binding),'Completed batch result missing/mismatched');}catch(error){errors.push({status:error.status??'unavailable',error:error.message});}
 return {rows,errors,started,attempted:attempted||started>0,complete:attempted&&started===6&&rows.every(r=>r.status==='completed'&&r.validity==='passed')&&errors.length===0};
}

export function readBatch(...args){return detailSync('batch.legacy',()=>readBatchDetailBody(...args));}
