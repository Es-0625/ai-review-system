import assert from 'node:assert/strict';
import {readFileSync,mkdirSync} from 'node:fs';
import {resolve,join,dirname} from 'node:path';
import {ArtifactStore,readArtifact,sha256,jsonBytes} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectFormalCore,inspectSourceManifest,inspectLocalChecks,inspectPlan,currentControl} from '../../wholeflow-controller-proposal-v10/preflight.mjs';
import {runCandidateConversation,runBaselineConversation} from '../../wholeflow-stage-evaluation-v01/conversation/conversations.mjs';
import {createPromptOverlayFactory} from '../prompt.mjs';
import {inspectEnvironmentEvidence} from '../../wholeflow-environment-proposal-v02/evidence.mjs';
import {inspectExecutionAsync} from './inspection-worker.mjs';
import {auditConversation} from '../../wholeflow-conversation-audit-proposal-v03/audit.mjs';
import {createStageAuthorization} from '../../wholeflow-controller-proposal-v10/stage-authorization.mjs';
import {inspectObservationPolicy} from '../../wholeflow-observation-quality-v04/policy.mjs';
import {observeFinalReview} from '../../wholeflow-f01-attribution-diagnostics-v01/observation.mjs';
import {inspectWiring,recheckWiring,WIRING} from '../wiring/bindings.mjs';
import {inspectSlotBinding} from '../wiring/slot-binding.mjs';
import {inspectFailurePolicy,failureDecision,policyRef as independentPolicyRef} from '../../wholeflow-stage-evaluation-v01/controller/policy.mjs';
import {inspectFailedSlot} from '../../wholeflow-stage-evaluation-v01/controller/failure-evidence.mjs';
import {inspectRoutingHoldPolicy,routingHoldDecision,routingHoldPolicyRef} from './routing-hold-policy.mjs';
import {inspectRoutingHoldEvidence,rejectedRoutingHoldEvidence} from '../observation/routing-hold-evidence.mjs';
const clone=structuredClone,read=(ref,roots)=>JSON.parse(readArtifact(ref,{roots}));

export function inspectConversationValidity(conversationRef,roots){
 const c=read(conversationRef,roots),errors=[];assert.equal(c.schema_version,'M1-CONVERSATION-0.2');
 if(c.protocol_error)errors.push('protocol_error');if(c.pending_scripted_events.length)errors.push('scripted_event_not_observed');
 if(c.terminal_reason==='no_new_answer_in_fixed_ledger')errors.push('question_without_available_answer');
 if(!c.turns.length)errors.push('no_observed_turn');
 for(const entry of c.turns){
  const t=read(entry.outcome_ref,roots);readArtifact(entry.monitor_ref,{roots});
  if(c.arm==='candidate'){
   if(t.kind!=='model_output'||t.report?.automatic?.status!=='passed'||t.report?.adoption?.accepted!==true||t.report?.review_status?.ai?.status!=='provisionally_aligned')errors.push('invalid_candidate_turn');
  }else if(t.accepted!==true||t.semantic_review?.ai_status!=='provisionally_aligned')errors.push('invalid_baseline_turn');
 }
 for(const ref of c.routes){const r=read(ref,roots);if(r.status!=='passed'||r.can_connect!==true)errors.push('invalid_routing');}
 if(c.arm==='candidate')for(const item of c.reviews){const link=read(item.artifact,roots);if(link.status!=='completed'||link.run?.result?.execution_status!=='completed')errors.push('invalid_review');}
 const audit=auditConversation({conversationRef,roots});if(audit.result.status!=='passed')errors.push('unverifiable_role_accounting');
 return {status:errors.length?'invalid':'valid',errors:[...new Set(errors)],audit:audit.result,natural_language_accuracy:'pending_user_confirmation',user_final:'not_run',approval_expanded:false};
}

