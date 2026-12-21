// Fresh fixed156 preparation; no authentication, environment probe or model call.
import fs from 'node:fs';
import {routingHoldPolicyRef,inspectRoutingHoldPolicy} from '../controller/routing-hold-policy.mjs';
import {inspectExecutionAuthorization} from './authorization.mjs';
import {policyRef as failurePolicyRef,inspectFailurePolicy} from '../controller/policy.mjs';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {ArtifactStore,readArtifact,readPath} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectFormalCore,inspectSourceManifest,inspectLocalChecks,inspectPlan} from '../../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectMeaningAdoption} from '../../wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs';
import {inspectScopeExpectationAlignment} from '../../wholeflow-scope-expectation-alignment-v01/alignment-boundary.mjs';
import {inspectPromptBindings} from '../../wholeflow-prompt-overlay-v03/index.mjs';
import {inspectExactProof,inspectExactCheck} from '../../wholeflow-observation-proof-v02/proof-contract.mjs';
import {POLICY,CHECKPOINT,choiceRef,inspectObservationPolicy} from '../../wholeflow-observation-quality-v04/policy.mjs';
import {wiringRef,inspectWiring} from '../../wholeflow-observation-wiring-v02/bindings.mjs';
import {inspectExecutionAsync} from '../controller/inspection-worker.mjs';
import {verifyRuntimeSelection} from '../../wholeflow-dispatch-proposal-v01/runtime.mjs';
const r=resolve(import.meta.dirname,'../..'),packageDirectory=resolve(import.meta.dirname,'..'),root=resolve(r,'../..'),workspace=resolve(root,'../..'),roots=[workspace];
const parse=p=>JSON.parse(fs.readFileSync(p)),decoded=ref=>JSON.parse(readArtifact(ref,{roots})),descriptor=p=>readPath(p,{roots}).descriptor;
const save=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
const cli=process.argv.slice(2);assert.equal(cli.length,4,'Usage: node prepare-independent-wholeflow-v01.mjs --meaning-adoption <absolute JSON path> --execution-authorization <absolute JSON path>');assert.equal(cli[0],'--meaning-adoption');assert.equal(cli[2],'--execution-authorization');
const authorization=inspectExecutionAuthorization({authorizationPath:cli[3],roots,sourceManifestRef:parse(join(packageDirectory,'source-descriptor.json')),preparationSource:inspectScopeExpectationAlignment().planRef});
const adoption=await inspectMeaningAdoption(cli[1]);
const alignment=inspectScopeExpectationAlignment(),prompt=inspectPromptBindings();
const formalCore={root,planDirectory:join(r,'formal-plan-09'),runDirectory:join(r,'formal-run-09')},formal=inspectFormalCore(formalCore);
const input=parse(join(r,'wholeflow-input-contract-v05/summary.json'));assert.equal(input.status,'passed');assert.equal(input.planned_conversations,156);assert.equal(input.R02_confirmations,4);assert.deepEqual(input.input_contract_candidate,alignment.planRef);
const planned=inspectPlan(alignment.planRef,roots);assert.equal(planned.preparation_only,true);assert.equal(planned.execution_authority,false);assert.equal(planned.cases.length,26);assert.equal(planned.schedule.length,156);assert.equal(planned.cases.filter(c=>c.kind==='equivalent_expression').length,4);
const sourceManifestRef=parse(join(packageDirectory,'source-descriptor.json')),sourceInspection=inspectSourceManifest(sourceManifestRef,roots);
const localSummary=parse(join(packageDirectory,'local-proof/summary.json'));assert.equal(localSummary.status,'passed');assert.deepEqual(localSummary.source_manifest,sourceManifestRef);assert.equal(localSummary.source_files,sourceInspection.files);
const localProofRef=localSummary.proof;assert.equal(inspectLocalChecks(localProofRef,sourceManifestRef,roots).checks,8);inspectExactProof(localProofRef,sourceManifestRef,roots);
const proof=decoded(localProofRef),manifest=decoded(sourceManifestRef);
assert.deepEqual(localSummary.entrypoint_check,proof.checks.find(c=>c.role==='controller'));assert.deepEqual(localSummary.runtime_check,proof.additional_checks.find(c=>c.kind==='runtime_wiring'));
const reporterFiles=['../controller/report.mjs','../observation/report-base.mjs','../../wholeflow-report-proposal-v04/expectations.mjs','./final-report.mjs'].map(f=>descriptor(resolve(import.meta.dirname,f)));
const reportChecks=[localSummary.entrypoint_check,localSummary.runtime_check];
for(const check of reportChecks)inspectExactCheck(check,manifest.files,roots);
for(const ref of reporterFiles){assert.deepEqual(manifest.files.find(f=>f.record_ref===ref.record_ref),ref);assert.ok(reportChecks.some(c=>c.covered_sources.some(f=>f.record_ref===ref.record_ref&&f.sha256===ref.sha256&&f.bytes===ref.bytes)),'Reporter lacks an executed source binding');}
const reportContract={schema_version:'M1-WHOLEFLOW-OBSERVATION-REPORT-CONTRACT-0.1',files:reporterFiles,checks:reportChecks,
 async_build:true,async_save:true,returned_saved_bytes_equal:true,expected_pair_schema:'M1-WHOLEFLOW-PAIR-RESULT-0.2',expected_report_schema:'M1-WHOLEFLOW-OBSERVATION-REPORT-0.1',wiring:wiringRef,independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',
 missing_outcomes_remain_in_denominator:true,correction_unit:'N05_criterion_rows_not_unique_errors',observation_is_quality_pass:false,...limits};
