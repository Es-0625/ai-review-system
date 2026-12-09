import fs from 'node:fs';
import path from 'node:path';
import {writeJSON,readJSON,safeResolve} from './io.mjs';
import {initialState,beginCell,finishCell} from './sequence.mjs';
import {ACTUAL_CLAIM,ACTUAL_DIRECTORY,operationalError} from './actual-authority.mjs';

// This engine has no process launcher or target selection. The only production
// adapter is constructed inside the fixed-root actual entry; tests supply authored
// observations. A label cannot grant access to that adapter or its input paths.
export function claimSession(root){
 root=path.resolve(root);fs.mkdirSync(safeResolve(root,'records'),{recursive:true});
 const directory=safeResolve(root,ACTUAL_DIRECTORY),claim_path=safeResolve(root,ACTUAL_CLAIM);
 const claim={schema_version:'M07-ACTUAL-COMPARISON-CLAIM-0.1',root,directory,session_id:'fixed-v01',observer_pid:process.pid,reserved_at:new Date().toISOString(),actual_cells_spawn_observed:0,automatic_retries:0,replacement_cells:0};
 try{writeJSON(claim_path,claim);}catch(error){if(error.code==='EEXIST')throw new Error('Actual session already reserved; no retry, replacement or fresh UUID is allowed');throw error;}
 // A crash or failure after the exclusive claim still permanently consumes it.
 fs.mkdirSync(directory);
 return {...claim,claim_path};
}

export function comparisonInitialState(plan,kind){
 if(!['product_comparison','authored_local'].includes(kind))throw new Error('Known comparison adapter kind required');
 const product=kind==='product_comparison';
 return {...initialState(plan),schema_version:'M07-COMPARISON-SEQUENCE-0.1',authority:product,comparison_authorized:product,synthetic_only:!product,product_comparison:product,execution_kind:kind,semantic_actual_execution:'not_run_unverified',provider_calls_observed:null,precheck_attempts:0,launch_requests:0,actual_comparison_cells:0,authored_cells_spawn_observed:0};
}
const eligible=(audit,cell)=>audit?.execution_outcome==='passed'&&audit.evidence_status==='complete'&&audit.exposure===(cell.arm==='A'?'serial_isolated':'concurrent_overlap_valid')&&audit.can_continue===true;
const spawned=outer=>Boolean(outer?.events?.some(event=>event.event==='spawn'&&Number.isSafeInteger(event.child_pid)&&event.child_pid>0&&event.child_pid===outer.child_pid));
function recoveredOuter(directory){
 const result=path.join(directory,'outer/result.json');let result_read_error=null;
 if(fs.existsSync(result))try{return readJSON(result);}catch(error){result_read_error=operationalError(error);}
 const file=path.join(directory,'outer/events.jsonl');if(!fs.existsSync(file)){if(result_read_error)throw new Error('Process result unreadable and no raw events: '+result_read_error.message);return null;}
 const text=fs.readFileSync(file,'utf8'),lines=text.split('\n'),events=[],event_read_errors=[];
 for(const [index,line] of lines.entries()){if(!line)continue;try{events.push(JSON.parse(line));}catch(error){event_read_errors.push({line:index+1,error:operationalError(error)});}}
 const spawn=events.find(e=>e.event==='spawn');
 return {recovered_from_partial_events:true,result_read_error,event_read_errors,child_pid:spawn?.child_pid??null,events,exit:events.find(e=>e.event==='exit')??null,close:events.find(e=>e.event==='close')??null,spawn_error:events.find(e=>e.event==='spawn.throw'||e.event==='error')?.error??null,unterminated_events:!text.endsWith('\n')};
}

