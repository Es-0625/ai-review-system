import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {here,r,desc,decoded,read,save} from './dependencies.mjs';

const suite=read(join(here,'suite-freeze.json')),verification=read(join(here,'proof/verify-001/summary.json'));
assert.equal(verification.status,'passed');assert.equal(verification.exit_code,0);
assert.equal(verification.counts.tests,suite.expected_tests);assert.equal(verification.counts.pass,suite.expected_tests);
assert.equal(verification.counts.fail,0);assert.equal(verification.source_unchanged,true);
for(const ref of suite.local_sources) assert.deepEqual(desc(ref.record_ref),ref);
const before=read(join(here,'preservation-before.json')),after=before.files.map(ref=>desc(ref.record_ref));
assert.deepEqual(after,before.files);
save(join(here,'preservation-after.json'),{status:'passed',before:desc(join(here,'preservation-before.json')),
  file_count:after.length,files:after,unchanged:true,boundary:before.method,
  excluded:before.exclusions,new_whole_history_preservation_claim:false});
const m=read(join(here,'alignment-metadata.json'));
const references={metadata:desc(join(here,'alignment-metadata.json')),boundary:desc(join(here,'alignment-boundary.mjs')),
  base_plan:m.old_plan,next_plan:m.next_plan,base_summary:m.old_input_summary,next_summary:m.input_summary,
  plan_validation:m.plan_validation,parent_alignment:m.parent_alignment,P03_continuity:m.P03_continuity,
  dependencies:desc(join(here,'preservation-before.json')),preservation_after:desc(join(here,'preservation-after.json')),
  suite_freeze:desc(join(here,'suite-freeze.json')),red:desc(join(here,'proof/red-001/summary.json')),
  green:desc(join(here,'proof/green-002/summary.json')),verification:desc(join(here,'proof/verify-001/summary.json')),
  local_build_failure:desc(join(here,'build-failure-001.json')),local_build_continuation:desc(join(here,'build-continuation-001.json'))};
const result={schema_version:'M1-SCOPE-EXPECTATION-ALIGNMENT-RESULT-0.1',status:'local_implementation_verified_pending_independent_reviews',
  references,cases:m.cases,counts:{changed_cases:3,allowed_fields_per_case:3,unchanged_cases:23,cases:26,ordered_slots:156,
    original_expression_confirmations:4,red_expected_failures:3,green_tests:3,final_tests:verification.counts.tests,
    bounded_original_files:before.file_count,static_dependency_modules:before.static_module_count,
    final_before_after_files:verification.verified_file_count,local_build_failures:1,local_test_failures_beyond_expected_red:0},
  verification:{real_comparator:true,real_unchanged_inspectPlan:true,unchanged_parent_gate_called:true,
    current_session:'wholeflow-f01-session-proposal-v04/session.mjs',actual_makeRequest:'wholeflow-f01-meaning-proposal-v03/validator.mjs',
    same_old_new_model_requests_for:['D10','D13','P03'],scheduled_and_fallback_checked:true,
    mandatory_semantics_visible_to_model:[],expected_item_ids_maxItems:0,generation_material_unchanged:true},
  local_failure_record:'The initial artifact build incorrectly required absent v04 M1_complete. The failed source bytes were recovered and checked against pre-fix hashes. Continuation checked all seven already-written partial artifacts and wrote only missing v05/metadata files; no overwrite or actual-model retry.',
  earlier_green_record:'green-001 passed the three comparator tests but captured only originals and harness. green-002 followed the harness change to also freeze derived cases and metadata. Both records remain.',
  preservation_limit:'114 named original/dependency files were rehashed, including 47 statically followed modules. No recursive workspace, 64,336-reference or whole historical execution preservation claim.',
  fixture_usage:m.fixture_usage,historical_trial:{name:'wholeflow-baseline-contract-actual-v03',closed:true,planned:156,
    valid:21,invalid:1,not_run:134,actual_model_calls:102,automatic_retries:0,regraded:false,resumed:false},
  gaps:['Independent spec and quality reviews pending','No integration with a new execution entrypoint or overlay yet',
    'No new evaluation, model/auth/transport/probe, preparation or execution','D13/P03 fixtures are not actual observations or semantic approval',
    'Meaning accuracy and future output user confirmation remain unverified'],
  preparation_only:true,execution_authority:false,actual_model_calls:0,actual_probe_calls:0,actual_auth_calls:0,
  actual_transport_calls:0,real_prepare:false,semantic_accuracy_verified:false,no_new_user_confirmation:true,
  model_output_approval:false,user_final:'not_run',R3_B:'undetermined',approval_expanded:false,M1_complete:false};
