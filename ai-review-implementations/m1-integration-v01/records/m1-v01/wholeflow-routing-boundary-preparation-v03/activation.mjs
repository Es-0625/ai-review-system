// Future-only bridge. The current preparation and its template are never grants.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve,isAbsolute} from 'node:path';
import {ArtifactStore,readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectFormalCore,inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectMeaningAdoption} from '../wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs';
import {inspectPromptBindings} from '../wholeflow-prompt-overlay-v03/index.mjs';
import {POLICY,CHECKPOINT,choiceRef,inspectObservationPolicy} from '../wholeflow-observation-quality-v04/policy.mjs';
import {wiringRef,inspectWiring} from '../wholeflow-observation-wiring-v02/bindings.mjs';
import {inspectExecutionAuthorization} from '../wholeflow-routing-boundary-proposal-v01/entrypoint/authorization.mjs';
import {routingHoldPolicyRef,inspectRoutingHoldPolicy} from '../wholeflow-routing-boundary-proposal-v01/controller/routing-hold-policy.mjs';
import {policyRef as failurePolicyRef,inspectFailurePolicy} from '../wholeflow-routing-boundary-proposal-v01/controller/policy.mjs';
import {inspectExecutionAsync} from '../wholeflow-routing-boundary-proposal-v01/controller/inspection-worker.mjs';
import {verifyRuntimeSelection} from '../wholeflow-dispatch-proposal-v01/runtime.mjs';
import {H,R,roots,limits,scope,parse,read,desc,save,currentInputs,inspectFrozenClosure,inspectPreparedReview,inspectPreparationProof} from './preparation.mjs';

// Pure path validation runs before any provenance, authorization or live work.
export function inspectFixedExecutionPaths(args){
 const directory=join(H,'actual-v01');
 const expected={directory:join(directory,'execution'),environmentDirectory:join(directory,'environment'),controlFile:join(directory,'control.json')};
 for(const [key,value] of Object.entries(expected))assert.equal(args?.[key],value,'Fixed execution '+key+' required');
 assert.deepEqual(args?.roots,roots,'Fixed execution roots required');
 assert.deepEqual(args?.formalCore,{root:resolve(R,'../..'),planDirectory:join(R,'formal-plan-09'),runDirectory:join(R,'formal-run-09')},'Fixed execution formalCore required');
 return {status:'passed',scope:'fixed_execution_paths_only',execution_authority:false};
}

// Read only this package's frozen pin. No caller can supply an expected descriptor.
// This is offline: it never opens the executable or invokes --version.
function fixedRuntimeSelectionSource(){
 const sourceManifestRef=parse(join(H,'source-descriptor.json'));inspectFrozenClosure(sourceManifestRef);
 const path=join(R,'d07-runtime-observation-v01/selection.json'),matches=read(sourceManifestRef).files.filter(f=>f.record_ref===path);
 assert.equal(matches.length,1,'Fixed runtime source must occur exactly once in the frozen manifest');
 const ref=matches[0],source=read(ref);
 assert.ok(isAbsolute(source.executable??''),'Fixed runtime source requires an absolute executable');
 return {ref,normalized:{executable:resolve(source.executable),version:source.version,sha256:source.sha256}};
}
export function inspectFixedRuntimeSelection(args,provenance){
 const fixed=fixedRuntimeSelectionSource();
 assert.deepEqual(provenance?.runtime_selection_source,fixed.ref,'Fixed runtime source descriptor required');
 assert.deepEqual(args?.runtimeSelection,fixed.normalized,'Fixed runtime normalized selection required');
 return {status:'passed',scope:'fixed_runtime_selection_binding_only',execution_authority:false};
}

