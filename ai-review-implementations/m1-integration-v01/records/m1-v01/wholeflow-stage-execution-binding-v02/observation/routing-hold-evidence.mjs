import assert from 'node:assert/strict';
import {resolve,sep} from 'node:path';
import {readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectControl} from '../../wholeflow-stage-evaluation-v01/n05/src/intake.mjs';
import {createReaderEvidence} from '../../wholeflow-observation-quality-v04/reader-evidence.mjs';
import {currentControl,inspectPlan,inspectSourceManifest} from '../../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectSlotBinding} from '../../wholeflow-stage-evaluation-v01/wiring/slot-binding.mjs';
import {inspectObservationPolicy} from '../../wholeflow-observation-quality-v04/policy.mjs';
import {inspectFailurePolicy,failureDecision} from '../../wholeflow-stage-evaluation-v01/controller/policy.mjs';
import {inspectFailedSlot} from '../../wholeflow-stage-evaluation-v01/controller/failure-evidence.mjs';
import {inspectRoutingHoldPolicy,CHECK_IDS,routingHoldDecision,routingHoldPolicyRef} from '../controller/routing-hold-policy.mjs';
import {observeFinalReview} from '../../wholeflow-stage-evaluation-v01/observation/observer.mjs';
import {inspectOwnedCleanup,inspectOwnedInspection,inspectChronologicalRoles} from '../../wholeflow-stage-evaluation-v01/observation/cleanup-evidence.mjs';

async function inspectHistory({args,context,plan,read,consumed,failure}){
 const history=read(context.history_ref);assert.equal(history.schema_version,'M1-ROUTING-HOLD-HISTORY-0.1');
 assert.deepEqual(history.plan,args.planRef);assert.equal(history.execution_directory,context.execution_directory);
 assert.equal(history.rows.length,context.schedule_index);
 for(let i=0;i<history.rows.length;i++)for(const key of ['slot_id','case_id','repeat','arm'])assert.equal(history.rows[i][key],plan.schedule[i][key]);
 let suffixFailures=0,derived=0;
 for(let i=history.rows.length-1;i>=0;i--){
  const row=history.rows[i],slot=plan.schedule[i];
  if(row.status==='valid'){
   const validation=read(row.validation);assert.deepEqual(validation.slot,slot);assert.deepEqual(validation.conversation,row.conversation);
   const priorConversation=read(row.conversation),caseData=read(plan.cases.find(c=>c.case_id===slot.case_id)?.data);
   assert.deepEqual(read(priorConversation.ledger_ref),caseData.ledger);assert.deepEqual(read(priorConversation.schedule_ref),caseData.schedule??{schema_version:'M1-CONVERSATION-SCHEDULE-0.1',events:[],checkpoints:[]});
   const binding=inspectSlotBinding({slot,conversationRef:row.conversation,originalFactoryRef:validation.transport_summary,promptSummaryRef:validation.prompt_summary,expectedBinding:validation.wiring,roots:args.roots,executionDirectory:context.execution_directory});consumed.push(...binding.consumed_refs);
   const observation=await observeFinalReview({conversationRef:row.conversation,roots:args.roots,purpose:'historical_diagnostic'});consumed.push(...observation.evidence);
   assert.equal(observation.observation_status,'valid');assert.deepEqual(observation.errors,[]);
   assert.equal(validation.validity.status,'valid');assert.deepEqual(validation.validity.observation,row.observation);
   assert.equal(row.observation.next_independent_case.allowed,true,'Preserved original observation must have permitted the next independent slot');
   assert.deepEqual(row.observation.policy_ref,args.policyRef);
   const savedCurrent=row.observation.current_control,tracking=createReaderEvidence(args.roots);tracking.control(savedCurrent?.control);consumed.push(...tracking.evidence);
   const current=inspectControl({manifest:{request_identity:observation.request_identity},control:savedCurrent?.control,roots:args.roots,executionMode:args.executionMode});consumed.push(...current.row.evidence_refs);
   assert.equal(current.row.status,'passed');assert.deepEqual(current,savedCurrent);
   derived=suffixFailures;break;
  }
  assert.equal(row.status,'unavailable');
  if(row.routing_hold){
   const h=row.routing_hold,saved=read(h.evidence_ref),decision=read(h.decision_ref),prior=await inspectRoutingHoldEvidence({args,contextRef:saved.context_ref});consumed.push(...prior.consumed_refs);
   assert.deepEqual(saved,prior.evidence);assert.deepEqual(prior.context.slot,slot);assert.equal(prior.context.schedule_index,i);
   assert.deepEqual(read(prior.context.history_ref).rows,history.rows.slice(0,i));
   assert.deepEqual(decision,routingHoldDecision({evidenceRef:h.evidence_ref,evidence:saved,slotId:slot.slot_id,nextSlot:plan.schedule[i+1],consecutiveFailures:prior.context.consecutive_failures}));
   assert.deepEqual(decision,h.decision);assert.equal(decision.action,'continue');derived=prior.context.consecutive_failures+suffixFailures;break;
  }
  const receipt=read(row.scheduling_record);assert.equal(receipt.schema_version,'M1-INDEPENDENT-FAILURE-DECISION-0.1');
  assert.deepEqual(receipt.slot,slot);assert.deepEqual(receipt.next_slot,plan.schedule[i+1]);
  for(const [field,key] of [['plan','planRef'],['permission','permissionRef'],['source_manifest','sourceManifestRef']])assert.deepEqual(receipt[field],args[key]);
  assert.deepEqual(receipt.diagnostic,row.wiring_failure);assert.deepEqual(receipt.policy,failure.policy_ref);
  assert.equal(receipt.current_control.authorized,true);assert.equal(receipt.current_control.action,'none');
  for(const [field,key] of [['plan','planRef'],['permission','permissionRef'],['source_manifest','sourceManifestRef']])assert.deepEqual(receipt.current_control[field],args[key]);
  assert.equal(receipt.actual_new_model_calls,0);assert.equal(receipt.automatic_retries,0);assert.equal(receipt.R3_B,'undetermined');assert.equal(receipt.user_final,'not_run');assert.equal(receipt.approval_expanded,false);assert.equal(receipt.M1_complete,false);
  const checked=inspectFailedSlot({slot,diagnosticRef:receipt.diagnostic,roots:args.roots,executionDirectory:context.execution_directory,runtimeSelection:args.runtimeSelection});consumed.push(...checked.consumed_refs);
  assert.deepEqual(receipt.verified,checked);assert.deepEqual(receipt.decision,row.scheduling_decision);
  const previous=receipt.decision.consecutive_failures-1;assert.ok(Number.isSafeInteger(previous)&&previous>=0);
  assert.deepEqual(receipt.decision,failureDecision({verified:checked,consecutiveFailures:previous,hasNext:true,policy:failure.policy}));assert.equal(receipt.decision.allowed,true);
  suffixFailures++;assert.equal(receipt.decision.consecutive_failures,context.consecutive_failures-suffixFailures+1);derived=suffixFailures;
 }
 assert.equal(context.consecutive_failures,derived,'Recoverable failure streak must derive from preserved preceding evidence');
}