export async function executeComparisonSequence({directory,plan,adapter}){
 let state=comparisonInitialState(plan,adapter.kind),preflight=null,final=null,session_error=null;
 state.evidence_origin=adapter.evidence_origin??'authored_adapter_observations';
 const cells=[],precheck_failures=[],persistence_errors=[];
 const save=(relative,value)=>writeJSON(safeResolve(directory,relative),value);
 const saveState=()=>save(`state-${String(state.revision).padStart(3,'0')}.json`,state);
 const unavailable=error=>({complete:false,issues:[{code:'OPERATIONAL_EXCEPTION',error:operationalError(error)}]});
 fs.mkdirSync(path.join(directory,'cells'));
 for(const cell of plan.schedule)fs.mkdirSync(path.join(directory,'cells',cell.cell_id));
 save('run-plan.json',{schema_version:'M07-COMPARISON-RUN-PLAN-0.1',evidence_origin:state.evidence_origin,synthetic_only:state.synthetic_only,product_comparison:state.product_comparison,plan,semantic_actual_execution:'not_run_unverified',automatic_retries:0,replacement_cells:0});saveState();
 try{
  try{preflight=await adapter.preflight(directory);}catch(error){preflight=unavailable(error);}
  save('preflight.json',preflight);
  for(const cell of plan.schedule){
   const cellDirectory=path.join(directory,'cells',cell.cell_id);
   state=beginCell(state,cell.cell_id);state.precheck_attempts++;
   let active=state.cells.find(c=>c.cell_id===cell.cell_id);
   active.attempt_id=cell.cell_id+'-attempt-01';active.phase='prechecking';active.spawn_observed=false;
   save(`cells/${cell.cell_id}/attempt.json`,{attempt_id:active.attempt_id,cell_id:cell.cell_id,observer_pid:process.pid,precheck_attempted:true,spawn_observed:false,synthetic_only:state.synthetic_only});saveState();
   let before=null;
   if(preflight.complete)try{before=await adapter.before(cell,cellDirectory);}catch(error){before=unavailable(error);}
   const checks={preflight,...(preflight.complete?{before:before??{complete:false,issues:[{code:'PRECHECK_EVIDENCE_UNAVAILABLE'}]}}:{})};
   save(`cells/${cell.cell_id}/precheck.json`,checks);
   const reasons=Object.entries(checks).filter(([,check])=>check?.complete!==true).map(([gate,check])=>({gate,issues:check?.issues??[{code:'PRECHECK_EVIDENCE_UNAVAILABLE'}]}));
   if(reasons.length){
    Object.assign(active,{status:'not_run',phase:'precheck_failed',execution_outcome:'not_run',evidence_status:'partial',precheck_failed:true,can_continue:false,precheck_failure_reasons:reasons});state.revision++;
    const record={schema_version:'M07-PRECHECK-FAILURE-0.1',synthetic_only:state.synthetic_only,attempt_id:active.attempt_id,attempted_cell_id:cell.cell_id,execution_outcome:'not_run',precheck_attempted:true,precheck_failed:true,reasons,checks,state_after:structuredClone(state)};
    save(`cells/${cell.cell_id}/precheck-failure.json`,record);precheck_failures.push(record);saveState();break;
   }
   let outer=null,detail=null,launchError=null,failure_evidence=null;
   active.phase='launch_requested';state.launch_requests++;state.revision++;saveState();
   save(`cells/${cell.cell_id}/launch-request.json`,{cell_id:cell.cell_id,attempt_id:active.attempt_id,observer_pid:process.pid,launch_requested:true,spawn_observed:false,synthetic_only:state.synthetic_only});
   try{
    outer=await adapter.launch(cell,cellDirectory);
    // Save the observed process record before any parser/auditor can throw.
    save(`cells/${cell.cell_id}/execution.json`,{cell_id:cell.cell_id,spawn_observed:spawned(outer),outer});
    detail=await adapter.audit(cell,cellDirectory,outer);
    if(!detail?.audit)throw new Error('Cell audit unavailable');
   }catch(error){
    launchError=operationalError(error);
    if(!outer)try{outer=recoveredOuter(cellDirectory);}catch(recoveryError){launchError.recovery_error=operationalError(recoveryError);}
    if(!fs.existsSync(path.join(cellDirectory,'execution.json')))save(`cells/${cell.cell_id}/execution.json`,{cell_id:cell.cell_id,spawn_observed:spawned(outer),outer,operational_error:launchError});
    if(adapter.failureEvidence)try{failure_evidence=await adapter.failureEvidence(cell,cellDirectory,outer);}catch(failureError){failure_evidence=unavailable(failureError);}
    detail={audit:{execution_outcome:outer?.exit&&(outer.exit.code!==0||outer.exit.signal)?(outer.exit.signal?'aborted':'failed'):'unknown',evidence_status:'partial',exposure:'unavailable',can_continue:false,issues:[{code:'CELL_OPERATIONAL_EXCEPTION',error:launchError}]}};
   }
   const observation=spawned(outer);active.spawn_observed=observation;
   if(observation){if(state.product_comparison)state.actual_comparison_cells++;else state.authored_cells_spawn_observed++;}
   const audit={...detail.audit,can_continue:eligible(detail.audit,cell)&&observation&&Boolean(outer?.close)&&!launchError};
   const completed={...detail,evidence_origin:state.evidence_origin,cell,directory:cellDirectory,outer,operational_error:launchError,failure_evidence,spawn_observed:observation,synthetic_only:state.synthetic_only,product_comparison:state.product_comparison,audit};
   save(`cells/${cell.cell_id}/audit.json`,completed);cells.push(completed);
   state=finishCell(state,cell.cell_id,audit);active=state.cells.find(c=>c.cell_id===cell.cell_id);active.phase=outer?.close?'terminal':'pending';if(!outer?.close)active.status='pending';saveState();
   if(!audit.can_continue)break;
  }
 }catch(error){session_error=operationalError(error);const active=state.cells.find(c=>c.status==='running');if(active){active.status='pending';active.phase='operational_failure';active.can_continue=false;active.evidence_status='partial';active.execution_outcome='unknown';}state.revision++;try{saveState();}catch(persistenceError){persistence_errors.push(operationalError(persistenceError));}}
 try{final=await adapter.final();}catch(error){final=unavailable(error);}
 try{save('final-check.json',final);}catch(error){persistence_errors.push(operationalError(error));}
 const complete=!session_error&&!persistence_errors.length&&precheck_failures.length===0&&cells.length===4&&cells.every(c=>c.audit.can_continue)&&final?.complete===true;
 const result={schema_version:'M07-COMPARISON-RESULT-0.1',evidence_origin:state.evidence_origin,physical_product_execution:state.evidence_origin==='physical_product_execution'&&state.actual_comparison_cells>0,status:complete?'passed':'blocked',directory,complete,synthetic_only:state.synthetic_only,product_comparison:state.product_comparison,comparison_authorized:state.comparison_authorized,semantic_actual_execution:'not_run_unverified',state,cells,preflight,precheck_failures,final,session_error,persistence_errors,actual_comparison_cells:state.actual_comparison_cells,authored_cells_spawn_observed:state.authored_cells_spawn_observed,actual_product_tests_observed:state.product_comparison?cells.reduce((sum,c)=>sum+(c.named_cases_observed??0),0):0,worker_observation_scope:'target_file_only_not_all_product_workers',actual_target_workers_observed:state.product_comparison?cells.reduce((sum,c)=>sum+(c.trace?.strict?.workers?.length??0),0):0,provider_calls_observed:null,provider_calls_inferred:preflight?.provider?.provider_calls_inferred??null,genuine_probe_calls_inferred:preflight?.provider?.genuine_probe_calls_inferred??null,model_calls_inferred:preflight?.provider?.model_calls_inferred??null,automatic_retries:0,replacement_cells:0};
 try{save('result.json',result);}catch(error){result.complete=false;result.status='blocked';result.persistence_errors.push(operationalError(error));}
 return result;
}
