import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {loadVerifiedEvidence, readBoundArtifact, referenceIdentity} from '../evidence.mjs';
import {deriveAdjudication} from '../adjudication.mjs';
import {inspectEvidence, buildAdoption, verifyAdoption, writeExclusiveJSON} from '../adoption.mjs';

const home = path.resolve(import.meta.dirname, '..');
const fixtures = path.join(home, 'proof/synthetic-fixtures');
fs.mkdirSync(fixtures, {recursive:true});
fs.writeFileSync(path.join(fixtures, 'fixture-provenance.json'), JSON.stringify({
  purpose:'TEST ONLY: synthetic candidate adoption records and cloned artifact bytes',
  production_adoption:false, root_owned_C6_adoption_created:false,
  source:'cloned verified evidence, same semantic validator and production APIs; no model simulation or runtime bypass',
  excluded_from_public_selection:true
},null,2)+'\n',{flag:'wx'});
const original = await loadVerifiedEvidence();
const copy = () => structuredClone(original);
const reject = change => {
  const b=copy(); change(b.documents, b);
  // This pure-data seam treats mutated observations as reconstructed too, so semantic
  // cases reach their own validator instead of only the saved-summary equality check.
  b.reconstructed=structuredClone(b.documents.summary);
  assert.throws(()=>deriveAdjudication(b));
};
const cli = (...args) => spawnSync(process.execPath, [path.join(home,'cli.mjs'), ...args], {encoding:'utf8'});
let fixtureAdoption;

