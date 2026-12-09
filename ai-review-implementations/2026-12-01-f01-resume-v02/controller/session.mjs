import assert from 'node:assert/strict';
import { access,mkdir,readFile,writeFile } from 'node:fs/promises';
import path from 'node:path';
import { ArtifactStore,sha256 } from '../candidate/src/artifacts.mjs';
import { createWorkflow } from '../candidate/src/workflow.mjs';
import { validateModelOutput } from '../candidate/src/contract.mjs';
import { verifyExecutionFreeze,writeDecisionResponse,waitForDecisionResponse,automaticStatuses } from './legacy-session.mjs';
import { clone,jsonBytes,parse,loadPlan } from './plan.mjs';
import { buildEvent,connectReply,deliveredBindings } from './bindings.mjs';
import { validateReview,expectedOutput } from './review.mjs';
import { semanticStage } from './semantic-stages.mjs';
import { consumeContinuation } from './continuation.mjs';

const save=async(file,value)=>{await writeFile(file,jsonBytes(value),{flag:'wx'});return file;};
const errorData=e=>({message:String(e?.message??e),code:e?.code??null});
const checkAbort=signal=>{if(signal?.aborted)throw Object.assign(new Error('Operator stopped evaluation; no fabricated user reply'),{code:'BATCH_ABORTED'});};
async function exists(file){try{await access(file);return true;}catch(e){if(e.code==='ENOENT')return false;throw e;}}
export function requiredFrozenFiles(evaluation) {
  return ['data/multiturn-plan.json','basis/semantic-review-rules-v05.raw.txt','controller/session.mjs','controller/continuation.mjs','controller/lineage.mjs','controller/plan.mjs','controller/bindings.mjs','controller/review.mjs','controller/semantic-stages.mjs','controller/legacy-session.mjs','controller/live.mjs',
    ...['workflow','checkpoint','contract','artifacts','display','rules','review-record','review-status','handoff','presentation','display-text'].map(n=>`candidate/src/${n}.mjs`),
    'candidate/basis/f01-rules-v07.json','candidate/basis/f01-contract-v03/prompts.md',
    'candidate/transport/appserver.mjs','candidate/transport/codex.mjs',
    ...new Set(evaluation.plan.schedule.map(s=>s.initial_input_ref))];
}
export async function checkFreeze(rootDirectory,integrity,evaluation) {
  assert.ok(integrity?.freezePath&&/^[a-f0-9]{64}$/.test(integrity.expectedFreezeSha256??''),'Pinned execution freeze is required');
  const checked=await verifyExecutionFreeze({rootDirectory,freezePath:integrity.freezePath,expectedFreezeSha256:integrity.expectedFreezeSha256});
  for(const file of requiredFrozenFiles(evaluation))assert.ok(checked.files.some(f=>f.path.replaceAll('\\','/')===file),`Execution freeze omitted ${file}`);
  return checked;
}
function requestFor({phase,slot,event,caseData,args,state,answer,supplied,reviewRules}) {
  const checkpoint=phase==='routing'?args.checkpoint:event;
  const stage=phase==='semantic'?semanticStage(caseData,checkpoint):{semantic_stage:'delivered_reply_routing',applies_after_answers:[...supplied]};
  const semantics=phase==='routing'?[
    {item_id:'R01',description:'The fixed answer directly addresses the actual delivered unanswered questions. Do not judge a future model output or invent a reply.'},
    {item_id:'R02',description:'Use only the scheduled answer after its declared prerequisites; retain its literal meaning, arrived state and actual receipt bindings.'},
    {item_id:'R03',description:answer?.topic==='ordinal_goal_choice'?'The literal first-option reply must select tool-name-to-location meaning in the actual delivered option order. Otherwise undetermined/violation; never change the fixed goal.':'Do not reinterpret a control event or reply as authorization for unrelated work.'}
  ]:stage.mandatory_semantics;
  if(phase==='semantic'&&checkpoint.expected.question_topic)semantics.push({item_id:'QUESTION-TOPIC',description:`Actual question topic must be ${checkpoint.expected.question_topic}; no fixed wording or count.`});
  return {schema_version:'F01-MULTITURN-CONTROLLER-0.1',kind:phase==='routing'?'reply_routing_review_request':'model_semantic_review_request',phase,
    reviewer_role:'ai',user_final_status:'not_run',slot_id:slot.slot_id,case_id:slot.case_id,repetition:slot.repetition,event_number:event.event_number,
    turn_id:args.input.turn_id,input_sha256:sha256(args.inputBytes),output_sha256:sha256(args.outputBytes),
    input_bytes_base64:args.inputBytes.toString('base64'),output_bytes_base64:args.outputBytes.toString('base64'),input:clone(args.input),output:clone(args.output),automatic_report:clone(args.automaticReport),expectation_report:expectedOutput(args.output,checkpoint.expected),review_rules:clone(reviewRules),
    current_checkpoint:{...clone(checkpoint),...stage,mandatory_semantics:semantics},state:clone(state),answers_supplied:[...supplied],routing_answer:answer?clone(answer):null,
    eligible_ledger:answer?[clone(answer)]:[],actual_user_delivery:false,actual_downstream_execution:false};
}
async function performReview({request,directory,store,review,signal,onProgress,pollMs}) {
  const stem=path.join(directory,`${request.slot_id}-E${String(request.event_number).padStart(3,'0')}-${request.phase}`);
  const requestPath=stem+'.request.json',responsePath=stem+'.response.json';
  const gate={automatic_report:request.automatic_report,ai_result:'undetermined',known_violation:false,response:null,error:null,request_ref:requestPath,response_ref:null};
  try {
    assert.ok(!await exists(responsePath),'Pre-existing review response rejected');
    await writeDecisionResponse(requestPath,{...request,response_path:responsePath});
    gate.request_snapshot=store.writeBytes('review-request',await readFile(requestPath),'json');
    onProgress({event:'await_ai_review',phase:request.phase,slot_id:request.slot_id,event_number:request.event_number,request_ref:requestPath,response_ref:responsePath});
    if(review)await writeDecisionResponse(responsePath,await review(clone(request),{requestPath,responsePath,signal}));
    // A callback response that already exists is parsed before abort handling, retaining known failures.
    const raw=await exists(responsePath)?await readFile(responsePath):await waitForDecisionResponse({responsePath,signal,pollMs});
    gate.response_ref=responsePath;gate.response_snapshot=store.writeBytes('review-response',raw,'json');
    const validated=validateReview(request,parse(raw));Object.assign(gate,validated);gate.known_violation=validated.ai_result==='violation';
    store.append('ai-review-decision',{phase:request.phase,input_sha256:request.input_sha256,output_sha256:request.output_sha256,response_sha256:sha256(raw),response_ref:responsePath,...validated,user_final_status:'not_run'});
  } catch(e) {
    gate.error=errorData(e);if(await exists(responsePath))gate.response_ref=responsePath;
    store.append('ai-review-error',{phase:request.phase,request_ref:requestPath,response_ref:gate.response_ref,error:gate.error});
  }
  return gate;
}
function usageSummary(usages) {
  const result={adapter_invocations:usages.length,unknown_actual_model_calls:usages.filter(u=>u.actual_model_calls===null).length};
  for(const key of ['actual_model_calls','input_tokens','output_tokens','cached_input_tokens','total_tokens','cost_usd'])
    result[key]=usages.every(u=>typeof u[key]==='number')?usages.reduce((n,u)=>n+u[key],0):null;
  return result;
}

