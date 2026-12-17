import assert from 'node:assert/strict';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectControl} from '../general-m07-candidate-proposal-v02/candidate/src/intake.mjs';
import {buildWholeflowReport as baseReport,aggregateReportRows} from '../wholeflow-observation-quality-v04/report-base.mjs';
import {observeFinalReview} from '../wholeflow-observation-quality-v04/observer.mjs';
import {inspectObservationPolicy} from '../wholeflow-observation-quality-v04/policy.mjs';
import {createReaderEvidence} from '../wholeflow-observation-quality-v04/reader-evidence.mjs';
import {inspectWiring,WIRING} from '../wholeflow-observation-wiring-v02/bindings.mjs';
import {inspectSlotBinding} from '../wholeflow-observation-wiring-v02/slot-binding.mjs';
import {inspectFailurePolicy,failureDecision} from './policy.mjs';
import {inspectFailedSlot} from './failure-evidence.mjs';
const axes=['observation_status','quality_status','product_adoption','report_delivery','render_check'];
const finalizers=new WeakMap();
export function compareObservationRows(a,b){
 const complete=row=>row?.status==='valid'&&row.observation_status==='valid'&&row.quality_status!=='undetermined'&&row.reviews?.length>0&&row.reviews.every(r=>r.quality_status!=='undetermined'&&Number.isSafeInteger(r.important_correction_rows)&&r.important_correction_rows>=0&&!r.meaning_rows.some(m=>m.status==='undetermined')&&!(r.understanding_rows??[]).some(m=>m.status==='undetermined'));
 const match=complete(a)&&complete(b)&&equal(a.reviews.map(r=>r.checkpoint_ids),b.reviews.map(r=>r.checkpoint_ids));
 return {comparable_review_rows:!!match,reason:match?null:'Both complete trustworthy raw final reviews at matching checkpoints are required; undetermined, missing, not_run and normal zero-report holds are not zero errors.',
  candidate_correction_rows:match?a.reviews.reduce((n,r)=>n+r.important_correction_rows,0):null,
  baseline_correction_rows:match?b.reviews.reduce((n,r)=>n+r.important_correction_rows,0):null,
  unique_important_error_causes:null,user_final:'not_run'};
}
export async function buildWholeflowReport({evaluationRef,roots}){
 const read=ref=>JSON.parse(readArtifact(ref,{roots})),evaluation=read(evaluationRef);
 assert.equal(evaluation.schema_version,'M1-WHOLEFLOW-PAIR-RESULT-0.2');
 assert.equal(evaluation.wiring_contract,WIRING,'Trace-less historical results are not fully wired');
 const policyArgs={policyRef:evaluation.policy,planRef:evaluation.plan,permissionRef:evaluation.permission,sourceManifestRef:evaluation.source_manifest,roots,wiringRef:evaluation.wiring,executionMode:evaluation.execution_mode};
 inspectObservationPolicy(policyArgs);
 const dependencies=new Map(),add=(ref,slot=null)=>{if(!ref)return;const key=JSON.stringify(ref);if(!dependencies.has(key))dependencies.set(key,{ref:structuredClone(ref),global:false,slots:new Set()});const item=dependencies.get(key);if(slot===null)item.global=true;else item.slots.add(slot);};
 const policyTracking=createReaderEvidence(roots);policyTracking.policy(policyArgs);for(const ref of policyTracking.evidence)add(ref);add(evaluationRef);
 const planTracking=createReaderEvidence(roots),plan=planTracking.plan(evaluation.plan),cases=new Map(plan.cases.map(c=>[c.case_id,read(c.data)]));
 for(const ref of planTracking.evidence)add(ref);
 const wiring=inspectWiring(policyArgs,plan);for(const ref of wiring.consumed_refs)add(ref);
 const failurePolicy=inspectFailurePolicy(policyArgs);assert.deepEqual(evaluation.independent_failure_policy,failurePolicy.policy_ref);
 for(const ref of failurePolicy.consumed_refs)add(ref);
 const scheduling=new Map();let consecutiveFailures=0;
 for(let i=0;i<evaluation.rows.length;i++){
  const row=evaluation.rows[i],slot=plan.schedule[i],next=plan.schedule[i+1]??null;
  for(const key of ['slot_id','case_id','repeat','arm'])assert.equal(row[key],slot[key]);
  const laterExecuted=evaluation.rows.slice(i+1).some(r=>r.status!=='not_run');
  if(row.scheduling_record){
   const saved=read(row.scheduling_record);add(row.scheduling_record,row.slot_id);
   assert.equal(row.status,'unavailable','A preserved failure cannot become a valid observation');
   assert.deepEqual(saved.slot,slot);assert.deepEqual(saved.decision,row.scheduling_decision);
   assert.deepEqual(saved.diagnostic,row.wiring_failure);
   if(saved.schema_version==='M1-INDEPENDENT-FAILURE-DECISION-0.1'){
    assert.deepEqual(saved.plan,evaluation.plan);assert.deepEqual(saved.permission,evaluation.permission);
    assert.deepEqual(saved.source_manifest,evaluation.source_manifest);assert.deepEqual(saved.policy,failurePolicy.policy_ref);
    assert.deepEqual(saved.next_slot,next,'Decision must name the next planned independent slot');
    const verified=inspectFailedSlot({slot,diagnosticRef:row.wiring_failure,roots,executionDirectory:evaluation.execution_directory});
    assert.deepEqual(saved.verified,verified);for(const ref of verified.consumed_refs)add(ref,row.slot_id);
    const decision=failureDecision({verified,consecutiveFailures,hasNext:next!==null,policy:failurePolicy.policy});
    assert.deepEqual(saved.decision,decision);consecutiveFailures=decision.consecutive_failures;
    const ctrl=saved.current_control;assert.equal(ctrl.schema_version,'M1-WHOLEFLOW-CONTROL-0.1');
    assert.equal(ctrl.authorized,true);assert.equal(ctrl.action,'none');
    assert.deepEqual(ctrl.plan,evaluation.plan);assert.deepEqual(ctrl.permission,evaluation.permission);assert.deepEqual(ctrl.source_manifest,evaluation.source_manifest);
    assert.equal(saved.actual_new_model_calls,0);assert.equal(saved.automatic_retries,0);
    assert.equal(saved.user_final,'not_run');assert.equal(saved.approval_expanded,false);assert.equal(saved.R3_B,'undetermined');assert.equal(saved.M1_complete,false);
    if(!decision.allowed)assert.equal(laterExecuted,false,'A recorded stop cannot have later executions');
    scheduling.set(row.slot_id,{recorded:saved.decision,record:row.scheduling_record,verification_status:'verified_historical_decision',current_execution_authority:false});
   }else{
    assert.equal(saved.schema_version,'M1-INDEPENDENT-FAILURE-BLOCKED-0.1');assert.equal(saved.decision.allowed,false);assert.equal(laterExecuted,false);
    scheduling.set(row.slot_id,{recorded:saved.decision,record:row.scheduling_record,verification_status:'verified_block_record',current_execution_authority:false});
   }
  }else if(row.status==='valid')consecutiveFailures=0;
  else if(row.status!=='not_run'){
   assert.equal(laterExecuted,false,'No later execution is allowed without a preserved continuation receipt');
   scheduling.set(row.slot_id,{recorded:row.scheduling_decision??null,record:null,verification_status:'unavailable',current_execution_authority:false});
  }
 }
 const observations=new Map(),validities=new Map();
 for(const row of evaluation.rows){
  if(row.status==='not_run'||!row.conversation)continue;
  const observation=await observeFinalReview({conversationRef:row.conversation,roots,purpose:'historical_diagnostic'});
  for(const ref of observation.evidence)add(ref,row.slot_id);add(row.validation,row.slot_id);
  try{
   const checked=read(row.validation);assert.deepEqual(checked.slot,plan.schedule.find(s=>s.slot_id===row.slot_id));assert.deepEqual(checked.conversation,row.conversation);assert.deepEqual(checked.validity.observation,row.observation);
   add(checked.transport_summary,row.slot_id);add(checked.prompt_summary,row.slot_id);
   const bound=inspectSlotBinding({slot:checked.slot,conversationRef:row.conversation,originalFactoryRef:checked.transport_summary,promptSummaryRef:checked.prompt_summary,roots,executionDirectory:evaluation.execution_directory,expectedBinding:checked.wiring});
   for(const ref of bound.consumed_refs)add(ref,row.slot_id);
   for(const axis of axes)assert.deepEqual(row.observation[axis],observation[axis],'Saved '+axis+' differs from exact recheck');
   assert.deepEqual(row.observation.reviews,observation.reviews);
   if(row.status==='valid'){
    assert.equal(row.observation.next_independent_case.allowed,true);assert.deepEqual(row.observation.policy_ref,evaluation.policy);
    const savedCurrent=row.observation.current_control;
    const controls=createReaderEvidence(roots);controls.control(savedCurrent?.control);for(const ref of controls.evidence)add(ref,row.slot_id);
    const current=inspectControl({manifest:{request_identity:observation.request_identity},control:savedCurrent?.control,roots,executionMode:evaluation.execution_mode});
    for(const ref of current.row.evidence_refs)add(ref,row.slot_id);
    assert.equal(current.row.status,'passed');assert.deepEqual(current,savedCurrent);
   }
  }catch(error){observation.observation_status='unavailable';observation.next_independent_case={allowed:false,reason:error.message};observation.errors.push({code:'REPORT_BINDING',message:error.message});}
  observations.set(row.slot_id,observation);validities.set(row.slot_id,{status:observation.observation_status,errors:observation.errors,audit:observation.audit??{actual_model_calls:null,simulated_model_calls:null}});
 }
 // The copied base changes only schema admission and injection of independently
 // rechecked validity. Original comparison, expectation and source checks execute.
 const base=baseReport({evaluationRef,roots,observationBySlot:validities});
 // Every base reader descriptor is either already scoped to its observed row or
 // becomes a report-wide dependency. Hidden baseline/semantic reads are covered
 // by the original observer's captured dependencies; plan/case/source are above.
 for(const ref of base.evidence)if(!dependencies.has(JSON.stringify(ref)))add(ref);
 function finalize(){
  const failures=[];
  for(const item of dependencies.values())try{readArtifact(item.ref,{roots});}catch(error){failures.push({code:'REPORT_EVIDENCE_INTEGRITY',record:item.ref,scope:item.global?'report':'rows',slots:[...item.slots],message:error.message});}
  for(const row of base.rows){
   const affected=failures.filter(f=>f.scope==='report'||f.slots.includes(row.slot_id));if(!affected.length||row.status==='not_run')continue;
   row.status='unavailable';row.evidence_error='Report integrity: '+affected.map(f=>f.record.record_ref+': '+f.message).join('; ');
   row.validity_errors=[...(row.validity_errors??[]).filter(e=>e?.code!=='REPORT_EVIDENCE_INTEGRITY'),...affected];row.structural_fingerprint=null;row.review_fingerprint=null;row.actual_model_calls=null;row.simulated_model_calls=null;
   const obs=observations.get(row.slot_id);if(obs){obs.observation_status='unavailable';obs.errors=[...obs.errors.filter(e=>e.code!=='REPORT_EVIDENCE_INTEGRITY'),...affected];obs.next_independent_case={allowed:false,reason:row.evidence_error};}
  }
  // No await or further evidence reads after this report-wide barrier. Aggregate
  // computation is pure; actual recorded later execution/decisions stay visible.
  const report=aggregateReportRows({evaluationRef,evaluation,plan,cases,rows:base.rows,evidence:base.evidence});
 for(const row of report.rows){
  const obs=observations.get(row.slot_id),recorded=evaluation.rows.find(r=>r.slot_id===row.slot_id);
  row.observation_status=row.status==='unavailable'?'unavailable':obs?.observation_status??(row.status==='valid'?'valid':'unavailable');
  row.observation_execution=row.status==='not_run'?'not_run':'executed';
  row.quality_status=obs?.quality_status??'not_run';row.product_adoption=obs?.product_adoption??'not_run';
  row.report_delivery=obs?.report_delivery??{status:'not_run',reason:'No final review delivery executed'};
  row.render_check=obs?.render_check??{status:'not_run',reason:'No final review rendering check executed'};
  row.next_independent_case=row.status==='valid'?(recorded?.observation?.next_independent_case??{allowed:false,reason:'No verified execution permission'}):{allowed:false,reason:row.evidence_error??recorded?.reason??'Not executed or unavailable'};
  row.recorded_next_independent_case=recorded?.observation?.next_independent_case??null;row.recorded_validation=recorded?.validation??null;
  const decision=scheduling.get(row.slot_id);
  row.execution_continuation=decision?{...decision,verification_status:failures.some(f=>f.scope==='report'||f.slots.includes(row.slot_id))?'unavailable':decision.verification_status}:
   {recorded:recorded?.observation?.next_independent_case??null,record:recorded?.validation??null,verification_status:row.status==='valid'?'verified_observation_policy':row.status==='not_run'?'not_run':'unavailable',current_execution_authority:false};
  row.recorded_actual_model_calls=recorded?.actual_model_calls??null;row.recorded_simulated_model_calls=recorded?.simulated_model_calls??null;
  row.product_terminal_state=obs?.product_terminal_state??row.terminal_state;
  row.review_missing_reason=!row.reviews.length?(row.status==='valid'?'Normal product terminal state has no final review':'No trustworthy final review available'):null;
  row.unique_important_error_causes=null;
  row.reviews=row.reviews.map((review,index)=>({...review,quality_status:obs?.reviews[index]?.quality_status??'not_run',
   understanding_family:obs?.reviews[index]?.understanding_family??null,understanding_rows:obs?.reviews[index]?.understanding_rows??[],unique_important_error_causes:null}));
 }
 report.quality_counts=Object.fromEntries(['provisionally_aligned','violation','undetermined','not_run'].map(k=>[k,report.rows.filter(r=>r.quality_status===k).length]));
 report.observation_counts=Object.fromEntries(['valid','invalid','unavailable'].map(k=>[k,report.rows.filter(r=>r.observation_status===k&&r.observation_execution!=='not_run').length]));
 report.review_pairs=report.review_pairs.map(pair=>({...pair,...compareObservationRows(...['candidate','baseline'].map(arm=>report.rows.find(r=>r.case_id===pair.case_id&&r.repeat===pair.repeat&&r.arm===arm)))}));
 report.all_review_pairs_comparable=report.review_pairs.every(p=>p.comparable_review_rows);
 report.policy=evaluation.policy;report.schema_version='M1-WHOLEFLOW-OBSERVATION-REPORT-0.1';report.unique_important_error_causes=null;
 report.wiring_contract=WIRING;report.wiring=evaluation.wiring;
 report.independent_failure_policy=evaluation.independent_failure_policy;
 report.important_correction_unit='N05 criterion rows at shared raw FINAL-review checkpoints, not unique important error causes';
 report.observation_is_quality_pass=false;report.original_trial_regraded=false;report.final_review_axes_only=true;
 report.report_integrity={status:failures.length?'unavailable':'passed',synchronous:true,evidence_count:dependencies.size,failures};
 finalizers.set(report,finalize);
 return report;
 }
 return finalize();
}
export async function saveWholeflowReport(args){
 const built=await buildWholeflowReport(args);
 // The await above is itself a publication boundary. Recheck synchronously again
 // and recompute purely before either JSON or Markdown is written.
 const report=finalizers.get(built)?.()??built,store=new ArtifactStore(args.directory),json=store.append('observation-report',report);
 const esc=x=>String(x??'unknown').replaceAll('|','\\|').replaceAll('\n',' ');
 const lines=['# Final-review observation and quality','',
  'Observation validity is evidence integrity. It is not quality success, product adoption or user approval.',
  'The checkpoint is raw_final_review_before_adoption. Report delivery and render status describe only the FINAL review, not a hold notice.','',
  '| Slot | observation_status | quality_status | product_adoption | report_delivery | render_check | observation policy allows next | recorded scheduling | scheduling verification | integrity reason | user_final |',
  '|---|---|---|---|---|---|---|---|---|---|---|',
  ...report.rows.map(r=>'| '+[r.slot_id,r.observation_execution==='not_run'?'unavailable (not_run)':r.observation_status,r.quality_status,r.product_adoption,r.report_delivery?.status,r.render_check?.status,r.next_independent_case?.allowed??false,r.execution_continuation.recorded?.allowed??null,r.execution_continuation.verification_status,r.evidence_error??null,'not_run'].map(esc).join(' | ')+' |'),'',
  'Counts: '+JSON.stringify(report.counts)+'; quality: '+JSON.stringify(report.quality_counts)+'.','',
  'Comparison counts are N05 criterion rows, not unique important error causes. Unknown, missing, undetermined and normal zero-report holds remain null, never zero errors.',
  'Unavailable observations remain excluded from valid comparisons. A separate verified terminal-failure scheduling receipt may have allowed the next independent slot. Recorded scheduling is history, not current execution authority, quality success, retry or product delivery.',
  'R3_B=undetermined; M1_complete=false; user_final=not_run; approval_expanded=false. Policy approval does not confirm any final report.',''];
 const markdown=store.writeBytes('observation-report',lines.join('\n'),'md');return {report,json,markdown};
}