// Receipts are derived from original files and exact validator replay. Callers never supply Hxx booleans.
export async function inspectRoutingHoldEvidence({args,contextRef,currentExecution=false}){
 const roots=args.roots,consumed=[],read=ref=>{assert.ok(ref,'Required routing-hold evidence missing');const v=JSON.parse(readArtifact(ref,{roots}));consumed.push(ref);return v;};
 const context=read(contextRef),plan=inspectPlan(args.planRef,roots),permission=read(args.permissionRef);
 consumed.push(args.planRef,args.sourceManifestRef);inspectSourceManifest(args.sourceManifestRef,roots);
 assert.equal(context.schema_version,'M1-ROUTING-HOLD-CONTEXT-0.1');
 for(const [field,key] of [['plan','planRef'],['permission','permissionRef'],['source_manifest','sourceManifestRef']])assert.deepEqual(context[field],args[key]);
 assert.equal(context.execution_mode,args.executionMode);assert.ok(['live','simulation'].includes(args.executionMode));
 const policy=inspectRoutingHoldPolicy(args),failure=inspectFailurePolicy(args);consumed.push(...policy.consumed_refs,...failure.consumed_refs);
 inspectObservationPolicy(args);consumed.push(args.policyRef);
 const index=plan.schedule.findIndex(s=>s.slot_id===context.slot.slot_id);assert.ok(index>=0);assert.deepEqual(context.slot,plan.schedule[index]);
 assert.deepEqual(context.next_slot,plan.schedule[index+1]??null);assert.equal(context.schedule_index,index);
 assert.equal(context.closed_trial_resume,false);assert.equal(context.automatic_retries,0);assert.equal(context.model_switch,false);
 assert.equal(context.R3_B,'undetermined');assert.equal(context.user_final,'not_run');assert.equal(context.approval_expanded,false);assert.equal(context.M1_complete,false);
 const c=read(context.conversation),factory=read(context.transport_summary),inspection=read(context.inspection);
 const caseRef=plan.cases.find(item=>item.case_id===context.slot.case_id)?.data,caseData=read(caseRef);
 assert.equal(caseData.case_id,context.slot.case_id);assert.equal(caseData.synthetic,true);
 assert.deepEqual(caseData.ledger.initial_sources,caseData.initial_sources);
 assert.deepEqual(read(c.ledger_ref),caseData.ledger,'Held conversation must use the entire fixed case ledger');
 assert.deepEqual(read(c.schedule_ref),caseData.schedule??{schema_version:'M1-CONVERSATION-SCHEDULE-0.1',events:[],checkpoints:[]},'Held conversation must use the entire fixed case schedule');
 assert.equal(c.execution_mode,args.executionMode);assert.equal(c.terminal_reason,'routing_passed_undetermined');assert.equal(c.status,'on_hold');assert.equal(c.protocol_error,null);
 assert.equal(c.final_review,null);assert.deepEqual(c.pending_scripted_events,[]);
 assert.ok(resolve(context.conversation.record_ref).startsWith(resolve(context.execution_directory,context.slot.slot_id,'conversation')+sep));
 const observation=await observeFinalReview({conversationRef:context.conversation,roots,purpose:'historical_diagnostic',allowRoutingHold:true});
 if(observation.errors.some(e=>e.code==='EVIDENCE_UNAVAILABLE'))throw Object.assign(new Error('Required conversation evidence unavailable'),{code:'EVIDENCE_UNAVAILABLE',status:'unavailable'});
 assert.deepEqual(observation.errors,[],'Routing hold requires a fully verified conversation prefix');
 assert.equal(observation.observation_status,'unavailable');assert.equal(observation.quality_status,'not_run');assert.equal(observation.routing_hold?.status,'verified_conversation_prefix');
 assert.equal(observation.next_independent_case.allowed,false);consumed.push(...observation.evidence);
 const held=observation.routing_hold,route=read(held.route_ref),raw=read(held.raw_ref),request=read(held.request_ref),validation=read(held.validation_ref),bridge=read(held.transport_ref);
 assert.deepEqual(c.routes.at(-1),held.route_ref);assert.equal(route.schema_version,'M1-ROUTING-REVIEW-RESULT-0.2');
 assert.equal(raw.schema_version,'M1-ROUTING-REVIEW-0.2');assert.equal(route.status,'passed');assert.equal(route.semantic_status,'undetermined');assert.equal(route.uncertainty_kind,'semantic_scope');
 assert.equal(validation.uncertainty_kind,'semantic_scope');assert.equal(route.can_connect,false);assert.equal(route.delivery,null);assert.equal(route.routing_response,null);
 assert.deepEqual(c.supplied_answer_ids,held.prior_supplied_answer_ids);assert.deepEqual(request.request.supplied_answer_ids,held.local_supplied_answer_ids);
 assert.ok(raw.assignments.every(a=>!['violation'].includes(a.ai_result)&&!['ambiguous_selection','conflicting_constraints'].includes(a.uncertainty_kind)));
 const bound=inspectSlotBinding({slot:context.slot,conversationRef:context.conversation,originalFactoryRef:context.transport_summary,promptSummaryRef:context.prompt_summary,roots,executionDirectory:context.execution_directory});
 consumed.push(...bound.consumed_refs);assert.deepEqual(context.slot_binding,bound.binding);
 inspectChronologicalRoles({factory,binding:bound.binding,expected:held.expected_role_order});
 assert.ok(factory.roles.length>0);assert.equal(factory.roles.at(-1).role,'answer_routing');assert.deepEqual(factory.roles.at(-1).transport_record,bridge.transport_record);
 // Complete trace/audit cardinality rejects allocated, orphan, extra and post-hold roles.
 inspectOwnedInspection({inspection,context});
 const cleanupRefs=[context.inspection];
 for(const role of factory.roles){
  const cleanup=inspectOwnedCleanup({role,executionMode:args.executionMode,roots,runtimeSelection:args.runtimeSelection});cleanupRefs.push(...cleanup.consumed_refs);consumed.push(...cleanup.consumed_refs);
 }
 const control=read(context.control);assert.equal(control.schema_version,'M1-WHOLEFLOW-CONTROL-0.1');assert.equal(control.authorized,true);assert.equal(control.action,'none');
 for(const [field,key] of [['plan','planRef'],['permission','permissionRef'],['source_manifest','sourceManifestRef']])assert.deepEqual(control[field],args[key]);
 assert.ok(Number.isSafeInteger(context.consecutive_failures)&&context.consecutive_failures>=0&&context.consecutive_failures<failure.policy.max_consecutive_recoverable_failures);
 await inspectHistory({args,context,plan,read,consumed,failure});
 // An asynchronous observer cannot grant execution; the caller's synchronous current boundary is last.
 for(const ref of consumed)readArtifact(ref,{roots});
 inspectRoutingHoldPolicy(args);inspectFailurePolicy(args);inspectObservationPolicy(args);
 if(currentExecution){assert.deepEqual(currentControl(args.controlFile,args),control);assert.equal(args.signal?.aborted??false,false);}
 const evidenceFor={
  H01:[args.planRef,args.permissionRef,args.sourceManifestRef,policy.policy_ref,caseRef],H02:[held.request_ref,context.conversation],
  H03:[held.request_ref,held.raw_ref,held.validation_ref,held.route_ref,held.transport_ref],H04:[held.raw_ref,held.validation_ref,held.route_ref],
  H05:[held.request_ref,held.raw_ref,held.validation_ref],H06:[context.conversation,held.route_ref],H07:[context.conversation,context.transport_summary,context.prompt_summary],
  H08:[caseRef,context.conversation,c.ledger_ref,c.schedule_ref,context.prompt_summary],H09:cleanupRefs,H10:[context.control,args.permissionRef,args.sourceManifestRef],
  H11:[contextRef,args.planRef],H12:[contextRef,context.history_ref,failure.policy_ref,args.permissionRef]
 };
 const evidence={schema_version:'M1-ROUTING-HOLD-EVIDENCE-0.1',slot_id:context.slot.slot_id,context_ref:contextRef,policy_ref:policy.policy_ref,
  plan_ref:args.planRef,permission_ref:args.permissionRef,conversation_ref:context.conversation,routing_input_ref:held.request_ref,routing_raw_ref:held.raw_ref,
  routing_validation_ref:held.validation_ref,routing_result_ref:held.route_ref,transport_ref:held.transport_ref,cleanup_refs:cleanupRefs,control_ref:context.control,source_manifest_ref:args.sourceManifestRef,
  checks:CHECK_IDS.map(id=>({id,status:'passed',evidence_refs:evidenceFor[id]})),outcome:'verified_routing_hold',observation_status:'unavailable',quality_status:'not_run',
  next_independent_case:{allowed:false,reason:'routing_not_connected'},user_final:'not_run',approval_expanded:false,
  verified_dependencies:[...new Map(consumed.map(ref=>[ref.record_ref,ref])).values()]};
 return {evidence,observation,consumed_refs:consumed,context};
}