save(join(here,'result.json'),result);
const lines=[
  '# Initial scope expectation alignment v01','',
  'D10, D13 and P03 now have checker-only initial scope expectations of `unclear`. Each derived case changes exactly the provenance scope and its scheduled/fallback STATE descriptions. SOURCE items, source messages, ledger/answers/events, hold reasons, zero-question expectations, remaining semantics, N05 and baseline expectations remain unchanged.','',
  'The v05 plan is derived from v04, retaining D02/P02, 23 untouched cases, all 26 cases and all 156 ordered slots. The v04 plan omits M1_complete; v05 preserves that exact field shape. Metadata, summary and result explicitly retain M1_complete=false. The summary preserves the complete v04 derivation as parent_derivation and links the prior plan, summary and D02 gate.','',
  'P03 continuity preserves the original quote “네 쌍의 표현 동등성만 확인”, user-message source, base D10, approved case P03 and all original limits. It binds the original/new case hashes and the three declared changes. The other three confirmation references, including P02 continuity, are unchanged. No new confirmation or model-output approval is created.','',
  `Verification: the real comparator RED failed as expected in 3/3 cases. GREEN passed 3/3. The final local suite passed ${verification.counts.tests}/${verification.counts.tests} with ordinary exit 0, empty stderr and no skips/cancellations. Tests call unchanged inspectPlan and the new fixed gate, which first calls the unchanged D02 gate. They reject missing/extra changes and expanded/tampered confirmations.`,
  '',
  'The no-oracle tests call real makeRequest from current meaning-v03 (used by session-v04), with identical local input/output/state and old/new checker contexts. Both request serializations are identical for each case, scheduled and fallback; mandatory_semantics stays empty and expected_item_ids has maxItems 0. The generation prompt and input sources remain unchanged.','',
  'Fixture limits: D10 reuses its unchanged historical raw output in an isolated local comparator. D13/P03 reuse those bytes as explicitly local counterfactual scope-only fixtures. The D13 reason_code mismatch remains visible. These are not their actual executions, full semantic correctness or user output approval.','',
  `Preservation: ${before.file_count} named original/dependency files, including ${before.static_module_count} statically followed modules, were rehashed unchanged. Final before/after evidence freezes ${verification.verified_file_count} total files. This is a bounded verification, not a new whole-workspace or 64,336-file historical proof.`,
  '',
  'One local build failure is preserved in build-failure-001.json and proof/build-001/. It required a field absent from v04. The corrected continuation verified all seven existing partial artifacts without rewriting them, then created the missing plan/summary/metadata. green-001 is retained; green-002 also freezes the derived artifacts after a harness coverage correction.','',
  '| Artifact | SHA-256 |','|---|---|',
  `| v04 base plan | ${m.old_plan.sha256} |`,`| v05 plan | ${m.next_plan.sha256} |`,
  `| Alignment metadata | ${references.metadata.sha256} |`,`| Fixed boundary | ${references.boundary.sha256} |`,
  `| P03 continuity | ${m.P03_continuity.sha256} |`,`| Final proof summary | ${references.verification.sha256} |`,
  `| Result | ${desc(join(here,'result.json')).sha256} |`,'',
  'Exact descriptors and all preserved hashes are in result.json, preservation-before.json, preservation-after.json, suite-freeze.json and artifact-manifest.json. TAP/stdout, stderr, command plans and before/after hashes are under proof/red-001, proof/green-001, proof/green-002 and proof/verify-001.','',
  'Independent spec/quality reviews and later wiring remain pending. The closed original trial remains 156 planned, 21 valid, 1 invalid, 134 not run, 102 calls, 0 retries. No actual model/auth/transport/probe/prepare/execute call occurred. R3_B=undetermined; user_final=not_run; approval_expanded=false; M1_complete=false.','',
  'Execution location: workspace root, Node.js v24.18.0. Builders and proof runners are write-once; existing proof directories must never be overwritten. A new local proof is warranted only after a new change or unresolved failure.','',
  '```powershell',
  "node 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-scope-expectation-alignment-v01/run-proof.mjs' verify verify-002",
  '```',''
];
fs.writeFileSync(join(here,'README.md'),lines.join('\n'),{flag:'wx'});
const manifestFiles=[...suite.local_sources,desc(join(here,'suite-freeze.json')),desc(join(here,'preservation-after.json')),
  desc(join(here,'result.json')),desc(join(here,'README.md'))];
for(const directory of ['red-001','green-001','green-002','verify-001']) for(const name of ['plan.json','before.json','after.json','stdout.tap','stderr.txt','summary.json']) manifestFiles.push(desc(join(here,'proof',directory,name)));
const unique=[...new Map(manifestFiles.map(ref=>[ref.record_ref,ref])).values()];
save(join(here,'artifact-manifest.json'),{scope:'New checker implementation and v05 exact artifacts; original dependencies are separately frozen in preservation-before.json',files:unique,file_count:unique.length,
  actual_model_calls:0,real_prepare:false,execution_authority:false,user_final:'not_run',R3_B:'undetermined',approval_expanded:false,M1_complete:false});
console.log(JSON.stringify({status:result.status,tests:verification.counts.tests,originals:before.file_count,final_files:verification.verified_file_count,
  result:desc(join(here,'result.json')),manifest:desc(join(here,'artifact-manifest.json')),readme:desc(join(here,'README.md'))}));