export function inspectExecution(args,{environmentRequired=true}={}){
 const {roots,executionMode}=args;assert.ok(['simulation','live'].includes(executionMode));
 const plan=inspectPlan(args.planRef,roots),code=inspectSourceManifest(args.sourceManifestRef,roots);
 assert.deepEqual(plan.source_manifest,args.sourceManifestRef);
 const control=currentControl(args.controlFile,args);assert.equal(control.authorized,true);assert.equal(control.action,'none');
 const wiring=inspectWiring(args,plan);
 if(executionMode==='live'){
  assert.equal(plan.preparation_only,false,'WHOLEFLOW_PLAN_PREPARATION_ONLY: live execution requires an explicitly finalized plan');
  assert.equal(plan.execution_authority,true,'WHOLEFLOW_PLAN_EXECUTION_AUTHORITY: plan must explicitly permit execution, in addition to bound permission');
  assert.equal(args.localRunnerFactory,undefined);assert.equal(args.simulationEvidenceRef,undefined);
  inspectFormalCore(args.formalCore);inspectLocalChecks(args.localProofRef,args.sourceManifestRef,roots);
  const p=read(args.permissionRef,roots);assert.equal(p.schema_version,'M1-WHOLEFLOW-LIVE-PERMISSION-0.1');assert.equal(p.live_evaluation,true);assert.equal(p.scope,'whole_conversation_evaluation');
  assert.deepEqual(p.plan,args.planRef);assert.deepEqual(p.source_manifest,args.sourceManifestRef);assert.deepEqual(p.local_proof,args.localProofRef);
  assert.equal(p.user_final,'not_run');assert.equal(p.approval_expanded,false);assert.equal(p.R3_B,'undetermined');
  assert.ok(typeof p.authorization_quote==='string'&&p.authorization_quote.trim()&&readArtifact(p.user_message,{roots}).toString('utf8').includes(p.authorization_quote));
  if(environmentRequired){
   const e=read(args.environmentRef,roots);assert.equal(e.schema_version,'M1-WHOLEFLOW-ENVIRONMENT-0.1');assert.equal(e.status,'passed');assert.equal(e.actual_model_calls,0);
   assert.deepEqual(e.plan,args.planRef);assert.deepEqual(e.source_manifest,args.sourceManifestRef);assert.deepEqual(e.local_proof,args.localProofRef);assert.deepEqual(e.permission,args.permissionRef);assert.deepEqual(e.runtime_selection,args.runtimeSelection);
   const transport=read(e.transport,roots);assert.equal(transport.status,'completed');assert.equal(transport.probe_only,true);assert.equal(transport.spawn_count,1);assert.equal(transport.turn_start_dispatch_count,0);
   assert.equal(transport.owned_process?.close_observed,true);assert.equal(transport.owned_process?.exit_observed,true);
   const runtime=read(e.runtime_observation,roots);assert.equal(runtime.isolation?.cleanup_status,'passed');assert.equal(runtime.isolation?.source_auth_unchanged,true);assert.equal(runtime.probe_only,true);
   assert.deepEqual(runtime.runtime,args.runtimeSelection);
   inspectEnvironmentEvidence({transportRef:e.transport,runtimeRef:e.runtime_observation,runtimeSelection:args.runtimeSelection,roots});
  }
 }else{
  const s=read(args.simulationEvidenceRef,roots);assert.equal(s.schema_version,'M1-AUTHORED-CONTROLLER-TEST-0.1');assert.equal(s.actual_execution_authority,false);assert.equal(s.actual_model_calls,0);
  assert.equal(typeof args.localRunnerFactory,'function');
 }
 inspectObservationPolicy(args);
 const failure_policy=inspectFailurePolicy(args);
 const routing_hold_policy=inspectRoutingHoldPolicy(args);
 return {plan,code,status:'passed',control,wiring,failure_policy,routing_hold_policy};
}

