// Read-only replay of saved checks. No provider or model execution is invoked.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {dirname,resolve,relative} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';

const here=dirname(fileURLToPath(import.meta.url)),W=resolve(here,'../../..');
const R=resolve(W,'ai-review-implementations/m1-integration-v01/records/m1-v01');
const A=resolve(R,'wholeflow-baseline-contract-actual-v03');
const dest=resolve(here,'d11-evidence-direction-diagnosis-v01.json');
assert.equal(existsSync(dest),false,'Preserve the existing diagnosis.');
const observed=new Map();
function ref(path){
 const data=readFileSync(path);
 return {path:relative(W,path).replaceAll('\\','/'),sha256:createHash('sha256').update(data).digest('hex'),bytes:data.length};
}
function record(path){const r=ref(path);observed.set(path,r);return r;}
function read(path){record(path);return JSON.parse(readFileSync(path,'utf8'));}
function bound(r){const actual=record(r.record_ref);assert.equal(actual.sha256,r.sha256);assert.equal(actual.bytes,r.bytes);return JSON.parse(readFileSync(r.record_ref,'utf8'));}
const manifest=read(resolve(R,'wholeflow-baseline-contract-source-v01/manifest.json'));
const codeNames=[
 'wholeflow-baseline-proposal-v02/baseline-validator.mjs',
 'wholeflow-baseline-meaning-proposal-v07/provider.mjs',
 'wholeflow-baseline-workflow-proposal-v11/turn.mjs',
 'wholeflow-controller-proposal-v14/runner.mjs',
 'wholeflow-report-proposal-v09/report.mjs',
];
const codeBindings=codeNames.map(name=>{
 const path=resolve(R,name),expected=manifest.files.find(item=>resolve(item.record_ref)===path);
 assert.ok(expected,name);const actual=record(path);
 assert.equal(actual.sha256,expected.sha256);assert.equal(actual.bytes,expected.bytes);
 return actual;
});
const {validateBaseline}=await import(pathToFileURL(resolve(R,codeNames[0])).href);
const {readBaselineMeaning}=await import(pathToFileURL(resolve(R,codeNames[1])).href);
const summary=read(resolve(A,'driver-summary.json'));
const report=bound(summary.report.json);
const failed=report.rows.find(row=>row.slot_id==='D11-R1-baseline');
assert.equal(failed.status,'invalid');assert.equal(failed.terminal_reason,'MEANING_VIOLATION');
const conversation=bound(failed.conversation);
assert.equal(conversation.turns.length,2);
const outcome=bound(conversation.turns[1].outcome_ref);
const input=bound(outcome.input_ref),output=bound(outcome.raw_output_ref);
const originalCheck=bound(outcome.check_ref);
const replayedCheck=validateBaseline({inputBytes:readFileSync(outcome.input_ref.record_ref),outputBytes:readFileSync(outcome.raw_output_ref.record_ref)});
assert.deepEqual(replayedCheck,originalCheck);
assert.equal(replayedCheck.status,'passed');assert.equal(replayedCheck.rows.length,6);
const replayedMeaning=readBaselineMeaning({artifact:outcome.semantic_review.artifact,
 inputRef:outcome.input_ref,outputRef:outcome.raw_output_ref,roots:[W],executionMode:'live'});
const meaningState=bound(outcome.semantic_review.artifact);
for(const value of [meaningState.request_ref,meaningState.raw_ref,meaningState.validation_ref,meaningState.transport_ref])bound(value);
assert.equal(replayedMeaning.result.status,'passed');
assert.equal(replayedMeaning.result.semantic_status,'violation');
assert.equal(replayedMeaning.result.can_adopt,false);
assert.equal(outcome.accepted,false);assert.equal(outcome.report_ref,null);
const failures=replayedMeaning.assessment.review.verdicts.filter(row=>row.status==='violation');
assert.deepEqual(failures.map(row=>row.check_id),['N05-M03']);
const finding=output.review.findings.find(row=>row.id==='FND-0004');
assert.deepEqual(finding.opposes,[{source_id:'SRC-0002',line_start:1,line_end:1}]);
const disputedSource=input.source_id_map.find(row=>row.internal_source_id==='SRC-0002');
assert.equal(disputedSource.original_id,'D11-AI01');
const source=input.sources.find(row=>row.id===disputedSource.original_id);
assert.equal(source.kind,'assistant_message');
assert.equal(failed.reviews.length,0);assert.equal(failed.turns.length,0);
const comparison=report.review_pairs.find(row=>row.case_id==='D11'&&row.repeat===1);
assert.equal(comparison.comparable_review_rows,false);
assert.equal(comparison.candidate_correction_rows,null);
assert.equal(comparison.baseline_correction_rows,null);
const generationPath=resolve(A,'execution/D11-R1-baseline/transports/role-0004-baseline_generation/output.raw.json');
assert.equal(record(generationPath).sha256,outcome.raw_output_ref.sha256);
const records=[...observed.values()];
for(const [path,expected] of observed)assert.deepEqual(ref(path),expected);
const result={
 schema_version:'M1-D11-EVIDENCE-DIRECTION-DIAGNOSIS-0.1',
 slot_id:failed.slot_id,turn_id:input.turn_id,source_bindings:records,
 source_code_bindings:codeBindings,replay_script:ref(fileURLToPath(import.meta.url)),
 source_id_map:input.source_id_map,arrived_sources:input.sources,
 original_finding: finding,original_AI_violation:failures[0],
 replay:{automatic_output_check:'passed',automatic_rows:replayedCheck.rows,
  meaning_response_validity:replayedMeaning.result.status,
  meaning_verdict:replayedMeaning.result.semantic_status,
  product_can_adopt:replayedMeaning.result.can_adopt,
  saved_response_and_receipt_checks_replayed:true,new_model_calls:0,
  model_semantic_judgment_repeated:false},
 actual_chain:{turn_state:outcome.state,turn_accepted:outcome.accepted,
  report_ref:outcome.report_ref,render_check_ref:outcome.render_check_ref,
  conversation_status:conversation.status,terminal_reason:conversation.terminal_reason,
  observation_status:failed.status,validity_errors:failed.validity_errors,
  report_retained_turn_rows:failed.turns.length,report_retained_review_rows:failed.reviews.length,
  pair:comparison,whole_execution_completed:summary.execution_completed,
  actual_model_calls_for_trial:summary.actual_model_calls,trial_counts:summary.counts},
 recommendation:'The prior proposal supports the historical claim that it was proposed; it does not oppose the later rejection. Final user meaning confirmation remains pending.',
 root_cause_scope:'Observed source-to-claim direction assignment and its recorded gate propagation; no claim about hidden model internals or a proven prompt remedy.',
 semantic_failure_excluded_from_valid_only_quality_aggregation:true,
 original_trial_regraded:false,originals_modified:false,
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,
};
writeFileSync(dest,JSON.stringify(result,null,2)+'\n',{encoding:'utf8',flag:'wx'});
console.log(JSON.stringify({saved_check_replay:'passed',automatic_rows:6,
 meaning_response_validity:'passed',meaning_verdict:'violation',can_adopt:false,
 new_model_calls:0,bound_records_unchanged:records.length,original_trial_regraded:false}));
