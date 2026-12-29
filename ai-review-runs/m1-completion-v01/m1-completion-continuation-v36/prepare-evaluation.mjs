/** Bind the new explicit evaluation request; no runtime or model access here. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {inspectPrepared,inspectEnvironment,inspectLiveAuthority} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/authority.mjs';
import {descriptor,verifyPin,read,bytes,INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/core.mjs';
const H=path.dirname(fileURLToPath(import.meta.url)),P=path.join(H,'../m1-completion-continuation-v35');
const save=(name,o)=>{const file=path.join(H,name);fs.writeFileSync(file,bytes(o),{flag:'wx'});return descriptor(file);};
const before=read(path.join(H,'preservation-before.json'));before.records.forEach(verifyPin);verifyPin(before.control_snapshot);
const prior=read(path.join(P,'preflight-result-v01.json'));assert.equal(prior.status,'passed_zero_turn_preflight');
const preparationRef=read(path.join(P,'readiness-result-v01.json')).preparation;
const prepared=inspectPrepared(preparationRef),p=prepared.coordinates,environmentRef=prior.environment;
inspectEnvironment({environmentRef,prepared});
assert.equal(fs.existsSync(p.run_directory),false);assert.equal(read(p.probe_control).authorized,false);
const original=read(p.evaluation_control);assert.equal(original.action,'pause');assert.equal(original.authorized,false);assert.equal(original.grant,null);
const grant=read(path.join(path.dirname(preparationRef.record_ref),'evaluation-grant.template.json'));
Object.assign(grant,{authorized:true,source_kind:'explicit_new_user_message',user_message:descriptor(path.join(H,'captured-user-message.txt')),
 authorization_quote:'권고대로 고정 57개 관측을 실제 평가해줘.',issued_at:new Date().toISOString(),environment:environmentRef});
const grantRef=save('evaluation-grant-v01.json',grant);
const control={...original,action:'run',authorized:true,grant:grantRef};
save('evaluation-control-active-v01.json',control);
const options={preparationRef,grantRef,environmentRef};
fs.writeFileSync(p.evaluation_control,bytes(control));
try{inspectLiveAuthority(options);}catch(error){fs.writeFileSync(p.evaluation_control,fs.readFileSync(before.control_snapshot.record_ref));throw error;}
save('evaluation-options-v01.json',options);
save('host-session-v01.json',{host_id:'codex-primary-host',session_id:'C36-host-'+crypto.randomUUID(),identity_kind:'locally_assigned_host_assessment_session',actual_chat_session_id:'not_available',origin:'live_host_ai'});
const result={status:'passed_live_evaluation_readiness',preparation:preparationRef,environment:environmentRef,evaluation_grant:grantRef,
 source_closure_files:606,prior_local_tests:141,prior_suite_rerun:false,planned_observations:57,planned_max_dispatches:84,
 original_records:before.records.length,probe_repeated:false,probe_authorized:false,evaluation_authorized:true,
 current_evaluation_control:descriptor(p.evaluation_control),actual_model_calls:0,...INVARIANTS};
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
save('readiness-result-v01.json',result);
console.log(JSON.stringify({status:result.status,original_records:before.records.length,planned_observations:57,planned_max_dispatches:84,probe_repeated:false,evaluation_authorized:true}));