export async function runPairSchedule(original){
 const args={...original,directory:resolve(original.directory)};
 for(const key of ['roots','planRef','permissionRef','sourceManifestRef','simulationEvidenceRef','formalCore','localProofRef','environmentRef','runtimeSelection','policyRef','wiringRef'])if(args[key]!==undefined)args[key]=clone(args[key]);
 // No directory or process is created before the immutable prerequisites pass.
 const initial=await inspectExecutionAsync(args);mkdirSync(dirname(args.directory),{recursive:true});mkdirSync(args.directory);
 const store=new ArtifactStore(join(args.directory,'records')),roots=[...args.roots,args.directory],rows=[],aborter=new AbortController();
 let continuationRefs=[];
 const verifyContinuation=()=>{for(const ref of continuationRefs)readArtifact(ref,{roots});};
 const inspectionRecords=[store.append('inspection',initial.inspection)];
 const checked=async(subject=null)=>{try{const result=await inspectExecutionAsync({...args,signal},{subject});inspectionRecords.push(store.append('inspection',result.inspection));verifyContinuation();return result;}catch(error){if(error.inspection)inspectionRecords.push(store.append('inspection',error.inspection));throw error;}};
 const signals=[aborter.signal,...(args.signal?[args.signal]:[])],signal=AbortSignal.any(signals);let stopReason=null,monitorError=null,consecutiveFailures=0;
 const snapshot=()=>currentControl(args.controlFile,{...args,roots});
 const monitor=setInterval(()=>{try{const c=snapshot();if(!c.authorized||c.action!=='none')aborter.abort(new Error('Current wholeflow execution control changed'));}catch(error){monitorError=error.message;aborter.abort(error);}},25);
 try{
  for(const slot of initial.plan.schedule){
   if(stopReason||signal.aborted){rows.push({...slot,status:'not_run',reason:stopReason??'execution_control',actual_model_calls:0});continue;}
   const slotDirectory=join(args.directory,slot.slot_id);mkdirSync(slotDirectory);let completedConversation=null,observation=null,transport=null,wire=null,promptSummary=null,attributionSummary=null,slotBinding=null,hold=null,holdContext=null,holdContextRef=null;
   try{
    await checked();const c=initial.plan.cases.find(c=>c.case_id===slot.case_id),data=read(c.data,roots);
    assert.equal(data.case_id,c.case_id);assert.equal(data.synthetic,true);assert.deepEqual(data.ledger.initial_sources,data.initial_sources);
    const requestId='M1-WF-'+c.case_id,turnId=n=>'T'+String(n).padStart(3,'0');
    const permissions=new Map();
    function runtime(){const current=snapshot();return {runtime:{control:'none',control_refs:[],authorization:{clarify:current.authorized&&current.action==='none',next_review:current.authorized&&current.action==='none',external_lookup:false,execute_changes:false,new_sessions:false},budget:{mode:'record_only',policy_id:null,status:'not_applicable'},input_status:'complete'},mandatory_limits:false,record_ref:args.permissionRef.record_ref,control_sources:[]};}
    function reviewControl({request_identity}){
     const current=snapshot(),revision=request_identity.accepted_revision;
     if(!permissions.has(revision))permissions.set(revision,store.append('stage-authorization',createStageAuthorization({...args,requestIdentity:request_identity,roots})));
     return {revision,control:current.action,pending_change:false,pending_block:false,next_review_authorized:current.authorized,authorization_ref:permissions.get(revision),observed_at:new Date().toISOString(),input_status:'complete',budget:{mode:'record_only',status:'not_applicable',policy_ref:null}};
    }
    const currentState=()=>{const current=snapshot();assert.equal(current.authorized,true);assert.equal(current.action,'none');assert.equal(signal.aborted,false);inspectSourceManifest(args.sourceManifestRef,roots);inspectPlan(args.planRef,roots);recheckWiring(initial.wiring,roots);inspectObservationPolicy({...args,roots});inspectFailurePolicy({...args,roots});inspectRoutingHoldPolicy({...args,roots});verifyContinuation();return {status:'passed',authorized:current.authorized,action:current.action,source_bindings:'passed',local_proof:'passed',environment:'passed'};};
    transport=createPromptOverlayFactory({attributionDirectory:join(slotDirectory,'attribution'),directory:join(slotDirectory,'transports'),traceDirectory:join(slotDirectory,'prompt-traces'),workingDirectory:slotDirectory,executionMode:args.executionMode,roots,liveAuthorization:args.executionMode==='live'?args.permissionRef:null,runtimeSelection:args.runtimeSelection,
     readCurrent:async()=>{await checked();return currentState();},readCurrentSync:currentState,
     localRunnerFactory:args.executionMode==='simulation'?context=>args.localRunnerFactory({...context,slot:clone(slot),caseData:clone(data)}):undefined});
    const sources=clone(data.initial_sources);
    const initialInput=slot.arm==='candidate'?{contract_version:'F01-CONTRACT-0.4',request_id:requestId,turn_id:turnId(1),base_revision:0,event:{kind:'new_request',source_ids:sources.map(s=>s.id),reply_to:[]},sources,previous:null,question_log:[],runtime:runtime().runtime}:
     {schema_version:'M1-BASELINE-INPUT-0.1',request_id:requestId,turn_id:turnId(1),sources,source_id_map:sources.map((s,i)=>({internal_source_id:'SRC-'+String(i+1).padStart(4,'0'),original_id:s.id})),prior_turns:[],operating_context:{scope:'personal_workflow_or_automation',stage:'review_only',budget_mode:'record_only'}};
    const options={directory:join(slotDirectory,'conversation'),roots,executionMode:args.executionMode,ledger:data.ledger,initialInput,slotId:slot.slot_id,runId:'N05-'+slot.slot_id,turnId,
     f01OutputSchema:initial.plan.f01_output_schema,mandatorySemantics:data.mandatory_semantics,schedule:data.schedule,
     developmentExpectations:slot.arm==='candidate'?data.n05_expectations:data.baseline_expectations,planDirectory:initial.plan.n05_plan_directory,
     transportFactory:transport.factory,controlProvider:async a=>reviewControl(a),finalControlProvider:reviewControl,runtimeProvider:async()=>runtime(),finalRuntimeProvider:runtime,signal,
     f01DeliverySink:async a=>({status:'sent',kind:'synthetic_test_sink',record_ref:store.append('f01-delivery',{status:'sent',request_id:a.requestId,turn_id:a.turnId,questions:a.questions,actual_user_delivery:false}).record_ref}),
     baselineDeliverySink:async a=>store.append('baseline-delivery',{kind:'evaluation_question_delivery',status:'sent',...a,actual_user_delivery:false})};
    const conversation=await (slot.arm==='candidate'?runCandidateConversation:runBaselineConversation)(options);
    completedConversation=conversation;
    wire=transport.finish();promptSummary=transport.finishTrace(wire);attributionSummary=transport.finishAttribution(wire,promptSummary);
    const coupling=()=>inspectSlotBinding({slot,conversationRef:conversation.artifact,originalFactoryRef:wire,promptSummaryRef:promptSummary,attributionSummaryRef:attributionSummary,roots,executionDirectory:args.directory});
    slotBinding=coupling();
    if(conversation.result.terminal_reason==='routing_passed_undetermined'){
     await checked({slot,conversation:conversation.artifact});currentState();
     const controlRef=store.append('routing-hold-control',snapshot()),next=initial.plan.schedule[rows.length+1]??null;
     const historyRef=store.append('routing-hold-history',{schema_version:'M1-ROUTING-HOLD-HISTORY-0.1',plan:args.planRef,execution_directory:args.directory,rows});
     holdContext={schema_version:'M1-ROUTING-HOLD-CONTEXT-0.1',slot,schedule_index:rows.length,next_slot:next,history_ref:historyRef,
      plan:args.planRef,permission:args.permissionRef,source_manifest:args.sourceManifestRef,execution_mode:args.executionMode,execution_directory:args.directory,
      conversation:conversation.artifact,transport_summary:wire,prompt_summary:promptSummary,slot_binding:slotBinding.binding,
      inspection:inspectionRecords.at(-1),control:controlRef,consecutive_failures:consecutiveFailures,closed_trial_resume:false,automatic_retries:0,model_switch:false,
      R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
     const contextRef=holdContextRef=store.append('routing-hold-context',holdContext);
     const verified=await inspectRoutingHoldEvidence({args:{...args,roots,signal},contextRef,currentExecution:true});
     currentState();assert.deepEqual(snapshot(),read(controlRef,roots));for(const ref of verified.consumed_refs)readArtifact(ref,{roots});
     const evidenceRef=store.append('routing-hold-evidence',verified.evidence);
     const decision=routingHoldDecision({evidenceRef,evidence:verified.evidence,slotId:slot.slot_id,nextSlot:next,consecutiveFailures});
     const decisionRef=store.append('routing-hold-continuation',decision);
     continuationRefs=[...verified.consumed_refs,evidenceRef,decisionRef];verifyContinuation();
     hold={evidence_ref:evidenceRef,decision_ref:decisionRef,decision};observation=verified.observation;
    }else observation=await observeFinalReview({...args,roots,conversationRef:conversation.artifact,currentControlProvider:reviewControl,purpose:'new_evaluation',signal});
    const validity={status:observation.observation_status,errors:observation.errors,audit:observation.audit,observation};await checked();
    currentState();slotBinding=coupling();
    const record=store.append('slot-validation',{slot,conversation:conversation.artifact,transport_summary:wire,prompt_summary:promptSummary,attribution_summary:attributionSummary,attribution_wiring:slotBinding.attribution_binding,wiring:slotBinding.binding,validity});
    if(hold)continuationRefs.push(record);
    rows.push({...slot,status:validity.status,conversation:conversation.artifact,validation:record,attribution_summary:attributionSummary,observation,
     actual_model_calls:validity.audit?.actual_model_calls??null,simulated_model_calls:validity.audit?.simulated_model_calls??null,...(hold?{routing_hold:hold}:{})});
    if(hold){assert.equal(validity.status,'unavailable');assert.equal(hold.decision.current_execution_authority,false);}
    else if(validity.status!=='valid'||observation&&!observation.next_independent_case.allowed)stopReason='prior_slot_invalid';
    else{consecutiveFailures=0;continuationRefs=[];}
   }catch(error){
    if(observation){observation.observation_status='unavailable';observation.next_independent_case={allowed:false,reason:error.message};observation.errors.push({code:error.code??'FINAL_OUTER_CONTROL',message:error.message});}
    // Diagnostic capture does not relabel a missing final summary as success.
    // Original in-memory rows retain known dispatch/raw refs even if finishTrace
    // cannot persist. Unknown counts remain null, never zero.
    let diagnostic=null;const originalRows=transport?.records()??null,traceRows=transport?.traceRecords()??null;
    const sum=key=>!originalRows||originalRows.some(r=>r[key]===null)?null:originalRows.reduce((n,r)=>n+r[key],0);
    try{if(transport&&!wire)wire=transport.finish();if(transport&&wire&&!promptSummary)promptSummary=transport.finishTrace(wire);if(transport&&wire&&promptSummary&&!attributionSummary)attributionSummary=transport.finishAttribution(wire,promptSummary);}catch{/* preserve independent failure below */}
    try{diagnostic=store.append('slot-wiring-failure',{slot,conversation:completedConversation?.artifact??null,transport_summary:wire,prompt_summary:promptSummary,attribution_summary:attributionSummary,original_factory_rows:originalRows,selected_trace_rows:traceRows,error:{message:error.message,code:error.code??null},actual_model_calls:sum('actual_model_calls'),simulated_model_calls:sum('simulated_model_calls')});}catch{/* failure to preserve is not success */}
    const failedRow={...slot,status:'unavailable',conversation:completedConversation?.artifact??null,observation,wiring_failure:diagnostic,error:{message:error.message,code:error.code??null},actual_model_calls:sum('actual_model_calls'),simulated_model_calls:sum('simulated_model_calls')};
    rows.push(failedRow);stopReason='slot_or_precondition_unavailable';
    if(completedConversation?.result.terminal_reason==='routing_passed_undetermined'){
     try{
      holdContext??={schema_version:'M1-ROUTING-HOLD-CONTEXT-0.1',slot,schedule_index:rows.length-1,next_slot:initial.plan.schedule[rows.length]??null,
       plan:args.planRef,permission:args.permissionRef,source_manifest:args.sourceManifestRef,execution_mode:args.executionMode,execution_directory:args.directory,
       conversation:completedConversation.artifact,transport_summary:wire,prompt_summary:promptSummary,inspection:inspectionRecords.at(-1),control:null,
       consecutive_failures:consecutiveFailures,closed_trial_resume:false,automatic_retries:0,model_switch:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
      holdContextRef??=store.append('routing-hold-rejected-context',holdContext);
      const evidence=rejectedRoutingHoldEvidence({args:{...args,roots,signal},contextRef:holdContextRef,context:holdContext,error}),evidenceRef=store.append('routing-hold-rejected-evidence',evidence);
      const decision=routingHoldDecision({evidenceRef,evidence,slotId:slot.slot_id,nextSlot:null,consecutiveFailures}),decisionRef=store.append('routing-hold-continuation',decision);
      failedRow.status=evidence.observation_status;failedRow.routing_hold={evidence_ref:evidenceRef,decision_ref:decisionRef,decision};
      failedRow.observation={observation_status:evidence.observation_status,quality_status:'not_run',product_adoption:'blocked',report_delivery:{status:'not_run',reason:'Rejected routing hold'},render_check:{status:'not_run',reason:'Rejected routing hold'},
       next_independent_case:evidence.next_independent_case,errors:[evidence.error],user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false};
      stopReason='routing_hold_evidence_rejected';
     }catch(captureError){failedRow.rejection_capture_error={code:captureError.code??null,message:captureError.message};}
     store.append('progress',{completed_rows:rows.length,total:initial.plan.schedule.length,latest:failedRow,stop_reason:stopReason});continue;
    }
    try{
     const verified=inspectFailedSlot({slot,diagnosticRef:diagnostic,roots,executionDirectory:args.directory,runtimeSelection:args.runtimeSelection});
     await checked();
     const control=snapshot();assert.equal(signal.aborted,false);assert.equal(control.authorized,true);assert.equal(control.action,'none');
     inspectSourceManifest(args.sourceManifestRef,roots);inspectPlan(args.planRef,roots);recheckWiring(initial.wiring,roots);inspectObservationPolicy({...args,roots});
     const policy=inspectFailurePolicy({...args,roots}),next=initial.plan.schedule[rows.length]??null;
     for(const ref of verified.consumed_refs)readArtifact(ref,{roots});
     const decision=failureDecision({verified,consecutiveFailures,hasNext:next!==null,policy:policy.policy});
     const saved=store.append('independent-failure-decision',{schema_version:'M1-INDEPENDENT-FAILURE-DECISION-0.1',slot,plan:args.planRef,permission:args.permissionRef,source_manifest:args.sourceManifestRef,policy:policy.policy_ref,
      diagnostic,verified,decision,next_slot:next,current_control:control,actual_new_model_calls:0,automatic_retries:0,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false});
     readArtifact(saved,{roots});failedRow.scheduling_record=saved;failedRow.scheduling_decision=decision;
     consecutiveFailures=decision.consecutive_failures;stopReason=decision.action==='pause'?decision.reason:null;
    }catch(rejection){
     failedRow.scheduling_decision={allowed:false,action:'stop',reason:'failure_not_recoverable_or_current_gate_blocked',error:{code:rejection.code??null,message:rejection.message},same_conversation_continuation:false,failed_slot_retry:false,blocked_output_downstream_use:false};
     try{failedRow.scheduling_record=store.append('independent-failure-blocked',{schema_version:'M1-INDEPENDENT-FAILURE-BLOCKED-0.1',slot,diagnostic,decision:failedRow.scheduling_decision,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false});}catch{/* Missing preservation is blocking, never continuation authority. */}
    }
   }
   store.append('progress',{completed_rows:rows.length,total:initial.plan.schedule.length,latest:rows.at(-1),stop_reason:stopReason});
  }
 }finally{clearInterval(monitor);}
 if(args.policyRef)for(const row of rows){
  row.observation??={observation_status:'unavailable',quality_status:'not_run',product_adoption:'not_run',
   report_delivery:{status:'not_run',reason:'No verified final-review user delivery'},render_check:{status:row.status==='not_run'?'not_run':'unavailable',reason:row.reason??row.error?.message??'Final review evidence unavailable'},
   next_independent_case:{allowed:false,reason:row.reason??row.error?.message??'Observation unavailable'},user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false};
  row.observation_execution=row.status==='not_run'?'not_run':'executed';
 }
 const calls=rows.some(r=>r.actual_model_calls===null)?null:rows.reduce((n,r)=>n+r.actual_model_calls,0);
 const result={schema_version:'M1-WHOLEFLOW-PAIR-RESULT-0.2',routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',wiring_contract:WIRING,wiring:args.wiringRef,execution_directory:args.directory,attribution_profile:initial.plan.attribution_profile,attribution_sources:initial.plan.attribution_sources,policy:args.policyRef,independent_failure_policy:independentPolicyRef,permission:args.permissionRef,execution_mode:args.executionMode,plan:args.planRef,source_manifest:args.sourceManifestRef,status:rows.every(r=>r.status==='valid')?'valid':'incomplete',rows,stop_reason:stopReason,monitor_error:monitorError,inspection_records:inspectionRecords,actual_model_calls:calls,automatic_retries:0,whole_execution_deadline_ms:null,
  natural_language_accuracy:'pending_user_confirmation',M1_complete:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false};
 return {result,artifact:store.append('pair-result',result)};
}
