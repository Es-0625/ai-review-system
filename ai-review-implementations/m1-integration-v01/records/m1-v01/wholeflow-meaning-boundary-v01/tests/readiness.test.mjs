import test,{after} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {N,pin,read,save,limits} from './runtime-fixtures.mjs';
import {currentInputs,buildPlan,inspectPlanBinding,prepareRun} from '../preparation.mjs';
const proofRoot=process.env.TASK06_PROOF_DIR;
async function api(file){assert.ok(fs.existsSync(path.join(N,file)),'Task7 implementation missing: '+file);return import('../'+file);}

test('Task7 mixed stdout retains exact byte offsets and validates failure receipts separately',async()=>{
 const {inspectMixedTap}=await api('runtime/final-proof.mjs');
 const receipt={status:'failed_execution_wrapper',errors:[{phase:'evaluation',message:'authored local failure'}],evaluation_authorized:false,evaluation_control_restored:true,restoration_attempted:true,automatic_retries:0,...limits};
 const prefix=JSON.stringify(receipt)+'\n',tap='TAP version 13\n'+JSON.stringify(receipt)+'\nok 1 - authored fixture\n1..1\n# tests 1\n# pass 1\n# fail 0\n# cancelled 0\n# skipped 0\n# todo 0\n';
 const raw=Buffer.from(prefix+tap),view=Buffer.from(tap),out=inspectMixedTap(raw,view,{start:Buffer.byteLength(prefix),end:raw.length,receipts:2});
 assert.equal(out.receipts,2);assert.equal(out.tests,1);
 assert.throws(()=>inspectMixedTap(raw,view,{start:0,end:raw.length,receipts:2}));
 assert.throws(()=>inspectMixedTap(raw,view,{start:Buffer.byteLength(prefix),end:raw.length,receipts:1}));
 assert.throws(()=>inspectMixedTap(Buffer.from('{}\n'+tap),view,{start:3,end:Buffer.byteLength('{}\n'+tap),receipts:2}));
});
test('Task7 missing final proof binding blocks before creating a run directory',()=>{
 const run=path.join(N,'execution-runs','task07-missing-proof-'+path.basename(proofRoot));
 assert.throws(()=>prepareRun({runDirectory:run,localProofRef:null,evidenceBindingRef:null}));assert.equal(fs.existsSync(run),false);
});
test('Task7 readiness requires exact source plan inventory and non-authorizing evidence binding',async()=>{
 const {inspectEvidenceBinding}=await api('runtime/readiness.mjs'),i=currentInputs();
 const directory=fs.mkdtempSync(path.join(proofRoot,'readiness-'));
 const proof=save(path.join(directory,'proof.json'),{authored_validator_fixture:true});
 const runtime=save(path.join(directory,'runtime.json'),{schema_version:'M1-LOCAL-RUNTIME-READ-0.1',runtime_selection:i.inputs.runtime_selection,executable:i.runtime.executable,sha256:i.runtime.sha256,bytes:1,executable_invoked:false,authorization_read:false,environment_or_transport_probe:false,actual_execution_authority:false,...limits});
 const value={schema_version:'M1-MEANING-READINESS-BINDING-0.1',source_manifest:i.sourceManifestRef,prepared_plan:i.staticPlanRef,profile:i.profileRef,source_inventory:i.inventoryRef,local_proof:proof,runtime_evidence:runtime,actual_execution_authority:false,automatic_retries:0,...limits};
 const binding=save(path.join(directory,'binding.json'),value);
 const overrides={inspectProof:()=>({status:'passed',authored_validator_fixture:true}),inspectRuntimeEvidence:()=>({status:'passed',authored_validator_fixture:true})};
 assert.equal(inspectEvidenceBinding(binding,i,proof,overrides).status,'passed');
 for(const key of ['source_manifest','prepared_plan','profile','source_inventory','local_proof']){
  const bad=structuredClone(value);bad[key]={...bad[key],sha256:'0'.repeat(64)};
  assert.throws(()=>inspectEvidenceBinding(save(path.join(directory,key+'.json'),bad),i,proof,overrides));
 }
 const active={...value,actual_execution_authority:true};assert.throws(()=>inspectEvidenceBinding(save(path.join(directory,'active.json'),active),i,proof,overrides));
});
test('Task7 runtime read evidence requires exact selected binary binding without invocation',async()=>{
 const {inspectRuntimeEvidence}=await api('runtime/readiness.mjs'),i=currentInputs();
 const directory=fs.mkdtempSync(path.join(proofRoot,'runtime-read-'));
 const bad=save(path.join(directory,'bad.json'),{schema_version:'M1-LOCAL-RUNTIME-READ-0.1',runtime_selection:i.inputs.runtime_selection,executable:i.runtime.executable,sha256:'0'.repeat(64),bytes:1,executable_invoked:false,authorization_read:false,environment_or_transport_probe:false,actual_execution_authority:false,...limits});
 assert.throws(()=>inspectRuntimeEvidence(bad,i));
});
test('Task7 exact plan comparison rejects changes beyond pinned new bindings',()=>{
 const i=currentInputs(),plan=buildPlan(i);assert.equal(inspectPlanBinding(plan,i).status,'passed');
 for(const changed of [{...plan,repetitions:2},{...plan,cases:plan.cases.slice(1)},{...plan,schedule:[...plan.schedule].reverse()},{...plan,extra_field:true}])assert.throws(()=>inspectPlanBinding(changed,i));
});
test('Task7 inactive preparation creates two paused controls and refuses duplicate or foreign runs',async()=>{
 const {prepareRun:prepare}=await import('../preparation.mjs'),i=currentInputs();
 const root=path.join(proofRoot,'fixtures');fs.mkdirSync(root,{recursive:true});
 const run=path.join(root,'task07-inactive');
 const proof=save(path.join(proofRoot,'authored-proof-ref.json'),{authored_local_fixture:true});
 const binding=save(path.join(proofRoot,'authored-binding-ref.json'),{authored_local_fixture:true});
 const overrides={fixtureRoot:root,inputs:()=>i,readiness:()=>({status:'passed',authored_local_fixture:true})};
 const prepared=prepare({runDirectory:run,localProofRef:proof,evidenceBindingRef:binding},overrides);
 assert.equal(prepared.status,'passed');assert.deepEqual(prepared.coordinates.evidence_binding,binding);
 for(const file of ['probe-control.json','evaluation-control.json']){const control=read(path.join(run,file));assert.equal(control.action,'pause');assert.equal(control.authorized,false);}
 for(const file of ['probe-authorization.json','evaluation-authorization.json','environment','evaluation','bound'])assert.equal(fs.existsSync(path.join(run,file)),false);
 assert.throws(()=>prepare({runDirectory:run,localProofRef:proof,evidenceBindingRef:binding},overrides),/reuse|exists/i);
 assert.throws(()=>prepare({runDirectory:path.join(proofRoot,'foreign'),localProofRef:proof,evidenceBindingRef:binding},overrides));
});
test('Task7 local build entrypoint exposes only explicit directory and pinned evidence arguments',async()=>{
 await api('entrypoint/build-local.mjs');const text=fs.readFileSync(path.join(N,'entrypoint/build-local.mjs'),'utf8');
 assert.doesNotMatch(text,/runProbe|authorizationQuote|probeGrant|evaluatePrepared/);
 assert.match(text,/evidenceBindingRef/);assert.match(text,/process\.argv\.length/);
});
test('Task7 proof commands must exactly match the frozen executable arguments and working directory',async()=>{
 const {inspectFrozenCommand}=await api('runtime/final-proof.mjs');assert.equal(typeof inspectFrozenCommand,'function');
 const fixed={command:['node','--import','file:///authored-no-model.mjs','--test','authored.test.mjs'],cwd:N};
 assert.equal(inspectFrozenCommand(structuredClone(fixed),fixed).status,'passed');
 for(const changed of [{...fixed,command:['node','authored.test.mjs']},{...fixed,cwd:path.dirname(N)},{...fixed,command:[...fixed.command,'--test-name-pattern=one']}])assert.throws(()=>inspectFrozenCommand(changed,fixed));
});
test('Task7 fixed guard types reject empty missing and nonzero evidence instead of inferring zero calls',async()=>{
 const {inspectLocalGuard}=await api('runtime/final-proof.mjs');assert.equal(typeof inspectLocalGuard,'function');
 const fixtures={task05:{forbidden_attempts:[],actual_model_calls:0,probe_calls:0,automatic_retries:0,semantic_accuracy_verified:false},python:{scope:'Python unit test process; subprocess.run replaced at every execute_once invocation',actual_child_invocations:0,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,automatic_retries:0},task06_node:{scope:'Task6 Node test process only',attempts:[],model_calls:0,probe_calls:0,auth_reads:0,automatic_retries:0,...limits}};
 for(const [kind,valid] of Object.entries(fixtures)){
  assert.equal(inspectLocalGuard(valid,kind).status,'passed');assert.throws(()=>inspectLocalGuard({},kind));
  for(const key of Object.keys(valid)){const missing=structuredClone(valid);delete missing[key];assert.throws(()=>inspectLocalGuard(missing,kind));}
  const nonzero={...valid,automatic_retries:1};assert.throws(()=>inspectLocalGuard(nonzero,kind));
 }
 assert.throws(()=>inspectLocalGuard({},'unknown_guard'));
});
test('Task7 entry-specific cold failure output preserves exact receipts and rejects missing extra or changed bytes',async()=>{
 const {inspectColdFailureOutput}=await api('runtime/final-proof.mjs');assert.equal(typeof inspectColdFailureOutput,'function');
 const errors=[{phase:'source-binding',code:'ENOENT',message:'TASK06_COLD_READ_FAULT: authored local fixture'}];
 const common={evaluation_authorized:false,evaluation_control_restored:true,restoration_attempted:true,automatic_retries:0,...limits};
 const receipt={status:'failed_execution_wrapper',report_status:null,evaluation:null,actual_model_calls:null,planned_conversations:null,errors,evaluation_invocations:0,...common};
 const failed={status:'failed_execution_wrapper',errors,execution_result:receipt,automatic_retries:0},bytes=value=>Buffer.from(JSON.stringify(value)+'\n');
 assert.deepEqual(inspectColdFailureOutput(bytes(receipt),bytes(failed),'evaluate'),failed);
 for(const output of [Buffer.alloc(0),Buffer.from('unexpected output\n'+JSON.stringify(receipt)),Buffer.concat([bytes(receipt),bytes(receipt)]),bytes({...receipt,evaluation_authorized:true}),bytes({...receipt,actual_model_calls:0})])assert.throws(()=>inspectColdFailureOutput(output,bytes(failed),'evaluate'));
 for(const changed of [{...receipt,actual_model_calls:0},{...receipt,planned_conversations:0},{...receipt,evaluation_control_restored:false},{...receipt,errors:[]}])assert.throws(()=>inspectColdFailureOutput(bytes(changed),bytes({...failed,execution_result:changed}),'evaluate'));
 const preparation={...failed,execution_result:{status:'failed_preparation_wrapper',...common}};
 assert.deepEqual(inspectColdFailureOutput(Buffer.alloc(0),bytes(preparation),'prepare-evaluation'),preparation);
 assert.throws(()=>inspectColdFailureOutput(bytes(preparation.execution_result),bytes(preparation),'prepare-evaluation'));
 assert.throws(()=>inspectColdFailureOutput(Buffer.alloc(0),bytes({...preparation,execution_result:{...preparation.execution_result,actual_model_calls:0}}),'prepare-evaluation'));
 assert.throws(()=>inspectColdFailureOutput(bytes(receipt),Buffer.concat([bytes(failed),bytes(failed)]),'evaluate'));
 assert.throws(()=>inspectColdFailureOutput(bytes(receipt),bytes(failed),'unknown-entry'));
});
test('Task7 cold guard requires complete consistent counters verified flags and evaluator observations',async()=>{
 const {inspectColdGuard}=await api('runtime/final-proof.mjs');assert.equal(typeof inspectColdGuard,'function');
 const counters={actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,automatic_retries:0};
 const proof={call_counts_verified:true,...counters},row={entry:'evaluate',call_counts_verified:true,actual_evaluator_invocations:0,product_exit_code:1,protection_passed:true,...counters};
 const receipt={status:'failed_execution_wrapper',evaluation_invocations:0},failure={execution_result:receipt};
 const observation={...counters,forbidden_attempts:[],owned_context_verified_before_fault:true,cli_exit_code:1,wrapper_preservation_reads:1,fault_reads:1,events:[{kind:'injected-read-fault',preservation_reads:1}],restored:true,restore_writes:1,model_directory_exists:false,bound_directory_exists:false,synthetic_fixture_only:true,new_real_execution_grant:false,execution_result:receipt,...limits};
 assert.equal(inspectColdGuard(proof,row,observation,failure).status,'passed');
 for(const index of [0,1,2])for(const key of Object.keys(counters))for(const mutation of ['missing','nonzero']){
  const values=structuredClone([proof,row,observation,failure]);if(mutation==='missing')delete values[index][key];else values[index][key]=1;assert.throws(()=>inspectColdGuard(...values));
 }
 for(const index of [0,1])for(const value of [false,undefined]){const values=structuredClone([proof,row,observation,failure]);values[index].call_counts_verified=value;assert.throws(()=>inspectColdGuard(...values));}
 for(const value of [undefined,1]){assert.throws(()=>inspectColdGuard(proof,{...row,actual_evaluator_invocations:value},observation,failure));assert.throws(()=>inspectColdGuard(proof,row,{...observation,execution_result:{...receipt,evaluation_invocations:value}},failure));}
 for(const changed of [{...observation,events:[]},{...observation,forbidden_attempts:['authored forbidden attempt']},{...observation,cli_exit_code:0},{...observation,restored:false}])assert.throws(()=>inspectColdGuard(proof,row,changed,failure));
 const prep={execution_result:{status:'failed_preparation_wrapper'}},prepRow={...row,entry:'prepare-evaluation'},prepObservation={...observation,execution_result:null};
 assert.equal(inspectColdGuard(proof,prepRow,prepObservation,prep).status,'passed');
 assert.throws(()=>inspectColdGuard(proof,prepRow,prepObservation,{execution_result:{...prep.execution_result,evaluation_invocations:1}}));
});
after(()=>{assert.deepEqual(globalThis.localForbiddenAttempts,[]);save(path.join(proofRoot,'task07-no-model-guard.json'),{scope:'Task7 local test process only',attempts:globalThis.localForbiddenAttempts,model_calls:0,probe_calls:0,auth_reads:0,automatic_retries:0,...limits});});
