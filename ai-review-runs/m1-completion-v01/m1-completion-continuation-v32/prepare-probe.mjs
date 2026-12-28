/** Bind this user request to a fresh probe only; no runtime/auth/model execution. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {prepareInactive,inspectPrepared,inspectGrant} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01/authority.mjs';
import {ROOT,descriptor,verifyPin,read,bytes,INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01/core.mjs';
const H=path.dirname(fileURLToPath(import.meta.url));
const P=path.join(H,'../m1-completion-continuation-v31');
const save=(name,o)=>{const p=path.join(H,name);fs.writeFileSync(p,bytes(o),{flag:'wx'});return descriptor(p);};
for(const d of read(path.join(H,'preservation-before.json')).records)verifyPin(d);
const prior=read(path.join(P,'source-verification-v01.json'));
assert.equal(prior.status,'passed');assert.equal(prior.counts.tests,113);assert.equal(prior.counts.pass,113);
const sourceManifestRef=descriptor(path.join(P,'execution-source-manifest-v01.json'));
assert.deepEqual(sourceManifestRef,prior.execution_source_manifest);
const localProofRef=descriptor(path.join(P,'execution-local-proof-v01.json'));
const runtimeSelectionRef=descriptor(path.join(P,'runtime-selection-v01.json'));
const preparationRef=prepareInactive({directory:path.join(ROOT,'prepared-c32-v01'),runId:'C32-attribution-preflight-v01',sourceManifestRef,localProofRef,runtimeSelectionRef});
const prepared=inspectPrepared(preparationRef),p=prepared.coordinates;
const initial={probe:read(p.probe_control),evaluation:read(p.evaluation_control)};
for(const c of Object.values(initial)){assert.equal(c.action,'pause');assert.equal(c.authorized,false);assert.equal(c.grant,null);}
save('controls-before-v01.json',initial);
const grant=read(path.join(path.dirname(preparationRef.record_ref),'probe-grant.template.json'));
Object.assign(grant,{authorized:true,source_kind:'explicit_new_user_message',user_message:descriptor(path.join(H,'captured-user-message.txt')),authorization_quote:'권고대로 새 환경·전송 사전검사를 진행해줘.',issued_at:new Date().toISOString()});
const grantRef=save('probe-grant-v01.json',grant);
inspectGrant({grantRef,prepared,purpose:'regression_environment_probe'});
const activeControl={...initial.probe,action:'run',authorized:true,grant:grantRef};
fs.writeFileSync(p.probe_control,bytes(activeControl));
save('probe-control-active-v01.json',activeControl);
assert.deepEqual(read(p.evaluation_control),initial.evaluation);
assert.equal(fs.existsSync(p.run_directory),false);assert.equal(fs.existsSync(p.probe_directory),false);
save('probe-options-v01.json',{preparationRef,grantRef});
const result={status:'passed_probe_only_readiness',preparation:preparationRef,probe_grant:grantRef,source_manifest:sourceManifestRef,local_proof:localProofRef,runtime_selection:runtimeSelectionRef,
 source_closure_files:read(sourceManifestRef.record_ref).files.length,prior_local_tests:113,prior_suite_rerun:false,
 source_and_full_log_revalidated:true,probe_authorized:true,evaluation_authorized:false,evaluation_action:'pause',
 actual_model_calls:0,actual_probe_calls:0,run_id:p.run_id,...INVARIANTS};
save('readiness-result-v01.json',result);
console.log(JSON.stringify({status:result.status,source_closure_files:result.source_closure_files,prior_local_tests:113,prior_suite_rerun:false,evaluation_authorized:false}));
