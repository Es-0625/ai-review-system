// Assemble exact executed evidence; retained suites keep their original paths and dates.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join} from 'node:path';
import {ArtifactStore} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectLocalChecks} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectExactCheck,inspectExactProof} from '../wholeflow-observation-proof-v02/proof-contract.mjs';
import {H,R,roots,parse,read,desc,save,currentInputs,inspectRetainedProof,limits} from './preparation.mjs';
const cli=process.argv.slice(2);assert.ok(cli.length===2||cli.length===3,'assemble-proof.mjs <runtime-run> <fresh-output> [controller-run]');
for(const value of cli)assert.match(value,/^[A-Za-z0-9][A-Za-z0-9_-]*$/);
const [runtimeName,outputName,controllerName=runtimeName]=cli,inputs=currentInputs(),manifest=read(inputs.sourceManifestRef);
inspectRetainedProof();
const oldSummary=parse(join(R,'wholeflow-independent-proof-v01/summary.json')),old=read(oldSummary.proof);
function fresh(name,tag){
 const dir=join(H,'proof',name),summary=desc(join(dir,'summary.json')),plan=desc(join(dir,'plan.json')),stdout=desc(join(dir,'stdout.tap'));
 assert.equal(read(plan).frozen_complete_closure,true);assert.equal(read(summary).frozen_complete_closure,true);
 assert.deepEqual(read(plan).source_bindings,manifest.files);
 const result={...tag,summary,plan,stdout,covered_sources:manifest.files,new_run:true,evidence_scope:'Fresh fixed local preparation and current runtime binding checks; source binding is not statement coverage'};
 inspectExactCheck(result,manifest.files,roots);return result;
}
const runtime=fresh(runtimeName,{kind:'runtime_wiring'}),controller=fresh(controllerName,{role:'controller'});
assert.equal(read(runtime.plan).stage,'runtime');
const final=controllerName!==runtimeName;if(final)assert.equal(read(controller.plan).stage,'preparation');
const retained=c=>({...c,new_run:false,retained_original_evidence_scope:c.evidence_scope,evidence_scope:'Retained unchanged evidence in its original source scope; not executed in this preparation'});
const checks=old.checks.map(c=>c.role==='controller'?controller:retained(c));
const additional=[runtime,...old.additional_checks.map(c=>({...retained(c),kind:c.kind==='runtime_wiring'?'retained_runtime_wiring':c.kind})),{...retained(old.checks.find(c=>c.role==='controller')),role:undefined,kind:'retained_previous_controller'}];
const proof={schema_version:'M1-WHOLEFLOW-LOCAL-PROOF-0.1',phase:final?'final':'bootstrap',source_manifest:inputs.sourceManifestRef,checks,additional_checks:additional,
 source_binding_is_not_statement_coverage:true,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,...limits};
const directory=join(H,outputName);assert.equal(fs.existsSync(directory),false,'Proof output must be fresh');fs.mkdirSync(directory);
const store=new ArtifactStore(join(directory,'records')),proofRef=store.append('local-proof',proof);
const local=inspectLocalChecks(proofRef,inputs.sourceManifestRef,roots),exact=inspectExactProof(proofRef,inputs.sourceManifestRef,roots);
const freshTests=read(runtime.plan).expected_tests+(final?read(controller.plan).expected_tests:0);
const summary={status:'passed',phase:proof.phase,source_manifest:inputs.sourceManifestRef,source_files:manifest.files.length,proof:proofRef,entrypoint_check:controller,runtime_check:runtime,
 local_inspection:local,exact_inspection:exact,fresh_tests:freshTests,fresh_runtime_tests:read(runtime.plan).expected_tests,fresh_preparation_tests:final?read(controller.plan).expected_tests:0,
 inherited_roles_new_run:false,historical_counts_added_to_fresh_count:false,source_binding_is_not_statement_coverage:true,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,
 positive_activation:'not_run',environment_probe:'not_run',actual_evaluation:'not_run',...limits};
save(join(directory,'summary.json'),summary);
console.log(JSON.stringify({status:summary.status,phase:summary.phase,source_files:summary.source_files,fresh_tests:freshTests,checks:local.checks,actual_model_calls:0}));
