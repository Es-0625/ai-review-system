import assert from 'node:assert/strict';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {readBaselineMeaning} from '../../wholeflow-baseline-meaning-proposal-v07/provider.mjs';
import {buildExpectationReport} from '../checker/report.mjs';
import {compareHistoricalExpectations,inspectExpectations} from '../checker/expectations.mjs';
import {inspectPolicy} from '../policy/materials.mjs';
import {validateBoundReview} from '../policy/request-binding.mjs';

const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
const identity=(a,b)=>['slot_id','case_id','repeat','arm'].every(k=>a[k]===b[k]);
const emptySchedule={schema_version:'M1-CONVERSATION-SCHEDULE-0.1',events:[],checkpoints:[]};

/** Collect exact saved contexts. A final N05 pair and its F01 historical turn
 * have different byte identities; they share only the verified slot/checkpoint.
 * Missing/invalid historical context is retained as unavailable, never scored.
 */
export function collectExpectationSubjects({evaluationRef,baseReportRef,roots}){
 const consumed=new Map(),retain=ref=>{if(!ref)return;const old=consumed.get(ref.record_ref);if(old)assert.deepEqual(old,ref,'Sidecar descriptor conflict');else consumed.set(ref.record_ref,structuredClone(ref));};
 const read=ref=>{assert.ok(ref,'Exact saved context reference missing');const value=JSON.parse(readArtifact(ref,{roots}));retain(ref);return value;};
 const evaluation=read(evaluationRef),base=read(baseReportRef),plan=read(evaluation.plan);
 assert.deepEqual(base.evaluation,evaluationRef);assert.deepEqual(base.plan,evaluation.plan);
 assert.ok(Array.isArray(plan.schedule)&&Array.isArray(plan.cases));
 const historicalPlanRef=plan.historical_source_plan;
 if(historicalPlanRef)read(historicalPlanRef);
 const subjects=[],contexts=[],exclusions=[];
 for(const scheduled of plan.schedule){
  const recorded=evaluation.rows.filter(r=>r.slot_id===scheduled.slot_id),reported=base.rows.filter(r=>r.slot_id===scheduled.slot_id);
  assert.equal(recorded.length,1,'Exactly one recorded sidecar slot required');assert.equal(reported.length,1,'Exactly one base report sidecar slot required');
  const row=recorded[0],reportRow=reported[0];assert.ok(identity(row,scheduled)&&identity(reportRow,scheduled),'Sidecar slot identity differs');
  if(reportRow.status!=='valid'){
   exclusions.push({slot_id:scheduled.slot_id,status:reportRow.status,reason:reportRow.evidence_error??reportRow.validity_errors??row.reason??'No trustworthy saved subject: '+reportRow.status});continue;
  }
  const subjectStart=subjects.length,contextStart=contexts.length;
  try{
   assert.equal(row.status,'valid','A sidecar cannot promote an invalid recorded slot');
   assert.deepEqual(reportRow.conversation,row.conversation,'Base and evaluation conversations differ');
   const source=plan.cases.find(c=>c.case_id===scheduled.case_id);assert.ok(source?.data,'Exact case binding missing');
   const caseData=read(source.data),conversation=read(row.conversation),schedule=read(conversation.schedule_ref);
   assert.equal(caseData.case_id,scheduled.case_id);assert.equal(conversation.arm,scheduled.arm);assert.equal(conversation.execution_mode,evaluation.execution_mode);
   assert.deepEqual(read(conversation.ledger_ref),caseData.ledger);assert.deepEqual(schedule,caseData.schedule??emptySchedule);
   assert.ok(row.validation,'Saved execution validation binding missing');const validation=read(row.validation);
   assert.deepEqual(validation.slot,scheduled);assert.deepEqual(validation.conversation,row.conversation);assert.ok(validation.transport_summary,'Saved factory binding missing');
   read(validation.transport_summary);
   const slot={...scheduled,case_ref:source.data,plan_ref:historicalPlanRef??null};
   for(const entry of conversation.turns){
    const outcome=read(entry.outcome_ref),checkpointIds=structuredClone(entry.checkpoint_ids);
    let subject,historical=null,context={slot_id:slot.slot_id,checkpoint_ids:checkpointIds,historical_status:'unavailable',reason:null};
    if(slot.arm==='candidate'){
     const monitor=read(entry.monitor_ref),meaning=read(monitor.meaning_artifact),request=read(meaning.request_ref),raw=read(meaning.raw_ref);
     const input=read(outcome.artifacts.input),output=read(outcome.artifacts.output);
     assert.deepEqual(request.input,input);assert.deepEqual(request.output,output);assert.equal(request.input_sha256,outcome.artifacts.input.sha256);assert.equal(request.output_sha256,outcome.artifacts.output.sha256);
     assert.equal(request.slot_id,slot.slot_id);validateBoundReview(request,raw);
     assert.deepEqual(request.current_checkpoint.mandatory_semantics,[]);assert.ok(raw.ai_rows.every(r=>r.expected_item_ids.length===0));
     subject={slot,checkpointIds,inputRef:outcome.artifacts.input,outputRef:outcome.artifacts.output,output,meaning:{ref:meaning.raw_ref,value:raw}};
     historical={arm:slot.arm,caseData,caseRef:source.data,checkpointIds,input,output,aiRows:raw.ai_rows,schedule,scheduleRef:conversation.schedule_ref,
      inputRef:outcome.artifacts.input,outputRef:outcome.artifacts.output,meaningRef:meaning.raw_ref,meaningRequestRef:meaning.request_ref};
     const reviews=conversation.reviews.filter(r=>equal(r.checkpoint_ids,checkpointIds));assert.ok(reviews.length<=1,'Ambiguous N05 checkpoint context');
     if(reviews.length){
      const link=read(reviews[0].artifact);assert.ok(link.run?.artifact,'Saved N05 run binding missing');const run=read(link.run.artifact);assert.deepEqual(run,link.run.result);
      const n05Input=read(run.provenance.model_input),n05Output=read(run.provenance.raw_model_output),n05Meaning=read(run.semantic_review.ai.response_record);
      assert.equal(n05Input.request_identity.run_id,'N05-'+slot.slot_id);assert.deepEqual(n05Output.request_identity,n05Input.request_identity);
      assert.equal(n05Output.input_sha256,run.provenance.model_input.sha256);assert.deepEqual(n05Meaning.subjects.model_input,run.provenance.model_input);assert.deepEqual(n05Meaning.subjects.raw_model_output,run.provenance.raw_model_output);
      subject={...subject,inputRef:run.provenance.model_input,outputRef:run.provenance.raw_model_output,output:n05Output,meaning:{ref:run.semantic_review.ai.response_record,value:n05Meaning}};
     }
    }else{
     assert.equal(slot.arm,'baseline');const input=read(outcome.input_ref),output=read(outcome.raw_output_ref);
     subject={slot,checkpointIds,inputRef:outcome.input_ref,outputRef:outcome.raw_output_ref,output,meaning:null,
      executionBinding:{execution_directory:evaluation.execution_directory,conversation_ref:row.conversation,factory_ref:validation.transport_summary,outcome_ref:entry.outcome_ref}};
     try{
      const meaningRef=outcome.semantic_review?.artifact;read(meaningRef);
      const meaning=readBaselineMeaning({artifact:meaningRef,inputRef:outcome.input_ref,outputRef:outcome.raw_output_ref,roots,executionMode:evaluation.execution_mode});
      historical={arm:slot.arm,caseData,caseRef:source.data,checkpointIds,input,output,aiRows:meaning.assessment.understanding,schedule,scheduleRef:conversation.schedule_ref,
       inputRef:outcome.input_ref,outputRef:outcome.raw_output_ref,meaningRef,roots,executionMode:evaluation.execution_mode};
     }catch(error){context.reason=error.message;context.error_code=error.code??null;}
    }
    if(historical)try{
     const checked=compareHistoricalExpectations(historical);for(const ref of checked.meaning_evidence_binding.consumed_refs){readArtifact(ref,{roots});retain(ref);}
     subject.historical=historical;context.historical_status='validated';
    }catch(error){context.reason=error.message;context.error_code=error.code??null;}
    if(!subject.historical)context.reason??='No separately bound historical meaning context';
    contexts.push(context);subjects.push(subject);
   }
  }catch(error){subjects.splice(subjectStart);contexts.splice(contextStart);exclusions.push({slot_id:scheduled.slot_id,status:'unavailable',reason:error.message,error_code:error.code??null});}
 }
 return {subjects,contexts,exclusions,actual_evaluation_plan:evaluation.plan,historical_source_plan:historicalPlanRef??null,consumed_refs:[...consumed.values()]};
}

