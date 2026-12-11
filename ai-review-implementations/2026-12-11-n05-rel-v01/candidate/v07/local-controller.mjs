// Semantic0.7 local authored checks only. This is not execution controller-v07
// (historical runtime controller versions remain separate and unchanged).
import {writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {EvidenceError,jsonBytes,readArtifact} from '../src/artifacts.mjs';
import {ROOT,PROTOCOL,readJSON} from './contracts.mjs';
import {runLocalV07,createLocalStore,inspectHandoff} from './workflow.mjs';
import {validateReport} from './report.mjs';
import {failureDetails,requirePassed,mergeDiagnostics,diagnosticCounts,renderDiagnostics,combineStatus} from './diagnostics.mjs';

const IDS=['D11-R1-B','D11-R1-C','D11-R2-B','D11-R2-C','D11-R3-B','D11-R3-C'];
const check=(ok,message)=>{if(!ok)throw new EvidenceError(message);};
/** Reread a persisted result and every linked handoff/report before continuation.
 * Caller-supplied passed flags are not accepted by the controller API. */
export function inspectPersistedLocalSlot(recordRef){
 try{
  const s=readJSON(recordRef),r=s.result;
  check(r?.status==='passed'&&r.attempts===1,'Previous local slot did not pass exactly once');
  check(r.report&&r.report_markdown&&r.record,'Previous slot publication is incomplete');
  const report=readJSON(r.report);
  check(s.source_id===report.source_id,'Persisted slot source differs from report');
  for(const key of ['record','request','context','raw_response','validation','subject_call_evidence'])check(equal(r[key],report[key]),'Persisted result/report linkage differs: '+key);
  for(const key of ['validation_model_calls','subject_actual_model_calls','subject_call_status'])check(r[key]===report[key],'Persisted result/report observation differs: '+key);
  const handoff=inspectHandoff({requestRef:r.request,contextRef:r.context,rawRef:r.raw_response,validationRef:r.validation,subjectCallEvidenceRef:r.subject_call_evidence});
  requirePassed(handoff);
  const markdown=new TextDecoder('utf-8',{fatal:true}).decode(readArtifact(r.report_markdown,{roots:[ROOT]}));
  requirePassed(validateReport(report,markdown));
  return {status:'passed',errors:[],slot:s};
 }catch(error){return failureDetails(error);}
}
function requirePriorEvidence(result,requiredSlots,beforeSlot,phase='continuation'){
 const failures=[];
 for(const slot of requiredSlots){
  let checked=inspectPersistedLocalSlot(slot.evidence);
  if(checked.status==='passed'&&(checked.slot.slot!==slot.slot||checked.slot.batch!==slot.batch||checked.slot.source_id!==slot.source_id))checked={status:'failed',errors:['Persisted prior slot identity differs'],diagnostics:[]};
  if(checked.status!=='passed'){
   slot.continuation_status=checked.status;
   failures.push({slot:slot.slot,source_id:slot.source_id,status:checked.status,errors:checked.errors,diagnostics:checked.diagnostics??[]});
  }
 }
 const gate={phase,before_slot:beforeSlot,required_slots:requiredSlots.map(s=>s.slot),status:failures.length?combineStatus(failures.map(f=>f.status)):'passed',failures};
 result.continuation_checks.push(gate);result.gate_failure_count+=failures.length;
 requirePassed({status:gate.status,errors:failures.flatMap(f=>f.errors.map(e=>'Prior slot '+f.slot+': '+e)),diagnostics:mergeDiagnostics(...failures.map(f=>f.diagnostics)),validation_model_calls:0,subject_actual_model_calls:0,subject_call_status:'observed'});
}
export function runLocalBatch(options={}){
 const result={schema_version:'N05-M07-LOCAL-BATCH-0.7',criteria_version:PROTOCOL.criteria,status:'failed',errors:[],planned:0,executed:0,valid:0,currently_valid:0,failed:0,unavailable:0,not_run:0,slots:[],batches:[],continuation_checks:[],gate_failure_count:0,diagnostics:[],...diagnosticCounts(),actual_model_calls:0,validation_model_calls:0,subject_actual_model_calls:0,subject_call_status:'observed',live_binding_status:'unavailable',next_slot_allowed:false,next_batch_allowed:false,automatic_retries:0,whole_m07_verdict:null,user_final:'not_run',m07_user_final:'not_run',other_checks_status:'not_run',report:null,report_markdown:null};
 let store=null,claimed=false;
 Object.assign(result,{persistence_errors:[],publication_status:'not_run',publication_error:null,unadopted_report:null,unadopted_report_markdown:null,failure:null,failure_markdown:null,failure_persistence_error:null,failure_markdown_persistence_error:null});
 try{
  check(options&&typeof options==='object'&&!Array.isArray(options),'Local controller options must be an object');
  check(Object.keys(options).every(k=>['slots','directory'].includes(k)),'Live/probe/dispatch and supplied result flags are rejected; semantic0.7 is local-only');
  const {slots,directory}=options;check(Array.isArray(slots)&&[6,18].includes(slots.length),'Exactly six or eighteen authored local slots are required');
  for(const [i,s]of slots.entries()){
   check(s&&typeof s==='object'&&!Array.isArray(s)&&Object.keys(s).every(k=>['sourceId','batch','answerFile','control'].includes(k)),'Closed local slot definition required');
   check(s.sourceId===IDS[i%6]&&s.batch===Math.floor(i/6)+1,'Pinned six-source order and batch boundaries required');
   check(typeof s.answerFile==='string'&&s.answerFile.length>0,'Local authored answer file required');
   check(s.control===undefined||['unknown','interruption','stop'].includes(s.control),'Unknown control; no caller-supplied passed status');
  }
  store=createLocalStore(directory);
  try{writeFileSync(join(store.directory,'v07-local-batch-claim.json'),jsonBytes({schema_version:result.schema_version,criteria_version:PROTOCOL.criteria,slots,root:ROOT,mode:'local_authored_no_dispatch'}),{flag:'wx'});claimed=true;}
  catch(e){if(e.code==='EEXIST')throw new EvidenceError('Local batch already exists: replay/resume is prohibited; preserved attempts must not be retried automatically');throw e;}
  result.planned=slots.length;result.slots=slots.map((s,i)=>({slot:i+1,batch:s.batch,source_id:s.sourceId,status:'not_run',attempts:0,evidence:null,persistence_status:'not_run',persistence_error:null,unadopted_outcome:null,unadopted_outcome_ref:null,unadopted_persistence_error:null}));
  let halted=false;
  for(const [i,s]of slots.entries()){
   if(halted)break;
   // Every preceding batch remains a prerequisite at a batch boundary. A
   // non-last earlier proof may have changed since its immediate-slot check.
   if(i>0)requirePriorEvidence(result,i%6===0?result.slots.slice(0,i):[result.slots[i-1]],i+1);
   if(s.control){result.slots[i].status=s.control;result.errors.push('Explicit synthetic local '+s.control+' before slot '+(i+1));result.status='unavailable';halted=true;break;}
   const local=runLocalV07({sourceId:s.sourceId,answerFile:s.answerFile,directory:join(store.directory,'slot-'+String(i+1).padStart(2,'0'))});
   // A completed local workflow is an observed attempt, even if the controller
   // cannot persist its summary. Account it before any further storage call.
   const completed={slot:i+1,batch:s.batch,source_id:s.sourceId,result:local};
   result.slots[i]={...result.slots[i],status:local.status,attempts:1,persistence_status:'pending'};result.executed++;
   result.diagnostics=mergeDiagnostics(result.diagnostics,local.diagnostics);
   if(local.status==='passed')result.valid++;
   else{if(local.status==='failed')result.failed++;else result.unavailable++;result.status=local.status==='failed'?'failed':'unavailable';result.errors.push(...local.errors);halted=true;}
   try{result.slots[i].evidence=store.append('v07-local-slot',completed);result.slots[i].persistence_status='passed';}
   catch(error){
    const failure=failureDetails(error),slot=result.slots[i];
    slot.persistence_status=failure.status;slot.continuation_status=failure.status;slot.persistence_error=failure;
    slot.unadopted_outcome=structuredClone(completed);
    result.persistence_errors.push({phase:'slot_outcome',slot:slot.slot,status:failure.status,errors:failure.errors});
    // Independent failure evidence is best effort. The return value retains
    // every completed descriptor even if this second storage channel fails.
    try{slot.unadopted_outcome_ref=store.append('v07-unadopted-local-slot',{schema_version:'N05-M07-UNADOPTED-LOCAL-SLOT-0.7',...completed,persistence_error:failure,user_final:'not_run'});}
    catch(unadoptedError){slot.unadopted_persistence_error=failureDetails(unadoptedError);}
    throw error;
   }
  }
  if(!halted){requirePriorEvidence(result,result.slots,null,'final_adoption');result.status='passed';}
 }catch(error){const f=failureDetails(error);result.status=result.status==='failed'&&result.failed>0?'failed':f.status;result.errors.push(...f.errors);result.diagnostics=mergeDiagnostics(result.diagnostics,f.diagnostics);}
 result.not_run=result.planned-result.executed;result.currently_valid=result.slots.filter(s=>s.status==='passed'&&s.persistence_status==='passed'&&(!s.continuation_status||s.continuation_status==='passed')).length;Object.assign(result,diagnosticCounts(result.diagnostics));
 for(let b=1;b<=Math.ceil(result.planned/6);b++){
  const slots=result.slots.filter(s=>s.batch===b),states=slots.map(s=>s.status==='failed'?'failed':s.continuation_status??s.status);
  result.batches.push({batch:b,status:states.every(s=>s==='passed')?'passed':states.includes('failed')?'failed':states.every(s=>s==='not_run')?'not_run':'unavailable',executed:slots.filter(s=>s.attempts===1).length,valid:slots.filter(s=>s.status==='passed').length,next_batch_allowed:false});
 }
 if(store&&claimed){
  let preparedReport=null,preparedMarkdown=null;
  result.publication_status='pending';
  try{
   const publication={...result,publication_status:'passed',report:null,report_markdown:null};
   preparedReport=store.append('v07-local-batch-result',publication);
   preparedMarkdown=store.writeBytes('v07-local-batch-result',batchMarkdown(publication),'md');
   // Neither artifact is adopted until both independent writes completed.
   result.report=preparedReport;result.report_markdown=preparedMarkdown;result.publication_status='passed';
  }catch(error){
   const failure=failureDetails(error);
   result.status=result.status==='failed'?'failed':failure.status;result.errors.push(...failure.errors);
   result.publication_status=failure.status;result.publication_error=failure;
   result.unadopted_report=preparedReport;result.unadopted_report_markdown=preparedMarkdown;
   result.report=null;result.report_markdown=null;
   // A publication failure must not leave a passed report pointer. Preserve
   // the prepared JSON separately and attempt failure evidence exactly once.
   try{result.failure=store.append('v07-local-batch-failure',{...result,failure:null,failure_markdown:null});}
   catch(failureError){result.failure_persistence_error=failureDetails(failureError);}
   try{result.failure_markdown=store.writeBytes('v07-local-batch-failure',batchMarkdown(result),'md');}
   catch(markdownError){result.failure_markdown_persistence_error=failureDetails(markdownError);}
  }
 }
 return result;
}
function batchMarkdown(result){
 return renderDiagnostics(result)+'\nLocal authored controller: planned='+result.planned+'; executed='+result.executed+'; initially_valid='+result.valid+'; currently_valid='+result.currently_valid+'; failed='+result.failed+'; gate_failure_count='+result.gate_failure_count+'; persistence_failure_count='+result.persistence_errors.length+'; publication_status='+result.publication_status+'; not_run='+result.not_run+'.\nPrior accepted raw/validation records are retained; persistence and continuation findings are separate.\nLive binding=unavailable; no retries or actual execution authorization.\n';
}
