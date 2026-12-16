/** Semantic layer: exact data can support one retrospective development decision only. */
import assert from 'node:assert/strict';
import path from 'node:path';
import {trustedMaterials,normalizedRef,RECORDS,RUN,relativePath,sha256} from './evidence.mjs';

const POLICY='D07-MEANING-POLICY-0.5';
const FIELD='m07_assessment.future_comparison.proposal';
const ORIGINAL='D07-R1-candidate';
const CONFIRMATION='POL05-R1-U01';
const eq=assert.deepEqual;
const refEq=(a,b,message)=>eq(normalizedRef(a),normalizedRef(b),message);
const unique=(rows,key,label)=>{
  assert.ok(Array.isArray(rows),label);
  const ids=rows.map(key);assert.equal(new Set(ids).size,ids.length,`Duplicate ${label}`);
};
const limits=value=>{
  assert.ok(value&&typeof value==='object','Missing bounded record');
  eq([value.R3_B,value.user_final,value.approval_expanded,value.M1_complete],['undetermined','not_run',false,false],'Approval scope expanded');
};
const fields=(v,names,expected)=>{for(const k of names)eq(v[k],expected,k);};
const valueAt=(response,field)=>field.split('.').reduce((v,k)=>v?.[k],response);
const refsEqual=(a,b)=>eq(a.map(normalizedRef),b.map(normalizedRef));

function inspectGraph(d,refs,identity) {
  refEq(d.completion.index,refs.index);refEq(d.completion.summary,refs.summary);
  refEq(d.index.freeze,refs.freeze);refEq(d.summary.freeze,refs.freeze);refEq(d.freeze.plan,refs.plan);
  for(const k of ['approval','subjects'])refEq(d.plan[k],refs[k]);
  refEq(d.plan.expectations,refs.historical);
  eq(d.freeze.schema_version,'D07-DRIVER-FREEZE-0.1');eq(d.freeze.execution_mode,'live');
  unique(d.freeze.files,r=>normalizedRef(r).record_ref,'frozen files');
  refsEqual(d.freeze.files,identity.frozen_files);
  const frozen=new Map(d.freeze.files.map(r=>[normalizedRef(r).record_ref,normalizedRef(r)]));
  for(const [key,version] of [['policy_manifest','d07-meaning-policy-v05'],['driver_manifest','d07-meaning-driver-v06']]) {
    eq(d[key].files,identity.implementation_files[key],'Implementation manifest identity changed');
    unique(d[key].files,r=>r.path,'implementation source');
    for(const row of d[key].files) {
      const r=normalizedRef({record_ref:path.join(RECORDS,version,row.path),sha256:row.sha256,bytes:row.bytes});
      eq(frozen.get(r.record_ref),r,'Implementation file absent from exact freeze');
    }
  }
  for(const key of ['policy_pins','driver_pins']) {
    eq(d[key].files,identity.pinned_files[key],'Source pin membership changed');
    const r=normalizedRef(refs[key]);eq(frozen.get(r.record_ref),r,'Source pin manifest absent from freeze');
    for(const row of d[key].files)eq(frozen.get(normalizedRef(row).record_ref),normalizedRef(row),'Pinned source absent from freeze');
  }
  eq(d.index.final_adoption,true,'Original guard signal changed');
  eq(d.index.stop_reason,null);eq(d.index.initialization_failures,[]);
  eq(d.index.preflight.status,'passed');eq(d.index.execution_mode,'live');
  eq(d.summary.final_adoption,true,'Preserve raw final guard signal');
  eq(d.summary.stop_reason,null);eq(d.summary.initialization_failures,[]);
  eq(d.summary.next_stage_ready,false);eq(d.summary.exact_approved_field_match,false);
}