export async function inspectSavedRoutingHold({args,evidenceRef,decisionRef,slot,consecutiveFailures,executionDirectory}){
 const read=ref=>JSON.parse(readArtifact(ref,{roots:args.roots})),saved=read(evidenceRef),decision=read(decisionRef);
 assert.equal(saved.schema_version,'M1-ROUTING-HOLD-EVIDENCE-0.1');assert.equal(saved.slot_id,slot.slot_id);
 assert.deepEqual(saved.checks.map(c=>c.id),CHECK_IDS);assert.ok(saved.checks.every(c=>c.status==='passed'&&Array.isArray(c.evidence_refs)&&c.evidence_refs.length>0),'Incomplete H01-H12 evidence cannot authorize continuation');
 const checked=await inspectRoutingHoldEvidence({args,contextRef:saved.context_ref});
 assert.deepEqual(saved,checked.evidence,'Saved H01-H12 receipt differs from source replay');assert.deepEqual(checked.context.slot,slot);
 assert.equal(resolve(checked.context.execution_directory),resolve(executionDirectory));assert.equal(checked.context.consecutive_failures,consecutiveFailures);
 const expected=routingHoldDecision({evidenceRef,evidence:saved,slotId:slot.slot_id,nextSlot:checked.context.next_slot,consecutiveFailures});
 assert.deepEqual(decision,expected,'Saved next-slot decision differs');
 for(const ref of [...checked.consumed_refs,evidenceRef,decisionRef])readArtifact(ref,{roots:args.roots});
 return {...checked,decision,consumed_refs:[...checked.consumed_refs,evidenceRef,decisionRef]};
}

