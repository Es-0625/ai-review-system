import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {inspectColdFailureOutput,inspectColdGuard} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01/runtime/final-proof.mjs';
const root=import.meta.dirname;
function read(ref){const raw=fs.readFileSync(ref.record_ref);assert.equal(raw.length,ref.bytes);assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),ref.sha256);return raw;}
const saved=JSON.parse(fs.readFileSync(path.join(root,'TASK07-cold-cli-final-002/result.json'),'utf8'));
assert.equal(saved.runs.length,6);
const checked=[];
for(const row of saved.runs){
 const stdout=read(row.stdout),stderr=read(row.stderr),failure=inspectColdFailureOutput(stdout,stderr,row.entry);
 const observation=JSON.parse(read(row.observation));
 assert.equal(inspectColdGuard(saved,row,observation,failure).status,'passed');
 let mutations=0;
 for(const index of [0,1,2])for(const key of ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries'])for(const mutation of ['missing','nonzero']){
  const values=structuredClone([saved,row,observation,failure]);if(mutation==='missing')delete values[index][key];else values[index][key]=1;assert.throws(()=>inspectColdGuard(...values));mutations++;
 }
 for(const index of [0,1])for(const mutation of ['missing','false']){
  const values=structuredClone([saved,row,observation,failure]);if(mutation==='missing')delete values[index].call_counts_verified;else values[index].call_counts_verified=false;assert.throws(()=>inspectColdGuard(...values));mutations++;
 }
 for(const mutation of ['missing','nonzero']){
  const changed=structuredClone(row);if(mutation==='missing')delete changed.actual_evaluator_invocations;else changed.actual_evaluator_invocations=1;assert.throws(()=>inspectColdGuard(saved,changed,observation,failure));mutations++;
 }
 if(row.entry==='evaluate'){
  const changed=structuredClone(observation);changed.execution_result.evaluation_invocations=1;assert.throws(()=>inspectColdGuard(saved,row,changed,failure));mutations++;
 }else{
  const changed=structuredClone(failure);changed.execution_result.evaluation_invocations=1;assert.throws(()=>inspectColdGuard(saved,row,observation,changed));mutations++;
 }
 assert.equal(row.product_exit_code,1);assert.equal(row.protection_passed,true);
 if(row.entry==='evaluate')assert.equal(failure.execution_result.actual_model_calls,null);
 checked.push({entry:row.entry,missing:row.missing,stdout:row.stdout,stderr:row.stderr,observation:row.observation,status:'passed_exact_saved_output_and_guard_contract',in_memory_mutations_rejected:mutations});
}
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
process.stdout.write(JSON.stringify({status:'passed_saved_cold_output_contract',checked,source_scope:'Corrected typed-output adapter only; historical raw remains bound to its original source, not retested against final source',prior_cold_processes_reexecuted:0,local_check_processes:1,forbidden_attempts:globalThis.localForbiddenAttempts,call_counts_verified:true,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,automatic_retries:0,actual_execution_authority:false})+'\n');