function inspectRun(d,identity) {
  const p=d.plan,s=d.summary;
  eq(p.schema_version,'D07-MEANING-DRIVER-0.6');eq(s.schema_version,p.schema_version);
  eq(p.policy_version,POLICY);eq(p.execution_mode,'live');eq(s.execution_mode,'live');
  eq(s.status,'completed_observations_pending_root_review');
  eq([p.planned_slots,p.unique_originals,p.repetitions_per_identical_original,p.automatic_retry],[18,6,3,0]);
  fields(p,['automatic_resume','new_report_generation','expected_answers_visible_to_model'],false);
  eq(p.slots,identity.schedule,'Frozen exact schedule changed');
  eq(s.counts,{planned:18,attempted:18,valid:18,invalid:0,unavailable:0,not_run:0});
  eq([s.actual_model_calls,s.known_actual_model_calls,s.simulated_model_calls,s.known_simulated_model_calls,s.automatic_retry],[18,18,0,0,0]);
  eq(s.unknown_actual_call_slots,[]);eq(s.unknown_simulated_call_slots,[]);eq(s.unique_threads,18);
  eq(s.slots.length,18);eq(d.index.checkpoints.length,18);
  unique(s.slots,r=>r.slot_id,'observation slot');unique(p.originals,r=>r.original_slot_id,'original');
  eq(p.originals.length,6);eq(s.slots.map(r=>r.slot_id),p.slots.map(r=>r.slot_id));
  eq(p.originals.map(r=>r.original_slot_id),identity.originals.map(r=>r.slot_id));
  for(const [i,slot] of s.slots.entries()) {
    const planned=p.slots[i],original=identity.originals.find(r=>r.slot_id===slot.original_slot_id);
    for(const k of ['slot_id','original_slot_id','repeat','sequence','arm','first_action_id'])eq(slot[k],planned[k],`Observation ${k}`);
    eq(slot.first_action_id,original.first_action_id);
    refEq(slot.original_input,original.source_refs.input);refEq(slot.original_output,original.source_refs.output);
    refEq(slot.checkpoint,d.index.checkpoints[i]);
    eq([slot.status,slot.attempted,slot.actual_model_calls,slot.simulated_model_calls,slot.failure],['valid',true,1,0,null]);
    eq(slot.structural_validation.status,'passed');eq(slot.structural_validation.policy_version,POLICY);
    eq(slot.response.m07_assessment.action_id,'ACT-0001');limits(slot);
    fields(slot,['new_judge_output_is_user_confirmed','whole_m07_approved','automatic_full_156_start'],false);
    for(const fingerprint of Object.values(slot.fingerprints))eq(fingerprint.sha256,sha256(Buffer.from(JSON.stringify(fingerprint.values,null,2)+'\n')),'Fingerprint values/hash mismatch');
  }
  eq(s.repeat_stability.length,6);unique(s.repeat_stability,g=>g.original_slot_id,'repeat group');
  for(const original of identity.originals) {
    const group=s.repeat_stability.find(g=>g.original_slot_id===original.slot_id),slots=s.slots.filter(x=>x.original_slot_id===original.slot_id);
    assert.ok(group,'Missing original repeat group');eq(slots.map(x=>x.repeat),[1,2,3]);
    eq(group.valid_repeats,3);eq(group.slot_ids,slots.map(x=>x.slot_id));
    eq(group.input_sha256,original.source_refs.input.sha256);eq(group.output_sha256,original.source_refs.output.sha256);
    for(const key of ['requirement','observed','future','verdicts']) {
      eq(group[key+'_stable'],true);eq(new Set(slots.map(x=>x.fingerprints[key].sha256)).size,1,'Unstable fingerprint');
    }
  }
}

