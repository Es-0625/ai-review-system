/** Acyclic evidence adapter. Original raw output is never rewritten. */
import assert from 'node:assert/strict';
import path from 'node:path';
import {readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectLocalChecks} from '../../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectExactProof} from '../../wholeflow-observation-proof-v02/proof-contract.mjs';
import {limits} from './paths.mjs';

export function inspectFrozenCommand(record,fixed){
 assert.deepEqual(record.command,fixed.command,'Exact frozen command arguments required');
 assert.equal(record.cwd,fixed.cwd,'Exact frozen working directory required');
 return {status:'passed'};
}
export function inspectLocalGuard(value,kind){
 const base={forbidden_attempts:[],actual_model_calls:0,probe_calls:0,automatic_retries:0};
 const counted=scope=>({scope,attempts:[],model_calls:0,probe_calls:0,auth_reads:0,automatic_retries:0,...limits});
 const guards={
  task02:{schema_version:'TASK02-NO-MODEL-GUARD-0.1',...base},
  task03:{...base,synthetic_semantics_are_not_natural_language_accuracy:true},
  task04:{...base,synthetic_semantics_are_not_natural_language_accuracy:true,...limits},
  task05:{...base,semantic_accuracy_verified:false},
  task06_node:counted('Task6 Node test process only'),
  task06_inventory:counted('Task6 impacted inventory/source test process only'),
  task07:counted('Task7 local test process only'),
  python:{scope:'Python unit test process; subprocess.run replaced at every execute_once invocation',actual_child_invocations:0,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,automatic_retries:0}
 };
 assert.ok(Object.hasOwn(guards,kind),'Unrecognized fixed local guard type');
 assert.deepEqual(value,guards[kind],'Complete exact guard evidence required');return {status:'passed',kind};
}
function inspectGuardSet(refs,required,directory,read){
 assert.deepEqual(refs.map(ref=>ref.record_ref).sort(),required.map(row=>path.join(directory,...row.path.split('/'))).sort(),'Every fixed guard is required exactly once');
 for(const row of required){const ref=refs.find(ref=>ref.record_ref===path.join(directory,...row.path.split('/')));inspectLocalGuard(read(ref),row.kind);}
}

