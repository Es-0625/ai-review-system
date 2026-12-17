// Bounded read-only collection of the terminated actual-v01 trial. No model calls.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
const C=path.dirname(fileURLToPath(import.meta.url)),W=path.resolve(C,'../../..');
const A=path.join(W,'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-actual-v01');
const sources=new Map(),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function ref(p){const absolute=path.resolve(p),bytes=fs.readFileSync(absolute),relative=path.relative(W,absolute).split(path.sep).join('/');assert.equal(relative.startsWith('../'),false);const r={path:relative,sha256:sha(bytes),bytes:bytes.length};sources.set(absolute,r);return r;}
function read(p){ref(p);return JSON.parse(fs.readFileSync(p));}
function bound(r){const got=ref(r.record_ref);assert.equal(got.sha256,r.sha256,r.record_ref);assert.equal(got.bytes,r.bytes,r.record_ref);return JSON.parse(fs.readFileSync(r.record_ref));}
function put(name,value){fs.writeFileSync(path.join(C,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});}
const freeze=read(path.join(C,'observation-fixed156-v01/freeze.json'));
const native=read(path.join(C,'observation-fixed156-v01/execute/exit.json'));
const driver=read(path.join(A,'driver-summary.json')),coordinates=read(path.join(A,'coordinates.json'));
const evaluation=bound(driver.evaluation),report=bound(driver.report.json),plan=bound(coordinates.args.planRef);
ref(driver.report.markdown.record_ref);assert.equal(ref(driver.report.markdown.record_ref).sha256,driver.report.markdown.sha256);
assert.equal(native.exit_code,1);assert.equal(native.launch_error,null);
assert.equal(driver.report_validation.status,'passed');assert.equal(driver.failure,null);assert.equal(driver.observations_completed,false);
assert.deepEqual(evaluation.rows.map(r=>r.slot_id),freeze.schedule.map(r=>r.slot_id));assert.deepEqual(plan.schedule,freeze.schedule);
assert.equal(evaluation.rows.length,156);assert.equal(report.rows.length,156);
assert.deepEqual(driver.counts,report.counts);assert.deepEqual(driver.quality_counts,report.quality_counts);
const counts=Object.fromEntries(['valid','invalid','unavailable','not_run'].map(s=>[s,evaluation.rows.filter(r=>r.status===s).length]));
assert.deepEqual(counts,{valid:3,invalid:0,unavailable:1,not_run:152});
const unavailable=evaluation.rows.find(r=>r.status==='unavailable'),failure=bound(unavailable.wiring_failure),failedConversation=bound(unavailable.conversation);
const failingRole=failure.original_factory_rows.find(r=>r.status==='failed');assert.ok(failingRole);assert.equal(failingRole.index,13);assert.equal(failingRole.turn_id,'T005');
const failingWire=bound(failingRole.transport_record),promptSummary=bound(failure.prompt_summary);
assert.equal(failingWire.error.message,'Selected model is at capacity. Please try a different model.');
assert.equal(failingWire.output_present,false);assert.equal(failingWire.automatic_retries,0);assert.equal(failingWire.turn_start_dispatch_count,1);
assert.equal(failedConversation.final_review,null);assert.equal(failedConversation.terminal_reason,'TRANSPORT_ERROR');assert.equal(promptSummary.status,'unavailable');
const roleRows=[],issues=[],tokenKeys=['input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens','total_tokens'];
for(const slot of evaluation.rows.filter(r=>r.status!=='not_run')){
 const directory=path.join(A,'execution',slot.slot_id,'transports/records');
 const finals=fs.readdirSync(directory).filter(n=>/^\d+-transport-factory-result\.json$/.test(n));assert.equal(finals.length,1);
 const factory=read(path.join(directory,finals[0]));assert.equal(factory.execution_mode,'live');assert.equal(new Set(factory.roles.map(r=>r.index)).size,factory.roles.length);
 let calls=0;
 for(const role of factory.roles){
  const wire=bound(role.transport_record);assert.equal(wire.execution_mode,'live');assert.equal(wire.actual_model_calls,role.actual_model_calls);assert.equal(wire.automatic_retries,0);assert.equal(wire.simulated_model_calls,0);
  assert.equal(wire.actual_model_calls,1);assert.equal(wire.turn_start_dispatch_count,1);calls+=wire.actual_model_calls;
  const usage=Object.fromEntries(tokenKeys.map(k=>[k,wire.usage?.[k]??null]));
  for(const value of Object.values(usage))assert.ok(value===null||(Number.isSafeInteger(value)&&value>=0));
  if(['input_tokens','output_tokens','total_tokens'].every(k=>usage[k]!==null)&&usage.total_tokens!==usage.input_tokens+usage.output_tokens)issues.push({slot:slot.slot_id,index:role.index,issue:'provider_total_relation_mismatch'});
  for(const [part,total]of [['cached_input_tokens','input_tokens'],['reasoning_output_tokens','output_tokens']])if(usage[part]!==null&&usage[total]!==null&&usage[part]>usage[total])issues.push({slot:slot.slot_id,index:role.index,issue:'provider_subset_relation_mismatch',part,total});
  const isolation=wire.runtime_observation?.isolation;
  roleRows.push({slot:slot.slot_id,arm:slot.arm,role:role.role,index:role.index,status:wire.status,output_present:wire.output_present,dispatches:wire.turn_start_dispatch_count,acknowledged:wire.turn_start_acknowledged_count,
   actual_model_calls:wire.actual_model_calls,transport:ref(role.transport_record.record_ref),usage,usage_unavailable_reason:wire.usage?.usage_unavailable_reason??null,
   owned_exit_observed:wire.owned_process?.exit_observed??null,owned_close_observed:wire.owned_process?.close_observed??null,descendant_tree_verified:wire.owned_process?.descendant_tree_verified??null,
   cleanup_status:isolation?.cleanup_status??null,source_auth_unchanged:isolation?.source_auth_unchanged??null,error:wire.error??null});
 }
 assert.equal(calls,slot.actual_model_calls);
}
assert.equal(roleRows.length,33);assert.equal(roleRows.filter(r=>r.status==='completed').length,32);assert.equal(roleRows.filter(r=>r.status==='failed').length,1);
const calls=roleRows.reduce((n,r)=>n+r.actual_model_calls,0);assert.equal(calls,driver.actual_model_calls);assert.equal(calls,driver.recorded_actual_model_calls);
const tokenSummary=Object.fromEntries(tokenKeys.map(k=>{const known=roleRows.filter(r=>r.usage[k]!==null);return [k,{observed_subtotal:known.reduce((n,r)=>n+r.usage[k],0),reported_roles:known.length,expected_roles:roleRows.length,missing_roles:roleRows.length-known.length,complete_total:known.length===roleRows.length?known.reduce((n,r)=>n+r.usage[k],0):null}];}));
const familyRows=name=>report.rows.filter(r=>r.status==='valid').flatMap(r=>r.reviews.flatMap(x=>x[name]??[]));
const statusCount=rows=>Object.fromEntries([...new Set(rows.map(r=>r.status))].sort().map(s=>[s,rows.filter(r=>r.status===s).length]));
const variants=Object.fromEntries(['equivalent_expression','changed_condition'].map(k=>{const rows=report.variant_groups.filter(r=>r.kind===k);return [k,{planned:rows.length,structurally_compared:rows.filter(r=>r.structural_same!==null).length,output_equivalence_approved:rows.filter(r=>r.output_equivalence_approved===true).length}];}));
const preservationMismatches=[];
for(const item of freeze.files){const p=path.join(W,item.path);try{const b=fs.readFileSync(p);if(sha(b)!==item.sha256||b.length!==item.bytes)preservationMismatches.push({path:item.path,reason:'hash_or_length_changed'});}catch(error){preservationMismatches.push({path:item.path,reason:error.code??error.message});}}
const preservation={status:preservationMismatches.length?'failed':'passed',freeze:ref(path.join(C,'observation-fixed156-v01/freeze.json')),compared:freeze.files.length,mismatches:preservationMismatches,originals_repaired:false,full_workspace_walk:false};
assert.equal(preservationMismatches.length,0);
const cleanup={roles:roleRows.length,owned_exit_and_close:roleRows.filter(r=>r.owned_exit_observed===true&&r.owned_close_observed===true).length,isolation_cleanup_passed:roleRows.filter(r=>r.cleanup_status==='passed').length,source_auth_unchanged:roleRows.filter(r=>r.source_auth_unchanged===true).length,complete_descendant_tree_claim:false};
const closedReview=read(path.join(C,'closed-observation-meaning-review-v01.json'));ref(path.join(C,'closed-observation-meaning-review-v01.md'));
const result={schema_version:'M1-OBSERVATION-TERMINAL-COLLECTION-0.1',status:'closed_incomplete_provider_capacity',planned:156,counts:driver.counts,quality_counts:driver.quality_counts,
 native_exit_code:native.exit_code,driver_status:driver.status,driver_additional_exception:driver.failure,report_validation:driver.report_validation.status,report_integrity:report.report_integrity,
 root_cause:{stage:'D02-R1-candidate/T005/f01_generation',code:failingWire.error.code,message:failingWire.error.message,output_present:false,failed_transport:ref(failingRole.transport_record.record_ref),secondary_error:unavailable.error,trace_status:promptSummary.status,
  provider_capacity_restored:'unknown_not_probed',quota_or_global_outage_inferred:false,automatic_retry_or_model_switch:false},
 actual_model_call_metric:'Recorded turn/start dispatches, not successful responses or independently audited billed inferences',actual_model_calls:calls,completed_transport_responses:32,failed_transport_attempts:1,
 actual_slots:evaluation.rows.filter(r=>r.status!=='not_run').map(r=>({slot:r.slot_id,status:r.status,calls:r.actual_model_calls,quality:r.observation?.quality_status??null,conversation:r.conversation})),
 expectation_coverage:report.expectation_coverage,repeat_groups:{planned:report.repeat_groups.length,three_valid_repetitions:report.repeat_groups.filter(r=>r.valid_repetitions===3).length},variants,
 review_pairs:{planned:report.review_pairs.length,comparable:report.review_pairs.filter(r=>r.comparable_review_rows).length,comparisons:report.review_pairs.filter(r=>r.comparable_review_rows)},
 N05_rows:statusCount(familyRows('meaning_rows')),baseline_understanding_rows:statusCount(familyRows('understanding_rows')),families_are_not_combined_scores:true,
 overall_accuracy:report.overall_accuracy,overall_nonworsening:report.overall_nonworsening,critical_error_count:report.critical_error_count,unique_important_error_causes:report.unique_important_error_causes,
 A_final_quality_failure_continue_live_path_observed:false,A_intermediate_transport_stop_live_path_observed:true,partial_result_capture_live_observed:true,
 entrypoint_OE_SPEC_001_specific_violation_undetermined_regression_live_observed:false,
 preservation,cleanup,token_summary:tokenSummary,usage_issues:issues,cached_and_reasoning_are_subsets_not_additions:true,measured_charge:null,
 charge_reason:'No measured charge supplied; missing usage is not zero. Known subtotals are not complete totals.',
 native_elapsed_seconds:(Date.parse(native.finished_at)-Date.parse(native.started_at))/1000,native_elapsed_includes_admission_protocol_and_waiting:true,
 role_usage:roleRows,source_refs:[...sources.values()],additional_AI_review:{path:path.relative(W,path.join(C,'closed-observation-meaning-review-v01.json')).split(path.sep).join('/'),fixed_trial_reissued:false,user_approval:false},
 no_model_calls_by_collection:true,prior_trials_stitched:false,old_trial_regraded:false,automatic_retries:0,whole_execution_deadline_ms:null,
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
for(const [p,r]of sources){const b=fs.readFileSync(p);assert.equal(sha(b),r.sha256,p);assert.equal(b.length,r.bytes,p);}
put('observation-terminal-preservation-v01.json',preservation);put('observation-actual-terminal-v01.json',result);
console.log(JSON.stringify({status:result.status,counts:result.counts,calls,completed_responses:32,failed_attempts:1,preservation:preservation.status,preserved_files:preservation.compared,cleanup,explicit_fields:report.expectation_coverage.compared_explicit_fields,field_mismatches:report.expectation_coverage.explicit_field_mismatches,pairs:result.review_pairs.comparable,token_summary:tokenSummary,elapsed_seconds:result.native_elapsed_seconds}));
