/** Verify saved run evidence and recompute reporting values; never execute a model. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {descriptor,verifyPin,read,bytes,hash,INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/core.mjs';
import {inspectPrepared,inspectEnvironment,inspectGrant} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/authority.mjs';
import {plannedRows} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/materials.mjs';
import {summarize} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/report.mjs';
import {validateSubmission} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/host-assessment.mjs';
const H=path.dirname(fileURLToPath(import.meta.url)),checks=[];
const check=(id,fn)=>{fn();checks.push({id,status:'passed'});};
const execution=read(path.join(H,'execution-result-v01.json')),before=read(path.join(H,'preservation-before.json'));
const options=read(path.join(H,'evaluation-options-v01.json'));
let prepared,report;
check('preserved_originals',()=>{before.records.forEach(verifyPin);verifyPin(before.control_snapshot);});
check('source_and_prior_full_test_log',()=>{prepared=inspectPrepared(options.preparationRef);});
check('environment_evidence_unchanged',()=>inspectEnvironment({environmentRef:options.environmentRef,prepared}));
check('scoped_evaluation_grant',()=>inspectGrant({grantRef:options.grantRef,prepared,purpose:'regression57_evaluation',environmentRef:options.environmentRef}));
check('saved_report_binding',()=>{verifyPin(execution.report);report=read(execution.report.record_ref);assert.equal(report.execution_mode,'live');});
check('fixed_observation_order',()=>{assert.deepEqual(report.rows.map(r=>({observation_id:r.observation_id,phase:r.phase,case_id:r.case_id,repeat:r.repeat,logical_meaning_slot_id:r.logical_meaning_slot_id,role_count:r.role_count,planned_status:r.planned_status})),plannedRows());});
const counts=Object.fromEntries(['valid','failed','unavailable','not_run'].map(k=>[k,report.rows.filter(r=>r.status===k).length]));
check('observation_counts',()=>{assert.equal(Object.values(counts).reduce((a,b)=>a+b,0),57);for(const [k,v] of Object.entries(counts))assert.equal(execution[k],v);assert.equal(execution.observed,report.rows.filter(r=>r.observed).length);});
const refs=new Map();
function collect(value){if(!value||typeof value!=='object')return;if(typeof value.record_ref==='string'&&typeof value.sha256==='string'&&Number.isSafeInteger(value.bytes)){const d={record_ref:value.record_ref,sha256:value.sha256,bytes:value.bytes};const prior=refs.get(d.record_ref);if(prior)assert.deepEqual(prior,d);else refs.set(d.record_ref,d);}for(const v of Object.values(value))collect(v);}
check('all_report_descriptor_bytes',()=>{collect(report);for(const d of refs.values())verifyPin(d);});
const run=prepared.coordinates.run_directory;
check('each_saved_row_matches_report',()=>{for(const r of report.rows)assert.deepEqual(read(path.join(run,'rows',r.observation_id+'.json')),r);});
const modelTurns=[],threads=new Set(),accepted=[],hostRows=[];
check('dispatch_records_and_zero_retries',()=>{
 const expected=report.rows.flatMap(r=>r.phase==='calibration'?[r.observation_id+'-meaning']:[r.observation_id+'-generate',r.observation_id+'-meaning']);
 assert.deepEqual(report.dispatches.map(d=>d.identity.dispatch_id),expected.slice(0,report.dispatches.length));
 for(const d of report.dispatches){
  const id=d.identity.dispatch_id;
  const saved=read(path.join(run,'dispatches',id,'result.json'));
  assert.equal(saved.identity.dispatch_id,id);assert.equal(saved.invoked,d.invoked);
  if(!d.wire_valid)continue;
  const outer=read(d.refs.transport.record_ref);verifyPin(outer.source_transport_record);
  const transport=read(outer.source_transport_record.record_ref);
  const runtime=read(path.join(path.dirname(outer.source_transport_record.record_ref),'runtime-observation.json'));
  const requests=fs.readFileSync(path.join(path.dirname(outer.source_transport_record.record_ref),'stdin.raw.jsonl'),'utf8').trim().split('\n').filter(Boolean).map(JSON.parse);
  assert.equal(requests.filter(x=>x.method==='turn/start').length,1);assert.equal(requests.filter(x=>x.method==='thread/start').length,1);
  assert.equal(transport.automatic_retries,0);assert.equal(transport.turn_start_dispatch_count,1);assert.equal(transport.turn_start_acknowledged_count,1);
  assert.equal(threads.has(transport.thread_id),false);threads.add(transport.thread_id);
  for(const key of ['spawn_observed','exit_observed','close_observed'])assert.equal(transport.owned_process[key],true);
  assert.equal(runtime.isolation.cleanup_status,'passed');assert.equal(runtime.isolation.source_auth_unchanged,true);assert.equal(fs.existsSync(runtime.isolation.home),false);
  assert.equal(runtime.evaluation_model_calls,1);assert.equal(hash(fs.readFileSync(d.refs.response.record_ref)),transport.output_sha256);
  modelTurns.push(id);
 }
});
check('host_and_acceptance_bindings',()=>{
 for(const row of report.rows){
  const savedHost=path.join(run,'observations',row.observation_id,'host-submission.json');
  const hostRef=row.refs.host_submission??(fs.existsSync(savedHost)?descriptor(savedHost):null);
  if(hostRef){
   verifyPin(hostRef);const rawHost=read(hostRef.record_ref);
   assert.deepEqual(rawHost.request_ref,row.refs.assessment_request);
   try{const submitted=validateSubmission({requestRef:row.refs.assessment_request,submissionRef:hostRef});
    hostRows.push({observation_id:row.observation_id,submission_valid:true,meaning_rows:submitted.submission.meaning_rows,public_reason:submitted.assessment.public_reason});
   }catch(error){assert.ok(['failed','unavailable'].includes(row.status));assert.ok(row.failure);
    hostRows.push({observation_id:row.observation_id,submission_valid:false,submission:hostRef,meaning_rows:rawHost.meaning_rows,public_reason:rawHost.assessment.public_reason,validation_error:{code:error.code??null,message:String(error.message)}});}
  }
  if(row.status==='valid'){
   assert.equal(row.comparison.label_match,true);assert.equal(row.comparison.evidence_agreement,true);
   verifyPin(row.refs.acceptance_record);const original=read(row.refs.acceptance_record.record_ref);
   assert.equal(original.status,'valid');assert.deepEqual(original.core_fingerprint,row.core_fingerprint);accepted.push(row.observation_id);
  }
 }
});
check('failed_host_submission_preserved',()=>{
 const failed=hostRows.filter(r=>!r.submission_valid);
 assert.equal(failed.length,1);assert.equal(failed[0].observation_id,'AC08-R2');
 assert.equal(failed[0].meaning_rows.find(r=>r.criterion_id==='M06').status,'disagreement');
 assert.equal(hostRows.length,18);assert.equal(accepted.length,17);
 assert.equal(report.rows.find(r=>r.observation_id==='AC08-R2').raw_meaning_rows.find(r=>r.criterion_id==='M06').ai_result,'undetermined');
 assert.equal(report.rows.filter(r=>r.phase==='generation'&&r.observed).length,0);
});
check('calibration_gate',()=>{if(report.rows.some(r=>r.phase==='generation'&&r.observed))assert.equal(report.rows.filter(r=>r.phase==='calibration'&&r.status==='valid').length,30);});
const recomputed=summarize({rows:report.rows,dispatches:report.dispatches,stop:report.stop,manifest:report.source_manifest_sha256,sourceRefs:report.source_refs});
check('accuracy_and_consistency_recalculated',()=>{for(const k of ['calibration','generation','repeat_groups','repeat_consistency','contrasts','expectation_issues'])assert.deepEqual(report[k],recomputed[k]);});
check('call_accounting',()=>{if(report.dispatches.every(d=>d.wire_valid&&d.invoked)){assert.equal(report.accounting.actual_model_calls,modelTurns.length);assert.equal(report.accounting.actual_turn_start_count,modelTurns.length);}assert.equal(report.accounting.simulated_dispatch_count,0);assert.equal(report.accounting.host_assessment_count,report.rows.filter(r=>r.refs.assessment).length);});
check('no_automatic_retry_or_result_adoption',()=>{assert.equal(execution.automatic_retries,0);for(const row of report.rows){assert.equal(row.adoption.accepted,false);assert.equal(row.actual_user_delivery,false);assert.equal(row.actual_downstream_execution,false);}});
check('closed_control_restored',()=>{assert.deepEqual(descriptor(prepared.coordinates.evaluation_control),before.evaluation_control);const e=read(prepared.coordinates.evaluation_control),p=read(prepared.coordinates.probe_control);assert.equal(e.action,'pause');assert.equal(e.authorized,false);assert.equal(e.grant,null);assert.equal(p.action,'pause');assert.equal(p.authorized,false);});
check('process_and_wrapper_preserved',()=>{const processResult=read(path.join(H,'process-result-v01.json')),command=read(path.join(H,'process-command-v01.json'));verifyPin(processResult.stdout);verifyPin(processResult.stderr);verifyPin(command.entrypoint);assert.deepEqual(command.entrypoint,processResult.entrypoint_unchanged);assert.equal(processResult.exit_code,report.status==='finished_provisional_live_regression'?0:1);});
check('invariants_and_prior156',()=>{for(const [k,v] of Object.entries(INVARIANTS)){assert.equal(report[k],v);assert.equal(execution[k],v);}assert.deepEqual(report.prior_actual156,{valid:108,invalid:1,unavailable:0,not_run:47,executed_here:false});});
check('no_model_verification_guard',()=>assert.deepEqual(globalThis.localForbiddenAttempts,[]));
const result={status:'passed_saved_evidence_checks',checks,checks_passed:checks.length,checks_total:checks.length,
 report:execution.report,evaluation_status:report.status,original_records_checked:before.records.length,changed_original_records:0,
 verified_artifact_descriptors:refs.size,planned_observations:57,observed:execution.observed,counts,
 actual_model_calls:report.accounting.actual_model_calls,individually_verified_turns:modelTurns.length,host_submissions_saved:hostRows.length,host_assessments_accepted:accepted.length,host_submissions_rejected:hostRows.filter(r=>!r.submission_valid).length,
 repeat_consistency:report.repeat_consistency,complete_repeat_groups:report.repeat_groups.filter(g=>g.complete).length,
 semantic_authority:'AI-provisional',user_final:'not_run',stop:report.stop,prior_suite_rerun:false,
 evaluation_authorized:false,probe_authorized:false,...INVARIANTS};
fs.writeFileSync(path.join(H,'verification-result-v01.json'),bytes(result),{flag:'wx'});
fs.writeFileSync(path.join(H,'host-comparison-v01.json'),bytes({authority:'AI-provisional',user_final:'not_run',rows:hostRows,...INVARIANTS}),{flag:'wx'});
console.log(JSON.stringify({status:result.status,checks:checks.length,evaluation_status:report.status,counts,observed:execution.observed,actual_model_calls:result.actual_model_calls,original_records:before.records.length}));
