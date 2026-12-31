import {inspectPrepared,inspectEvaluationGrant} from '../preparation.mjs';
import {inspectProbeResult,evaluationBindings,activePlan} from '../evaluation-binding.mjs';
import assert from 'node:assert/strict';
import {resolve,join} from 'node:path';
import {readArtifact,readPath} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';

export const POLICY='M1-ROUTING-HOLD-POLICY-0.1';
export const CHECK_IDS=Array.from({length:12},(_,i)=>'H'+String(i+1).padStart(2,'0'));
const directory=resolve(import.meta.dirname,'../../wholeflow-stage-evaluation-v01/controller'),packageDirectory=resolve(directory,'..');
export const routingHoldPolicyRef=readPath(join(directory,'routing-hold-policy.json'),{roots:[packageDirectory]}).descriptor;
export function inspectRoutingHoldPolicy(args){
 const read=ref=>JSON.parse(readArtifact(ref,{roots:args.roots}));
 const policy=read(routingHoldPolicyRef),plan=read(args.planRef),permission=read(args.permissionRef);
 assert.equal(policy.schema_version,POLICY);assert.deepEqual(policy.required_checks,CHECK_IDS);
 assert.equal(policy.eligible_uncertainty,'semantic_scope');assert.equal(policy.observation_status,'unavailable');assert.equal(policy.quality_status,'not_run');
 for(const k of ['same_conversation_continuation','blocked_output_downstream_use','closed_trial_resume','model_switch','resets_recoverable_failure_count','increments_recoverable_failure_count','live_evaluation_authorized_by_this_change','approval_expanded','M1_complete'])assert.equal(policy[k],false);
 assert.equal(policy.automatic_retries,0);assert.equal(policy.user_final,'not_run');assert.equal(policy.R3_B,'undetermined');
 assert.deepEqual(plan.routing_hold_policy,routingHoldPolicyRef,'Plan must freeze the current routing hold policy');
 assert.deepEqual(permission.routing_hold_policy,routingHoldPolicyRef,'Permission must bind the current routing hold policy');
 assert.equal(plan.routing_schema,'M1-ROUTING-REVIEW-0.2');assert.equal(permission.routing_schema,plan.routing_schema);
 assert.equal(permission.closed_trial_resume,false);assert.equal(permission.R3_B,'undetermined');assert.equal(permission.user_final,'not_run');assert.equal(permission.approval_expanded,false);
 const closure=readPath(join(packageDirectory,'source-manifest.json'),{roots:args.roots}),manifest=read(args.sourceManifestRef);
 const expected=JSON.parse(closure.bytes);assert.equal(expected.schema_version,'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1');assert.ok(expected.files.length>0);
 for(const ref of expected.files){
  readArtifact(ref,{roots:args.roots});
  assert.ok(manifest.files.some(f=>f.record_ref===ref.record_ref&&f.sha256===ref.sha256&&f.bytes===ref.bytes),'Bound manifest lacks routing-boundary source: '+ref.record_ref);
 }
 if(args.executionMode==='live'){
  assert.ok(plan.execution_authorization,'New policy requires a distinct execution authorization');
  assert.deepEqual(permission.execution_authorization,plan.execution_authorization);
  assert.deepEqual(permission.execution_grant,plan.execution_authorization);
  const coordinates=read(permission.preparation_coordinates);
  assert.equal(coordinates.schema_version,'M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1');
  assert.ok(coordinates.plan?.record_ref,'Current preparation coordinates require plan');
  assert.equal(Object.hasOwn(coordinates,'plan_template'),false,'Legacy plan_template coordinates are not accepted');
  const context={runDirectory:coordinates.run_directory,preparationRef:permission.preparation_coordinates};
  const prepared=inspectPrepared(context),probe=inspectProbeResult(context);
  const grant=inspectEvaluationGrant(plan.execution_authorization,evaluationBindings(prepared,probe));
  assert.deepEqual(plan,activePlan(plan.execution_authorization),'Current active execution plan must match preparation');
  assert.deepEqual(permission.plan,args.planRef,'permission plan');
  assert.deepEqual(grant.source_manifest,args.sourceManifestRef);assert.deepEqual(grant.local_proof,permission.local_proof);assert.deepEqual(grant.probe_result,permission.probe_result);
  for(const key of ['source_kind','user_message','authorization_quote'])assert.deepEqual(permission[key],grant[key],'permission '+key);
 }else{assert.equal(args.executionMode,'simulation');assert.equal(permission.actual_execution_authority,false);}
 return {status:'passed',policy,policy_ref:routingHoldPolicyRef,consumed_refs:[routingHoldPolicyRef,closure.descriptor,...expected.files]};
}

export function routingHoldDecision({evidenceRef,evidence,slotId,nextSlot,consecutiveFailures,maxConsecutiveFailures=2}){
 assert.equal(evidence.schema_version,'M1-ROUTING-HOLD-EVIDENCE-0.1');assert.equal(evidence.slot_id,slotId);
 if(evidence.outcome==='rejected'){
  assert.deepEqual(evidence.checks.map(c=>c.id),CHECK_IDS);assert.ok(evidence.checks.every(c=>c.status==='failed'&&c.reason==='not_certified'));
  assert.ok(['invalid','unavailable'].includes(evidence.observation_status));assert.equal(evidence.quality_status,'not_run');assert.ok(evidence.error?.message);
  return {schema_version:'M1-ROUTING-HOLD-CONTINUATION-0.1',slot_id:slotId,action:'stop',next_slot_id:null,reason:'routing_hold_evidence_rejected',evidence_ref:evidenceRef,current_execution_authority:false};
 }
 assert.deepEqual(evidence.checks.map(c=>c.id),CHECK_IDS);assert.ok(evidence.checks.every(c=>c.status==='passed'&&c.evidence_refs.length>0));
 assert.equal(evidence.outcome,'verified_routing_hold');assert.equal(evidence.observation_status,'unavailable');assert.equal(evidence.quality_status,'not_run');
 assert.ok(Number.isSafeInteger(consecutiveFailures)&&consecutiveFailures>=0&&consecutiveFailures<maxConsecutiveFailures);
 return {schema_version:'M1-ROUTING-HOLD-CONTINUATION-0.1',slot_id:slotId,action:nextSlot?'continue':'end',next_slot_id:nextSlot?.slot_id??null,
  reason:nextSlot?'verified_routing_hold_next_independent_slot':'schedule_exhausted',evidence_ref:evidenceRef,current_execution_authority:false};
}