const runtimeSelectionSource=descriptor(join(r,'d07-runtime-observation-v01/selection.json'));
const runtimeSelection=await verifyRuntimeSelection(decoded(runtimeSelectionSource));assert.equal(runtimeSelection.executable,resolve(decoded(runtimeSelectionSource).executable));
function recheck(){
 assert.deepEqual(inspectExecutionAuthorization({authorizationPath:authorization.authorizationRef.record_ref,roots,sourceManifestRef,preparationSource:alignment.planRef}),authorization);readArtifact(failurePolicyRef,{roots});
 assert.deepEqual(inspectScopeExpectationAlignment(),alignment);assert.deepEqual(inspectPromptBindings(),prompt);
 inspectSourceManifest(sourceManifestRef,roots);inspectExactProof(localProofRef,sourceManifestRef,roots);
 for(const ref of [adoption.adoptionRef,adoption.prerequisiteRef,adoption.boundaryRef,...Object.values(adoption.refs),runtimeSelectionSource])readArtifact(ref,{roots});
}
recheck();
const directory=join(packageDirectory,'actual-v01');assert.equal(fs.existsSync(directory),false,'Never reuse a wholeflow actual directory');fs.mkdirSync(directory);
const store=new ArtifactStore(join(directory,'records')),reporterRef=store.append('report-contract',reportContract),alignmentRef=store.append('checker-alignment',alignment);
const requestRef=authorization.userMessageRef;
const plan={...planned,source_manifest:sourceManifestRef,preparation_only:false,execution_authority:true,preparation_source:alignment.planRef,report_contract:reporterRef,
 independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',execution_authorization:authorization.authorizationRef,observation_policy:POLICY,wiring:wiringRef,wiring_mode:'fixed_live156',actual_execution_scope:'fixed_26_development_cases_both_arms_three_repetitions_156_conversations',
 input_approval_scope:'Fixed v05 checker-only derivation; exact original inputs, order, answers and R02 confirmations; no output approval expansion'};
assert.deepEqual(plan.cases,planned.cases);assert.deepEqual(plan.schedule,planned.schedule);
const planRef=store.append('actual-plan',plan);inspectPlan(planRef,roots);
const permissionRef=store.append('permission',{schema_version:'M1-WHOLEFLOW-LIVE-PERMISSION-0.1',live_evaluation:true,environment_probe:true,scope:'whole_conversation_evaluation',actual_execution_authority:true,
 plan:planRef,source_manifest:sourceManifestRef,local_proof:localProofRef,user_message:requestRef,authorization_quote:authorization.quote,execution_authorization:authorization.authorizationRef,independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',closed_trial_resume:false,planned_conversations:156,repetitions:3,budget_mode:'record_only',whole_execution_deadline_ms:null,automatic_retries:0,observation_policy:POLICY,wiring:wiringRef,...limits});
const policyRef=store.append('observation-policy',{schema_version:POLICY,choice:'A',checkpoint:CHECKPOINT,user_choice:choiceRef,plan:planRef,source_manifest:sourceManifestRef,permission:permissionRef,
 final_review_only:true,same_conversation_continuation:false,blocked_output_downstream_use:false,closed_trial_resume:false,...limits});
const controlFile=join(directory,'control.json');save(controlFile,{schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,plan:planRef,permission:permissionRef,source_manifest:sourceManifestRef});
const args={roots,executionMode:'live',planRef,sourceManifestRef,permissionRef,policyRef,wiringRef,controlFile,formalCore,localProofRef,runtimeSelection,environmentDirectory:join(directory,'environment'),directory:join(directory,'execution')};
const provenance={formal_candidate_sha256:formal.candidate_sha256,formal_proof:descriptor(join(formalCore.runDirectory,'full-local-proof.json')),
 meaning_adoption:adoption.adoptionRef,meaning_adoption_prerequisites:adoption.prerequisiteRef,meaning_adoption_boundary:adoption.boundaryRef,meaning_actual_summary:adoption.refs.summary,meaning_root_reason_review:adoption.refs.root_review,
 checker_alignment_prerequisite:alignment.prerequisiteRef,checker_alignment_boundary:alignment.boundaryRef,checker_alignment_result:alignmentRef,prompt_bindings:prompt.bindingRef,prompt_source_lock:prompt.sourceLockRef,wiring:wiringRef,
 independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',execution_authorization:authorization.authorizationRef,report_contract:reporterRef,preparation_script:descriptor(import.meta.filename),execution_driver:descriptor(join(import.meta.dirname,'execute-independent-wholeflow-v01.mjs')),runtime_selection_source:runtimeSelectionSource,
 input_contract_summary:descriptor(join(r,'wholeflow-input-contract-v05/summary.json')),source_closure:descriptor(join(packageDirectory,'source-manifest.json')),local_proof_summary:descriptor(join(packageDirectory,'local-proof/summary.json'))};
try{
 inspectWiring(args);inspectObservationPolicy(args);inspectFailurePolicy(args);inspectRoutingHoldPolicy(args);
 const inspection=await inspectExecutionAsync(args,{environmentRequired:false});recheck();inspectWiring(args);inspectObservationPolicy(args);inspectFailurePolicy(args);inspectRoutingHoldPolicy(args);
 const preflight=store.append('preflight',inspection);save(join(directory,'coordinates.json'),{schema_version:'M1-WHOLEFLOW-ACTUAL-COORDINATES-0.1',args,provenance,preflight,planned_conversations:156,actual_model_calls:0,environment_checked:false,automatic_retries:0,...limits});
 console.log(JSON.stringify({status:'prepared',planned_conversations:156,actual_model_calls:0,environment_checked:false,M1_complete:false}));
}catch(error){store.append('preparation-failure',{status:'unavailable',error:{code:error.code??null,message:error.message},inspection:error.inspection??null,actual_model_calls:0,...limits});throw error;}
