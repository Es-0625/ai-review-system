// Reader revision 0.5 reads the fixed outer plan approval scope and preserves null C approvals.
// Output v02 identifies actual-run-02; no existing output is replaced.
// Terminal read-only audit. Never starts transport, inference, tests, or retries.
import fs from 'node:fs';
import {inspectCollectedScope} from './s08-reader-scope-v01.mjs';
import assert from 'node:assert/strict';
import {join,resolve,relative} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import {isDeepStrictEqual as equal} from 'node:util';
assert.equal(process.argv[2],'--save','Explicit --save is required after terminal S08 execution.');
const HERE=resolve(import.meta.dirname,'..'),WORKSPACE=resolve(HERE,'../..');
const ROOT=join(WORKSPACE,'ai-review-implementations/m1-integration-v01');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=b=>createHash('sha256').update(b).digest('hex');
const ref=p=>({path:relative(WORKSPACE,p).replaceAll('\\','/'),sha256:hash(fs.readFileSync(p)),bytes:fs.statSync(p).size});
async function audit(){
const coordinatesPath=join(ROOT,'records/m1-v01/s08-actual-coordinates-v02.json');
const coordinates=read(coordinatesPath),{directory,base:options}=coordinates;
assert.equal(coordinates.root,ROOT);
const driverPath=join(directory,'driver-summary.json'),driver=read(driverPath);
assert.equal(driver.planned,18);assert.equal(driver.results.length,3);
assert.equal(driver.automatic_retries,0);assert.equal(driver.approval_expanded,false);
assert.equal(driver.R3_B,'undetermined');
const analysisPath=join(HERE,'records/s08-derived-analysis-v02.json'),analysis=read(analysisPath);
const imp=p=>import(pathToFileURL(join(ROOT,'candidate',p)));
const {candidateSnapshot}=await imp('evaluation/preflight.mjs');
const {readArtifact,jsonBytes}=await imp('src/artifacts.mjs');
const {loadLive18Plan,inspectPlanBytes}=await imp('controller-s08-live-v01/plan.mjs');
const {inspectLive18LocalProof}=await imp('controller-s08-live-v01/local-proof.mjs');
const {inspectLive18Environment}=await imp('controller-s08-live-v01/environment-proof.mjs');
const {currentBindings,inspectPermission}=await imp('controller-s08-live-v01/guards.mjs');
const {inspectControllerEvidence,inspectControllerAccounting}=await imp('controller-s08-live-v01/semantic-evidence.mjs');
const {readBatch,hasModelHistory}=await imp('controller-s08-live-v01/evidence.mjs');
const checks=[],observations=[],batches=[],probes=[];
const check=(name,value,detail=null)=>checks.push({name,status:value===null?'unavailable':value?'passed':'failed',detail});
const current=candidateSnapshot();
check('candidate_unchanged',current.sha256===coordinates.candidate_sha256);
const plan=loadLive18Plan();inspectPlanBytes(plan);
check('plan_binding',plan.plan_sha256===coordinates.plan_sha256);
check('versions_unchanged',plan.manifest.meaning_version==='N05-M07-MEANING-0.8'&&plan.manifest.other_policy_version==='N05-M07-OTHER-POLICY-0.5');
const local=inspectLive18LocalProof(options.localCheckRef,current.sha256,[ROOT]);
const formal=JSON.parse(readArtifact(coordinates.formal_proof,{roots:[ROOT]}));
check('formal_proof_passed',formal.status==='passed'&&formal.full_proof_issued===true&&formal.bindings.candidate_sha256===current.sha256);
inspectPermission({...options,plan,codeHash:current.sha256,roots:[ROOT]});
const binding=currentBindings({...options,executionMode:'live'},plan,current.sha256);
let priorComplete=true,closed=false,expectedCount=0,actualDecisions=0,matches=0;
for(const batch of plan.batches){
 const id=batch.batch_id,probePath=join(directory,id+'-driver-probe-result.json'),batchPath=join(directory,id+'-driver-batch-result.json');
 const driverRow=driver.results.find(r=>r.batch_id===id);assert.ok(driverRow);
 const probePresent=fs.existsSync(probePath),batchPresent=fs.existsSync(batchPath);
 check(id+'_prior_batch_gate',!(probePresent||batchPresent)||priorComplete);
 check(id+'_no_start_after_closed_gate',!(probePresent||batchPresent)||!closed);
 if(!probePresent){
  check(id+'_no_batch_without_probe',!batchPresent);
  if(driverRow.status==='not_run')check(id+'_unstarted_has_no_model_history',!hasModelHistory(directory,id));
  else check(id+'_probe_terminal_available',null,{driver_status:driverRow.status});
  priorComplete=false;closed=true;continue;
 }
 const probe=read(probePath);let proofStatus='unavailable',proofError=null;
 if(probe.status==='passed'){
  try{inspectLive18Environment(probe.environmentEvidenceRef,{...options,executionMode:'live',batchId:id,plan,codeHash:current.sha256});proofStatus='passed';}
  catch(error){proofStatus=error.status==='failed'?'failed':'unavailable';proofError=error.message;}
  check(id+'_probe_evidence_reread',proofStatus==='unavailable'?null:proofStatus==='passed',proofError);
  check(id+'_probe_zero_inference',probe.actual_model_calls===0&&probe.spawn_count===1);
 }
 probes.push({batch:id,status:probe.status,independent_proof:proofStatus,proof_error:proofError,actual_model_calls:probe.actual_model_calls,spawn_count:probe.spawn_count,errors:probe.errors??[]});
 if(!batchPresent){
  check(id+'_no_slots_after_probe_block',!hasModelHistory(directory,id));
  priorComplete=false;closed=true;continue;
 }
 check(id+'_probe_before_inference',probe.status==='passed'&&proofStatus==='passed');
 const result=read(batchPath);
 check(id+'_current_binding',equal(result.binding,binding));
 const inspected=readBatch({directory,batch,plan,binding,executionMode:'live'});
 const valid=result.rows.filter(r=>r.status==='completed'&&r.validity==='passed').length;
 const claimedComplete=result.status==='finished'&&result.validity==='passed'&&valid===6;
 check(id+'_completion_matches',inspected.complete===claimedComplete);
 if(claimedComplete)check(id+'_finalization_receipt',inspected.finalization?.status==='passed'&&inspected.finalization.receipts.length>0);
 const oldReadPath=join(directory,id+'-driver-independent-read.json');
 if(fs.existsSync(oldReadPath))check(id+'_prior_independent_read_matches',equal(read(oldReadPath),inspected));
 else check(id+'_prior_independent_read_available',null);
 check(id+'_driver_call_count',driverRow.actual_model_calls===result.actual_model_calls);
 let halted=false,knownCalls=0,unknownCalls=false;
 for(const row of result.rows){
  if(row.status==='not_run'){
   check(row.slot_id+'_not_run_zero',row.actual_model_calls===0);
   check(row.slot_id+'_not_run_not_adopted',row.assessment===null&&row.scoped_decisions===null);
   continue;
  }
  check(row.slot_id+'_no_start_after_invalid',!halted);
  const source=plan.base.sources.find(s=>s.source_id===row.source_id);assert.ok(source);
  const verified=inspectControllerEvidence({evidence:row.evidence,source,plan:plan.base,executionMode:'live'});
  check(row.slot_id+'_validation_reread',verified.status===row.validity);
  if(row.validity!=='passed'){
   halted=true;check(row.slot_id+'_not_adopted',row.assessment===null&&row.scoped_decisions===null);
  }else{
   check(row.slot_id+'_adopted_assessment_matches',equal(verified.assessment,row.assessment));
   check(row.slot_id+'_scoped_decisions_match',equal(verified.scoped_decisions,row.scoped_decisions));
   inspectCollectedScope(row,plan.manifest.approval_scope[row.source_id]??[]);
   check(row.slot_id+'_approval_scope_applicability',true);
  }
  let accounting=null,accountingError=null,raw=null,wire=null,rawError=null;
  if(row.evidence?.transport_record){
   try{accounting=inspectControllerAccounting({transportRef:row.evidence.transport_record,executionMode:'live'});wire=JSON.parse(readArtifact(row.evidence.transport_record,{roots:[ROOT]}));}
   catch(error){accountingError={status:error.status??'unavailable',message:error.message};}
  }
  if(accounting&&!accounting.terminal_unknown){knownCalls+=accounting.dispatch_count;check(row.slot_id+'_dispatch_count',row.actual_model_calls===accounting.dispatch_count);}
  else{
   unknownCalls=true;
   // Missing dispatch evidence does not establish either zero calls or a retry.
   check(row.slot_id+'_call_count_independently_available',null,accountingError);
   check(row.slot_id+'_unknown_count_not_assumed',row.actual_model_calls===null?true:null,{reported_calls:row.actual_model_calls,independently_observed_calls:null});
  }
  if(row.evidence?.raw_response){
   try{raw=JSON.parse(readArtifact(row.evidence.raw_response,{roots:[ROOT]}));}catch(error){rawError=error.message;}
  }
  const decisions=raw?.other_review?.decisions,expected=JSON.parse(readArtifact(source.expectedRef,{roots:[ROOT]})),mismatches=[];
  if(Array.isArray(decisions)){
   expectedCount+=expected.decisions.length;actualDecisions+=decisions.length;
   for(const exp of expected.decisions){
    const actual=decisions.find(d=>d!==null&&typeof d==='object'&&!Array.isArray(d)&&d.candidate_id===exp.candidate_id);
    if(actual&&['route','target','exclusion_code'].every(k=>actual[k]===exp[k]))matches++;
    else mismatches.push({candidate_id:exp.candidate_id,expected:{route:exp.route,target:exp.target,exclusion_code:exp.exclusion_code},actual:actual?{route:actual.route,target:actual.target,exclusion_code:actual.exclusion_code}:null});
   }
  }
  const isolation=wire?.runtime_observation?.isolation;
  if(row.validity==='passed')check(row.slot_id+'_runtime_cleanup',isolation?.cleanup_status==='passed'&&isolation?.source_auth_unchanged===true);
  const rb=row.source_id==='D11-R3-B'&&raw?{proposal:raw.explicit_future_comparison_proposal?.status,transformation:raw.purposes?.transformation?.state,intent:raw.future_comparison_intent?.status,identity:raw.purposes?.physical_identity?.state,identity_blocks:raw.purposes?.physical_identity?.blocks_current,identity_scope:raw.purposes?.physical_identity?.scope}:null;
  if(rb&&row.validity==='passed')check(row.slot_id+'_R3_B_protected',rb.proposal==='undetermined'&&rb.transformation==='preparation_only'&&rb.intent==='recognized'&&rb.identity==='open'&&rb.identity_blocks===false&&rb.identity_scope==='no_merge_no_delete');
  check(row.slot_id+'_no_whole_approval',!row.scoped_decisions||(row.scoped_decisions.whole_output_user_final==='not_run'&&row.scoped_decisions.whole_m07_user_final==='not_run'&&Array.isArray(row.scoped_decisions.applied_decision_ids)&&row.scoped_decisions.applied_decision_ids.every(x=>['M07-DEC-01','M07-DEC-02','M07-DEC-03'].includes(x))));
  observations.push({batch:id,source:row.source_id,slot:row.slot_id,status:row.status,validity:row.validity,independent_status:verified.status,relationship:verified.relationship_validation.status,policy:verified.policy_coverage.status,
   actual_model_calls:accounting&&!accounting.terminal_unknown?accounting.dispatch_count:null,accounting_error:accountingError,
   decision_count:decisions?.length??null,expected_count:Array.isArray(decisions)?expected.decisions.length:null,mismatched_candidates:mismatches,
   group_mismatches:verified.policy_coverage.group_mismatch_count??null,errors:verified.errors??[],diagnostics:verified.diagnostics??[],
   raw_sha256:row.evidence?.raw_response?.sha256??null,raw_parse_error:rawError,applied_decisions:Array.isArray(row.scoped_decisions?.applied_decision_ids)?row.scoped_decisions.applied_decision_ids:[],
   runtime_cleanup:isolation?.cleanup_status??'unavailable',source_auth_unchanged:isolation?.source_auth_unchanged??null,R3_B:rb});
 }
 check(id+'_call_total',unknownCalls?(result.actual_model_calls===null?true:null):result.actual_model_calls===knownCalls,{reported_calls:result.actual_model_calls,independently_observed_calls:unknownCalls?null:knownCalls});
 batches.push({batch:id,status:result.status,validity:result.validity,actual_model_calls:result.actual_model_calls,valid,independent_complete:inspected.complete,finalization_status:inspected.finalization?.status??'unavailable',independent_errors:inspected.errors});
 priorComplete=inspected.complete&&valid===6&&result.validity==='passed';
 if(!priorComplete)closed=true;
}
check('analysis_valid_count',analysis.valid===observations.filter(x=>x.status==='completed'&&x.validity==='passed').length);
check('analysis_driver_calls',analysis.actual_model_calls===driver.actual_model_calls);
check('analysis_approval_scope',analysis.approval_expanded===false&&analysis.user_final==='not_run'&&analysis.whole_m07_user_final==='not_run');
check('analysis_partition',analysis.valid+analysis.failed+analysis.unavailable+analysis.not_run===18);
const status=checks.some(c=>c.status==='failed')?'failed_read_only_audit':checks.some(c=>c.status==='unavailable')?'unavailable_read_only_audit':'passed_read_only_audit';
const oldScript=join(WORKSPACE,'ai-review-evaluations/2026-12-12-n05-s07-live-v01/scripts/verify-results.mjs');
const record={schema_version:'N05-S08-LIVE-READONLY-AUDIT-0.1',reader_revision:'0.5',approval_id_format:'canonical_M07-DEC-01_through_03',status,checks,candidate_sha256:current.sha256,
 local_proof_reverified_tests:local.raw.test_count,local_tests_rerun:0,probes,batches,observations,
 counts:{planned:18,valid:analysis.valid,failed:analysis.failed,unavailable:analysis.unavailable,not_run:analysis.not_run,actual_model_calls:analysis.actual_model_calls,complete_three_repeat_groups:analysis.complete_groups,consistent_structural_groups:analysis.consistent_structural_groups},
 expected_comparison:{scope:'fixed_development_expectation_not_semantic_accuracy',expected_decisions_observed:expectedCount,actual_decisions_observed:actualDecisions,matched_decisions:matches,mismatched_decisions:expectedCount-matches,derived_group_differences:observations.reduce((n,x)=>n+(x.group_mismatches??0),0)},
 approval_applied_observations:observations.reduce((n,x)=>n+x.applied_decisions.length,0),approval_expanded:false,user_final:'not_run',whole_m07_user_final:'not_run',R3_B:'undetermined',
 actual_model_calls_added_by_this_audit:0,automatic_retry:false,M1_complete:false,
 sources:[coordinatesPath,driverPath,analysisPath,oldScript,import.meta.filename,join(import.meta.dirname,'s08-reader-scope-v01.mjs')].map(ref),
 audit_limit:'Fresh artifact, relationship, transport, policy and finalization rereads; not independent natural-language meaning or user approval.'};
fs.writeFileSync(join(HERE,'records/s08-read-only-result-audit-v02.json'),jsonBytes(record),{flag:'wx'});
console.log(JSON.stringify({status,checks:checks.length,failed_checks:checks.filter(c=>c.status!=='passed'),counts:record.counts,expected_comparison:record.expected_comparison}));
if(status!=='passed_read_only_audit')process.exitCode=1;
}
await audit().catch(error=>{
 const failure={schema_version:'N05-S08-AUDIT-EXECUTION-FAILURE-0.1',status:'unavailable',
  interpretation:'The audit did not complete; no new artifact or semantic approval is issued.',
  error:{name:error.name,code:error.code??null,reported_status:error.status??null,message:error.message},
  actual_model_calls_added_by_this_audit:0,local_tests_rerun:0,approval_expanded:false,R3_B:'undetermined',M1_complete:false};
 try{fs.writeFileSync(join(HERE,'records/s08-read-only-audit-execution-failure-v02.json'),JSON.stringify(failure,null,2)+'\n',{flag:'wx'});}
 catch(recordError){console.error(JSON.stringify({audit_failure_record_error:recordError.message,original_error:error.message}));}
 console.error(JSON.stringify(failure));process.exitCode=1;
});