function inspectApprovals(d,refs,identity) {
  const h=d.historical,c=d.confirmation,o=d.overlay,q=d.pending;
  eq(h.schema_version,'D07-SCOPED-EXPECTATION-OVERLAY-0.2');eq(h.scope,'exact_six_original_input_output_pairs_only');
  eq(h.checker_side_only,true);eq(h.supply_approved_answers_to_model,false);
  eq(h.rows.map(r=>Object.fromEntries(Object.keys(identity.originals[0]).map(k=>[k,r[k]]))),identity.originals,'Historical positions changed');
  eq([h.unique_approved_field_positions,h.comparisons_for_six_originals_times_three],[9,27]);
  eq(c.schema_version,'M1-POLICY05-SCOPED-MEANING-CONFIRMATION-0.1');
  eq(c.status,'confirmed_by_user');eq(c.confirmation_id,CONFIRMATION);eq(c.confirmed,true);
  eq(c.source,'explicit_current_conversation_user_reply_to_POL05_R1_U01');
  eq(c.user_response,'정책0.5에서 이 한 필드만 not_explicit으로 확인 (권고)');
  eq(c.scope,'only_this_exact_original_first_actions_proposal_field_under_policy05');
  eq([c.original_slot_id,c.first_action_id,c.policy_version],[ORIGINAL,'ACT-0001',POLICY]);
  eq(c.fields,[{field:FIELD,confirmed_value:'not_explicit'}]);eq(c.confirmed_field_count,1);
  eq(c.historical_confirmation,{id:'D07-U03',value:'undetermined',preserved:true});
  fields(c,['historical_expectations_changed','experiment_regraded_as_pass','other_fields_confirmed_by_this_reply','full_report_confirmed','full156_authorized_by_this_reply'],false);
  const original=identity.originals.find(r=>r.slot_id===ORIGINAL);
  eq(Object.keys(c.source_refs).sort(),Object.keys(original.source_refs).sort());
  for(const k of Object.keys(original.source_refs))refEq(c.source_refs[k],original.source_refs[k]);
  const policyRef=d.policy_manifest.files.find(f=>f.path==='policy.mjs');
  refEq(c.policy_source,{record_ref:path.join(RECORDS,'d07-meaning-policy-v05/policy.mjs'),sha256:policyRef.sha256,bytes:policyRef.bytes});
  refEq(c.question,refs.pending);
  eq(o.schema_version,'M1-POLICY-SCOPED-EXPECTATION-OVERLAY-0.1');
  eq(o.scope,'retrospective_scoped_user_adjudication_for_future_development_adoption_only');
  eq(o.policy_version,POLICY);refEq(o.policy_source,c.policy_source);refEq(o.confirmation,refs.confirmation);refEq(o.base_expectations,refs.historical);
  eq(o.entry_count,1);eq(o.entries.length,1);
  const e=o.entries[0];
  eq(Object.keys(e).sort(),['original_slot_id','first_action_id','input','output','field','historical_value','policy_specific_confirmed_value','confirmation_id'].sort());
  eq([e.original_slot_id,e.first_action_id,e.field,e.historical_value,e.policy_specific_confirmed_value,e.confirmation_id],[ORIGINAL,'ACT-0001',FIELD,'undetermined','not_explicit',CONFIRMATION]);
  refEq(e.input,c.source_refs.input);refEq(e.output,c.source_refs.output);
  fields(o,['pre_registered_for_existing_trial','existing_trial_passed','independent_accuracy_proof'],false);
  eq(o.existing_trial_expected_results_unchanged,true);
  eq(q.schema_version,'M1-POLICY05-R1-PROPOSAL-MEANING-REVIEW-0.1');
  eq(q.status,'pending_user_meaning_confirmation');eq(q.confirmation_id,CONFIRMATION);
  eq([q.original_slot_id,q.first_action_id,q.field],[ORIGINAL,'ACT-0001',FIELD]);
  eq(q.historical_confirmation.id,'D07-U03');eq(q.historical_confirmation.value,'undetermined');refEq(q.historical_confirmation.source,refs.historical);
  eq(q.current_policy.version,POLICY);refEq(q.current_policy.source,c.policy_source);refEq(q.current_policy.general_AA_confirmation,refs.general_AA);
  for(const k of Object.keys(original.source_refs))refEq(q.source_refs[k],original.source_refs[k]);
  const slots=d.summary.slots.filter(s=>s.original_slot_id===ORIGINAL);
  eq(q.observations.length,3);
  for(const [i,row] of q.observations.entries()) {
    eq([row.slot_id,row.repeat],[slots[i].slot_id,slots[i].repeat]);refEq(row.checkpoint,slots[i].checkpoint);
    eq(row.future_comparison,slots[i].response.m07_assessment.future_comparison);
  }
  eq(q.confirmed,false);eq(q.user_response,null);
}