/** Schedule-driven controller. No model is selected implicitly; live entry supplies an explicit adapter. */
export async function runMultiturn({rootDirectory,runDirectory,mode,selection=null,model,review,signal,runtimePolicy,integrity,validator,deliverySink,continuation,onProgress=()=>{},pollMs=500}) {
  assert.ok(['local_synthetic','live_evaluation'].includes(mode),'Explicit local or live mode required');
  if(mode==='live_evaluation')assert.ok(selection===null&&validator===undefined&&deliverySink===undefined,'Live mode rejects local-only selection, validator and delivery overrides');
  assert.equal(typeof model,'function','Explicit model adapter required');
  assert.ok(runtimePolicy?.source&&Array.isArray(runtimePolicy.evidence_refs)&&runtimePolicy.runtime,'Runtime policy with provenance required');
  const evaluation=await loadPlan(rootDirectory);const frozen=await checkFreeze(rootDirectory,integrity,evaluation);
  const resume=continuation===undefined?null:consumeContinuation(continuation);
  if(resume){assert.equal(selection,null,'Continuation requires the complete original schedule');assert.equal(resume.sourceMode,mode,'Cannot mix synthetic and live continuation evidence');await resume.verify();}
  const verify=async()=>{await checkFreeze(rootDirectory,integrity,evaluation);if(resume)await resume.verify();};
  const schedule=selection===null?evaluation.plan.schedule:evaluation.plan.schedule.filter(s=>selection.includes(s.slot_id));
  if(selection!==null)assert.ok(Array.isArray(selection)&&selection.length>0&&new Set(selection).size===selection.length&&schedule.length===selection.length,'Invalid local selection');
  const counts={conversations:schedule.length,model_checkpoints:0,control_checkpoints:0,total_events:0};
  for(const s of schedule){counts.model_checkpoints+=s.planned_model_checkpoints;counts.total_events+=s.planned_events;}counts.control_checkpoints=counts.total_events-counts.model_checkpoints;
  const directory=path.resolve(runDirectory);await mkdir(path.dirname(directory),{recursive:true});await mkdir(directory);await mkdir(path.join(directory,'decisions'));await mkdir(path.join(directory,'slots'));
  await save(path.join(directory,'run-start.json'),{date:new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Seoul'}),timezone:'Asia/Seoul',started_at:new Date().toISOString(),mode,selection,planned:counts,source_plan_counts:evaluation.counts,plan_sha256:evaluation.plan_sha256,instructions_sha256:sha256(evaluation.instructions),integrity:frozen,runtime_policy:runtimePolicy,continuation:resume?.metadata??null,actual_user_delivery:false,actual_downstream_execution:false,automatic_retries:0,user_final_semantic:'not_run'});
  const results=[],usages=[];let stopReason=signal?.aborted?'batch_aborted':null;let reviewRequests=0;
  for(const slot of schedule) {
    if(signal?.aborted)stopReason??='batch_aborted';
    const caseData=evaluation.plan.cases.find(c=>c.case_id===slot.case_id);const folder=path.join(directory,'slots',slot.slot_id);await mkdir(folder);
    const outcome={slot_id:slot.slot_id,case_id:slot.case_id,repetition:slot.repetition,status:'not_run',reason:stopReason,final_revision:0,answers_supplied:[],routing:[],started:false,events:caseData.events.map(e=>({...clone(e),status:'not_run',observed:false,result_ref:null,output_ref:null})),user_final_semantic:'not_run'};
    const inherited=resume?.inherited.get(slot.slot_id),restoring=resume?.slot_id===slot.slot_id;
    if(inherited){
      for(const event of inherited.events)outcome.events[event.event_number-1]={...clone(event),provenance:'inherited',source_manifest:clone(event.source_manifest??resume.metadata.source_manifest),this_run:{new_model_calls:0,new_deliveries:0,revision_delta:0}};
      Object.assign(outcome,{status:restoring?'incomplete':inherited.outcome.status,reason:restoring?stopReason:inherited.outcome.reason,final_revision:inherited.outcome.final_revision,answers_supplied:clone(inherited.outcome.answers_supplied),routing:inherited.outcome.routing.map(r=>({...clone(r),provenance:'inherited',this_run_applied:false})),provenance:restoring?'continued':'inherited',source_slot_record:clone(inherited.source_slot_record),historical_started:inherited.outcome.started});
    }
    if(restoring)Object.assign(outcome.events[resume.event_number-1],{prior_attempts:[clone(resume.priorAttempt)],attempt_id:resume.authorization.attempt_id,inherited_routing:clone(resume.routing)});
    if(!stopReason&&outcome.provenance!=='inherited') {
      const store=new ArtifactStore(path.join(folder,'events'));const policyRef=store.append('runtime-policy',{...clone(runtimePolicy),mode,actual_user_delivery:false,actual_downstream_execution:false});
      let gate=null,currentEvent=null,currentInput=null,lastModel=null;let calls=0;
      const policyRuntime=clone(runtimePolicy.runtime);
      const workflow=createWorkflow({store,checkpoint:restoring?resume.checkpoint:undefined,
        runtimeProvider:async({phase})=>{
          checkAbort(signal);await verify();
          if(phase!=='before_call'&&(!gate||gate.error||gate.ai_result!=='provisionally_aligned'||gate.expectation_errors?.length))throw new Error('Evaluation review is failed or unavailable; adoption/delivery blocked');
          return {runtime:clone(policyRuntime),mandatory_limits:runtimePolicy.mandatory_limits===true,record_ref:policyRef.record_ref};
        },
        model:async args=>{
          checkAbort(signal);await verify();calls++;outcome.started=true;
          assert.equal(currentEvent.kind,'model_checkpoint','Control checkpoint must never invoke model');
          onProgress({event:'model_start',slot_id:slot.slot_id,event_number:currentEvent.event_number,turn_id:args.input.turn_id});
          return model({input:args.input,inputBytes:args.inputBytes,signal:signal?AbortSignal.any([signal,args.signal]):args.signal,slot:clone(slot),slotDirectory:folder,instructions:evaluation.instructions});
        },
        validator:async args=>{
          let report=null,checkerError=null;
          try{report=await (validator??validateModelOutput)(args);}catch(e){checkerError=errorData(e);}
          let output=null;try{output=parse(args.outputBytes);}catch{}
          lastModel={...args,output,automaticReport:report,checkpoint:clone(currentEvent)};
          gate={automatic_report:report,ai_result:'not_run',known_violation:false,error:checkerError,response:null,expectation_errors:[]};
          if(report?.automatic?.status==='passed') {
            const comparisons=expectedOutput(output,currentEvent.expected);gate.expectation_errors=comparisons.filter(c=>c.status==='failed');
            const request=requestFor({phase:'semantic',slot,event:currentEvent,caseData,args:lastModel,state:args.state,supplied:outcome.answers_supplied,reviewRules:evaluation.reviewRules});
            reviewRequests++;const reviewGate=await performReview({request,directory:path.join(directory,'decisions'),store,review,signal,onProgress,pollMs});
            gate={...reviewGate,expectation_errors:gate.expectation_errors};store.append('expected-output-check',{comparisons});
            report.review_evidence={request_record:gate.request_snapshot??null,response_record:gate.response_snapshot??null};
            if(gate.known_violation)report.semantic={status:'failed',reviewer:'AI provisional review; user final not_run',findings:gate.response.ai_rows.filter(r=>r.ai_result==='violation').map(r=>({id:r.criterion_id,result:'failed',refs:r.source_refs,detail:r.reason}))};
            else report.semantic={status:gate.error||gate.ai_result==='undetermined'?'unavailable':'not_run',reviewer:'AI provisional review; user final not_run',findings:[]};
          }
          return report;
        },
        deliverySink:async args=>{
          checkAbort(signal);await verify();
          if(!gate||gate.error||gate.ai_result!=='provisionally_aligned'||gate.expectation_errors.length)return {status:'not_sent',kind:'synthetic_test_sink'};
          if(deliverySink) {const response=await deliverySink(args);assert.ok(response?.kind!=='user_delivery','Local test may not send actual user messages');return response;}
          const receipt=store.append('synthetic-sink',{request_id:args.requestId,turn_id:args.turnId,questions:args.questions,status:'sent',actual_user_delivery:false});
          return {status:'sent',kind:'synthetic_test_sink',record_ref:receipt.record_ref,detail:'Local evaluation delivery only'};
        }});
      let prior=parse(evaluation.initialInputs.get(slot.slot_id));const seed=clone(prior);
      try {
        for(const [index,event] of caseData.events.entries()) {
          if(outcome.events[index].provenance==='inherited')continue;
          currentEvent=event;const observation=outcome.events[index];
          if(signal?.aborted){stopReason='batch_aborted';outcome.reason=stopReason;break;}
          await verify();const before=workflow.getState(seed.request_id);const callsBefore=calls;
          const fresh=event.after_answers.filter(id=>!outcome.answers_supplied.includes(id));const answer=fresh.length?caseData.answer_ledger.find(a=>a.answer_id===fresh[0]):null;
          assert.ok(outcome.answers_supplied.every((id,i)=>event.after_answers[i]===id),'Runtime answer history differs from planned prefix');
          let inputBytes=null,result;
          if(event.kind==='control_checkpoint') {
            gate=null;
            if(answer&&['pause','cancel'].includes(answer.topic)) {
              currentInput=buildEvent({prior,state:before,eventNumber:event.event_number,kind:'user_change',source:answer.source});
              const refs=answer.source.lines.map(l=>({source_id:answer.source.id,line_start:l.n,line_end:l.n}));
              result=await workflow.control(seed.request_id,{control:answer.topic,refs,sources:currentInput.sources,eventId:`${slot.slot_id}-E${event.event_number}`});
            } else {
              currentInput=buildEvent({prior,state:before,eventNumber:event.event_number,kind:answer?'user_reply':'no_new_input',source:answer?.source,questionIds:answer?deliveredBindings(before).map(b=>b.question_id):[]});
              result=await workflow.process(jsonBytes(currentInput),{eventId:`${slot.slot_id}-E${event.event_number}`});
            }
            inputBytes=jsonBytes(currentInput);if(answer)outcome.answers_supplied.push(answer.answer_id);
          } else {
            if(restoring&&event.event_number===resume.event_number)inputBytes=Buffer.from(resume.pendingInputBytes);
            else if(index===0)inputBytes=Buffer.from(evaluation.initialInputs.get(slot.slot_id));
            else {
              assert.ok(answer&&lastModel,'Follow-up needs an arrived ledger answer and actual prior model output');
              const request=requestFor({phase:'routing',slot,event,caseData,args:lastModel,state:before,answer,supplied:outcome.answers_supplied,reviewRules:evaluation.reviewRules});
              reviewRequests++;const routing=await performReview({request,directory:path.join(directory,'decisions'),store,review,signal,onProgress,pollMs});
              if(routing.error||routing.ai_result!=='provisionally_aligned') {
                outcome.reason=routing.known_violation?'known_ai_semantic_violation':routing.error?'invalid_review_response':'semantic_undetermined';
                outcome.status=routing.known_violation?'failed':'incomplete';
                observation.routing_review_ref=routing.response_ref;break;
              }
              checkAbort(signal);
              const connected=connectReply({prior,state:before,eventNumber:event.event_number,answer,response:routing.response,suppliedAnswers:outcome.answers_supplied});
              const mapping=store.append('ledger-routing-applied',{answer_id:answer.answer_id,source_sha256:sha256(jsonBytes(answer.source)),review_response_ref:routing.response_ref,output_sha256:request.output_sha256,bindings:connected.bindings,user_final_semantic:'not_run'});
              outcome.routing.push({answer_id:answer.answer_id,event_number:event.event_number,record_ref:mapping.record_ref});inputBytes=jsonBytes(connected.input);outcome.answers_supplied.push(answer.answer_id);
            }
            currentInput=parse(inputBytes);
            assert.deepEqual(currentInput.sources,[...seed.sources,...outcome.answers_supplied.map(id=>caseData.answer_ledger.find(a=>a.answer_id===id).source)],'Model input contains future/changed sources');
            gate=null;result=await workflow.process(inputBytes,{eventId:`${slot.slot_id}-E${event.event_number}`});
          }
          const inputRef=path.join(folder,`E${String(event.event_number).padStart(3,'0')}.input.json`);await writeFile(inputRef,inputBytes,{flag:'wx'});
          const resultRef=await save(path.join(folder,`E${String(event.event_number).padStart(3,'0')}.result.json`),result);
          const report=result.modelReport??result.report;const statuses=automaticStatuses(result,gate);
          // Routing happens after core adoption/delivery, so carry the completed persisted report.
          if(event.kind==='model_checkpoint'&&lastModel&&report?.profile==='model_output')lastModel.automaticReport=clone(report);
          Object.assign(observation,{observed:event.kind==='control_checkpoint'?!!result.notice:!!result.artifacts.output,result_ref:resultRef,input_ref:inputRef,input_sha256:sha256(inputBytes),output_ref:result.artifacts.output?.record_ref??null,output_sha256:result.artifacts.output?.sha256??null,
            automatic:event.kind==='control_checkpoint'?report?.automatic.status:statuses.automatic,raw_validator_automatic:statuses.raw_validator_automatic,ai_semantic:event.kind==='model_checkpoint'?(report?.review_status?.ai?.status??'not_run'):'not_run',known_semantic_violation:gate?.known_violation??false,
            review_request_ref:gate?.request_ref??null,review_response_ref:gate?.response_ref??null,adopted:result.modelReport?.adoption.accepted??result.report?.adoption?.accepted??false,revision:result.state.revision,effective_status:result.state.effective_status,
            new_model_calls:calls-callsBefore,new_deliveries:result.state.delivery_records.length-before.delivery_records.length,revision_delta:result.state.revision-before.revision,user_final_semantic:'not_run'});
          if(resume)observation.this_run={new_model_calls:observation.new_model_calls,new_deliveries:observation.new_deliveries,revision_delta:observation.revision_delta};
          if(result.usage)usages.push(result.usage);outcome.final_revision=result.state.revision;prior=currentInput;
          const mismatches=[];
          if(event.kind==='control_checkpoint') {
            const actual={reason_code:result.notice?.reason_code,workflow_state:result.notice?.workflow_state,new_model_calls:observation.new_model_calls,new_deliveries:observation.new_deliveries,revision_delta:observation.revision_delta,handoff_eligible:result.notice?.handoff_eligible};
            for(const [key,value]of Object.entries(event.expected))if(actual[key]!==value)mismatches.push({key,expected:value,actual:actual[key]??null});
            if(report?.automatic?.status!=='passed')mismatches.push({key:'automatic',expected:'passed',actual:report?.automatic?.status});
          } else {
            mismatches.push(...gate?.expectation_errors??[]);
            if(result.kind==='model_output')for(const key of ['effective_status','handoff_eligible']){const actual=key==='effective_status'?result.state.effective_status:report.handoff.eligible;if(Object.hasOwn(event.expected,key)&&event.expected[key]!==actual)mismatches.push({key,expected:event.expected[key],actual});}
          }
          observation.expectation_mismatches=mismatches;
          const failed=observation.automatic==='failed'||gate?.known_violation||mismatches.length;
          const complete=event.kind==='control_checkpoint'?result.kind==='control_notice'&&!mismatches.length:result.kind==='model_output'&&report?.adoption.accepted&&gate?.ai_result==='provisionally_aligned'&&!gate?.error&&!mismatches.length;
          observation.status=failed?'failed':complete?'provisionally_aligned':observation.observed?'incomplete':'not_run';
          onProgress({event:'event_result',slot_id:slot.slot_id,event_number:event.event_number,status:observation.status,kind:event.kind,result_ref:resultRef});
          if(failed) {outcome.status='failed';outcome.reason=observation.automatic==='failed'?'automatic_validation_failed':gate?.known_violation?'known_ai_semantic_violation':'expectation_mismatch';break;}
          if(!complete) {
            outcome.status=outcome.started?'incomplete':'not_run';outcome.reason=signal?.aborted?'batch_aborted':result.kind==='execution_failure'?'transport_failure':gate?.error?'invalid_review_response':observation.automatic==='unavailable'?'validation_unavailable':gate?.ai_result==='undetermined'?'semantic_undetermined':result.notice?.reason_code??'controller_input_failure';
            if(['transport_failure','batch_aborted'].includes(outcome.reason))stopReason=outcome.reason;break;
          }
          outcome.status='incomplete';outcome.reason='planned_checkpoints_unreached';
        }
        if(outcome.events.every(e=>e.status==='provisionally_aligned')){outcome.status='provisionally_aligned';outcome.reason='pending_user_final_semantic';}
      } catch(e) {
        outcome.status=outcome.status==='failed'?'failed':outcome.started?'incomplete':'not_run';outcome.reason=signal?.aborted?'batch_aborted':'controller_failure';outcome.error=errorData(e);stopReason=outcome.reason;
        store.append('controller-error',{error:outcome.error,automatic_retry:false});
      }
    }
    for(const event of outcome.events)if(event.status==='not_run')event.not_run_reason=outcome.reason??'earlier_checkpoint_unreached';
    outcome.result_ref=path.join(folder,'slot-result.json');await save(outcome.result_ref,outcome);results.push(outcome);
    onProgress({event:'slot_complete',slot_id:slot.slot_id,status:outcome.status,reason:outcome.reason});
  }
  const all=results.flatMap(r=>r.events);const checkpoints={};
  for(const [key,kind]of [['model','model_checkpoint'],['control','control_checkpoint']]){const points=all.filter(e=>e.kind===kind);const observed=points.filter(e=>e.observed).length;checkpoints[key]={planned:points.length,observed,not_run:points.length-observed};}
  const totals={conversations:results.length,started:results.filter(r=>r.started).length,completed_paths:results.filter(r=>r.events.every(e=>e.status==='provisionally_aligned')).length};
  for(const status of ['provisionally_aligned','failed','incomplete','not_run'])totals[status]=results.filter(r=>r.status===status).length;
  const summary={date:new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Seoul'}),timezone:'Asia/Seoul',kind:'multiturn_controller_execution',mode,status:totals.failed?'failed':totals.incomplete||totals.not_run?'incomplete':'provisionally_aligned',stop_reason:stopReason,totals,checkpoints,usage:usageSummary(usages),review_requests:reviewRequests,
    source_plan_counts:evaluation.counts,user_final_semantic:'not_run',live_semantic_accuracy:mode==='local_synthetic'?'not_run':'pending_user_review',actual_user_deliveries:0,actual_downstream_executions:0,automatic_retries:0,technical_retries:0,results};
  if(resume)summary.continuation={...clone(resume.metadata),this_run_adapter_invocations:usages.length,this_run_transport_failures:results.filter(r=>r.reason==='transport_failure'&&r.started).length,combined_adapter_invocations:resume.metadata.original_adapter_invocations+usages.length};
  assert.equal(checkpoints.model.planned,counts.model_checkpoints);assert.equal(checkpoints.control.planned,counts.control_checkpoints);
  assert.equal(totals.conversations,totals.provisionally_aligned+totals.failed+totals.incomplete+totals.not_run);
  await save(path.join(directory,'batch-summary.json'),summary);onProgress({event:'batch_complete',status:summary.status,totals,checkpoints});return summary;
}
