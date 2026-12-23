// Collect a terminated run once. No model call, retry, source edit or regrading.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {createHash} from 'node:crypto';import {pathToFileURL} from 'node:url';
const H=import.meta.dirname,W=path.resolve(H,'../../..'),RUN=path.join(H,'routing-fixed156-v01'),sources=new Map();
const hash=b=>createHash('sha256').update(b).digest('hex');
function ref(p){p=path.resolve(p);const raw=fs.readFileSync(p),relative=path.relative(W,p).split(path.sep).join('/');assert.ok(!relative.startsWith('../'));const v={path:relative,sha256:hash(raw),bytes:raw.length};sources.set(p,v);return v;}
function read(p){ref(p);return JSON.parse(fs.readFileSync(p));}
function bound(r){assert.ok(r?.record_ref);const a=ref(r.record_ref);assert.equal(a.sha256,r.sha256);assert.equal(a.bytes,r.bytes);return JSON.parse(fs.readFileSync(r.record_ref));}
const frozen=read(path.join(RUN,'freeze.json')),A=path.join(W,frozen.actual_directory),stages={};
for(const name of ['verify','activate','execute']){const p=path.join(RUN,name,'exit.json');stages[name]=fs.existsSync(p)?read(p):null;}
assert.ok(stages.execute||(stages.activate&&stages.activate.exit_code!==0)||(stages.verify&&stages.verify.exit_code!==0),'Never finalize a running trial');
const driverPath=path.join(A,'driver-summary.json'),driver=fs.existsSync(driverPath)?read(driverPath):null;
const coordinates=fs.existsSync(path.join(A,'coordinates.json'))?read(path.join(A,'coordinates.json')):null;
const environment=driver?.environment?bound(driver.environment):null;
if(environment)for(const key of ['proof','transport','runtime_observation'])if(environment[key])bound(environment[key]);
const evaluation=driver?.evaluation?bound(driver.evaluation):null,report=driver?.report?.json?bound(driver.report.json):null;
const executionDirectory=path.join(A,'execution');
if(!evaluation&&fs.existsSync(executionDirectory)&&fs.readdirSync(executionDirectory).length>0)throw new Error('Execution artifacts exist without a final evaluation record. Preserve this collector failure and analyze partial records explicitly; do not label every slot not_run.');
if(report){const b=ref(driver.report.markdown.record_ref);assert.equal(b.sha256,driver.report.markdown.sha256);assert.equal(b.bytes,driver.report.markdown.bytes);}
if(evaluation){assert.equal(evaluation.rows.length,156);assert.deepEqual(evaluation.rows.map(r=>r.slot_id),frozen.schedule.map(s=>s.slot_id));}
if(coordinates){const plan=bound(coordinates.args.planRef);assert.deepEqual(plan.schedule,frozen.schedule);const prepared=bound(frozen.prepared_coordinates),preparationPlan=bound(prepared.plan);assert.deepEqual(plan.independent_failure_policy,preparationPlan.independent_failure_policy);assert.deepEqual(plan.routing_hold_policy,preparationPlan.routing_hold_policy);assert.equal(plan.routing_schema,'M1-ROUTING-REVIEW-0.2');assert.deepEqual(plan.execution_authorization,frozen.authorization);}
const rows=evaluation?.rows??[],states=['valid','invalid','unavailable','not_run'];
const recordedCounts=evaluation?Object.fromEntries(states.map(s=>[s,rows.filter(r=>r.status===s).length])):{valid:0,invalid:0,unavailable:0,not_run:156};
const roleRows=[],scheduling=[],routingHolds=[],errors=[],issues=[],tokenKeys=['input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens','total_tokens'];
for(let i=0;i<rows.length;i++){
 const slot=rows[i];if(slot.status==='not_run')continue;
 if(slot.routing_hold){
  const h=slot.routing_hold,evidence=bound(h.evidence_ref),decision=bound(h.decision_ref);assert.deepEqual(decision,h.decision);
  const shown=report?.rows[i];const next=rows[i+1]??null;
  routingHolds.push({slot:slot.slot_id,observation_status:slot.status,outcome:evidence.outcome,checks:evidence.checks.map(c=>({id:c.id,status:c.status})),error:evidence.error??null,
   decision,evidence:h.evidence_ref,decision_ref:h.decision_ref,final_verification:shown?.execution_continuation?.verification_status??null,
   current_quality:shown?.quality_status??null,next_slot:next?.slot_id??null,next_slot_attempted:next?next.status!=='not_run':false});
 }

 if(slot.scheduling_record){const receipt=bound(slot.scheduling_record);assert.deepEqual(receipt.decision,slot.scheduling_decision);scheduling.push({slot:slot.slot_id,status:slot.status,receipt:ref(slot.scheduling_record.record_ref),decision:receipt.decision,next_slot:receipt.next_slot??null,later_independent_execution_observed:rows.slice(i+1).some(r=>r.status!=='not_run')});}
 if(slot.wiring_failure){const diag=bound(slot.wiring_failure);errors.push({slot:slot.slot_id,type:'wiring_failure',error:diag.error,record:ref(slot.wiring_failure.record_ref)});}
 const rd=path.join(A,'execution',slot.slot_id,'transports/records');
 const names=fs.existsSync(rd)?fs.readdirSync(rd).filter(n=>/^\d+-transport-factory-result\.json$/.test(n)).sort():[];
 if(names.length!==1){issues.push({slot:slot.slot_id,kind:'factory_summary_missing_or_ambiguous',records:names.length});continue;}
 const factory=read(path.join(rd,names[0]));assert.equal(factory.execution_mode,'live');assert.equal(new Set(factory.roles.map(r=>r.index)).size,factory.roles.length);
 for(const role of factory.roles){
  if(!role.transport_record){issues.push({slot:slot.slot_id,index:role.index,kind:'missing_transport_ref'});continue;}
  const wire=bound(role.transport_record);assert.equal(wire.execution_mode,'live');assert.equal(wire.automatic_retries,0);assert.equal(wire.simulated_model_calls,0);
  const usage=Object.fromEntries(tokenKeys.map(k=>[k,wire.usage?.[k]??null]));for(const n of Object.values(usage))assert.ok(n===null||Number.isSafeInteger(n)&&n>=0);
  if(['input_tokens','output_tokens','total_tokens'].every(k=>usage[k]!==null)&&usage.total_tokens!==usage.input_tokens+usage.output_tokens)issues.push({slot:slot.slot_id,index:role.index,kind:'provider_total_relation_mismatch'});
  const iso=wire.runtime_observation?.isolation;
  roleRows.push({slot:slot.slot_id,arm:slot.arm,role:role.role,index:role.index,status:wire.status,output_present:wire.output_present,actual_model_calls:wire.actual_model_calls??null,dispatches:wire.turn_start_dispatch_count??null,acknowledged:wire.turn_start_acknowledged_count??null,usage,usage_unavailable_reason:wire.usage?.usage_unavailable_reason??null,error:wire.error??null,transport:ref(role.transport_record.record_ref),owned_exit_observed:wire.owned_process?.exit_observed??null,owned_close_observed:wire.owned_process?.close_observed??null,cleanup_status:iso?.cleanup_status??null,source_auth_unchanged:iso?.source_auth_unchanged??null});
 }
}
const knownSum=(rs,key)=>rs.every(r=>Number.isSafeInteger(r[key])&&r[key]>=0)?rs.reduce((n,r)=>n+r[key],0):null;
const completeRoleAccounting=!issues.some(r=>r.kind.startsWith('factory_')||r.kind==='missing_transport_ref');
const transportCalls=completeRoleAccounting?(roleRows.length?knownSum(roleRows,'actual_model_calls'):driver?(driver.recorded_actual_model_calls??null):stages.execute?null:0):null;
const calls=evaluation?(evaluation.actual_model_calls??null):driver?(driver.recorded_actual_model_calls??null):stages.execute?null:0;
if(calls!==null&&transportCalls!==null)assert.equal(transportCalls,calls);
if(report){assert.equal(report.rows.length,156);if(driver.report_validation.status==='passed'){assert.deepEqual(report.counts,driver.counts);assert.deepEqual(report.quality_counts,driver.quality_counts);}else issues.push({kind:'report_not_accepted_by_final_validator',validation:driver.report_validation});}
let currentFinalValidation=null;
if(report&&driver.report_validation?.status==='passed'){
 const inspector=await import(pathToFileURL(path.join(W,'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-proposal-v01/entrypoint/final-report.mjs')).href);
 currentFinalValidation=inspector.inspectFinalReport({args:coordinates.args,evaluation:{artifact:driver.evaluation,result:evaluation},saved:{json:driver.report.json,markdown:driver.report.markdown,report}});
 assert.deepEqual(currentFinalValidation,driver.report_validation);
}
const familyRows=name=>report?.rows.filter(r=>r.status==='valid').flatMap(r=>(r.reviews??[]).flatMap(x=>x[name]??[]))??[];
const countStatus=rs=>Object.fromEntries([...new Set(rs.map(r=>r.status))].map(s=>[s,rs.filter(r=>r.status===s).length]));
const tokens=Object.fromEntries(tokenKeys.map(k=>{const known=roleRows.filter(r=>r.usage[k]!==null);return [k,{observed_subtotal:known.reduce((n,r)=>n+r.usage[k],0),reported_roles:known.length,expected_roles:roleRows.length,missing_roles:roleRows.length-known.length,complete_total:roleRows.length&&known.length===roleRows.length?known.reduce((n,r)=>n+r.usage[k],0):null}];}));
const changed=[];for(const v of frozen.files){try{const b=fs.readFileSync(path.join(W,v.path));if(hash(b)!==v.sha256||b.length!==v.bytes)changed.push(v.path);}catch{changed.push(v.path);}}
assert.deepEqual(changed,[]);
const preservation={status:'passed',freeze:ref(path.join(RUN,'freeze.json')),files_checked:frozen.files.length,changed:0,recursive_scan:false,old_trial_regraded:false,prior_trials_stitched:false};
const status=driver?.observations_completed?'closed_observations_complete':evaluation?'closed_incomplete':driver?'closed_environment_or_driver_blocked':'closed_preparation_blocked';
const qualityContinuations=(report?.rows??[]).flatMap((r,i)=>{
 if(r.status!=='valid'||!['violation','undetermined'].includes(r.quality_status))return [];
 const next=rows[i+1]??null;
 return [{slot:r.slot_id,observation_status:r.observation_status,quality_status:r.quality_status,product_adoption:r.product_adoption,report_delivery:r.report_delivery,render_check:r.render_check,next_independent_case:r.next_independent_case,next_planned_slot:next?.slot_id??null,next_slot_observation_status:next?.status??null,next_independent_slot_attempted:next?next.status!=='not_run':null,final_report_validation_status:driver?.report_validation?.status??null}];
});
const result={schema_version:'M1-INDEPENDENT-TERMINAL-COLLECTION-0.1',status,planned_conversations:156,stages,environment_status:environment?.status??'not_run',environment_model_calls:environment?.actual_model_calls??null,environment_error:environment?.error??null,recorded_counts:recordedCounts,report_counts:report?.counts??null,quality_counts:report?.quality_counts??null,driver_status:driver?.status??null,driver_failure:driver?.failure??null,stop_reason:evaluation?.stop_reason??null,report_validation:driver?.report_validation??null,current_report_revalidation:currentFinalValidation,report_integrity:report?.report_integrity??null,actual_model_call_metric:'Recorded turn/start dispatches; not billed-inference claims',actual_model_calls:calls,completed_transport_responses:roleRows.filter(r=>r.status==='completed').length,failed_transport_attempts:roleRows.filter(r=>r.status==='failed').length,scheduling,routing_holds:routingHolds,quality_failure_continuations:qualityContinuations,errors,role_accounting_issues:issues,
 actual_slots:rows.filter(r=>r.status!=='not_run').map(r=>({slot:r.slot_id,status:r.status,actual_model_calls:r.actual_model_calls,quality_status:r.observation?.quality_status??null,product_terminal_state:r.observation?.product_terminal_state??null,product_adoption:r.observation?.product_adoption??null,report_delivery:r.observation?.report_delivery??null,next_independent_case:r.observation?.next_independent_case??null,conversation:r.conversation??null,validation:r.validation??null})),
 expectation_coverage:report?.expectation_coverage??null,repeat_groups:report?{planned:report.repeat_groups.length,three_valid_repetitions:report.repeat_groups.filter(r=>r.valid_repetitions===3).length,structural_same:report.repeat_groups.filter(r=>r.structural_same===true).length,structural_different:report.repeat_groups.filter(r=>r.structural_same===false).length,structural_unavailable:report.repeat_groups.filter(r=>r.structural_same===null).length,review_verdict_same:report.repeat_groups.filter(r=>r.review_verdict_same===true).length,review_verdict_different:report.repeat_groups.filter(r=>r.review_verdict_same===false).length,groups:report.repeat_groups,semantic_equivalence:'not_automatically_adjudicated'}:null,
 variants:report?Object.fromEntries(['equivalent_expression','changed_condition'].map(k=>{const groups=report.variant_groups.filter(r=>r.kind===k);return [k,{planned:groups.length,structurally_compared:groups.filter(r=>r.structural_same!==null).length,structural_same:groups.filter(r=>r.structural_same===true).length,structural_different:groups.filter(r=>r.structural_same===false).length,expected_change_adjudication:'pending_source_comparison',output_equivalence_approved:groups.filter(r=>r.output_equivalence_approved===true).length,groups}];})):null,
 review_pairs:report?{planned:report.review_pairs.length,comparable:report.review_pairs.filter(r=>r.comparable_review_rows).length,comparisons:report.review_pairs.filter(r=>r.comparable_review_rows)}:null,
 N05_rows:countStatus(familyRows('meaning_rows')),baseline_understanding_rows:countStatus(familyRows('understanding_rows')),families_are_not_combined_scores:true,overall_accuracy:report?.overall_accuracy??'not_evaluated',overall_nonworsening:report?.overall_nonworsening??null,critical_error_count:report?.critical_error_count??null,unique_important_error_causes:report?.unique_important_error_causes??null,
 preservation,verified_transport_dispatches:transportCalls,original_unknown_call_count_not_replaced:true,cleanup:{roles:roleRows.length,owned_exit_and_close:roleRows.filter(r=>r.owned_exit_observed===true&&r.owned_close_observed===true).length,isolation_cleanup_passed:roleRows.filter(r=>r.cleanup_status==='passed').length,source_auth_unchanged:roleRows.filter(r=>r.source_auth_unchanged===true).length,complete_descendant_tree_claim:false},
 token_summary:tokens,cached_and_reasoning_are_subsets_not_additions:true,measured_charge:null,usage_unknown_is_not_zero:true,roles:roleRows,source_refs:[...sources.values()],no_model_calls_by_collection:true,automatic_retries:0,whole_execution_deadline_ms:null,budget_mode:'record_only',R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
for(const [p,v]of sources){const b=fs.readFileSync(p);assert.equal(hash(b),v.sha256);assert.equal(b.length,v.bytes);}
for(const [name,v]of [['terminal-preservation-v01.json',preservation],['terminal-result-v01.json',result]])fs.writeFileSync(path.join(H,name),JSON.stringify(v,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status,recorded_counts:recordedCounts,report_counts:result.report_counts,quality_counts:result.quality_counts,calls,stop_reason:result.stop_reason,preserved:preservation.files_checked,scheduling_decisions:scheduling.length,completed_responses:result.completed_transport_responses,failed_attempts:result.failed_transport_attempts,M1_complete:false}));
