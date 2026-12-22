// Review artifacts only. This module neither selects a runtime nor reads authentication.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve,relative,isAbsolute} from 'node:path';
import {ArtifactStore,readPath,readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectSourceManifest,inspectLocalChecks,inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectExactProof,inspectExactCheck} from '../wholeflow-observation-proof-v02/proof-contract.mjs';
import {inspectScopeExpectationAlignment} from '../wholeflow-scope-expectation-alignment-v01/alignment-boundary.mjs';
import {routingHoldPolicyRef} from '../wholeflow-routing-boundary-proposal-v01/controller/routing-hold-policy.mjs';
import {policyRef as failurePolicyRef} from '../wholeflow-routing-boundary-proposal-v01/controller/policy.mjs';
export const H=import.meta.dirname,R=resolve(H,'..'),D=join(R,'wholeflow-routing-boundary-proposal-v01');
export const roots=[resolve(R,'../../../..')];
export const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
export const scope='fixed_26_development_cases_both_arms_three_repetitions_156_conversations';
export const parse=p=>JSON.parse(fs.readFileSync(p,'utf8'));
export const desc=p=>readPath(p,{roots}).descriptor;
export const read=ref=>JSON.parse(readArtifact(ref,{roots}));
export const save=(p,value)=>fs.writeFileSync(p,JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const contained=p=>{const rel=relative(H,resolve(p));return rel!==''&&!isAbsolute(rel)&&rel!=='..'&&!rel.startsWith('..'+(process.platform==='win32'?'\\':'/'));};
export function inspectFrozenClosure(ref){
 const result=inspectSourceManifest(ref,roots),manifest=read(ref),original=parse(join(D,'source-manifest.json'));
 assert.equal(original.files.length,287);
 const own=parse(join(H,'source-files.json')).map(name=>{const p=resolve(H,name);assert.ok(contained(p));return desc(p);});
 assert.deepEqual(manifest.files,[...original.files,...own],'Exact inherited and new source closure required');
 return result;
}
export function currentInputs(){
 const sourceManifestRef=parse(join(H,'source-descriptor.json'));inspectFrozenClosure(sourceManifestRef);
 const alignment=inspectScopeExpectationAlignment(),fixed=inspectPlan(alignment.planRef,roots),input=read(alignment.summaryRef);
 assert.equal(input.status,'passed');assert.equal(input.planned_conversations,156);assert.equal(input.R02_confirmations,4);assert.deepEqual(input.input_contract_candidate,alignment.planRef);
 assert.equal(fixed.preparation_only,true);assert.equal(fixed.execution_authority,false);assert.equal(fixed.cases.length,26);assert.equal(fixed.schedule.length,156);
 return {sourceManifestRef,alignment,fixed};
}
export function buildReviewPlan({fixed,alignment,sourceManifestRef}){
 assert.equal(fixed.cases.length,26);assert.equal(fixed.schedule.length,156);
 return {...fixed,source_manifest:sourceManifestRef,preparation_source:alignment.planRef,preparation_only:true,execution_authority:false,live_evaluation:false,environment_probe:false,
  execution_authorization:null,actual_execution_scope:scope,independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',...limits};
}
export function buildAuthorizationTemplate({preparationPlanRef,localProofRef,sourceManifestRef}){
 return {schema_version:'M1-ROUTING-BOUNDARY-AUTHORIZATION-TEMPLATE-0.1',status:'TEMPLATE_NOT_AUTHORIZED',authorization_stage:'not_authorized',
  actual_execution_authority:false,live_evaluation:false,environment_probe:false,source_kind:null,user_message:null,authorization_quote:null,
  new_preparation_plan:preparationPlanRef,local_proof:localProofRef,source_manifest:sourceManifestRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',
  scope,planned_conversations:156,automatic_retries:0,model_switch:false,separate_explicit_future_authorization_required:true,...limits};
}
export function inspectRuntimeBindings(){
 const names=['routing/contract.mjs','conversation/conversations.mjs','controller/runner.mjs','controller/inspection-worker.mjs','entrypoint/environment.mjs','controller/report.mjs','observation/report-base.mjs','entrypoint/final-report.mjs'];
 const reportNames=['controller/report.mjs','observation/report-base.mjs','../wholeflow-report-proposal-v04/expectations.mjs','entrypoint/final-report.mjs'];
 const expected=[['conversation/conversations.mjs','../routing/provider.mjs'],['controller/runner.mjs','../conversation/conversations.mjs'],['controller/runner.mjs','./routing-hold-policy.mjs'],['controller/report.mjs','../observation/report-base.mjs'],['entrypoint/environment.mjs','../controller/inspection-worker.mjs'],['observation/conversation-integrity.mjs','../routing/contract.mjs']];
 for(const [name,target] of expected)assert.ok(fs.readFileSync(join(D,name),'utf8').includes("from '"+target+"'"),'Current runtime path binding absent: '+name);
 return {routing_schema:'M1-ROUTING-REVIEW-0.2',files:names.map(n=>desc(join(D,n))),report_files:reportNames.map(n=>desc(join(D,n)))};
}
export function inspectPreparationProof(proofRef,sourceManifestRef){
 inspectFrozenClosure(sourceManifestRef);const local=inspectLocalChecks(proofRef,sourceManifestRef,roots),exact=inspectExactProof(proofRef,sourceManifestRef,roots),proof=read(proofRef);
 const controller=proof.checks.find(c=>c.role==='controller'),runtime=proof.additional_checks.find(c=>c.kind==='runtime_wiring');
 assert.equal(controller.new_run,true);assert.equal(runtime.new_run,true);
 assert.equal(proof.actual_model_calls,0);assert.equal(proof.actual_probe_calls,0);assert.equal(proof.actual_auth_reads,0);
 const bindings=inspectRuntimeBindings(),files=read(sourceManifestRef).files;
 for(const check of [controller,runtime])inspectExactCheck(check,files,roots);
 for(const ref of [...bindings.files,...bindings.report_files])assert.ok([controller,runtime].some(c=>c.covered_sources.some(f=>f.record_ref===ref.record_ref&&f.sha256===ref.sha256&&f.bytes===ref.bytes)),'Runtime/report requires an executed source binding');
 return {local,exact,proof,controller,runtime,bindings};
}
export function inspectRetainedProof(){
 const summary=parse(join(R,'wholeflow-independent-proof-v01/summary.json'));assert.equal(summary.status,'passed');
 inspectSourceManifest(summary.source_manifest,roots);inspectLocalChecks(summary.proof,summary.source_manifest,roots);
 return {...inspectExactProof(summary.proof,summary.source_manifest,roots),new_run:false,summary_ref:desc(join(R,'wholeflow-independent-proof-v01/summary.json')),proof_ref:summary.proof};
}
function retainedRun(name,expected){
 const directory=join(D,'proof',name),summaryRef=desc(join(directory,'summary.json')),planRef=desc(join(directory,'plan.json')),stdoutRef=desc(join(directory,'stdout.tap'));
 const summary=read(summaryRef),plan=read(planRef),raw=readArtifact(stdoutRef,{roots}).toString('utf8');
 assert.deepEqual(summary.counts,expected);assert.equal(summary.source_unchanged,true);assert.equal(summary.actual_model_calls,0);
 for(const [key,count] of Object.entries(expected))assert.deepEqual([...raw.matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))].map(m=>Number(m[1])),[count]);
 for(const ref of plan.runtime_sources)readArtifact(ref,{roots});
 return {status:summary.status,counts:summary.counts,summary:summaryRef,plan:planRef,stdout:stdoutRef,new_run:false,scope:'Historical TAP and runtime byte bindings; test sources were not rerun'};
}
export function inspectRetainedRouting(){
 return {full142:retainedRun('final-local-02',{tests:142,pass:105,fail:37,cancelled:0,skipped:0,todo:0}),hold61:retainedRun('final-local-03',{tests:61,pass:61,fail:0,cancelled:0,skipped:0,todo:0}),added_to_fresh_count:false,used_as_strict_proof:false,
  scope:'Retained full142 failure and subsequent hold61 pass are separate evidence; no relabeling or fresh execution claim'};
}
function closedTrial(){
 const driver=desc(join(R,'wholeflow-independent-actual-v01/driver-summary.json')),terminal=desc(join(roots[0],'ai-review-runs/m1-completion-v01/m1-completion-continuation-v13/terminal-result-v01.json'));
 const d=read(driver),t=read(terminal);assert.equal(t.status,'closed_incomplete');assert.equal(t.planned_conversations,156);
 assert.deepEqual(t.recorded_counts,{valid:29,invalid:1,unavailable:0,not_run:126});for(const [key,value] of Object.entries(t.recorded_counts))assert.equal(d.counts[key],value);
 assert.equal(d.actual_model_calls,138);
 return {driver,terminal,status:t.status,attempted:30,planned:156,counts:t.recorded_counts,recorded_actual_model_calls:138,closed_trial_resume:false,regraded:false};
}
export function prepareReview({directory=join(H,'prepared-v01'),localProofRef=parse(join(H,'local-proof/summary.json')).proof,sourceManifestRef}={}){
 directory=resolve(directory);assert.ok(contained(directory),'Preparation must stay inside the new package');assert.equal(fs.existsSync(directory),false,'Never reuse an existing preparation directory');
 const inputs=currentInputs();if(sourceManifestRef)assert.deepEqual(sourceManifestRef,inputs.sourceManifestRef);sourceManifestRef=inputs.sourceManifestRef;
 const checks=inspectPreparationProof(localProofRef,sourceManifestRef),retained=inspectRetainedRouting(),history=closedTrial();
 const report={schema_version:'M1-ROUTING-PREPARATION-REPORT-CONTRACT-0.1',files:checks.bindings.report_files,checks:[checks.controller,checks.runtime],routing_schema:'M1-ROUTING-REVIEW-0.2',routing_hold_policy:routingHoldPolicyRef,
  async_build:true,async_save:true,returned_saved_bytes_equal:true,expected_pair_schema:'M1-WHOLEFLOW-PAIR-RESULT-0.2',expected_report_schema:'M1-WHOLEFLOW-OBSERVATION-REPORT-0.1',missing_outcomes_remain_in_denominator:true,source_binding_is_not_statement_coverage:true,...limits};
 fs.mkdirSync(resolve(directory,'..'),{recursive:true});fs.mkdirSync(directory);
 const store=new ArtifactStore(join(directory,'records')),plan=store.append('preparation-plan',buildReviewPlan(inputs));inspectPlan(plan,roots);
 const authorizationTemplate=store.append('authorization-template',buildAuthorizationTemplate({preparationPlanRef:plan,localProofRef,sourceManifestRef}));
 const reportContract=store.append('report-contract',report),retainedRouting=store.append('retained-routing-evidence',retained),closed=store.append('closed-trial-history',history);
 const coordinates={schema_version:'M1-ROUTING-PREPARATION-COORDINATES-0.1',executable:false,plan,source_manifest:sourceManifestRef,local_proof:localProofRef,authorization_template:authorizationTemplate,report_contract:reportContract,
  retained_routing:retainedRouting,closed_trial:closed,preparation_source:inputs.alignment.planRef,planned_conversations:156,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,environment_checked:false,
  activation:{status:'requires_separate_explicit_future_authorization',entrypoint:desc(join(H,'entrypoint/activate.mjs')),execution_entrypoint:desc(join(H,'entrypoint/execute.mjs')),meaning_adoption_required:true,positive_live_validation:'not_run'},...limits};
 inspectFrozenClosure(sourceManifestRef);inspectPreparationProof(localProofRef,sourceManifestRef);
 save(join(directory,'coordinates.json'),coordinates);
 const result=inspectPreparedReview(directory);
 return {status:result.status,directory,coordinates:join(directory,'coordinates.json'),plan,authorization_template:authorizationTemplate,source_manifest:sourceManifestRef,local_proof:localProofRef,planned_conversations:156,actual_model_calls:0,environment_checked:false,...limits};
}
export function inspectPreparedReview(directory){
 directory=resolve(directory);assert.ok(contained(directory));const c=parse(join(directory,'coordinates.json'));
 assert.equal(c.schema_version,'M1-ROUTING-PREPARATION-COORDINATES-0.1');assert.equal(c.executable,false);assert.equal(c.args,undefined);assert.equal(c.execution_driver,undefined);
 for(const [key,value] of Object.entries({...limits,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,environment_checked:false}))assert.equal(c[key],value);
 const i=currentInputs();assert.deepEqual(c.source_manifest,i.sourceManifestRef);assert.deepEqual(c.preparation_source,i.alignment.planRef);
 const checked=inspectPreparationProof(c.local_proof,c.source_manifest),plan=inspectPlan(c.plan,roots);assert.deepEqual(plan,buildReviewPlan(i));
 assert.deepEqual(read(c.authorization_template),buildAuthorizationTemplate({preparationPlanRef:c.plan,localProofRef:c.local_proof,sourceManifestRef:c.source_manifest}));
 const report=read(c.report_contract);assert.deepEqual(report.files,checked.bindings.report_files);assert.deepEqual(report.checks,[checked.controller,checked.runtime]);assert.equal(report.routing_schema,'M1-ROUTING-REVIEW-0.2');
 for(const ref of report.files)readArtifact(ref,{roots});
 assert.deepEqual(read(c.retained_routing),inspectRetainedRouting());assert.deepEqual(read(c.closed_trial),closedTrial());
 assert.deepEqual(c.activation.entrypoint,desc(join(H,'entrypoint/activate.mjs')));assert.deepEqual(c.activation.execution_entrypoint,desc(join(H,'entrypoint/execute.mjs')));
 return {status:'passed',directory,coordinates:c,coordinates_ref:desc(join(directory,'coordinates.json')),plan,exact_proof:checked.exact,proof:checked.proof,report_contract:report,retained_routing:read(c.retained_routing)};
}
