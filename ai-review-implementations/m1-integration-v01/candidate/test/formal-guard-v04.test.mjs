import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {loadPolicy,inspectPolicy,executionContext,inspectContext,caseGuardMs} from '../acceptance-v03/policy.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),policy=loadPolicy(ROOT);
test('guard v05 binds the measured additional cases without adding a performance budget',()=>{
 assert.equal(policy.value.schema_version,'N05-EXECUTION-POLICY-0.6');
 assert.deepEqual(policy.value.formal_guard.applies_to,['T02','T03','T04','T05','T07','T08']);
 assert.equal(policy.value.performance_requirement,null);assert.equal(policy.value.full_job_wall_limit_ms,null);
 assert.equal(policy.value.automatic_retry,false);assert.equal(policy.value.automatic_policy_change,false);
});
test('guard v05 rejects the old policy version instead of silently migrating evidence',()=>{
 const old=structuredClone(policy.value);old.schema_version='N05-EXECUTION-POLICY-0.3';assert.equal(inspectPolicy(old).status,'failed');
});
test('guard v05 rejects missing duplicate and extra targets',()=>{
 for(const applies_to of [['T03','T04'],['T02','T03','T04','T05','T08','T08'],['T01','T02','T03','T04','T05','T08']]){
  const changed=structuredClone(policy.value);changed.formal_guard.applies_to=applies_to;assert.equal(inspectPolicy(changed).status,'failed');
 }
});
test('guard v05 cannot be requested for unlisted cases',()=>{
 for(const id of ['T01','T06','T09','T10','unknown'])assert.throws(()=>caseGuardMs(executionContext(policy),id));
 for(const id of policy.value.formal_guard.applies_to)assert.equal(caseGuardMs(executionContext(policy),id),180000);
});
test('guard v05 cannot authorize formal work using a changed limit or stale target context',()=>{
 const changed=executionContext(policy);changed.formal_guard=structuredClone(changed.formal_guard);changed.formal_guard.native_case_limit=180001;
 assert.equal(inspectContext(changed,policy).status,'failed');changed.formal_guard.applies_to=['T03','T04'];assert.throws(()=>caseGuardMs(changed,'T02'));
});
test('guard v05 basis keeps earlier evidence and four diagnostic completions distinct from acceptance',()=>{
 const basis=JSON.parse(fs.readFileSync(join(ROOT,policy.value.formal_guard.basis_ref)));
 assert.deepEqual(basis.applies_to,policy.value.formal_guard.applies_to);
 assert.equal(basis.prior_diagnostic_observations.length,6);assert.equal(basis.normal_duration_calibrated,false);
 assert.ok(basis.prior_diagnostic_observations.filter(r=>['T02','T05','T08'].includes(r.case_id)).every(r=>r.duration_ms>45000&&r.duration_ms<180000&&r.functional==='passed'));
 assert.equal(basis.on_expiration,'preserve native timeout and functional not_completed; block full proof; no automatic retry or limit increase');
});
