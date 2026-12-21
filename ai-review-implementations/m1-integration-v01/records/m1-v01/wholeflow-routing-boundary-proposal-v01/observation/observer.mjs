import assert from 'node:assert/strict';
import {sha256,jsonBytes,aggregate} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectControl,receive,buildModelInput} from '../../general-m07-candidate-proposal-v02/candidate/src/intake.mjs';
import {validateReview as validateFinal} from '../../general-m07-candidate-proposal-v02/candidate/src/review-validator.mjs';
import {validateReview as validateF01Meaning} from '../../general-m07-candidate-proposal-v02/candidate/vendor/f01/review-record.mjs';
import {validateModelOutput} from '../../general-m07-candidate-proposal-v02/candidate/vendor/f01/contract.mjs';
import {inspectSemantic} from '../../wholeflow-n05-policy-runtime-proposal-v03/semantic.mjs';
import {validateM07Policy} from '../../d07-meaning-policy-v05/index.mjs';
import {validateBaseline} from '../../wholeflow-baseline-proposal-v02/baseline-validator.mjs';
import {reviewProjection} from '../../wholeflow-baseline-meaning-proposal-v07/contract.mjs';
import {observedProjection} from '../../general-m07-candidate-proposal-v02/candidate/evaluation/report.mjs';
import {auditConversation} from '../../wholeflow-conversation-audit-proposal-v03/audit.mjs';
import {inspectConversationValidity} from '../controller/runner.mjs';
import {CHECKPOINT,inspectObservationPolicy} from '../../wholeflow-observation-quality-v04/policy.mjs';
import {createReaderEvidence} from '../../wholeflow-observation-quality-v04/reader-evidence.mjs';
import {inspectConversationOrder} from './conversation-integrity.mjs';
import {inspectRequiredRoles} from '../../wholeflow-observation-quality-v04/role-completeness.mjs';
const ids=Array.from({length:8},(_,i)=>'N05-M0'+(i+1));
const quality=rows=>rows.some(r=>r.status==='violation')?'violation':rows.some(r=>r.status==='undetermined')?'undetermined':'provisionally_aligned';
const unavailable=message=>Object.assign(new Error(message),{status:'unavailable'});
const required=(ref,label)=>{if(!ref)throw unavailable('Missing '+label);return ref;};

