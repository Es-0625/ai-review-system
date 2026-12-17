// Package already executed suites. Never runs a test, model, auth or environment probe.
import fs from 'node:fs';import assert from 'node:assert/strict';import {join,resolve,isAbsolute} from 'node:path';
import {ArtifactStore,readPath,readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectSourceManifest,inspectLocalChecks} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectExactCheck,inspectExactProof} from './proof-contract.mjs';
const here=import.meta.dirname,R=resolve(here,'..'),root=resolve(R,'../..'),W=resolve(root,'../..'),roots=[W];
const parse=p=>JSON.parse(fs.readFileSync(p)),desc=p=>readPath(p,{roots}).descriptor,save=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const sourceManifestRef=parse(join(R,'wholeflow-observation-source-v02/descriptor.json')),manifest=JSON.parse(readArtifact(sourceManifestRef,{roots}));
const fresh=join(R,'wholeflow-observation-entrypoint-v02/proof/final-fixed-001'),wired=join(R,'wholeflow-observation-integration-v02/proof/final-fixed-001');
function check(role,folder,summaryName,relativeBase=null,kind=null){
 const plan=parse(join(folder,'plan.json')),bound=new Map();
 for(const [key,hash]of Object.entries(plan.source_sha256)){assert.ok(isAbsolute(key)||relativeBase);const file=isAbsolute(key)?resolve(key):resolve(relativeBase,key),actual=desc(file);assert.equal(actual.sha256,hash);bound.set(file,actual);}
 const covered_sources=manifest.files.filter(f=>{if(!bound.has(f.record_ref))return false;assert.deepEqual(bound.get(f.record_ref),f);return true;});
 const value={...(role?{role}:{}),...(kind?{kind}:{}),plan:desc(join(folder,'plan.json')),summary:desc(join(folder,summaryName)),stdout:desc(join(folder,'stdout.tap')),covered_sources,
 ...(relativeBase?{relative_base:relativeBase}:{}),evidence_scope:folder===fresh?'fresh_exact_entrypoint_bytes_and_bounded_readers':folder===wired?'reviewed_fixed53_runtime_connection_suite_reused_unchanged':'historical_unchanged_source_scope_only',new_run:folder===fresh};
 inspectExactCheck(value,manifest.files,roots);return value;
}
const checks=[check('conversation',wired,'result.json'),check('accounting',join(R,'wholeflow-conversation-audit-local-v03'),'summary.json',R),
 check('dispatch',join(R,'wholeflow-dispatch-local-v01'),'summary.json',root),check('dispatch_factory',join(R,'wholeflow-dispatch-connection-local-v01'),'summary.json',R),
 check('dispatch_coupling',join(R,'wholeflow-dispatch-coupling-local-v06/proof-001'),'summary.json'),check('controller',fresh,'result.json'),check('inspection',wired,'result.json'),check('environment',wired,'result.json')];
const extra=[check(null,wired,'result.json',null,'runtime_wiring'),check(null,join(R,'wholeflow-n05-policy-runtime-local-v03/proof-001'),'summary.json',null,'historical_policy_boundary'),check(null,join(R,'wholeflow-baseline-contract-integration-v01/contract-proof-001'),'summary.json',null,'historical_contract_boundary')];
const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
const value={schema_version:'M1-WHOLEFLOW-LOCAL-PROOF-0.1',source_manifest:sourceManifestRef,checks,additional_checks:extra,
 scope:'Exact executed source binding across eight logical roles. Shared suite references are not additional executions. New drivers use sealed authored orchestration, original readonly scope/plan/source/proof readers; formal/adoption also inspected separately.',
 historical_tests_added_to_fresh_count:false,source_binding_is_not_statement_coverage:true,actual_model_calls:0,actual_environment_checked:false,formal_core_proof_issued:false,...limits};
const store=new ArtifactStore(join(here,'records')),proof=store.append('local-proof',value);
const sourceInspection=inspectSourceManifest(sourceManifestRef,roots),originalInspection=inspectLocalChecks(proof,sourceManifestRef,roots),exact=inspectExactProof(proof,sourceManifestRef,roots);
const result={status:'passed',source_manifest:sourceManifestRef,source_files:manifest.files.length,proof,checks:8,source_inspection:sourceInspection,local_inspection:originalInspection,exact_inspection:exact,
 entrypoint_check:checks.find(c=>c.role==='controller'),runtime_check:extra.find(c=>c.kind==='runtime_wiring'),fresh_tests:parse(join(fresh,'plan.json')).expected_tests,
 historical_unique_suite_counts:[53,12,10,6,3,11,9],historical_counts_not_added:true,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,real_prepare:false,real_execute:false,...limits};
save(join(here,'summary.json'),result);console.log(JSON.stringify({status:'passed',source_files:manifest.files.length,logical_roles:8,fresh_tests:result.fresh_tests,unique_suites:exact.unique_suites.length,proof}));