export function buildExpectationSidecar(args){
 const collection=collectExpectationSubjects(args),checker=buildExpectationReport({subjects:collection.subjects}),policy=inspectPolicy(),materials=inspectExpectations();
 const refs=new Map(),consume=ref=>{readArtifact(ref,{roots:args.roots});const old=refs.get(ref.record_ref);if(old)assert.deepEqual(old,ref);else refs.set(ref.record_ref,structuredClone(ref));};
 // Captures the checker's returned execution and historical validation closure,
 // including original comparator/material references. It never refreshes pins.
 const walk=value=>{if(!value||typeof value!=='object')return;if(typeof value.record_ref==='string'&&typeof value.sha256==='string'&&Number.isSafeInteger(value.bytes)){consume(value);return;}for(const item of Object.values(value))walk(item);};
 collection.consumed_refs.forEach(consume);walk(checker);walk(policy);walk(materials.refs);
 const unavailable=collection.contexts.filter(c=>c.historical_status!=='validated');
 return {schema_version:'M1-WHOLEFLOW-EXPECTATION-SIDECAR-0.1',evaluation:args.evaluationRef,base_report:args.baseReportRef,
  actual_evaluation_plan:collection.actual_evaluation_plan,historical_source_plan:collection.historical_source_plan,
  shared_policy:policy,applied_expectations:materials.refs.applied_expectations_ref,
  collection:{status:collection.exclusions.some(r=>r.status==='unavailable')||unavailable.length?'partially_unavailable':'collected',
   subject_count:collection.subjects.length,historical_contexts:collection.contexts,historical_unavailable_subjects:unavailable.length,exclusions:collection.exclusions},
  checker,consumed_refs:[...refs.values()],production_report_wired:true,final_wholeflow_closure:false,
  criterion_count_unit:'criterion rows, not unique important causes',unique_important_error_causes:null,unique_cause_status:'manual_not_evaluated',
  semantic_accuracy_verified:false,model_visible:false,actual_new_model_calls:0,...limits};
}

