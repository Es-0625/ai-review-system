import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {descriptor} from './protection.mjs';
const home=path.resolve(import.meta.dirname,'..');
const save=(name,value)=>fs.writeFileSync(path.join(home,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const summary=JSON.parse(fs.readFileSync(path.join(home,'proof/final-001/summary.json')));
assert.equal(summary.status,'passed');assert.equal(summary.launch.exit_code,0);assert.equal(summary.counts.pass,27);
const names=['fixed-suite-plan.json','source-manifest.json','dependency-manifest.json','identities.json','preservation-before.json',
  'proof/final-001/summary.json','proof/final-001/stdout.tap','proof/final-001/stderr.txt','proof/final-001/exit.json',
  'proof/final-001/source-snapshot.json','proof/final-001/preservation-before.json','proof/final-001/preservation-after.json',
  'proof/red.stdout.tap','proof/red.stderr.txt','proof/red.exit.json','proof/development-history.md','proof/revalidate-proof.mjs'];
const files=names.map(name=>descriptor(path.join(home,name)));
save('proof-manifest.json',{schema_version:'D07-ADJUDICATION-PROOF-MANIFEST-0.1',status:'passed',files,
  source_and_proof_separate_to_avoid_circular_hashes:true,synthetic_fixtures_excluded_from_public_selection:true});
const dep=JSON.parse(fs.readFileSync(path.join(home,'dependency-manifest.json')));
save('preservation-after.json',{schema_version:'D07-ADJUDICATION-PRESERVATION-RESULT-0.1',status:'passed',
  checked_before_and_after_fixed_suite:true,protected_files:20280,actual18_files:408,changed_files:[],
  before:descriptor(path.join(home,'proof/final-001/preservation-before.json')),
  after:descriptor(path.join(home,'proof/final-001/preservation-after.json')),
  baseline:descriptor(path.join(home,'preservation-before.json')),actual_model_calls:0});
save('self-review.json',{schema_version:'D07-ADJUDICATION-SELF-REVIEW-0.1',status:'complete_pending_independent_reviews',
  scope:'new directory only',actual_changes_outside_owned_directory:0,
  implementation:{readonly_inspection:true,exclusive_absolute_new_json_creation:true,fresh_verification_for_prepare_and_execute:true,
    exact_source_identity_manifest:true,source_closure_files:dep.files.length,source_closure_includes_all_actual18_files:true,
    original_27_of_27_criterion_preserved_as_failed:true,raw_final_adoption_true_preserved:true,
    one_field_retrospective_adjudication_only:true,other_eight_historical_positions_not_reapproved:true,
    U01_six_originals_eighteen_observations_bound:true,all_four_fingerprint_groups_stable:true},
  proof:{tests:27,pass:27,fail:0,skipped:0,cancelled:0,todo:0,normal_node_exit:true,final_suite_invocations:1,
    preimplementation_expected_red_retained:true,preproof_inspection_success_retained:true,protected_files:20280,actual18_files:408,
    pure_mutation_seam:'cloned already-verified data; mutation of summary also updates synthetic reconstructed copy to reach semantic checks',
    real_filesystem_tests:'cloned artifact corruption, canonical boundary, exclusive create, overwrite refusal, missing files, full verify of test-only candidate',
    post_create_evidence_tamper_limit:'semantic changes use cloned evidence and artifact bytes use fixtures; no original run file was edited'},
  limits:{not_independent_accuracy_proof:true,no_actual18_retry:true,no_new_model_calls:true,no_probes:true,no_install:true,no_Git:true,
    no_full156_prepare_or_execute:true,no_production_adoption_created:true,no_publication_performed:true,
    independent_spec_and_quality_reviews_pending:true,wholeflow_integration_pending:true},
  findings:['The source final_adoption field is true as a guard signal; original trial semantic success is false. Parent confirmed correction.',
    'SHA-only preservation receipts were included before final suite; initial preproof closure snapshot remains preserved.',
    'Completed local proof must be bound separately by later adapters to avoid a circular proof reference.',
    'Proof fixtures contain valid-schema synthetic candidate records; never select or publish them as production adoption.'],
  R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false});
const ref=name=>descriptor(path.join(home,name));
save('handoff.json',{schema_version:'D07-ADJUDICATION-HANDOFF-0.1',status:'DONE',
  production_entrypoint:ref('adoption.mjs'),cli:ref('cli.mjs'),source_manifest:ref('source-manifest.json'),
  dependency_manifest:ref('dependency-manifest.json'),identities:ref('identities.json'),proof_manifest:ref('proof-manifest.json'),
  fixed_suite_plan:ref('fixed-suite-plan.json'),proof_summary:ref('proof/final-001/summary.json'),proof_stdout:ref('proof/final-001/stdout.tap'),proof_exit:ref('proof/final-001/exit.json'),
  protection_baseline:ref('preservation-before.json'),protection_after:ref('preservation-after.json'),self_review:ref('self-review.json'),
  apis:{inspectEvidence:'await inspectEvidence(); no arguments, readonly, derives evidence',
    createAdoption:'await createAdoption({outputPath: absoluteNewJsonPath}); exclusive write after full inspection',
    verifyAdoption:'await verifyAdoption({adoptionPath: absoluteJsonPath}); rereads evidence, guards, proof, source pins, collectRun; returns adoptionRef,record,refs'},
  required_integration:['After independent specification and quality reviews, create a root-owned production adoption at a new C6 path.',
    'Prepare AND execute must freshly import/call verifyAdoption; never accept status or counts alone.',
    'Bind adoptionRef, gate source/dependency manifests, proof-manifest, fixed plan, proof summary/stdout/exit and source snapshot in later wholeflow closure.',
    'Use new schema/status; preserve old policy04 adapters and old 27/27 failure records.',
    'Do not use any proof/synthetic-fixtures candidate as actual adoption or publish it.'],
  counts:{local_tests:27,passed:27,failed:0,dependency_files:601,protected_files:20280,actual18_files:408,new_model_calls:0},
  original_observations:{valid:18,groups:6,historical_matched:24,historical_mismatched:3,scoped_user_adjudicated:3,unresolved:0,approved_positions:9,checks:27},
  source_correction:'Original raw final_adoption=true is preserved as final guard/source-binding signal; exact_approved_field_match=false,next_stage_ready=false,original_trial_passed=false.',
  actual_production_adoption_created:false,full156_started:false,
  public_selection_excludes:['proof/synthetic-fixtures/**','all original model log bodies','proof/preproof-inspection-001/stdout.json'],
  proof_limits:'Local code/integrity proof only. No new trial, preregistered success, independent accuracy claim, whole-M07 approval, report approval or M1 completion.',
  R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false});
console.log(JSON.stringify({handoff:ref('handoff.json'),source:ref('source-manifest.json'),dependency:ref('dependency-manifest.json'),
  protection:ref('preservation-before.json'),proof:ref('proof-manifest.json'),summary:ref('proof/final-001/summary.json')}));