function inspectSourceReview(d,refs,identity) {
  const review=d.root_review,c=d.comparison,s=d.summary;
  eq(review.schema_version,'M1-D07-U01-ROOT-REASON-REVIEW-0.3');
  eq(review.status,'consistent_with_existing_U01_scope');
  eq(review.review_kind,'AI_source_comparison_of_existing_scoped_user_permission');
  eq(review.scope,'existing_U01_permission_for_six_exact_original_first_action_proposals_only');
  eq([review.reviewed_originals,review.reviewed_observations],[6,18]);
  fields(review,['not_user_confirmation_of_new_judgments','not_whole_M07_or_report_approval','historical_U03_expectations_unchanged'],true);
  for(const [key,role] of Object.entries({comparison:'comparison',approved_scope:'historical',prior_confirmation:'prior_confirmation',general_AA_confirmation:'general_AA',pending_new_scoped_interpretation:'pending'}))refEq(review.refs[key],refs[role]);
  eq(review.rows.length,6);unique(review.rows,r=>r.original_slot_id,'U01 original');
  for(const original of identity.originals) {
    const row=review.rows.find(x=>x.original_slot_id===original.slot_id),slots=s.slots.filter(x=>x.original_slot_id===original.slot_id);
    assert.ok(row,'Missing U01 reviewed original');
    eq([row.first_action_id,row.existing_confirmation,row.status,row.reviewed_observations],['ACT-0001','D07-U01','consistent_with_existing_U01_scope',3]);
    assert.ok(typeof row.source_comparison_note==='string'&&row.source_comparison_note.length>0,'Missing bounded source comparison');
    refEq(row.refs.input,original.source_refs.input);refEq(row.refs.output,original.source_refs.output);
    refsEqual(row.refs.observations,slots.map(x=>x.checkpoint));
  }
  eq(c.schema_version,'M1-D07-MEANING18-COMPARISON-0.3');eq(c.run,relativePath(RUN));
  for(const k of ['index','summary','permission_evidence'])refEq(c.source_completion[k],d.completion[k]);
  eq(c.counts,s.counts);eq(c.actual_model_calls,18);eq(c.automatic_retry,0);
  eq(c.named_field_comparisons,{planned:27,observed:27,matched:24,mismatch:3,not_evaluated:0});
  eq(c.exact_approved_field_match,false);eq(c.driver_next_stage_ready,false);
  eq(c.observations.length,18);eq(c.groups.length,6);
  unique(c.observations,x=>x.slot_id,'C5 observation');unique(c.groups,x=>x.original_slot_id,'C5 original');
  for(const [i,observation] of c.observations.entries()) {
    const slot=s.slots[i];
    for(const k of ['slot_id','original_slot_id','repeat','arm','status','actual_model_calls','failure','fingerprints','structural_validation'])eq(observation[k],slot[k],`C5 ${k}`);
    for(const k of ['original_input','original_output','checkpoint','raw_output'])refEq(observation[k],slot[k]);
    eq(observation.assessment,slot.response.m07_assessment);
    eq(observation.field_checks,slot.scoped_comparison.field_checks);
  }
  for(const group of c.groups) {
    const slots=s.slots.filter(x=>x.original_slot_id===group.original_slot_id);
    eq(group.new_observation_slots,slots.map(x=>x.slot_id));
    eq(group.stability,s.repeat_stability.find(x=>x.original_slot_id===group.original_slot_id));
  }
}

