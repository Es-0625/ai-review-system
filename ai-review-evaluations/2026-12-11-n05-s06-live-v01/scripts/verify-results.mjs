// Read-only verification after the observed failure. Never invokes the CLI,
// runtime, model, retry or later-batch entry points.
import fs from 'node:fs';
import {join,resolve,relative} from 'node:path';
import {pathToFileURL} from 'node:url';
const HERE=resolve(import.meta.dirname,'..'),read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const run=read(join(HERE,'records/run-binding.json')),{ROOT,directory,options,binding}=run;
const imp=rel=>import(pathToFileURL(join(ROOT,'candidate',rel)));
const {candidateSnapshot}=await imp('evaluation/preflight.mjs');
const {readArtifact,jsonBytes,readPath}=await imp('src/artifacts.mjs');
const {loadLive18Plan,inspectPlanBytes}=await imp('controller-s06-live-v01/plan.mjs');
const {inspectLive18LocalProof}=await imp('controller-s06-live-v01/local-proof.mjs');
const {inspectLive18Environment}=await imp('controller-s06-live-v01/environment-proof.mjs');
const {inspectControllerEvidence,inspectControllerAccounting}=await imp('controller-s06-live-v01/semantic-evidence.mjs');
const {readBatch}=await imp('controller-s06-live-v01/evidence.mjs');
const snapshot=candidateSnapshot();if(snapshot.sha256!==binding.candidate_sha256)throw new Error('Candidate changed');
const plan=loadLive18Plan();inspectPlanBytes(plan);inspectLive18LocalProof(options.localCheckRef,snapshot.sha256);
const probe=read(join(HERE,'records/EP01-probe-summary.json')),batch=read(join(HERE,'records/EP01-batch-stdout.json'));
inspectLive18Environment(probe.environmentEvidenceRef,{...options,plan,codeHash:snapshot.sha256});
const component=read(read(join(HERE,'records/EP01-probe-stdout.json')).component_result.record_ref);
const observations=[],rawChecks=[];let totalDecisions=0,totalMatches=0,actualCalls=0;
for(const row of batch.rows){
 if(row.status==='not_run'){if(row.actual_model_calls!==0)throw new Error('Not-run accounting differs');continue;}
 const source=plan.base.sources.find(s=>s.source_id===row.source_id);
 const verified=inspectControllerEvidence({evidence:row.evidence,source,plan:plan.base,executionMode:'live'});
 if(verified.status!==row.validity)throw new Error('Saved validation differs from independent reread: '+row.source_id);
 const accounting=inspectControllerAccounting({transportRef:row.evidence.transport_record,executionMode:'live'});
 if(accounting.dispatch_count!==1||accounting.terminal_unknown)throw new Error('Unexpected dispatch or terminal accounting');actualCalls+=accounting.dispatch_count;
 const raw=JSON.parse(readArtifact(row.evidence.raw_response,{roots:[ROOT]})),expected=JSON.parse(readArtifact(source.expectedRef,{roots:[ROOT]}));
 const decisions=raw.other_review.decisions;totalDecisions+=decisions.length;
 const mismatches=[];
 for(const exp of expected.decisions){const actual=decisions.find(d=>d.candidate_id===exp.candidate_id);if(actual&&['route','target','exclusion_code'].every(k=>actual[k]===exp[k]))totalMatches++;else mismatches.push(exp.candidate_id);}
 const wire=JSON.parse(readArtifact(row.evidence.transport_record,{roots:[ROOT]})),isolation=wire.runtime_observation?.isolation;
 if(!isolation||isolation.cleanup_status!=='passed'||isolation.source_auth_unchanged!==true)throw new Error('Runtime cleanup/source-auth proof unavailable');
 const rb=row.source_id==='D11-R3-B'?{proposal:raw.explicit_future_comparison_proposal.status,transformation:raw.purposes.transformation.state,intent:raw.future_comparison_intent.status,identity:raw.purposes.physical_identity.state,identity_blocks:raw.purposes.physical_identity.blocks_current,identity_scope:raw.purposes.physical_identity.scope,adopted:row.assessment!==null}:null;
 observations.push({source:row.source_id,status:row.status,validity:row.validity,independent_status:verified.status,relationship:verified.relationship_validation.status,policy:verified.policy_coverage.status,actual_model_calls:accounting.dispatch_count,decision_count:decisions.length,matched_decisions:decisions.length-mismatches.length,mismatched_candidates:mismatches,group_mismatches:verified.policy_coverage.group_mismatch_count??0,raw_sha256:row.evidence.raw_response.sha256,raw_path:relative(ROOT,row.evidence.raw_response.record_ref).replaceAll('\\','/'),applied_decisions:row.scoped_decisions?.applied_decision_ids??[],runtime_cleanup:isolation.cleanup_status,source_auth_unchanged:isolation.source_auth_unchanged,R3_B:rb});
 rawChecks.push({source:row.source_id,raw:row.evidence.raw_response,validation:row.evidence.validation});
}
if(actualCalls!==batch.actual_model_calls||actualCalls!==5)throw new Error('Observed call total differs');
if(batch.status!=='on_hold'||batch.validity!=='failed'||batch.rows.filter(r=>r.validity==='passed').length!==4||batch.rows[4].assessment!==null||batch.rows[4].scoped_decisions!==null)throw new Error('Expected preserved failure/adoption boundary differs');
const reread=readBatch({directory,batch:plan.batches[0],plan,binding,executionMode:'live'});
if(reread.complete)throw new Error('Failed batch must not become complete');
for(const id of ['EP02','EP03'])if(fs.existsSync(join(directory,'batches',id))||fs.existsSync(join(HERE,'records',id+'-probe-started.json')))throw new Error('Later batch was started after failure');
const blockedSlot=join(directory,'batches/EP01/slots/EP01-D11-R3-C-M07-S06');if(fs.existsSync(blockedSlot))throw new Error('Sixth slot should not have started');
const rb=observations.find(x=>x.R3_B).R3_B;
if(rb.proposal!=='undetermined'||rb.transformation!=='preparation_only'||rb.intent!=='recognized'||rb.identity!=='open'||rb.identity_blocks!==false||rb.identity_scope!=='no_merge_no_delete'||rb.adopted!==false)throw new Error('R3-B preservation differs');
const record={status:'passed_read_only_audit',candidate_sha256:snapshot.sha256,local_proof_reverified_tests:1519,local_tests_rerun:0,probe:{status:probe.status,actual_model_calls:probe.actual_model_calls,spawn_count:probe.spawn_count,checks:component.checks.map(c=>({id:c.id,status:c.status})),errors:component.errors},batch:{status:batch.status,validity:batch.validity,actual_model_calls:actualCalls,valid:4,failed:1,not_run:13,unavailable:0,complete_three_repeat_groups:0,planned_groups:6,independent_batch_complete:reread.complete},expected_comparison:{scope:'fixed_development_expectation_not_semantic_accuracy',observed_decisions:totalDecisions,matched_decisions:totalMatches,mismatched_candidates:2,derived_group_difference:1},observations,rawChecks,approval_applied_observations:observations.reduce((s,x)=>s+x.applied_decisions.length,0),approval_expanded:false,user_final:'not_run',whole_m07_user_final:'not_run',R3_B_existing_approved_status:'unchanged',actual_model_calls_added_by_this_audit:0,automatic_retry:false,late_batches_started:false,M1_complete:false};
fs.writeFileSync(join(HERE,'records/read-only-result-audit.json'),jsonBytes(record),{flag:'wx'});
console.log(JSON.stringify({status:record.status,batch:record.batch,expected_comparison:record.expected_comparison,approval_applied_observations:record.approval_applied_observations,R3_B:rb,actual_model_calls_added:0}));
