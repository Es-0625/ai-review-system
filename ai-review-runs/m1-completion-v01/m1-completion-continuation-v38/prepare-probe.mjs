/** Bind a fresh preparation to unchanged v03 source and the current probe-only request. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {prepareInactive,inspectPrepared,inspectGrant} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/authority.mjs';
import {ROOT,descriptor,verifyPin,read,bytes,INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
import {ATTRIBUTE_POLICY_VERSION,writeOrCheckAttributeArtifacts} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/attribute-policy.mjs';
import {MEANING_POLICY_VERSION,meaningPolicyEnvelope,checkMeaningPolicyDocument} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/meaning-judgment-policy.mjs';
const D=import.meta.dirname,P=path.join(D,'../m1-completion-continuation-v37');
const save=(name,o)=>{const p=path.join(D,name);fs.writeFileSync(p,bytes(o),{flag:'wx'});return descriptor(p);};
for(const d of read(path.join(D,'preservation-before.json')).records)verifyPin(d);
assert.equal(read(path.join(D,'runtime-file-observation-v01.json')).status,'file_identity_matches_prior_selection');
const prior=read(path.join(P,'results-v01.json'));
assert.equal(prior.status,'passed_local_revision');assert.equal(prior.full_suite.tests,158);assert.equal(prior.full_suite.pass,158);
const sourceManifestRef=descriptor(path.join(P,'source-manifest-v01.json'));assert.deepEqual(sourceManifestRef,prior.source_manifest);
const localProofRef=descriptor(path.join(P,'local-proof-v01.json'));assert.deepEqual(localProofRef,prior.local_proof);
const runtimeSelectionRef=descriptor(path.join(D,'runtime-selection-v01.json'));
writeOrCheckAttributeArtifacts({checkOnly:true});
checkMeaningPolicyDocument();
assert.equal(prior.user_review_item.status,'pending');
const preparationRef=prepareInactive({directory:path.join(ROOT,'prepared-c38-v01'),runId:'C38-meaning-scope-preflight-v01',sourceManifestRef,localProofRef,runtimeSelectionRef});
const prepared=inspectPrepared(preparationRef),p=prepared.coordinates;
const initial={probe:read(p.probe_control),evaluation:read(p.evaluation_control)};
for(const c of Object.values(initial)){assert.equal(c.action,'pause');assert.equal(c.authorized,false);assert.equal(c.grant,null);}
save('controls-before-v01.json',initial);
const grant=read(path.join(path.dirname(preparationRef.record_ref),'probe-grant.template.json'));
Object.assign(grant,{authorized:true,source_kind:'explicit_new_user_message',user_message:descriptor(path.join(D,'captured-user-message.txt')),
 authorization_quote:'권고대로 새 적용본에 실행 근거를 연결하고 환경·전송 사전검사까지 진행해줘.',issued_at:new Date().toISOString()});
assert.ok(fs.readFileSync(grant.user_message.record_ref,'utf8').includes('실제 평가는 보류해줘.'));
const grantRef=save('probe-grant-v01.json',grant);
inspectGrant({grantRef,prepared,purpose:'regression_environment_probe'});
const activeControl={...initial.probe,action:'run',authorized:true,grant:grantRef};
fs.writeFileSync(p.probe_control,bytes(activeControl));save('probe-control-active-v01.json',activeControl);
assert.deepEqual(read(p.evaluation_control),initial.evaluation);
assert.equal(fs.existsSync(p.run_directory),false);assert.equal(fs.existsSync(p.probe_directory),false);
save('probe-options-v01.json',{preparationRef,grantRef});
const result={status:'passed_probe_only_readiness',preparation:preparationRef,probe_grant:grantRef,source_manifest:sourceManifestRef,local_proof:localProofRef,runtime_selection:runtimeSelectionRef,
 attribute_policy_version:ATTRIBUTE_POLICY_VERSION,attribute_policy:descriptor(path.join(ROOT,'attribute-policy.json')),attribute_schema:descriptor(path.join(ROOT,'attribute-schema.json')),host_instruction_source:descriptor(path.join(ROOT,'host-assessment.mjs')),
 meaning_policy_version:MEANING_POLICY_VERSION,meaning_policy_envelope:meaningPolicyEnvelope(),meaning_policy_source:descriptor(path.join(ROOT,'meaning-judgment-policy.json')),meaning_policy_module:descriptor(path.join(ROOT,'meaning-judgment-policy.mjs')),meaning_policy_document:descriptor(path.join(ROOT,'MEANING-JUDGMENT.md')),user_review_item:prior.user_review_item,
 source_closure_files:read(sourceManifestRef.record_ref).files.length,prior_local_tests:158,prior_suite_rerun:false,
 source_and_full_log_revalidated:true,probe_authorized:true,evaluation_authorized:false,evaluation_action:'pause',actual_model_calls:0,actual_probe_calls:0,run_id:p.run_id,...INVARIANTS};
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
save('readiness-result-v01.json',result);
console.log(JSON.stringify({status:result.status,source_closure_files:result.source_closure_files,prior_local_tests:158,prior_suite_rerun:false,policy:ATTRIBUTE_POLICY_VERSION,evaluation_authorized:false}));