export function inspectActivationAuthorization({authorizationPath,preparation}={}){
 assert.ok(isAbsolute(authorizationPath??''),'Explicit absolute future activation authorization required');
 const authorizationRef=desc(authorizationPath),grant=read(authorizationRef);
 assert.equal(grant.schema_version,'M1-ROUTING-BOUNDARY-LIVE-AUTHORIZATION-0.1','Future live authorization schema required; TEMPLATE is disabled');
 assert.equal(grant.authorization_stage,'explicit_future_activation','Old authorization cannot activate this preparation');
 assert.equal(grant.status,'APPROVED_FOR_NEW_PREPARATION','Separate future authorization required');
 for(const key of ['actual_execution_authority','live_evaluation','environment_probe'])assert.equal(grant[key],true,'Future '+key+' authorization required');
 assert.ok(preparation,'Bound new preparation required for future authorization');
 assert.equal(preparation.proof.phase,'final','Final local proof required');
 assert.deepEqual(grant.new_preparation_plan,preparation.coordinates.plan,'Grant must bind this new preparation');
 assert.deepEqual(grant.local_proof,preparation.coordinates.local_proof,'Grant must bind this new local proof');
 assert.deepEqual(grant.preparation_coordinates,preparation.coordinates_ref,'Grant must bind exact preparation coordinates');
 const checked=inspectExecutionAuthorization({authorizationPath,sourceManifestRef:preparation.coordinates.source_manifest,preparationSource:preparation.coordinates.preparation_source,roots});
 return {...checked,newPreparationPlan:grant.new_preparation_plan,localProof:grant.local_proof,preparationCoordinates:grant.preparation_coordinates};
}
// This entry only constructs live coordinates after future authorization. Probes and
// model evaluation remain a separate explicit invocation of entrypoint/execute.mjs.
export async function activatePrepared({authorizationPath,preparationDirectory=join(H,'prepared-v01'),meaningAdoptionPath}={}){
 const directory=join(H,'actual-v01'),formalCore={root:resolve(R,'../..'),planDirectory:join(R,'formal-plan-09'),runDirectory:join(R,'formal-run-09')};
 const args={roots,formalCore,directory:join(directory,'execution'),environmentDirectory:join(directory,'environment'),controlFile:join(directory,'control.json')};
 inspectFixedExecutionPaths(args);
 // A disabled or legacy grant fails before even loading preparation/runtime state.
 const preliminary=read(desc(authorizationPath??''));
 assert.equal(preliminary.schema_version,'M1-ROUTING-BOUNDARY-LIVE-AUTHORIZATION-0.1','Future authorization required; TEMPLATE is disabled');
 assert.equal(preliminary.authorization_stage,'explicit_future_activation','Separate future activation authorization required');
 assert.equal(resolve(preparationDirectory),join(H,'prepared-v01'),'Activate only the fixed new preparation');
 const prepared=inspectPreparedReview(preparationDirectory),authorization=inspectActivationAuthorization({authorizationPath,preparation:prepared});
 const currentSummary=parse(join(H,'local-proof/summary.json'));assert.equal(currentSummary.phase,'final');assert.deepEqual(currentSummary.proof,prepared.coordinates.local_proof);
 const adoption=await inspectMeaningAdoption(meaningAdoptionPath),prompt=inspectPromptBindings(),alignment=currentInputs().alignment;
 const formal=inspectFormalCore(formalCore);
 const boundRuntime=fixedRuntimeSelectionSource(),runtimeSelectionSource=boundRuntime.ref,runtimeSelection=await verifyRuntimeSelection(boundRuntime.normalized);
 inspectFixedRuntimeSelection({runtimeSelection},{runtime_selection_source:runtimeSelectionSource});
 assert.equal(fs.existsSync(directory),false,'Never reuse an actual directory');
 const recheck=()=>{assert.deepEqual(inspectPreparedReview(preparationDirectory),prepared);assert.deepEqual(inspectActivationAuthorization({authorizationPath,preparation:prepared}),authorization);assert.deepEqual(inspectPromptBindings(),prompt);for(const ref of [adoption.adoptionRef,adoption.prerequisiteRef,adoption.boundaryRef,...Object.values(adoption.refs),runtimeSelectionSource])readArtifact(ref,{roots});};
 recheck();fs.mkdirSync(directory);const store=new ArtifactStore(join(directory,'records'));
 const plan={...prepared.plan,preparation_only:false,execution_authority:true,live_evaluation:true,environment_probe:true,execution_authorization:authorization.authorizationRef,
  new_preparation_plan:prepared.coordinates.plan,report_contract:prepared.coordinates.report_contract,observation_policy:POLICY,wiring:wiringRef,wiring_mode:'fixed_live156',actual_execution_scope:scope};
 assert.deepEqual(plan.cases,prepared.plan.cases);assert.deepEqual(plan.schedule,prepared.plan.schedule);
 const planRef=store.append('actual-plan',plan);inspectPlan(planRef,roots);
 const sourceManifestRef=prepared.coordinates.source_manifest,localProofRef=prepared.coordinates.local_proof;
 const permissionRef=store.append('permission',{schema_version:'M1-WHOLEFLOW-LIVE-PERMISSION-0.1',live_evaluation:true,environment_probe:true,scope:'whole_conversation_evaluation',actual_execution_authority:true,
  plan:planRef,source_manifest:sourceManifestRef,local_proof:localProofRef,user_message:authorization.userMessageRef,authorization_quote:authorization.quote,execution_authorization:authorization.authorizationRef,
  independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',planned_conversations:156,repetitions:3,budget_mode:'record_only',whole_execution_deadline_ms:null,automatic_retries:0,observation_policy:POLICY,wiring:wiringRef,...limits});
 const policyRef=store.append('observation-policy',{schema_version:POLICY,choice:'A',checkpoint:CHECKPOINT,user_choice:choiceRef,plan:planRef,source_manifest:sourceManifestRef,permission:permissionRef,
  final_review_only:true,same_conversation_continuation:false,blocked_output_downstream_use:false,...limits});
 const controlFile=args.controlFile;save(controlFile,{schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,plan:planRef,permission:permissionRef,source_manifest:sourceManifestRef});
 Object.assign(args,{executionMode:'live',planRef,sourceManifestRef,permissionRef,policyRef,wiringRef,localProofRef,runtimeSelection});inspectFixedExecutionPaths(args);
 const alignmentRef=store.append('checker-alignment',alignment);
 const provenance={formal_candidate_sha256:formal.candidate_sha256,formal_proof:desc(join(formalCore.runDirectory,'full-local-proof.json')),
  meaning_adoption:adoption.adoptionRef,meaning_adoption_prerequisites:adoption.prerequisiteRef,meaning_adoption_boundary:adoption.boundaryRef,meaning_actual_summary:adoption.refs.summary,meaning_root_reason_review:adoption.refs.root_review,
  checker_alignment_prerequisite:alignment.prerequisiteRef,checker_alignment_boundary:alignment.boundaryRef,checker_alignment_result:alignmentRef,
  prompt_bindings:prompt.bindingRef,prompt_source_lock:prompt.sourceLockRef,wiring:wiringRef,independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',execution_authorization:authorization.authorizationRef,
  report_contract:prepared.coordinates.report_contract,preparation_coordinates:prepared.coordinates_ref,preparation_script:desc(import.meta.filename),execution_driver:desc(join(H,'entrypoint/execute.mjs')),runtime_selection_source:runtimeSelectionSource,
  source_closure:desc(join(H,'source-manifest.json')),local_proof_summary:desc(join(H,'local-proof/summary.json'))};
 try{
  inspectWiring(args);inspectObservationPolicy(args);inspectFailurePolicy(args);inspectRoutingHoldPolicy(args);inspectPreparationProof(localProofRef,sourceManifestRef);
  const inspection=await inspectExecutionAsync(args,{environmentRequired:false});recheck();
  const preflight=store.append('preflight',inspection),coordinates={schema_version:'M1-WHOLEFLOW-ACTUAL-COORDINATES-0.1',executable:true,args,provenance,preflight,planned_conversations:156,actual_model_calls:0,environment_checked:false,automatic_retries:0,...limits};
  save(join(directory,'coordinates.json'),coordinates);return {status:'activated_not_executed',planned_conversations:156,actual_model_calls:0,environment_checked:false,...limits};
 }catch(error){store.append('activation-failure',{status:'unavailable',error:{code:error.code??null,message:error.message},actual_model_calls:0,...limits});throw error;}
}
export function inspectExecutableCoordinates(c){
 assert.equal(c?.schema_version,'M1-WHOLEFLOW-ACTUAL-COORDINATES-0.1','Preparation coordinates are not executable');assert.equal(c.executable,true,'Preparation is not executable');
 assert.equal(c.args.executionMode,'live');assert.equal(c.planned_conversations,156);
 inspectFixedExecutionPaths(c.args);
 inspectFixedRuntimeSelection(c.args,c.provenance);
 assert.equal(c.provenance.execution_driver.record_ref,join(H,'entrypoint/execute.mjs'));
 const preparation=inspectPreparedReview(join(H,'prepared-v01'));assert.deepEqual(c.provenance.preparation_coordinates,preparation.coordinates_ref);
 assert.deepEqual(c.args.sourceManifestRef,preparation.coordinates.source_manifest);assert.deepEqual(c.args.localProofRef,preparation.coordinates.local_proof);
 inspectActivationAuthorization({authorizationPath:c.provenance.execution_authorization.record_ref,preparation});
 return preparation;
}
