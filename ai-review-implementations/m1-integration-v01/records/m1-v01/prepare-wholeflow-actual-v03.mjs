// Revision 0.3 uses a new source-bound controller that carries the existing execution instruction into live stage authorization.
// Finalize the existing preparation schedule only after the S08 gate passes.
// No model, authentication read, environment probe or test execution occurs here.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {ArtifactStore,readPath,readArtifact,sha256} from './general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectFormalCore,inspectSourceManifest,inspectLocalChecks,inspectPlan} from './wholeflow-controller-proposal-v08/preflight.mjs';
import {inspectExecutionAsync} from './wholeflow-controller-proposal-v08/inspection-worker.mjs';
import {INSTALLED_RUNTIME,verifyRuntimeSelection} from './wholeflow-dispatch-proposal-v01/runtime.mjs';

const r=import.meta.dirname,root=resolve(r,'../..'),workspace=resolve(root,'../..');
const report=join(workspace,'ai-review-runs/m1-completion-v01'),roots=[workspace];
const read=p=>JSON.parse(fs.readFileSync(p));
const descriptor=p=>readPath(p,{roots}).descriptor;
const decoded=ref=>JSON.parse(readArtifact(ref,{roots}));
const s08=read(join(r,'s08-actual-summary-v02.json'));
const analysis=read(join(report,'records/s08-derived-analysis-v02.json'));
const audit=read(join(report,'records/s08-read-only-result-audit-v02.json'));
assert.equal(s08.status,'passed');assert.equal(s08.completed,true);assert.equal(s08.actual_model_calls,18);
assert.equal(analysis.planned,18);assert.equal(analysis.valid,18);assert.equal(analysis.complete_groups,6);
assert.equal(analysis.failed+analysis.unavailable+analysis.not_run,0);
assert.equal(audit.status,'passed_read_only_audit');assert.equal(audit.counts.valid,18);
for(const value of [s08,analysis,audit]){assert.equal(value.M1_complete,false);assert.equal(value.approval_expanded,false);}
const formalCore={root,planDirectory:join(r,'formal-plan-09'),runDirectory:join(r,'formal-run-09')};
const formal=inspectFormalCore(formalCore);
const input=read(join(r,'wholeflow-input-contract-v02/summary.json'));
assert.equal(input.status,'passed');assert.equal(input.planned_conversations,156);assert.equal(input.R02_confirmations,4);
const planned=inspectPlan(input.input_contract_candidate,roots);
assert.equal(planned.preparation_only,true);assert.equal(planned.execution_authority,false);
assert.equal(planned.cases.length,26);assert.equal(planned.schedule.length,156);
const sourceManifestRef=read(join(r,'wholeflow-source-freeze-v08/descriptor.json'));
assert.equal(inspectSourceManifest(sourceManifestRef,roots).files,698);
const localSummary=read(join(r,'wholeflow-local-proof-v03/summary.json'));
assert.equal(localSummary.status,'passed');assert.deepEqual(localSummary.source_manifest,sourceManifestRef);
const localProofRef=localSummary.proof;assert.equal(inspectLocalChecks(localProofRef,sourceManifestRef,roots).checks,8);

// Report interpretation was separately frozen and tested; it is not a model answer oracle.
const reportPlanPath=join(r,'wholeflow-report-local-v03/plan.json'),reportSummaryPath=join(r,'wholeflow-report-local-v03/summary.json');
const reportPlan=read(reportPlanPath),reportSummary=read(reportSummaryPath);
assert.equal(reportSummary.status,'passed');assert.equal(reportSummary.exit_code,0);assert.equal(reportSummary.source_unchanged,true);
assert.deepEqual(reportSummary.counts,{tests:8,pass:8,fail:0,cancelled:0,skipped:0,todo:0});
assert.equal(reportPlan.expected_tests,8);assert.equal(reportPlan.repetitions,1);assert.equal(reportPlan.automatic_retry,false);
assert.equal(sha256(fs.readFileSync(reportPlanPath)),reportSummary.artifacts['plan.json'].sha256);
for(const [path,digest] of Object.entries(reportPlan.source_sha256))assert.equal(sha256(fs.readFileSync(path)),digest,path);
const reporterFiles=['fixtures.json','report.mjs','report.test.mjs'].map(name=>descriptor(join(r,'wholeflow-report-proposal-v03',name)));
const reporterContract={schema_version:'M1-WHOLEFLOW-REPORT-CONTRACT-0.1',files:reporterFiles,
 local_plan:descriptor(reportPlanPath),local_summary:descriptor(reportSummaryPath),
 consistency_scope:'structured judgments; natural-language equivalence needs separate comparison',
 accuracy_scope:'AI provisional comparison; user final required',missing_outcomes_remain_in_denominator:true,
 correction_unit:'criterion_violation_rows_not_unique_errors',user_final:'not_run',approval_expanded:false};