// Read-only: all product functions remain unchanged. A report is observed from the
// raw checkpoint, never promoted into an accepted product history or delivery.
export async function observeFinalReview(args){
 const {conversationRef,roots,purpose='new_evaluation'}=args;
 const tracking=createReaderEvidence(roots),{evidence}=tracking,readArtifact=tracking.bytes,read=ref=>tracking.read(required(ref,'artifact'));
 const readBaselineOutcome=tracking.baselineOutcome,readBaselineMeaning=tracking.baselineMeaning;
 const result={schema_version:'M1-FINAL-REVIEW-OBSERVATION-0.1',checkpoint:CHECKPOINT,purpose,conversation:conversationRef,
  observation_status:'unavailable',quality_status:'not_run',product_adoption:'not_run',report_delivery:{status:'not_run',reason:'No actual user-report delivery observed'},render_check:{status:'not_run',reason:'No render check observed'},
  next_independent_case:{allowed:false,reason:'Evidence or policy not verified'},same_conversation_continuation:false,blocked_output_downstream_use:false,
  reviews:[],errors:[],audit:null,policy_ref:args.policyRef??null,current_control:null,actual_new_model_calls:0,automatic_retries:0,
  original_trial_regraded:false,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false,evidence};
 let mode,identity;
 const control=(value,expected)=>{
  tracking.control(value);
  const checked=inspectControl({manifest:{request_identity:expected},control:value,roots,executionMode:mode});
  assert.equal(checked.row.status,'passed','Current/recorded control blocks observation: '+checked.row.reason);
  tracking.refs(checked.row.evidence_refs);return checked;
 };
 const savedControls=(refs,expected,baseline)=>{
  assert.ok(refs?.length,'Required recorded controls missing');
  for(const ref of refs){const item=read(ref),actual=control(baseline?item.result?.control:item.control,expected);
   if(baseline){assert.equal(item.shared_predicate,'inspectControl');assert.deepEqual(item.result,actual);}}
 };
 const review=(entry,input,output,rows,m07,inputRef,rawRef,meaningRef,checkerRef,q)=>{
  assert.deepEqual(rows.map(r=>r.check_id),ids);assert.ok(rows.every(r=>['aligned','violation','undetermined'].includes(r.status)));
  return {checkpoint_ids:entry.checkpoint_ids,checkpoint:CHECKPOINT,input:inputRef,raw_output:rawRef,meaning_record:meaningRef,checker:checkerRef,
   projection:observedProjection(output,input),meaning_rows:rows,m07_assessment:m07,quality_status:q,
   important_correction_rows:rows.some(r=>r.status==='undetermined')?null:rows.filter(r=>r.status==='violation').length,
   undetermined_rows:rows.filter(r=>r.status==='undetermined').length,unique_important_error_causes:null,user_final:'not_run'};
 };
 try{
  assert.ok(['new_evaluation','historical_diagnostic'].includes(purpose));
  if(purpose==='new_evaluation'){inspectObservationPolicy(args);tracking.policy(args);}
  const c=read(conversationRef);mode=c.execution_mode;assert.ok(['live','simulation'].includes(mode));
  assert.equal(c.schema_version,'M1-CONVERSATION-0.2');assert.equal(c.user_final,'not_run');assert.equal(c.approval_expanded,false);assert.equal(c.automatic_retries,0);
  assert.equal(c.protocol_error,null,'Protocol failure is not a quality-only observation');assert.deepEqual(c.pending_scripted_events,[],'Unobserved scripted events still stop');
  assert.ok(c.turns.length>0);assert.notEqual(c.terminal_reason,'no_new_answer_in_fixed_ledger');
  const ledger=read(c.ledger_ref),schedule=read(c.schedule_ref);assert.equal(c.initial_sources_sha256,sha256(jsonBytes(ledger.initial_sources)));
  const allowedSources=[...ledger.initial_sources,...ledger.answer_ledger.map(a=>a.source),...(schedule.events??[]).map(e=>e.source).filter(Boolean)];
  function sourceBinding(input){for(const s of input.sources)assert.ok(allowedSources.some(x=>JSON.stringify(x)===JSON.stringify(s)),'Source differs from fixed case ledger/schedule');}
  const audit=auditConversation({conversationRef,roots}).result;result.audit=audit;tracking.refs(audit.evidence);
  assert.equal(audit.status,'passed','Complete role/call binding is required');
  result.role_completeness=inspectRequiredRoles({conversation:c,audit,tracking});
  for(let i=0;i<c.turns.length;i++){
   const entry=c.turns[i],out=read(entry.outcome_ref),monitor=read(entry.monitor_ref),last=i===c.turns.length-1;
   assert.equal(c.arm==='baseline'?monitor.disposed:monitor.monitor_disposed,true);assert.equal(c.arm==='baseline'?monitor.interrupted:monitor.monitor_interrupted,false,'Interrupted monitor stops observation');
   if(c.arm==='baseline'){
    const input=read(out.input_ref);sourceBinding(input);identity={request_id:input.request_id,accepted_revision:out.revision};
    savedControls(out.control_refs,identity,true);
    const check=read(required(out.check_ref,'actual structural checker')),tested=validateBaseline({inputBytes:readArtifact(out.input_ref,{roots}),outputBytes:readArtifact(required(out.raw_output_ref,'raw final output'),{roots})});
    assert.deepEqual(check,tested,'Recorded baseline checker differs from actual replay');assert.equal(tested.status,'passed');
    const meaning=readBaselineMeaning({artifact:required(out.semantic_review?.artifact,'meaning response'),inputRef:out.input_ref,outputRef:out.raw_output_ref,roots,executionMode:mode});
    assert.equal(out.semantic_review.ai_status,meaning.result.semantic_status);assert.equal(out.semantic_review.required,true);
    if(tested.output.status!=='review'){readBaselineOutcome(entry.outcome_ref,roots);assert.equal(meaning.result.can_adopt,true,'Intermediate meaning failure is outside policy A');continue;}
    const output=tested.output,q=meaning.result.semantic_status;assert.ok(['provisionally_aligned','violation','undetermined'].includes(q));
    if(q!=='provisionally_aligned'){
     assert.equal(last,true,'Only terminal final-review quality may be failed');
     assert.equal(out.accepted,false);assert.equal(out.report_ref,null);assert.equal(out.delivery_ref,null);assert.equal(out.render_check_ref,null);
     assert.deepEqual(out.delivered_question_ids,[]);assert.equal(out.error?.code,'MEANING_'+q.toUpperCase());assert.equal(out.error?.original_transport_error,null);
    }else readBaselineOutcome(entry.outcome_ref,roots);
    result.product_adoption=out.accepted?'accepted':'blocked';
    result.render_check=out.render_check_ref?{status:read(out.render_check_ref).status,record:out.render_check_ref}:{status:'not_run',reason:'Product meaning gate stopped before rendering'};
    const p=reviewProjection(input,output);
    result.reviews.push({...review(entry,p.input,p.output,meaning.assessment.review.verdicts,meaning.assessment.review.m07_assessment,out.input_ref,out.raw_output_ref,out.semantic_review.artifact,out.check_ref,q),
     understanding_family:'B-M01-M08',understanding_rows:meaning.assessment.understanding});
   }else{
    assert.equal(c.arm,'candidate');assert.equal(out.kind,'model_output');assert.equal(out.report.automatic.status,'passed');assert.equal(out.report.adoption.accepted,true,'Invalid intermediate F01 output cannot consume an answer');
    assert.equal(out.report.review_status.ai.status,'provisionally_aligned','F01 meaning failure remains blocking');
    const meaning=read(required(monitor.meaning_artifact,'F01 meaning')),request=read(meaning.request_ref),raw=read(meaning.raw_ref);
    assert.equal(meaning.status,'passed');assert.equal(meaning.response_evidence_adopted,true);validateF01Meaning(request,raw);
    assert.ok(raw.ai_rows.every(r=>r.ai_result==='provisionally_aligned'));assert.equal(request.input_sha256,out.artifacts.input.sha256);assert.equal(request.output_sha256,out.artifacts.output.sha256);
    assert.deepEqual(request.input,read(out.artifacts.input));assert.deepEqual(request.output,read(out.artifacts.output));sourceBinding(request.input);
    identity={request_id:request.input.request_id,turn_id:request.input.turn_id,accepted_revision:out.state.revision};
    const checker=read(required(out.artifacts.checkerObservation,'actual F01 structural checker')),runtime=read(out.artifacts.runtimeBefore);
    assert.equal(checker.checker_ran,true);assert.equal(checker.returned_report.automatic.status,'passed');
    const actual=validateModelOutput({inputBytes:readArtifact(out.artifacts.input,{roots}),outputBytes:readArtifact(out.artifacts.output,{roots}),runtimeSnapshot:runtime.observed,state:request.state});
    assert.equal(actual.automatic.status,'passed','Intermediate F01 structural replay must pass');
    assert.deepEqual(actual.automatic,checker.returned_report.automatic);
   }
  }
  result.conversation_integrity=inspectConversationOrder({conversation:c,roots,tracking,allowRoutingHold:args.allowRoutingHold===true});
  if(c.arm==='candidate')for(let i=0;i<c.reviews.length;i++){
   const entry=c.reviews[i],link=read(entry.artifact),run=read(required(link.run?.artifact,'final run'));
   assert.deepEqual(run,link.run.result);assert.equal(link.bridge.status,'passed');assert.equal(link.bridge.n05_dispatch_allowed,true);
   identity=run.request_identity;const manifest=read(run.provenance.received_input);
   savedControls(run.provenance.current_control_records,identity,false);
   const saved=read(run.provenance.current_control_records.at(-1));
   tracking.intake(run.provenance.received_input,saved.control);
   const intake=await receive({manifest,roots,currentControl:saved.control,executionMode:mode});
   tracking.refs(intake.subjects);for(const row of intake.rows)tracking.refs(row.evidence_refs);
   assert.ok(intake.rows.every(r=>!r.required||r.status==='passed'),'F01 handoff/source obligations remain blocking');
   const input=read(run.provenance.model_input),output=read(run.provenance.raw_model_output);sourceBinding(input);
   assert.deepEqual(buildModelInput(intake.bundle,input.source_binding.gate_record),input,'Model input must derive from actual F01 source binding');
   const record=read(required(run.semantic_review.ai.response_record,'meaning response')),actor=read(record.actor_record);
   tracking.semanticAI({requestRef:run.semantic_review.ai.request_record,responseRef:run.semantic_review.ai.response_record,inputRef:run.provenance.model_input,outputRef:run.provenance.raw_model_output});
   const meaning=await inspectSemantic({request_identity:identity,inputRef:run.provenance.model_input,outputRef:run.provenance.raw_model_output,
    roots,evidence:{ai:{request:run.semantic_review.ai.request_record,response:run.semantic_review.ai.response_record}},trustedActors:[record.actor_record]});
   tracking.refs(meaning.check.evidence_refs);
   const q=meaning.status.ai.status;assert.ok(['provisionally_aligned','violation','undetermined'].includes(q),'Valid complete candidate meaning response required');
   assert.equal(actor.source_kind,mode==='live'?'model_transport':'local_fixture');
   assert.equal(validateM07Policy({input,output,assessment:record.m07_assessment,verdicts:record.verdicts}).status,'passed');
   assert.equal(run.semantic_review.ai.status,q);assert.equal(run.semantic_review.user_final.status,'not_run');
   const tested=validateFinal({input,inputBytes:readArtifact(run.provenance.model_input,{roots}),outputBytes:readArtifact(run.provenance.raw_model_output,{roots}),semanticCheck:meaning.check});
   const check=read(required(run.review_validation.record,'actual final checker'));
   assert.deepEqual(check.rows,tested.rows,'All recorded candidate rows, including V13, must exactly match original validator replay');
   assert.equal(check.status,aggregate(tested.rows));assert.equal(run.review_validation.status,check.status);
   assert.equal(tested.output.mode,'review','F01 recheck is not a final review');assert.equal(tested.rows.length,13);
   assert.ok(tested.rows.slice(0,12).every(r=>r.required&&r.status==='passed'),'Every structural final-review obligation must pass');
   assert.equal(tested.rows[12].status,q==='violation'?'failed':q==='undetermined'?'unavailable':'passed');
   assert.deepEqual(check.request_identity,identity);assert.ok(check.subjects.some(ref=>JSON.stringify(ref)===JSON.stringify(run.provenance.raw_model_output)));
   if(q!=='provisionally_aligned'){
    assert.equal(i,c.reviews.length-1,'Only terminal failed quality may be observed');
    assert.equal(run.adopted_review,null);assert.equal(run.published_report,null);assert.equal(run.rendering_validation.status,'not_run');assert.equal(run.rendering_validation.record,null);
    assert.equal(link.run.candidate_report,null);assert.equal(run.notice.reason_code,'semantic_blocked');
    assert.ok(run.failures.length>0&&run.failures.every(f=>f.code==='N05-V13'),'Nonsemantic execution failure remains blocking');
   }else{assert.deepEqual(run.failures,[],'Nonsemantic execution failure remains blocking');assert.equal(run.execution_status,'completed');assert.deepEqual(run.adopted_review,run.provenance.raw_model_output);readArtifact(run.published_report,{roots});assert.equal(read(run.rendering_validation.record).status,'passed');}
   result.product_adoption=run.adopted_review?'accepted':'blocked';result.render_check={status:run.rendering_validation.status,record:run.rendering_validation.record};
   result.reviews.push(review(entry,input,output,record.verdicts,record.m07_assessment,run.provenance.model_input,run.provenance.raw_model_output,run.semantic_review.ai.response_record,run.review_validation.record,q));
  }
  const routingHold=result.conversation_integrity.routing_hold;
  if(routingHold){
   assert.equal(args.allowRoutingHold,true);assert.equal(c.terminal_reason,'routing_passed_undetermined');assert.equal(c.final_review,null);
   // Earlier reports remain historical records; they are not the final quality of this incomplete conversation.
   result.prior_reviews=result.reviews;result.reviews=[];result.quality_status='not_run';result.product_adoption='blocked';
   result.render_check={status:'not_run',reason:'Final routing hold: no current report rendered'};
  }else if(!result.reviews.length){
   const old=inspectConversationValidity(conversationRef,roots);assert.equal(old.status,'valid');
   assert.ok(['on_hold','out_of_scope'].includes(c.status),'Only normal hold/out-of-scope may have no final review');
   result.quality_status='not_run';result.product_adoption='not_run';
  }else result.quality_status=result.reviews.some(r=>r.quality_status==='violation')?'violation':result.reviews.some(r=>r.quality_status==='undetermined')?'undetermined':'provisionally_aligned';
  if(purpose==='new_evaluation'){
   if(typeof args.currentControlProvider!=='function')throw unavailable('Final synchronous current control provider missing');
   const current=args.currentControlProvider({request_identity:identity,checkpoint:CHECKPOINT});assert.ok(!current?.then,'Final current control must be synchronous');
   result.current_control=control(current,identity);assert.equal(args.signal?.aborted??false,false,'Current cancellation stops observation');
   inspectObservationPolicy(args);tracking.policy(args);
  }
  // Final synchronous preservation barrier; there is no await before permission is returned.
  tracking.barrier();result.dependency_capture=tracking.summary();
  result.request_identity=identity;result.product_terminal_state=routingHold?routingHold.last_product_state:c.status;result.observation_status=routingHold?'unavailable':'valid';
  if(routingHold){result.wrapper_terminal_state=c.status;result.last_product_output_status=routingHold.last_product_output_status;}
  result.next_independent_case=routingHold?{allowed:false,reason:'routing_not_connected'}:{allowed:purpose==='new_evaluation',reason:purpose==='historical_diagnostic'?'Historical diagnostic only; closed trial cannot resume':'Policy A bound; complete observation permits a freshly initialized independent slot only'};
  if(routingHold)result.routing_hold={status:'verified_conversation_prefix',...routingHold};
 }catch(error){
  result.observation_status=error.status==='unavailable'?'unavailable':'invalid';result.errors.push({code:error.code??'OBSERVATION_INVALID',message:error.message});
  result.next_independent_case={allowed:false,reason:'Observation/control/policy evidence incomplete or invalid'};
 }
 return result;
}