// Rejection is a diagnostic record, never a successful certificate. All H checks
// remain not-certified; original broken/missing references are retained as such.
export function rejectedRoutingHoldEvidence({args,contextRef,context,error}){
 let route=null,routeRef=null;
 try{const c=JSON.parse(readArtifact(context.conversation,{roots:args.roots}));routeRef=c.routes.at(-1)??null;if(routeRef)route=JSON.parse(readArtifact(routeRef,{roots:args.roots}));}catch{/* preserve rejection */}
 let currentStopped=false;
 try{const control=currentControl(args.controlFile,args);currentStopped=control.authorized!==true||control.action!=='none';}catch{/* retain original evidence error classification */}
 const unavailable=error?.status==='unavailable'||['EVIDENCE_UNAVAILABLE','STORAGE_UNAVAILABLE','CANCELLED'].includes(error?.code)||args.signal?.aborted||currentStopped;
 return {schema_version:'M1-ROUTING-HOLD-EVIDENCE-0.1',slot_id:context.slot.slot_id,context_ref:contextRef,policy_ref:routingHoldPolicyRef,
  plan_ref:args.planRef,permission_ref:args.permissionRef,conversation_ref:context.conversation,routing_input_ref:route?.request_ref??null,routing_raw_ref:route?.raw_ref??null,
  routing_validation_ref:route?.validation_ref??null,routing_result_ref:routeRef,transport_ref:route?.transport_ref??null,cleanup_refs:context.inspection?[context.inspection]:[],
  control_ref:context.control??null,source_manifest_ref:args.sourceManifestRef,checks:CHECK_IDS.map(id=>({id,status:'failed',reason:'not_certified',evidence_refs:[contextRef]})),
  outcome:'rejected',observation_status:unavailable?'unavailable':'invalid',quality_status:'not_run',next_independent_case:{allowed:false,reason:'routing_hold_evidence_rejected'},
  error:{code:error?.code??'ROUTING_HOLD_REJECTED',message:error?.message??'Routing hold could not be certified'},verified_dependencies:[],user_final:'not_run',approval_expanded:false};
}