export function expectationSummary(sidecar,ref){
 return {ref,base_report:sidecar.base_report,status:sidecar.collection.status,
  historical:structuredClone(sidecar.checker.historical),applied:structuredClone(sidecar.checker.applied),
  historical_unavailable_subjects:sidecar.collection.historical_unavailable_subjects,excluded_contexts:sidecar.collection.exclusions.length,
  axes_merged:false,semantic_accuracy_verified:false,user_final:'not_run'};
}
export function renderExpectationSection(report){
 const side=report.expectation_sidecar,h=side.historical,a=side.applied;
 return ['','<!-- M1-SEPARATE-EXPECTATIONS-0.1 -->','## Separate expectation comparisons','',
  'Sidecar: '+side.ref.record_ref,'Base report: '+side.base_report.record_ref,
  'Historical: '+h.status+'; eligible fields='+h.eligible_fields+'; mismatches='+h.mismatches+'; mismatch rate='+String(h.mismatch_rate)+'.',
  'Applied: '+a.status+'; eligible fields='+a.eligible_fields+'; mismatches='+a.mismatches+'; mismatch rate='+String(a.mismatch_rate)+'.',
  'Unavailable historical contexts='+side.historical_unavailable_subjects+'; excluded contexts='+side.excluded_contexts+'.',
  'Historical mismatches remain in expectation_coverage. Zero eligible is not_evaluated with a null rate. Criterion rows do not count unique important causes; that count remains manual/null.',
  '<!-- END-M1-SEPARATE-EXPECTATIONS-0.1 -->',''].join('\n');
}

/** Independent raw replay at each final boundary, with no cached sidecar trust. */
export function inspectExpectationSidecar({args,evaluation,saved}){
 assert.ok(saved.base&&saved.sidecar,'Saved immutable base report and expectation sidecar required');
 const read=ref=>JSON.parse(readArtifact(ref,{roots:args.roots})),report=read(saved.json),base=read(saved.base),sidecar=read(saved.sidecar);
 const {expectation_sidecar,...retainedBase}=report;assert.deepEqual(retainedBase,base,'Enriched main report changed the immutable base report');
 assert.deepEqual(sidecar,buildExpectationSidecar({evaluationRef:evaluation.artifact,baseReportRef:saved.base,roots:args.roots}),'Saved expectation sidecar differs from raw replay');
 assert.deepEqual(expectation_sidecar,expectationSummary(sidecar,saved.sidecar),'Saved expectation metadata differs');
 for(const ref of [...sidecar.consumed_refs,saved.base,saved.sidecar,saved.json])readArtifact(ref,{roots:args.roots});
 return sidecar;
}