const pathCheck=read(join(r,'wholeflow-runtime-path-local-v01/summary.json'));assert.equal(pathCheck.status,'passed');assert.equal(pathCheck.checks,5);assert.equal(pathCheck.old_probe_reuse_for_authority,false);
const verifiedRuntime=await verifyRuntimeSelection(INSTALLED_RUNTIME);
assert.deepEqual(verifiedRuntime,{...INSTALLED_RUNTIME,executable:resolve(INSTALLED_RUNTIME.executable)});
const prior=read(join(r,'wholeflow-actual-v02/driver-summary.json'));assert.equal(prior.status,'incomplete');assert.equal(prior.actual_model_calls,2);assert.equal(prior.counts.invalid,1);assert.equal(prior.counts.not_run,155);
const directory=join(r,'wholeflow-actual-v03');assert.equal(fs.existsSync(directory),false);
fs.mkdirSync(directory);const store=new ArtifactStore(join(directory,'records'));
const reporterRef=store.append('report-contract',reporterContract);
const requestPath=join(directory,'captured-execution-request.md');
fs.writeFileSync(requestPath,'# Captured execution instruction\n\n1차 완료까지 진행해봐\n\nR02의 네 쌍 표현 동등성 확인과 F01의 네 대표 판단 확인은 각 범위에 한정한다. 이 실행 기록은 다른 출력·M07·R3-B 또는 M1 전체 의미 승인을 뜻하지 않는다.\n',{flag:'wx'});
const requestRef=descriptor(requestPath);
const plan={...planned,source_manifest:sourceManifestRef,preparation_only:false,execution_authority:true,
 preparation_source:input.input_contract_candidate,report_contract:reporterRef,
 actual_execution_scope:'existing_development_and_predeclared_variants_only',
 input_approval_scope:'P01-P04 expression equivalence only; no output approval'};
const planRef=store.append('actual-plan',plan);inspectPlan(planRef,roots);
const permissionRef=store.append('permission',{schema_version:'M1-WHOLEFLOW-LIVE-PERMISSION-0.1',live_evaluation:true,environment_probe:true,
 scope:'whole_conversation_evaluation',plan:planRef,source_manifest:sourceManifestRef,local_proof:localProofRef,
 user_message:requestRef,authorization_quote:'1차 완료까지 진행해봐',planned_conversations:156,repetitions:3,
 budget_mode:'record_only',whole_execution_deadline_ms:null,automatic_retries:0,user_final:'not_run',approval_expanded:false,R3_B:'undetermined'});
const controlFile=join(directory,'control.json');
fs.writeFileSync(controlFile,JSON.stringify({schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,
 plan:planRef,permission:permissionRef,source_manifest:sourceManifestRef},null,2)+'\n',{flag:'wx'});
const args={roots,executionMode:'live',planRef,sourceManifestRef,permissionRef,controlFile,formalCore,localProofRef,
 runtimeSelection:verifiedRuntime,environmentDirectory:join(directory,'environment'),directory:join(directory,'execution')};
const provenance={formal_candidate_sha256:formal.candidate_sha256,formal_proof:descriptor(join(formalCore.runDirectory,'full-local-proof.json')),
 s08_driver:descriptor(join(r,'s08-actual-summary-v02.json')),s08_analysis:descriptor(join(report,'records/s08-derived-analysis-v02.json')),
 s08_audit:descriptor(join(report,'records/s08-read-only-result-audit-v02.json')),report_contract:reporterRef,
 preparation_script:descriptor(import.meta.filename),prior_failed_attempt:descriptor(join(r,'wholeflow-actual-v02/driver-summary.json')),stage_authorization_check:descriptor(join(r,'wholeflow-controller-local-v08/summary.json')),runtime_path_check:descriptor(join(r,'wholeflow-runtime-path-local-v01/summary.json')),runtime_selection_source:descriptor(join(r,'general-m07-candidate-proposal-v02/candidate/transport/runtime-selection.json')),execution_driver:descriptor(join(r,'execute-wholeflow-actual-v03.mjs'))};
try{
 const inspected=await inspectExecutionAsync(args,{environmentRequired:false});
 const preflight=store.append('preflight',inspected);
 const coordinates={schema_version:'M1-WHOLEFLOW-ACTUAL-COORDINATES-0.1',args,provenance,preflight,planned_conversations:156,
 actual_model_calls:0,environment_checked:false,automatic_retries:0,M1_complete:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false};
 fs.writeFileSync(join(directory,'coordinates.json'),JSON.stringify(coordinates,null,2)+'\n',{flag:'wx'});
 console.log(JSON.stringify({status:'prepared',planned_conversations:156,preflight:'passed',actual_model_calls:0,M1_complete:false}));
}catch(error){
 store.append('preparation-failure',{status:'unavailable',error:{code:error.code??null,message:error.message},inspection:error.inspection??null,
 actual_model_calls:0,M1_complete:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false});
 throw error;
}
