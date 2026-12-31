/** Read-only parent reinspection of actual proof and the existing inactive run. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {currentInputs,inspectPrepared} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01/preparation.mjs';
import {inspectFinalProof} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01/runtime/final-proof.mjs';
import {inspectEvidenceBinding,readinessAnchors} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01/runtime/readiness.mjs';
const C=import.meta.dirname,W=path.resolve(C,'../../..');
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const pin=file=>{const raw=fs.readFileSync(file);return {record_ref:path.resolve(file),sha256:crypto.createHash('sha256').update(raw).digest('hex'),bytes:raw.length};};
assert.equal(process.argv.length,2);
assert.ok(Array.isArray(globalThis.localForbiddenAttempts));
const freeze=read(path.join(C,'FREEZE-r02.json'));
for(const ref of [...freeze.source_bindings,...Object.values(freeze.helpers)]) assert.deepEqual(pin(ref.record_ref),ref);
const acceptance=read(path.join(C,'acceptance-r02/result.json'));
assert.equal(acceptance.status,'passed_full_local_proof_and_inactive_preparation');
assert.equal(acceptance.readiness_override_used,false);
assert.equal(acceptance.runtime_override_used,false);
const i=currentInputs(),proof=pin(path.join(C,'proof-r02/local-proof.json'));
const binding=pin(path.join(C,'proof-r02/evidence-binding.json'));
const strict=inspectFinalProof(proof,i.sourceManifestRef,{roots:[W],anchors:readinessAnchors(i),contractRef:i.inputs.local_check_contract});
const evidence=inspectEvidenceBinding(binding,i,proof);
const run=path.dirname(acceptance.coordinates_ref.record_ref);
const prepared=inspectPrepared({runDirectory:run,preparationRef:acceptance.coordinates_ref});
for(const name of ['probe-control.json','evaluation-control.json']){
  const control=read(path.join(run,name));assert.equal(control.action,'pause');assert.equal(control.authorized,false);
}
for(const name of ['probe-authorization.json','evaluation-authorization.json','environment','evaluation','bound','report']) assert.equal(fs.existsSync(path.join(run,name)),false,name);
for(const ref of [...freeze.source_bindings,...Object.values(freeze.helpers)]) assert.deepEqual(pin(ref.record_ref),ref);
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
const result={status:'passed_actual_read_only_parent_reinspection',strict_proof:strict,evidence_binding:evidence,coordinates_ref:acceptance.coordinates_ref,prepared_coordinates_match:JSON.stringify(prepared.coordinates)===JSON.stringify(read(acceptance.coordinates_ref.record_ref)),new_run_created:false,overrides_used:false,model_evaluation:'not_run',fresh_environment_transport_preflight:'not_run',actual_execution_authority:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
assert.equal(result.prepared_coordinates_match,true);
fs.writeFileSync(path.join(C,'parent-verification-v01/strict-reinspection.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
process.stdout.write(JSON.stringify({status:result.status,new_run_created:false,overrides_used:false})+'\n');
