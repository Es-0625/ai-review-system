import assert from 'node:assert/strict';
import {join} from 'node:path';
import {readArtifact,readPath} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
export const POLICY='M1-INDEPENDENT-FAILURE-POLICY-0.1';
const directory=import.meta.dirname;
export const policyRef=readPath(join(directory,'policy.json'),{roots:[directory]}).descriptor;
const runtimeNames=['policy.json','policy.mjs','failure-evidence.mjs','runner.mjs','report.mjs','inspection-worker.mjs','inspection-worker-entry.mjs'];
let runtimeRefs=null;
export function inspectFailurePolicy(args){
 const read=ref=>JSON.parse(readArtifact(ref,{roots:args.roots}));
 const policy=read(policyRef),plan=read(args.planRef),permission=read(args.permissionRef);
 assert.equal(policy.schema_version,POLICY);
 assert.deepEqual(policy.recoverable_error_classes,['provider_capacity','transport_timeout']);
 assert.equal(policy.max_consecutive_recoverable_failures,2);
 for(const key of ['same_conversation_continuation','blocked_output_downstream_use','closed_trial_resume','model_switch','live_evaluation_authorized_by_this_change','approval_expanded','M1_complete'])assert.equal(policy[key],false);
 assert.equal(policy.automatic_retries,0);assert.equal(policy.failure_status,'unavailable');
 assert.equal(policy.user_final,'not_run');assert.equal(policy.R3_B,'undetermined');
 assert.deepEqual(plan.independent_failure_policy,policyRef,'Plan must freeze the independent-failure policy');
 assert.deepEqual(permission.independent_failure_policy,policyRef,'Permission must bind the independent-failure policy');
 runtimeRefs??=runtimeNames.map(name=>readPath(join(directory,name),{roots:args.roots}).descriptor);
 for(const ref of runtimeRefs)readArtifact(ref,{roots:args.roots});
 if(args.executionMode==='live'){
  const manifest=read(args.sourceManifestRef);
  for(const ref of runtimeRefs)assert.ok(manifest.files.some(f=>f.record_ref===ref.record_ref&&f.sha256===ref.sha256&&f.bytes===ref.bytes),'Live manifest lacks current independent-failure source: '+ref.record_ref);
 }
 return {policy,policy_ref:policyRef,consumed_refs:[policyRef,...runtimeRefs]};
}

export function failureDecision({verified,consecutiveFailures,hasNext,policy}){
 assert.equal(verified.status,'verified_recoverable_failure');
 assert.ok(policy.recoverable_error_classes.includes(verified.error_class));
 assert.ok(Number.isSafeInteger(consecutiveFailures)&&consecutiveFailures>=0);
 const count=consecutiveFailures+1,pause=count>=policy.max_consecutive_recoverable_failures;
 return {allowed:hasNext&&!pause,action:pause?'pause':hasNext?'continue':'end',
  reason:pause?'consecutive_recoverable_failures':hasNext?'preserved_recoverable_failure':'schedule_exhausted',
  error_class:verified.error_class,consecutive_failures:count,
  failure_status:'unavailable',same_conversation_continuation:false,failed_slot_retry:false,
  blocked_output_downstream_use:false,model_switch:false};
}
