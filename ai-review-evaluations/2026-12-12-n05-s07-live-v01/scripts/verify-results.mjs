// Read-only post-run audit. No CLI, transport, inference, retry, or mutation of run evidence.
import fs from 'node:fs';
import {join,resolve,relative} from 'node:path';
import {pathToFileURL} from 'node:url';
const HERE=resolve(import.meta.dirname,'..'),read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const run=read(join(HERE,'records/run-binding.json')),{ROOT,directory,options,binding}=run;
const imp=rel=>import(pathToFileURL(join(ROOT,'candidate',rel)));
const {candidateSnapshot}=await imp('evaluation/preflight.mjs');
const {readArtifact,jsonBytes}=await imp('src/artifacts.mjs');
const {loadLive18Plan,inspectPlanBytes}=await imp('controller-s07-live-v01/plan.mjs');
const {inspectLive18LocalProof}=await imp('controller-s07-live-v01/local-proof.mjs');
const {inspectLive18Environment}=await imp('controller-s07-live-v01/environment-proof.mjs');
const {inspectControllerEvidence,inspectControllerAccounting}=await imp('controller-s07-live-v01/semantic-evidence.mjs');
const {readBatch}=await imp('controller-s07-live-v01/evidence.mjs');
const analysis=read(join(HERE,'records/derived-analysis.json'));
const checks=[],observations=[],batches=[],probes=[];
const check=(name,ok,detail=null)=>checks.push({name,status:ok?'passed':'failed',detail});
const snapshot=candidateSnapshot();check('candidate_unchanged',snapshot.sha256===binding.candidate_sha256);
const plan=loadLive18Plan();inspectPlanBytes(plan);
const local=inspectLive18LocalProof(options.localCheckRef,snapshot.sha256);
check('versions_unchanged',plan.manifest.meaning_version==='N05-M07-MEANING-0.7'&&plan.manifest.other_policy_version==='N05-M07-OTHER-POLICY-0.4');
let expectedCount=0,actualDecisions=0,matches=0,priorComplete=true,closed=false;
for(const batch of plan.batches){
 const id=batch.batch_id,probeFile=join(HERE,'records',id+'-probe-summary.json'),batchFile=join(HERE,'records',id+'-batch-stdout.json');
 const attempted=fs.existsSync(join(HERE,'records',id+'-probe-started.json'));
 check(id+'_prior_batch_gate',!attempted||priorComplete);
 check(id+'_no_start_after_closed_gate',!attempted||!closed);
 if(!attempted){priorComplete=false;continue;}
 const probe=read(probeFile),probeRaw=read(join(HERE,'records',id+'-probe-stdout.json'));
 let component=null,proofStatus='not_available';
 if(probeRaw.component_result)component=JSON.parse(readArtifact(probeRaw.component_result,{roots:[ROOT]}));
 if(probe.status==='passed'){
  inspectLive18Environment(probe.environmentEvidenceRef,{...options,batchId:id,plan,codeHash:snapshot.sha256});proofStatus='passed';
  check(id+'_probe_zero_inference',probe.actual_model_calls===0&&probe.spawn_count===1);
 }
 probes.push({batch:id,status:probe.status,independent_proof:proofStatus,actual_model_calls:probe.actual_model_calls,spawn_count:probe.spawn_count,checks:component?.checks?.map(c=>({id:c.id,status:c.status}))??[],errors:component?.errors??probe.errors});
 if(!fs.existsSync(batchFile)){closed=true;priorComplete=false;continue;}
 check(id+'_probe_before_inference',probe.status==='passed'&&proofStatus==='passed');
 const result=read(batchFile),summary=read(join(HERE,'records',id+'-batch-summary.json'));
 const inspected=readBatch({directory,batch,plan,binding,executionMode:'live'});
 const valid=result.rows.filter(r=>r.status==='completed'&&r.validity==='passed').length;
 check(id+'_batch_summary_matches',summary.actual_model_calls===result.actual_model_calls&&summary.valid_rows===valid);
 check(id+'_completion_matches',inspected.complete===(result.status==='finished'&&result.validity==='passed'&&valid===6));
 let halted=false,knownCalls=0,unknownCalls=false;
 for(const row of result.rows){
  if(row.status==='not_run'){check(row.slot_id+'_not_run_zero',row.actual_model_calls===0);continue;}
  check(row.slot_id+'_no_start_after_invalid',!halted);
  const source=plan.base.sources.find(s=>s.source_id===row.source_id);
  const verified=inspectControllerEvidence({evidence:row.evidence,source,plan:plan.base,executionMode:'live'});
  check(row.slot_id+'_validation_reread',verified.status===row.validity);
  if(row.validity!=='passed'){halted=true;check(row.slot_id+'_not_adopted',row.assessment===null&&row.scoped_decisions===null);}
  let accounting=null,accountingError=null,raw=null,wire=null;
  if(row.evidence?.transport_record){
   try{accounting=inspectControllerAccounting({transportRef:row.evidence.transport_record,executionMode:'live'});wire=JSON.parse(readArtifact(row.evidence.transport_record,{roots:[ROOT]}));}
   catch(e){accountingError={status:e.status??'unavailable',message:e.message};}
  }
  if(accounting&&!accounting.terminal_unknown){knownCalls+=accounting.dispatch_count;check(row.slot_id+'_dispatch_count',row.actual_model_calls===accounting.dispatch_count);}
  else{unknownCalls=true;check(row.slot_id+'_unknown_count_not_zero',row.actual_model_calls===null);}
  if(row.evidence?.raw_response)try{raw=JSON.parse(readArtifact(row.evidence.raw_response,{roots:[ROOT]}));}catch{}
  const decisions=raw?.other_review?.decisions,expected=JSON.parse(readArtifact(source.expectedRef,{roots:[ROOT]}));
  const mismatches=[];
  if(Array.isArray(decisions)){
   expectedCount+=expected.decisions.length;actualDecisions+=decisions.length;
   for(const exp of expected.decisions){const actual=decisions.find(d=>d.candidate_id===exp.candidate_id);if(actual&&['route','target','exclusion_code'].every(k=>actual[k]===exp[k]))matches++;else mismatches.push({candidate_id:exp.candidate_id,expected:{route:exp.route,target:exp.target,exclusion_code:exp.exclusion_code},actual:actual?{route:actual.route,target:actual.target,exclusion_code:actual.exclusion_code}:null});}
  }
  const isolation=wire?.runtime_observation?.isolation;
  if(row.validity==='passed')check(row.slot_id+'_runtime_cleanup',isolation?.cleanup_status==='passed'&&isolation?.source_auth_unchanged===true);
  const rb=row.source_id==='D11-R3-B'&&raw?{proposal:raw.explicit_future_comparison_proposal?.status,transformation:raw.purposes?.transformation?.state,intent:raw.future_comparison_intent?.status,identity:raw.purposes?.physical_identity?.state,identity_blocks:raw.purposes?.physical_identity?.blocks_current,identity_scope:raw.purposes?.physical_identity?.scope,adopted:row.assessment!==null}:null;
  if(rb&&row.validity==='passed')check(row.slot_id+'_R3_B_protected',rb.proposal==='undetermined'&&rb.transformation==='preparation_only'&&rb.intent==='recognized'&&rb.identity==='open'&&rb.identity_blocks===false&&rb.identity_scope==='no_merge_no_delete');
  check(row.slot_id+'_no_whole_approval',!row.scoped_decisions||(row.scoped_decisions.whole_output_user_final==='not_run'&&row.scoped_decisions.whole_m07_user_final==='not_run'));
  observations.push({batch:id,source:row.source_id,slot:row.slot_id,status:row.status,validity:row.validity,independent_status:verified.status,relationship:verified.relationship_validation.status,policy:verified.policy_coverage.status,actual_model_calls:accounting&&!accounting.terminal_unknown?accounting.dispatch_count:null,accounting_error:accountingError,decision_count:decisions?.length??null,expected_count:Array.isArray(decisions)?expected.decisions.length:null,mismatched_candidates:mismatches,group_mismatches:verified.policy_coverage.group_mismatch_count??null,errors:verified.errors??[],diagnostics:verified.diagnostics??[],raw_sha256:row.evidence?.raw_response?.sha256??null,raw_path:row.evidence?.raw_response?relative(ROOT,row.evidence.raw_response.record_ref).replaceAll('\\','/'):null,applied_decisions:row.scoped_decisions?.applied_decision_ids??[],runtime_cleanup:isolation?.cleanup_status??'unavailable',source_auth_unchanged:isolation?.source_auth_unchanged??null,R3_B:rb});
 }
 check(id+'_call_total',result.actual_model_calls===(unknownCalls?null:knownCalls));
 batches.push({batch:id,status:result.status,validity:result.validity,actual_model_calls:result.actual_model_calls,valid,independent_complete:inspected.complete,independent_errors:inspected.errors});
 priorComplete=inspected.complete&&valid===6&&result.validity==='passed';if(!priorComplete)closed=true;
}
check('analysis_valid_count',analysis.valid===observations.filter(x=>x.status==='completed'&&x.validity==='passed').length);
const record={schema_version:'N05-S07-LIVE-READONLY-AUDIT-0.1',status:checks.every(c=>c.status==='passed')?'passed_read_only_audit':'failed_read_only_audit',checks,candidate_sha256:snapshot.sha256,local_proof_reverified_tests:local.raw.test_count,local_tests_rerun:0,probes,batches,observations,counts:{planned:18,valid:analysis.valid,failed:analysis.failed,unavailable:analysis.unavailable,not_run:analysis.not_run,actual_model_calls:analysis.actual_model_calls,complete_three_repeat_groups:analysis.complete_groups,consistent_structural_groups:analysis.consistent_structural_groups},expected_comparison:{scope:'fixed_development_expectation_not_semantic_accuracy',expected_decisions_observed:expectedCount,actual_decisions_observed:actualDecisions,matched_decisions:matches,mismatched_decisions:expectedCount-matches,derived_group_differences:observations.reduce((s,x)=>s+(x.group_mismatches??0),0)},approval_applied_observations:observations.reduce((s,x)=>s+x.applied_decisions.length,0),approval_expanded:false,user_final:'not_run',whole_m07_user_final:'not_run',R3_B_existing_approved_status:'unchanged',actual_model_calls_added_by_this_audit:0,automatic_retry:false,M1_complete:false};
fs.writeFileSync(join(HERE,'records/read-only-result-audit.json'),jsonBytes(record),{flag:'wx'});
console.log(JSON.stringify({status:record.status,checks:checks.length,failed_checks:checks.filter(c=>c.status!=='passed'),counts:record.counts,expected_comparison:record.expected_comparison,approval_applied_observations:record.approval_applied_observations}));
if(record.status!=='passed_read_only_audit')process.exitCode=1;
