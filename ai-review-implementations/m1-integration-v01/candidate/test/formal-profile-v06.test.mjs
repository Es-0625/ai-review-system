import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {createHash} from 'node:crypto';
import {loadPolicy,inspectPolicy,executionContext,inspectContext} from '../acceptance-v03/policy.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),policy=loadPolicy(ROOT);
const hash=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
test('formal profile v06 accepts only the explicitly declared complete serial profile',()=>{
 assert.equal(inspectPolicy(policy.value).status,'passed');
 for(const change of [{full_file_concurrency:4},{full_file_concurrency:2},{fixed_file_concurrency:2},{repetitions:2},{automatic_profile_change:true},{contract_ref:'acceptance-plan-v01/acceptance-contract-v01.json'}]){
  const p=structuredClone(policy.value);Object.assign(p.formal_execution,change);assert.equal(inspectPolicy(p).status,'failed');
 }
 const missing=structuredClone(policy.value);delete missing.formal_execution;assert.equal(inspectPolicy(missing).status,'failed');
});
test('formal profile v06 cannot silently reuse the earlier execution policy binding',()=>{
 const old=structuredClone(policy.value);old.schema_version='N05-EXECUTION-POLICY-0.5';assert.equal(inspectPolicy(old).status,'failed');
 const stale=executionContext(policy);stale.policy_sha256='0'.repeat(64);assert.equal(inspectContext(stale,policy).status,'failed');
});
test('formal profile v06 preserves every original acceptance rule except the declared file profile',()=>{
 const old=JSON.parse(fs.readFileSync(join(ROOT,'acceptance-plan-v01/acceptance-contract-v01.json')));
 const current=JSON.parse(fs.readFileSync(join(ROOT,policy.value.formal_execution.contract_ref)));
 assert.equal(old.full_suite.file_concurrency,4);assert.equal(current.full_suite.file_concurrency,1);
 const comparable=structuredClone(current);comparable.schema_version=old.schema_version;comparable.full_suite.file_concurrency=4;delete comparable.supersedes_profile_only;delete comparable.profile_change_basis;
 assert.deepEqual(comparable,old);assert.equal(current.supersedes_profile_only.sha256,hash(join(ROOT,current.supersedes_profile_only.path)));
});
test('formal profile v06 pins the failed full run and keeps the isolated diagnosis nonformal',()=>{
 const c=JSON.parse(fs.readFileSync(join(ROOT,policy.value.formal_execution.contract_ref)));
 const failed=join(ROOT,'records/m1-v01/formal-run-03/summary.json'),diagnostic=join(ROOT,'records/m1-v01/isolated-full-failure-diagnostic-summary-v02.json');
 assert.equal(c.profile_change_basis.failed_full_summary_sha256,hash(failed));assert.equal(JSON.parse(fs.readFileSync(failed)).status,'failed');
 assert.equal(c.profile_change_basis.all_failed_files_diagnostic_sha256,hash(diagnostic));const d=JSON.parse(fs.readFileSync(diagnostic));assert.equal(d.status,'passed');assert.equal(d.formal_reuse_allowed,false);assert.equal(d.formal_proof,false);assert.equal(d.planned_files,d.results.length);assert.ok(d.results.length>0&&d.results.every(r=>r.status==='passed'&&r.quiescent&&r.source_unchanged));
});
test('formal profile v06 leaves native and phase guards and model budgets unchanged',()=>{
 const before=JSON.parse(fs.readFileSync(join(ROOT,'records/m1-v01/before-serial-formal-profile-v02/acceptance-v03/execution-policy.json')));
 assert.deepEqual(policy.value.formal_guard,before.formal_guard);assert.deepEqual(policy.value.diagnostic,before.diagnostic);
 assert.equal(policy.value.performance_requirement,null);assert.equal(policy.value.full_job_wall_limit_ms,null);assert.equal(policy.value.automatic_retry,false);
});