test('verified actual18 yields a bounded retrospective adjudication', async () => {
  const result = await inspectEvidence();
  assert.equal(result.eligible_for_development_comparison,true);
  assert.deepEqual(result.counts,{planned_slots:18,valid_slots:18,stable_groups:6,approved_positions:9,
    historical_checks:27,historical_matched:24,historical_mismatched:3,scoped_user_adjudicated:3,unresolved:0,
    other_historical_positions:8,repetitions:3,automatic_retry:0});
  assert.equal(result.adjudicated_observations.length,3);
  assert.deepEqual(result.adjudicated_observations.map(x=>x.repeat),[1,2,3]);
});
test('original failure and raw guard signal remain distinct', () => {
  const result=deriveAdjudication(copy());
  assert.equal(result.original_trial_passed,false); assert.equal(result.retrospective,true);
  assert.equal(result.original_driver_flags.final_adoption,true);
  assert.equal(result.original_driver_flags.exact_approved_field_match,false);
  assert.equal(result.original_driver_flags.next_stage_ready,false);
  assert.equal(result.independent_accuracy_proof,false); assert.equal(result.M1_complete,false);
});
test('missing or unconfirmed current reply cannot adjudicate', () => {
  reject(d=>delete d.confirmation);
  for(const value of [false,null,'true']) reject(d=>d.confirmation.confirmed=value);
});
test('confirmation schema scope and policy are exact', () => {
  for(const key of ['schema_version','scope','policy_version','confirmation_id','status']) reject(d=>d.confirmation[key]='unsupported');
  reject(d=>d.overlay.policy_version='D07-MEANING-POLICY-0.4');
  reject(d=>d.overlay.schema_version='arbitrary');
});
test('confirmation source identities cannot be substituted', () => {
  for(const key of ['input','output','meaning_record','meaning_raw']) reject(d=>d.confirmation.source_refs[key]=d.historical.rows[1].source_refs[key]);
  reject(d=>d.confirmation.policy_source.sha256='0'.repeat(64));
  reject(d=>d.overlay.entries[0].input=d.historical.rows[1].source_refs.input);
  reject(d=>d.overlay.entries[0].output.bytes++);
});
test('confirmation action field and acknowledged value cannot change', () => {
  reject(d=>d.confirmation.first_action_id='ACT-0002');
  reject(d=>d.confirmation.fields[0].field='m07_assessment.future_comparison.intent');
  reject(d=>d.confirmation.fields[0].confirmed_value='explicit');
  reject(d=>d.overlay.entries[0].first_action_id='ACT-0002');
  reject(d=>d.overlay.entries[0].original_slot_id='D07-R2-candidate');
  reject(d=>d.overlay.entries[0].policy_specific_confirmed_value='undetermined');
});
test('extra duplicate or missing adjudication entries fail closed', () => {
  reject(d=>d.overlay.entries=[]);
  reject(d=>d.overlay.entries.push(structuredClone(d.overlay.entries[0])));
  reject(d=>{d.overlay.entries.push({...d.overlay.entries[0],field:'m07_assessment.future_comparison.intent'});d.overlay.entry_count=2;});
  reject(d=>d.confirmation.fields.push({...d.confirmation.fields[0]}));
  reject(d=>d.confirmation.confirmed_field_count=2);
});
test('historical expectations remain nine unchanged positions', () => {
  reject(d=>d.historical.rows[0].approved_field_expectations[1].confirmed_value='not_explicit');
  reject(d=>d.historical.rows[3].approved_field_expectations[0].confirmed_value='not_recognized');
  reject(d=>d.historical.rows[1].approved_field_expectations.push({...d.historical.rows[0].approved_field_expectations[0]}));
  reject(d=>d.overlay.entries[0].historical_value='not_explicit');
});
test('declared success or edited comparison totals cannot authorize', () => {
  reject(d=>d.summary.exact_approved_field_match=true);
  reject(d=>d.summary.next_stage_ready=true);
  reject(d=>d.summary.field_comparison_counts={expected:27,observed:27,matched:27,mismatched:0,not_evaluated:0});
  reject(d=>d.overlay.existing_trial_passed=true);
  reject(d=>d.confirmation.experiment_regraded_as_pass=true);
});
test('frozen schedule order membership and retry policy are enforced', () => {
  reject(d=>d.plan.slots.reverse());
  reject(d=>d.plan.slots.pop());
  reject(d=>d.plan.slots[1]=structuredClone(d.plan.slots[0]));
  reject(d=>d.summary.slots.reverse());
  reject(d=>d.plan.automatic_retry=1);
  reject(d=>d.plan.repetitions_per_identical_original=4);
});
test('invalid unavailable not-run simulated and unknown call slots reject', () => {
  for(const value of ['invalid','unavailable','not_run']) reject(d=>d.summary.slots[0].status=value);
  reject(d=>d.summary.execution_mode='simulation');
  reject(d=>d.summary.slots[0].simulated_model_calls=1);
  reject(d=>d.summary.slots[0].actual_model_calls=null);
  reject(d=>d.summary.actual_model_calls=17);
  reject(d=>d.summary.counts.valid=17);
});
test('all four fingerprints and six repeated groups must stay stable', () => {
  for(const key of ['requirement_stable','observed_stable','future_stable','verdicts_stable']) reject(d=>d.summary.repeat_stability[0][key]=false);
  reject(d=>d.summary.repeat_stability[0].valid_repeats=2);
  reject(d=>d.summary.repeat_stability[1]=structuredClone(d.summary.repeat_stability[0]));
  reject(d=>d.summary.slots[6].fingerprints.future.sha256='0'.repeat(64));
});
test('every historical field check is unique complete and source bound', () => {
  reject(d=>d.summary.field_checks.pop());
  reject(d=>d.summary.field_checks[1]=structuredClone(d.summary.field_checks[0]));
  reject(d=>d.summary.field_checks[0].field='m07_assessment.future_comparison.other');
  reject(d=>d.summary.field_checks[0].expected='not_explicit');
  reject(d=>d.summary.field_checks[0].input_sha256='0'.repeat(64));
});
test('another mismatch or a different observed proposal stays unresolved', () => {
  reject(d=>{d.summary.field_checks[0].actual='not_recognized';d.summary.field_checks[0].status='mismatch';});
  reject(d=>{d.summary.field_checks[1].actual='explicit';d.summary.slots[0].response.m07_assessment.future_comparison.proposal='explicit';});
});
test('U01 reason review binds six originals and all eighteen checkpoints', () => {
  reject(d=>d.root_review.rows.pop());
  reject(d=>d.root_review.rows[1]=structuredClone(d.root_review.rows[0]));
  reject(d=>d.root_review.rows[0].refs.input=d.root_review.rows[1].refs.input);
  reject(d=>d.root_review.rows[0].refs.observations[0]=d.root_review.rows[1].refs.observations[0]);
  reject(d=>d.root_review.rows[0].first_action_id='ACT-0002');
  reject(d=>d.root_review.review_kind='user_confirmation');
});
test('pending historical and current confirmation references cannot drift', () => {
  reject(d=>d.confirmation.question.sha256='0'.repeat(64));
  reject(d=>d.overlay.confirmation.sha256='0'.repeat(64));
  reject(d=>d.overlay.base_expectations.sha256='0'.repeat(64));
  reject(d=>d.pending.source_refs.input=d.historical.rows[1].source_refs.input);
  reject(d=>d.root_review.refs.prior_confirmation=d.root_review.refs.general_AA_confirmation);
});
test('completion index freeze plan graph and raw guard provenance are checked', () => {
  reject(d=>d.completion.summary=d.completion.index);
  reject(d=>d.index.freeze.sha256='0'.repeat(64));
  reject(d=>d.freeze.plan.bytes++);
  reject(d=>d.index.final_adoption=false);
  reject(d=>d.summary.final_adoption=false);
  reject(d=>d.index.preflight.status='failed');
});
test('C5 comparison must describe the same run original pairs and observations', () => {
  reject(d=>d.comparison.run='other/run');
  reject(d=>d.comparison.observations.pop());
  reject(d=>d.comparison.observations[1]=structuredClone(d.comparison.observations[0]));
  reject(d=>d.comparison.observations[0].checkpoint=d.comparison.observations[1].checkpoint);
  reject(d=>d.comparison.groups[0].new_observation_slots[0]='other');
});
test('approval expansion and invented final decisions fail at every layer', () => {
  for(const key of ['confirmation','overlay','historical','root_review','summary','plan','comparison']) {
    reject(d=>d[key].approval_expanded='false');
    reject(d=>d[key].M1_complete=true);
    reject(d=>d[key].user_final='confirmed');
    reject(d=>d[key].R3_B='approved');
  }
  for(const key of ['other_fields_confirmed_by_this_reply','full_report_confirmed','full156_authorized_by_this_reply']) reject(d=>d.confirmation[key]=true);
  reject(d=>d.overlay.independent_accuracy_proof=true);
});
test('implementation and source pin membership must match actual18 freeze', () => {
  reject(d=>d.driver_manifest.files[0].sha256='0'.repeat(64));
  reject(d=>d.policy_manifest.files.pop());
  reject(d=>d.driver_pins.files.pop());
  reject(d=>d.freeze.files.pop());
  reject(d=>d.freeze.files.push(structuredClone(d.freeze.files[0])));
});
test('artifact reader detects cloned file tamper and missing evidence', () => {
  const p=path.join(fixtures,'cloned-evidence.json');
  fs.writeFileSync(p,'{"test_only":true}\n',{flag:'wx'});
  const ref=referenceIdentity(p);
  assert.equal(readBoundArtifact(ref).toString(),' {"test_only":true}\n'.trimStart());
  fs.appendFileSync(p,' ');
  assert.throws(()=>readBoundArtifact(ref),/hash|SHA|bytes/i);
  assert.throws(()=>readBoundArtifact({...ref,record_ref:path.join(fixtures,'missing.json')}));
});
test('canonical workspace paths accept relative receipts and reject escape aliases', () => {
  const ref=original.refs.confirmation;
  assert.ok(readBoundArtifact(ref).length>0);
  const absolute=referenceIdentity(path.resolve(home,'../../../../..',ref.record_ref));
  assert.equal(absolute.sha256,ref.sha256);
  assert.throws(()=>readBoundArtifact({...ref,record_ref:'../../outside.json'}));
  assert.throws(()=>readBoundArtifact({...ref,record_ref:ref.record_ref.replace('/confirmation.json','/../policy05-r1-confirmation-v01/confirmation.json')}));
});
test('CLI inspection reads verified evidence without creating adoption', () => {
  const result=cli('inspect'); assert.equal(result.status,0,result.stderr);
  assert.equal(JSON.parse(result.stdout).counts.historical_matched,24);
  assert.equal(JSON.parse(result.stdout).original_trial_passed,false);
});
test('test-only candidate creation and production verification use the same path', async () => {
  fixtureAdoption=path.join(fixtures,'candidate-adoption.json');
  const result=cli('create','--output',fixtureAdoption);
  assert.equal(result.status,0,result.stderr);
  const checked=await verifyAdoption({adoptionPath:fixtureAdoption});
  assert.equal(checked.record.status,'adopted_for_development_comparison_after_scoped_adjudication');
  assert.deepEqual(checked.record,buildAdoption(deriveAdjudication(copy())));
});
test('CLI refuses overwrite relative missing-parent and unsupported arguments', () => {
  const before=fs.readFileSync(fixtureAdoption);
  for(const args of [['create','--output',fixtureAdoption],['create','--output','relative.json'],
    ['create','--output',path.join(fixtures,'missing/record.json')],['create','--bypass','true'],['inspect','extra']]) {
    const result=cli(...args); assert.notEqual(result.status,0);
  }
  assert.deepEqual(fs.readFileSync(fixtureAdoption),before);
});
test('post-create record count flag reference and extra-field edits reject', async () => {
  const base=JSON.parse(fs.readFileSync(fixtureAdoption));
  const mutations=[r=>r.evidence.counts.historical_matched=27,r=>r.evidence.original_trial_passed=true,
    r=>r.evidence.approval_expanded=true,r=>r.evidence.refs.confirmation.sha256='0'.repeat(64),r=>r.extra=true];
  for(let i=0;i<mutations.length;i++) {
    const record=structuredClone(base); mutations[i](record);
    const p=path.join(fixtures,`tampered-${i}.json`);writeExclusiveJSON({outputPath:p,value:record});
    await assert.rejects(verifyAdoption({adoptionPath:p}));
  }
});
test('post-create evidence changes fail rederivation and adoption remains immutable', async () => {
  const record=JSON.parse(fs.readFileSync(fixtureAdoption));
  reject(d=>d.confirmation.confirmed=false);
  reject(d=>d.summary.slots[0].response.m07_assessment.future_comparison.proposal='explicit');
  assert.deepEqual((await verifyAdoption({adoptionPath:fixtureAdoption})).record,record);
  await assert.rejects(verifyAdoption({adoptionPath:path.join(fixtures,'absent-adoption.json')}));
  await assert.rejects(verifyAdoption({adoptionPath:fixtureAdoption,evidence:original}));
});
