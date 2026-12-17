import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {readArtifact,readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectSourceManifest} from '../wholeflow-controller-proposal-v10/preflight.mjs';
export const POLICY='M1-FINAL-REVIEW-OBSERVATION-A-0.1';
export const CHECKPOINT='raw_final_review_before_adoption';
const W=resolve(import.meta.dirname,'../../../../..');
export const choiceRef={record_ref:resolve(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v10/observation-policy-confirmation-v01.json'),sha256:'42e782b067bc1f90294b62253d46e60e786e7cc579845637338a1d6c84611ab8',bytes:1516};
export function inspectObservationPolicy(args){
 assert.ok(args.policyRef,'Explicit policy binding is required');
 const read=ref=>JSON.parse(readArtifact(ref,{roots:args.roots})),p=read(args.policyRef);
 assert.equal(p.schema_version,POLICY);assert.equal(p.choice,'A');assert.equal(p.checkpoint,CHECKPOINT);
 assert.deepEqual(p.user_choice,choiceRef);const choice=read(choiceRef);
 assert.equal(choice.status,'approved_by_user');assert.equal(choice.choice,'A');assert.equal(choice.decision_id,'M1-EVAL-OBS-U01');
 readArtifact({record_ref:resolve(W,choice.choice_document.path),sha256:choice.choice_document.sha256,bytes:choice.choice_document.bytes},{roots:args.roots});
 for(const key of ['plan','source_manifest','permission'])assert.deepEqual(p[key],args[{plan:'planRef',source_manifest:'sourceManifestRef',permission:'permissionRef'}[key]]);
 const plan=read(args.planRef),permission=read(args.permissionRef);inspectSourceManifest(args.sourceManifestRef,args.roots);
 if(args.executionMode==='live'){
  const manifest=read(args.sourceManifestRef),closure=readPath(resolve(import.meta.dirname,'dependency-manifest.json'),{roots:args.roots});
  const dependencies=JSON.parse(closure.bytes);assert.equal(dependencies.schema_version,'M1-OBSERVATION-DEPENDENCIES-0.1');
  for(const ref of [closure.descriptor,...dependencies.runtime]){assert.ok(manifest.files.some(f=>f.record_ref===ref.record_ref&&f.sha256===ref.sha256&&f.bytes===ref.bytes),'Live frozen source manifest lacks observation runtime dependency: '+ref.record_ref);readArtifact(ref,{roots:args.roots});}
 }
 assert.equal(plan.observation_policy,POLICY);assert.equal(permission.observation_policy,POLICY);
 assert.equal(p.final_review_only,true);assert.equal(p.same_conversation_continuation,false);assert.equal(p.blocked_output_downstream_use,false);
 assert.equal(p.closed_trial_resume,false);assert.equal(p.user_final,'not_run');assert.equal(p.approval_expanded,false);assert.equal(p.R3_B,'undetermined');assert.equal(p.M1_complete,false);
 return {status:'passed',policy:p,policy_ref:args.policyRef};
}
