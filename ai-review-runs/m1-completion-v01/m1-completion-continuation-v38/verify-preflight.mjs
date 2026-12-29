/** Read-only independent verification of saved evidence; run under no-model preload. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {inspectPrepared,inspectEnvironment,inspectLiveAuthority} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/authority.mjs';
import {descriptor,verifyPin,read,bytes,hash,INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
const H=path.dirname(fileURLToPath(import.meta.url)),checks=[];
function check(id,fn){fn();checks.push({id,status:'passed'});}
const result=read(path.join(H,'preflight-result-v01.json'));
const before=read(path.join(H,'preservation-before.json'));
const options=read(path.join(H,'probe-options-v01.json'));
const readiness=read(path.join(H,'readiness-result-v01.json'));
let prepared,environment;
check('prior_records_unchanged',()=>{for(const d of before.records)verifyPin(d);});
check('source_closure_and_original_full_tap',()=>{prepared=inspectPrepared(options.preparationRef);assert.equal(read(prepared.coordinates.source_manifest.record_ref).files.length,615);const p=read(prepared.coordinates.local_proof.record_ref);assert.equal(p.counts.tests,158);assert.equal(p.counts.pass,158);assert.equal(readiness.prior_suite_rerun,false);});
check('fresh_environment_receipts',()=>{environment=inspectEnvironment({environmentRef:result.environment,prepared});});
const p=prepared.coordinates,t=environment.environment.transport,r=environment.environment.runtime;
verifyPin(t);verifyPin(r);
const transport=read(t.record_ref),runtime=read(r.record_ref);
const stdinPath=path.join(path.dirname(t.record_ref),'stdin.raw.jsonl');
const requests=fs.readFileSync(stdinPath,'utf8').trim().split('\n').filter(Boolean).map(JSON.parse);
const methods=requests.map(x=>x.method).filter(Boolean);
check('single_initialize',()=>assert.equal(methods.filter(x=>x==='initialize').length,1));
check('single_account_read_without_refresh',()=>{const rows=requests.filter(x=>x.method==='account/read');assert.equal(rows.length,1);assert.equal(rows[0].params.refreshToken,false);});
check('catalog_and_configuration_observed',()=>{assert.ok(methods.includes('model/list'));assert.ok(methods.includes('config/read'));});
check('single_ephemeral_thread_and_release',()=>{assert.equal(methods.filter(x=>x==='thread/start').length,1);assert.equal(methods.filter(x=>x==='thread/unsubscribe').length,1);assert.equal(requests.find(x=>x.method==='thread/start').params.ephemeral,true);});
check('zero_model_turns',()=>{assert.equal(methods.includes('turn/start'),false);assert.equal(transport.turn_start_dispatch_count,0);assert.equal(transport.turn_start_acknowledged_count,0);assert.equal(runtime.evaluation_model_calls,0);assert.equal(result.actual_model_calls,0);});
check('no_generated_output',()=>{assert.equal(transport.output_present,false);assert.equal(fs.existsSync(path.join(path.dirname(t.record_ref),'output.raw.json')),false);});
check('runtime_bytes_still_match_selection',()=>assert.equal(hash(fs.readFileSync(prepared.runtime.executable)),prepared.runtime.sha256));
check('owned_process_closed',()=>{for(const k of ['spawn_observed','exit_observed','close_observed'])assert.equal(transport.owned_process[k],true);});
check('isolated_home_removed_and_auth_unchanged',()=>{assert.equal(runtime.isolation.cleanup_status,'passed');assert.equal(fs.existsSync(runtime.isolation.home),false);assert.equal(runtime.isolation.source_auth_unchanged,true);});
check('both_controls_paused',()=>{for(const f of [p.probe_control,p.evaluation_control]){const c=read(f);assert.equal(c.action,'pause');assert.equal(c.authorized,false);}});
check('evaluation_approval_absent',()=>{const c=read(p.evaluation_control);assert.equal(c.grant,null);assert.equal(read(path.join(path.dirname(options.preparationRef.record_ref),'evaluation-grant.template.json')).authorized,false);assert.equal(fs.existsSync(p.run_directory),false);});
check('live_evaluation_authority_rejected',()=>assert.throws(()=>inspectLiveAuthority({preparationRef:options.preparationRef,grantRef:null,environmentRef:result.environment}),/Artifact reference required/));
check('one_attempt_no_retry',()=>{assert.equal(result.probe_attempts,1);assert.equal(result.completed_probe_calls,1);assert.equal(result.automatic_retries,0);assert.equal(transport.automatic_retries,0);assert.equal(transport.spawn_count,1);});
check('process_log_and_entrypoint_unchanged',()=>{const command=read(path.join(H,'process-command-v01.json')),processResult=read(path.join(H,'process-result-v01.json'));verifyPin(command.entrypoint);verifyPin(processResult.stdout);verifyPin(processResult.stderr);assert.deepEqual(command.entrypoint,processResult.entrypoint_unchanged);assert.equal(processResult.exit_code,0);assert.equal(processResult.stderr.bytes,0);const line=JSON.parse(fs.readFileSync(processResult.stdout.record_ref,'utf8'));assert.equal(line.status,result.status);assert.equal(line.actual_model_calls,0);});
check('probe_only_user_scope',()=>{const g=read(options.grantRef.record_ref);assert.equal(g.purpose,'regression_environment_probe');assert.equal(g.authorization_quote,'권고대로 새 적용본에 실행 근거를 연결하고 환경·전송 사전검사까지 진행해줘.');assert.ok(fs.readFileSync(g.user_message.record_ref,'utf8').includes('실제 평가는 보류해줘.'));});
check('prior_counts_and_invariants',()=>{assert.deepEqual(before.old_counts,{valid:108,invalid:1,unavailable:0,not_run:47});for(const [key,value] of Object.entries(INVARIANTS))assert.equal(result[key],value);});

check('policy02_schema_host_source_bound',()=>{
 assert.equal(readiness.attribute_policy_version,'F01-ATTRIBUTION-STATES-0.2');
 for(const ref of [readiness.attribute_policy,readiness.attribute_schema,readiness.host_instruction_source])verifyPin(ref);
 assert.equal(read(readiness.attribute_policy.record_ref).schema_version,readiness.attribute_policy_version);
 assert.equal(read(readiness.attribute_schema.record_ref).title,readiness.attribute_policy_version);
 const source=read(p.source_manifest.record_ref).files;
 for(const ref of [readiness.attribute_policy,readiness.attribute_schema,readiness.host_instruction_source])assert.deepEqual(source.find(x=>x.record_ref===ref.record_ref),ref);
});
check('prior_C36_failure_and_counts_retained',()=>{
 const old=read(path.join(H,'../m1-completion-continuation-v36/results-v01.json'));
 assert.deepEqual(old.counts,before.prior_actual_counts);assert.deepEqual(old.counts,{valid:17,failed:1,unavailable:0,not_run:39});
 assert.equal(old.status,'held');assert.equal(before.prior_actual_observations,18);
});
check('runner_only_source_import_path_changed',()=>{
 const original=fs.readFileSync(path.join(H,'../m1-completion-continuation-v35/run-preflight.mjs'),'utf8');
 assert.equal(fs.readFileSync(path.join(H,'run-preflight.mjs'),'utf8'),original.replaceAll('wholeflow-attribution-regression-live-v02','wholeflow-attribution-regression-live-v03'));
 assert.deepEqual(fs.readFileSync(path.join(H,'execute-once.py')),fs.readFileSync(path.join(H,'../m1-completion-continuation-v35/execute-once.py')));
});


check('meaning_scope_policy_and_request_sources_bound',()=>{
 assert.equal(readiness.meaning_policy_version,'F01-MEANING-JUDGMENT-SCOPE-0.1');
 const refs=[readiness.meaning_policy_source,readiness.meaning_policy_module,readiness.meaning_policy_document,readiness.host_instruction_source];
 const source=read(p.source_manifest.record_ref).files;
 for(const ref of refs){verifyPin(ref);assert.deepEqual(source.find(x=>x.record_ref===ref.record_ref),ref);}
 assert.equal(read(readiness.meaning_policy_source.record_ref).policy_id,readiness.meaning_policy_version);
 assert.equal(readiness.meaning_policy_envelope.version,readiness.meaning_policy_version);
 assert.equal(readiness.meaning_policy_envelope.sha256,readiness.meaning_policy_source.sha256);
 assert.ok(fs.readFileSync(readiness.meaning_policy_document.record_ref,'utf8').includes(readiness.meaning_policy_envelope.text));
});
check('scoped_user_review_still_pending',()=>{
 assert.deepEqual(readiness.user_review_item,before.user_review_item);
 assert.equal(readiness.user_review_item.id,'C36-AC08-U01');assert.equal(readiness.user_review_item.status,'pending');
});

check('no_model_verifier_guard',()=>{assert.ok(Array.isArray(globalThis.localForbiddenAttempts));assert.deepEqual(globalThis.localForbiddenAttempts,[]);});
const output={status:'passed',checks,checks_passed:checks.length,checks_total:checks.length,
 original_records_checked:before.records.length,changed_original_records:0,source_closure_files:615,prior_local_tests:158,prior_suite_rerun:false,
 probe_attempts:1,actual_model_calls:0,evaluation_authorized:false,probe_authorized:false,evaluation_directory_created:false,
 request_method_counts:Object.fromEntries([...new Set(methods)].map(m=>[m,methods.filter(x=>x===m).length])),
 verified_environment:result.environment,current_evaluation_control:descriptor(p.evaluation_control),current_probe_control:descriptor(p.probe_control),
 process_exit_observed:transport.owned_process.exit_observed,process_close_observed:transport.owned_process.close_observed,
 source_auth_unchanged:true,isolated_home_removed:true,forbidden_attempts:[],semantic_accuracy:'not_evaluated',attribute_policy_version:readiness.attribute_policy_version,meaning_policy_version:readiness.meaning_policy_version,user_review_item:readiness.user_review_item,prior_actual_counts:before.prior_actual_counts,prior_actual_observations:18,old_counts:before.old_counts,...INVARIANTS};
fs.writeFileSync(path.join(H,'verification-result-v01.json'),bytes(output),{flag:'wx'});
console.log(JSON.stringify({status:output.status,checks:checks.length,original_records_checked:before.records.length,changed_original_records:0,actual_model_calls:0,evaluation_authorized:false}));