export function inspectRejectedRoutingHold({args,evidenceRef,decisionRef,slot,executionDirectory}){
 const refs=[evidenceRef,decisionRef],read=ref=>{const v=JSON.parse(readArtifact(ref,{roots:args.roots}));refs.push(ref);return v;},evidence=read(evidenceRef),decision=read(decisionRef),context=read(evidence.context_ref);
 assert.equal(evidence.outcome,'rejected');assert.deepEqual(context.slot,slot);assert.equal(resolve(context.execution_directory),resolve(executionDirectory));
 for(const [field,key] of [['plan','planRef'],['permission','permissionRef'],['source_manifest','sourceManifestRef']])assert.deepEqual(context[field],args[key]);
 for(const [field,key] of [['plan_ref','planRef'],['permission_ref','permissionRef'],['source_manifest_ref','sourceManifestRef']])assert.deepEqual(evidence[field],args[key]);
 assert.deepEqual(evidence.policy_ref,routingHoldPolicyRef);assert.equal(evidence.user_final,'not_run');assert.equal(evidence.approval_expanded,false);
 assert.equal(context.R3_B,'undetermined');assert.equal(context.user_final,'not_run');assert.equal(context.approval_expanded,false);assert.equal(context.M1_complete,false);
 assert.deepEqual(evidence.next_independent_case,{allowed:false,reason:'routing_hold_evidence_rejected'});assert.deepEqual(evidence.verified_dependencies,[]);
 assert.deepEqual(decision,routingHoldDecision({evidenceRef,evidence,slotId:slot.slot_id,nextSlot:null,consecutiveFailures:0}));
 return {evidence,decision,context,consumed_refs:refs};
}
