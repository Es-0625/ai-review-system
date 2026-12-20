// Pre-prepare verification; readonly, no auth, runtime probe or model execution.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {createHash} from 'node:crypto';
import {inspectSourceManifest,inspectLocalChecks,inspectPlan} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectExactProof} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-proof-v02/proof-contract.mjs';
import {inspectExecutionAuthorization} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-independent-entrypoint-v01/authorization.mjs';
const H=import.meta.dirname,W=path.resolve(H,'../../..'),R=path.join(W,'ai-review-implementations/m1-integration-v01/records/m1-v01'),roots=[W];
const read=p=>JSON.parse(fs.readFileSync(p)),hash=b=>createHash('sha256').update(b).digest('hex');
const frozen=read(path.join(H,'independent-fixed156-v01/freeze.json'));
for(const v of frozen.files){const b=fs.readFileSync(path.join(W,v.path));assert.equal(hash(b),v.sha256);assert.equal(b.length,v.bytes);}
const summary=read(path.join(R,'wholeflow-independent-proof-v01/summary.json'));
assert.equal(summary.status,'passed');assert.equal(summary.fresh_tests,64);assert.equal(summary.source_files,261);
const source=inspectSourceManifest(summary.source_manifest,roots),checks=inspectLocalChecks(summary.proof,summary.source_manifest,roots),exact=inspectExactProof(summary.proof,summary.source_manifest,roots);
const auth=inspectExecutionAuthorization({authorizationPath:path.join(H,'execution-authorization-v01.json'),roots,sourceManifestRef:summary.source_manifest,preparationSource:frozen.preparation_source});
const plan=inspectPlan(frozen.preparation_source,roots);assert.deepEqual(plan.schedule,frozen.schedule);assert.equal(plan.cases.length,26);assert.equal(plan.schedule.length,156);assert.equal(plan.preparation_only,true);assert.equal(plan.execution_authority,false);
assert.equal(fs.existsSync(path.join(W,frozen.actual_directory)),false);
console.log(JSON.stringify({status:'passed_readonly_preflight',files:frozen.files.length,source_files:source.files,local_roles:checks.checks,unique_suites:exact.unique_suites.length,local_fixed_tests:64,suite_rerun:false,authorization:auth.authorizationRef,planned:156,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false}));