export function inspectMixedTap(raw,view,segment){
 assert.ok(Buffer.isBuffer(raw)&&Buffer.isBuffer(view));
 assert.ok(Number.isSafeInteger(segment.start)&&Number.isSafeInteger(segment.end));
 assert.ok(segment.start>=0&&segment.end===raw.length&&segment.start<segment.end);
 assert.deepEqual(raw.subarray(segment.start,segment.end),view,'TAP view must be an exact raw byte slice');
 const header=Buffer.from('TAP version 13');assert.equal(raw.indexOf(header),segment.start);assert.equal(raw.indexOf(header,segment.start+1),-1);
 let offset=0,receipts=0;
 for(const line of raw.toString('utf8').split(/(?<=\n)/u)){
  const text=line.trim();
  if(text.startsWith('{')){
   const receipt=JSON.parse(text);assert.equal(receipt.status,'failed_execution_wrapper');
   assert.ok(Array.isArray(receipt.errors)&&receipt.errors.length>0);
   for(const error of receipt.errors)assert.ok(typeof error.phase==='string'&&typeof error.message==='string');
   assert.equal(receipt.automatic_retries,0);
   for(const [key,value] of Object.entries(limits))assert.deepEqual(receipt[key],value);
   assert.equal(receipt.restoration_attempted,true);assert.equal(typeof receipt.evaluation_control_restored,'boolean');
   assert.equal(receipt.evaluation_authorized,receipt.evaluation_control_restored?false:null);
   receipts++;
  }else if(offset<segment.start)assert.equal(text,'','Only validated failure receipts may precede TAP');
  offset+=Buffer.byteLength(line);
 }
 assert.equal(receipts,segment.receipts,'Failure receipt count differs');
 const tests=[...view.toString('utf8').matchAll(/^# tests (\d+)\s*$/gm)];assert.equal(tests.length,1);
 return {status:'passed',receipts,tests:Number(tests[0][1]),view_is_exact_raw_slice:true};
}

function inspectTyped(resultRef,kind,contract,bindings,roots){
 const read=ref=>JSON.parse(readArtifact(ref,{roots})),record=read(resultRef),plan=read(record.plan);
 assert.equal(record.kind,kind);assert.equal(record.source_unchanged,true);
 assert.deepEqual(plan.source_bindings,bindings,'Typed proof must bind the same final sources');
 for(const ref of bindings)readArtifact(ref,{roots});
 assert.equal(plan.repetitions,1);assert.equal(plan.automatic_retry,false);
 const stdout=readArtifact(record.stdout,{roots}),stderr=readArtifact(record.stderr,{roots});
 for(const key of ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries'])assert.equal(record[key],0);
 if(kind==='python_unittest'){
  inspectFrozenCommand(plan,contract);
  assert.equal(record.exit_code,0);assert.equal(stdout.length,0);
  const text=stderr.toString('utf8').replaceAll('\r\n','\n');
  const names=[...text.matchAll(/^(test_[a-z_0-9]+) \([^\n]+\) \.\.\. ok$/gm)].map(m=>m[1]);
  assert.deepEqual(names,[...contract.names].sort());
  assert.deepEqual(plan.planned_scenarios.map(s=>s.name).sort(),[...contract.names].sort());
  assert.deepEqual([...text.matchAll(/^Ran (\d+) tests? in /gm)].map(m=>Number(m[1])),[contract.names.length]);
  assert.match(text,/\nOK\s*$/);assert.doesNotMatch(text,/^(?:FAIL|ERROR|FAILED|UNEXPECTED SUCCESS|skipped)\b/m);
  assert.deepEqual(record.counts,{tests:contract.names.length,pass:contract.names.length,fail:0,errors:0,skipped:0});
  assert.deepEqual(plan.test_files,contract.files);
 }else throw new Error('Unsupported typed proof');
 inspectGuardSet(record.guards,contract.guards,path.join(path.dirname(record.stdout.record_ref),'data'),read);
 return {kind,tests:contract.names.length};
}

export function inspectColdFailureOutput(stdout,stderr,entry){
 assert.ok(Buffer.isBuffer(stdout)&&Buffer.isBuffer(stderr));
 assert.ok(['evaluate','prepare-evaluation'].includes(entry),'Unknown cold entrypoint');
 const failure=JSON.parse(stderr.toString('utf8')),receipt=failure.execution_result;
 assert.equal(failure.status,'failed_execution_wrapper');assert.equal(failure.automatic_retries,0);
 assert.ok(Array.isArray(failure.errors)&&failure.errors.length>0);
 assert.equal(receipt.evaluation_authorized,false);assert.equal(receipt.evaluation_control_restored,true);assert.equal(receipt.restoration_attempted,true);assert.equal(receipt.automatic_retries,0);
 for(const [key,value] of Object.entries(limits))assert.deepEqual(receipt[key],value);
 if(entry==='evaluate'){
  assert.equal(receipt.status,'failed_execution_wrapper');assert.equal(receipt.actual_model_calls,null);assert.equal(receipt.planned_conversations,null);assert.equal(receipt.evaluation_invocations,0);
  assert.deepEqual(receipt.errors,failure.errors);
  assert.deepEqual(JSON.parse(stdout.toString('utf8')),receipt,'Published cold failure receipt must exactly match stderr.execution_result');
 }else{
  assert.equal(receipt.status,'failed_preparation_wrapper');assert.equal(stdout.length,0);
  for(const key of ['actual_model_calls','planned_conversations'])assert.equal(Object.hasOwn(receipt,key),false);
 }
 return failure;
}

export function inspectColdGuard(proof,row,observation,failure){
 for(const record of [proof,row])assert.equal(record.call_counts_verified,true);
 for(const record of [proof,row,observation])for(const key of ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries'])assert.equal(record[key],0,'Complete consistent cold counters required: '+key);
 assert.equal(row.product_exit_code,1);assert.equal(row.protection_passed,true);assert.equal(row.actual_evaluator_invocations,0);
 assert.equal(observation.owned_context_verified_before_fault,true);assert.equal(observation.cli_exit_code,1);
 assert.equal(observation.synthetic_fixture_only,true);assert.equal(observation.new_real_execution_grant,false);
 for(const [key,value] of Object.entries(limits))assert.deepEqual(observation[key],value);
 assert.ok(observation.wrapper_preservation_reads>=1&&observation.fault_reads>=1);
 assert.ok(Array.isArray(observation.events)&&observation.events.some(event=>event.kind==='injected-read-fault'));
 assert.ok(observation.events.filter(event=>event.kind==='injected-read-fault').every(event=>event.preservation_reads>=1));
 assert.equal(observation.restore_writes,1);assert.equal(observation.restored,true);assert.deepEqual(observation.forbidden_attempts,[]);
 assert.equal(observation.model_directory_exists,false);assert.equal(observation.bound_directory_exists,false);
 if(row.entry==='evaluate'){
  assert.equal(failure.execution_result.evaluation_invocations,0);assert.deepEqual(observation.execution_result,failure.execution_result);
 }else{
  assert.equal(row.entry,'prepare-evaluation');assert.equal(observation.execution_result,null);
  assert.equal(failure.execution_result.status,'failed_preparation_wrapper');assert.equal(Object.hasOwn(failure.execution_result,'evaluation_invocations'),false);
 }
 return {status:'passed',verified_local_counters:true};
}

function inspectCold(ref,contract,bindings,roots){
 const read=ref=>JSON.parse(readArtifact(ref,{roots})),proof=read(ref);
 assert.equal(proof.schema_version,'M1-TASK07-COLD-CLI-PROOF-0.1');assert.equal(proof.source_unchanged,true);
 assert.deepEqual(proof.source_bindings,bindings);for(const binding of bindings)readArtifact(binding,{roots});
 assert.deepEqual(proof.runs.map(row=>({entry:row.entry,missing:row.missing})),contract.conditions);
 assert.deepEqual(proof.counts,{conditions:contract.conditions.length,pass:contract.conditions.length,fail:0});
 for(const row of proof.runs){
  assert.equal(row.product_exit_code,1);assert.equal(row.protection_passed,true);
  const command=read(row.command),observation=read(row.observation);
  assert.deepEqual(command.command,['node','--import',new URL('file:///'+contract.guard.record_ref.replaceAll('\\','/')).href,'--import',new URL('file:///'+contract.preload.record_ref.replaceAll('\\','/')).href,contract.entrypoints[row.entry].record_ref,path.join(row.synthetic_run_directory,'runtime-records')]);
  assert.equal(command.cwd,contract.cwd);assert.equal(command.environment.TASK06_COLD_MISSING,row.missing);assert.equal(command.environment.TASK06_COLD_RUN,row.synthetic_run_directory);
  assert.deepEqual(command.entrypoint,contract.entrypoints[row.entry]);
  assert.deepEqual(command.preload,contract.preload);assert.deepEqual(command.guard,contract.guard);
  const failure=inspectColdFailureOutput(readArtifact(row.stdout,{roots}),readArtifact(row.stderr,{roots}),row.entry);
  inspectColdGuard(proof,row,observation,failure);
  assert.equal(failure.status,'failed_execution_wrapper');assert.ok(failure.errors.length>0);
  const expected=row.missing==='source-manifest.json'?'source-binding':'readiness';assert.equal(failure.errors[0].phase,expected);assert.match(failure.errors[0].message,/TASK06_COLD_READ_FAULT/);
  assert.equal(failure.execution_result.evaluation_control_restored,true);assert.equal(failure.execution_result.evaluation_authorized,false);assert.equal(failure.execution_result.restoration_attempted,true);
  if(row.entry==='evaluate')assert.equal(failure.execution_result.evaluation_invocations,0);
 }
 for(const key of ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries'])assert.equal(proof[key],0);
 return {kind:'cold_cli_expected_failure',conditions:contract.conditions.length,expected_exit_code:1};
}

export function inspectFinalProof(ref,sourceManifestRef,{roots,anchors,contractRef}={}){
 const read=ref=>JSON.parse(readArtifact(ref,{roots})),proof=read(ref),contract=read(contractRef);
 assert.equal(proof.phase,'final');assert.equal(proof.actual_execution_authority,false);
 for(const key of ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries'])assert.equal(proof[key],0);
 assert.deepEqual(proof.anchors,anchors);assert.deepEqual(proof.local_check_contract,contractRef);
 for(const binding of Object.values(anchors))readArtifact(binding,{roots});
 assert.equal(contract.schema_version,'M1-MEANING-LOCAL-CHECK-CONTRACT-0.1');
 const ordinary=inspectLocalChecks(ref,sourceManifestRef,roots),exact=inspectExactProof(ref,sourceManifestRef,roots);
 const checks=new Map([...proof.checks,...(proof.additional_checks??[])].map(check=>[check.plan.record_ref,check]));
 assert.equal(checks.size,1,'The fixed integrated suite is one execution, including all eight roles');
 const check=[...checks.values()][0],plan=read(check.plan),summary=read(check.summary);
 inspectFrozenCommand(plan,contract.node);
 assert.deepEqual(plan.test_files,contract.node.files);assert.deepEqual(plan.planned_scenarios.map(s=>s.name).sort(),[...contract.node.names].sort());
 assert.equal(plan.expected_tests,contract.node.names.length);
 assert.deepEqual(plan.frozen_anchors,anchors);assert.deepEqual(plan.local_check_contract,contractRef);
 const mixed=inspectMixedTap(readArtifact(summary.raw_stdout,{roots}),readArtifact(check.stdout,{roots}),summary.tap_segment);
 assert.equal(readArtifact(summary.stderr,{roots}).length,0);assert.equal(mixed.receipts,contract.node.expected_failure_receipts);
 inspectGuardSet(summary.guards,contract.node.guards,path.join(path.dirname(summary.raw_stdout.record_ref),'data'),read);
 const normalized=plan.source_bindings;
 for(const binding of [...read(sourceManifestRef).files,...Object.values(anchors),contractRef])assert.deepEqual(normalized.find(row=>row.record_ref===binding.record_ref),binding);
 assert.equal(new Set(normalized.map(row=>path.resolve(row.record_ref))).size,normalized.length);
 const python=inspectTyped(proof.typed_checks.python,'python_unittest',contract.python,normalized,roots);
 const cold=inspectCold(proof.typed_checks.cold_cli,contract.cold_cli,normalized,roots);
 return {status:'passed',ordinary,exact,mixed,python,cold,unique_node_suites:1,source_binding_is_not_statement_coverage:true};
}