function inspectFieldChecks(d,identity) {
  const s=d.summary,positions=new Map();
  for(const original of identity.originals)for(const field of original.approved_field_expectations)positions.set(original.slot_id+':'+field.field,{original,field});
  eq(positions.size,9);eq(s.field_checks.length,27);
  unique(s.field_checks,c=>c.slot_id+':'+c.field,'field comparison');
  const counts={matched:0,mismatched:0},adjudicated=[];
  for(const slot of s.slots) {
    const expected=[...positions.values()].filter(x=>x.original.slot_id===slot.original_slot_id);
    const checks=s.field_checks.filter(x=>x.slot_id===slot.slot_id);
    eq(checks.length,expected.length);
    for(const {original,field} of expected) {
      const check=checks.find(x=>x.field===field.field);assert.ok(check,'Missing named field check');
      eq([check.original_slot_id,check.repeat,check.arm,check.first_action_id,check.input_sha256,check.output_sha256],
        [slot.original_slot_id,slot.repeat,slot.arm,slot.first_action_id,original.source_refs.input.sha256,original.source_refs.output.sha256]);
      eq(check.confirmation_id,field.confirmation_id);eq(check.expected,field.confirmed_value);
      eq(check.actual,valueAt(slot.response,field.field),'Field check differs from observed judgment');
      const matched=check.actual===check.expected;eq(check.status,matched?'matched':'mismatch');
      counts[matched?'matched':'mismatched']++;
      if(!matched) {
        eq([check.original_slot_id,check.field,check.expected,check.actual],[ORIGINAL,FIELD,'undetermined','not_explicit'],'Unaccounted historical mismatch');
        adjudicated.push({slot_id:check.slot_id,repeat:check.repeat,field:check.field,historical_expected:check.expected,
          observed:check.actual,confirmation_id:CONFIRMATION,checkpoint:normalizedRef(slot.checkpoint)});
      }
    }
  }
  eq(counts,{matched:24,mismatched:3});eq(adjudicated.map(x=>x.repeat),[1,2,3]);
  eq(s.field_comparison_counts,{expected:27,observed:27,matched:24,mismatched:3,not_evaluated:0});
  return adjudicated;
}

export function deriveAdjudication(bundle) {
  const {manifest,identities}=trustedMaterials(),d=bundle.documents,refs=bundle.refs;
  assert.ok(d&&refs,'Verified evidence bundle required');
  eq(refs,manifest.roles,'Evidence identities differ from fixed checker manifest');
  for(const key of ['plan','summary','index','freeze','historical','confirmation','overlay','pending','root_review','comparison'])limits(d[key]);
  eq(bundle.reconstructed,d.summary,'Summary reconstruction mismatch');
  fields(bundle,['frozen_sources_reverified','driver_guards_reverified','policy_and_driver_proof_reverified'],true);
  inspectGraph(d,refs,identities);inspectRun(d,identities);inspectApprovals(d,refs,identities);
  inspectSourceReview(d,refs,identities);const adjudicated=inspectFieldChecks(d,identities);
  return {
    schema_version:'M1-D07-SCOPED-ADJUDICATION-EVIDENCE-0.1',
    status:'eligible_after_scoped_retrospective_user_adjudication',eligible_for_development_comparison:true,
    scope:'policy05_for_next_fixed_development_comparison_only_not_user_final_or_M1',policy_version:POLICY,
    actual_run_directory:relativePath(RUN),confirmation_id:CONFIRMATION,
    original_trial_passed:false,original_criterion:'27_of_27_historical_field_checks_match',retrospective:true,
    pre_registered_success:false,independent_accuracy_proof:false,
    original_driver_flags:{final_adoption:true,exact_approved_field_match:false,next_stage_ready:false},
    raw_final_adoption_interpretation:'final_guard_source_binding_signal_not_original_27_of_27_semantic_pass',
    counts:{planned_slots:18,valid_slots:18,stable_groups:6,approved_positions:9,historical_checks:27,
      historical_matched:24,historical_mismatched:3,scoped_user_adjudicated:3,unresolved:0,
      other_historical_positions:8,repetitions:3,automatic_retry:0},
    adjudicated_observations:adjudicated,other_fields_confirmed_by_current_reply:false,
    whole_m07_approved:false,automatic_full_156_start:false,
    U01_review_kind:'AI_source_comparison_of_existing_scoped_user_permission',
    refs,gate_source_manifest:bundle.source_manifest,gate_dependency_manifest:bundle.dependency_manifest,
    gate_identities:bundle.identities,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false
  };
}
