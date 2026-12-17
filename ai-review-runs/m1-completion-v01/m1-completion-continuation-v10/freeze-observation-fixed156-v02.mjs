// Freeze an explicit reviewed inventory; no runtime/auth/model process is launched.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),W=path.resolve(here,'../../..');
const R=path.join(W,'ai-review-implementations/m1-integration-v01/records/m1-v01');
const E=path.join(R,'wholeflow-observation-entrypoint-v02');
const read=p=>JSON.parse(fs.readFileSync(p)),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const files=new Map();
function add(p,pinned){
 const absolute=path.resolve(p),relative=path.relative(W,absolute).split(path.sep).join('/');
 assert.equal(relative.startsWith('../')||path.isAbsolute(relative),false);
 const raw=fs.readFileSync(absolute),ref={path:relative,sha256:sha(raw),bytes:raw.length};
 if(pinned){assert.equal(ref.sha256,pinned.sha256,p);assert.equal(ref.bytes,pinned.bytes,p);}
 if(files.has(relative))assert.deepEqual(files.get(relative),ref);
 files.set(relative,ref);return ref;
}
function descriptor(ref){add(ref.record_ref,ref);return read(ref.record_ref);}
const handoffRef=add(path.join(E,'handoff.json'),{sha256:'fc1647550ae7b0101261dce636944d2587c6bd13866c3b3ebccefecced1c19fa',bytes:11992});
const h=read(path.join(E,'handoff.json'));for(const ref of Object.values(h.refs))add(ref.record_ref,ref);
for(const p of h.production){add(p.current.record_ref,p.current);add(p.original.record_ref,p.original);}
const inventory=descriptor(h.refs.inventory),localPlan=descriptor(h.refs.final_plan),localResult=descriptor(h.refs.final_result);
assert.equal(localResult.status,'passed');assert.deepEqual(localResult.counts,{tests:58,suites:0,pass:58,fail:0,cancelled:0,skipped:0,todo:0});
assert.equal(inventory.files.length,966);assert.equal(localPlan.snapshots.length,347);
for(const ref of inventory.files)add(ref.record_ref,ref);
for(const row of localPlan.snapshots){add(row.source.record_ref,row.source);add(row.snapshot.record_ref,row.snapshot);}
const original=descriptor(h.refs.preservation_after);assert.equal(original.unchanged,true);assert.equal(original.compared,1662);
for(const ref of original.files)add(ref.record_ref,ref);
for(const ref of descriptor(h.refs.admission_refs).files)add(ref.record_ref,ref);
const specPath=path.join(here,'observation-entrypoint-spec-review-v02.json'),qualityPath=path.join(here,'observation-entrypoint-quality-review-v01.json');
const specRef=add(specPath,{sha256:'fe8360d6c48a3407fb6ddaf26b3961f7377e3137ab6bafd550b5f3992b1fdc88',bytes:17201});
const qualityRef=add(qualityPath,{sha256:'19d5915155198e93b3e637e51eeb20584d8cce4690119f678cb3b2688a62b439',bytes:94909});
const spec=read(specPath),quality=read(qualityPath);assert.equal(spec.status,'PASS');assert.deepEqual(spec.open_findings_count,{Critical:0,Important:0,Minor:0});assert.equal(quality.verdict,'APPROVED');assert.deepEqual(quality.findings,[]);
for(const name of ['observation-entrypoint-spec-review-v02.md','observation-entrypoint-quality-review-v01.md','check-entrypoint-root-proof-v02.mjs','observation-entrypoint-root-proof-readcheck-v02.json','observation-operator-helper-preparation-v01.json','observation-operator-helper-syntax-v01.json','observation-entrypoint-local-result-v01.md','observation-fixed156-plan-v01.md'])add(path.join(here,name));
const verification=add(path.join(here,'verify-observation-entrypoint-v01.mjs'),{sha256:'0f1b564c8340c6de90a5616cf436f77b735f26eb26bad11c6b5e85df81b57b3b',bytes:fs.statSync(path.join(here,'verify-observation-entrypoint-v01.mjs')).size});
const wrapper=add(path.join(here,'run-observation-fixed-stage-v01.py'),{sha256:'736b63b323b27c7212f6ab56269d6d6b7ea892ae70519bcb0ad273b969666ec2',bytes:fs.statSync(path.join(here,'run-observation-fixed-stage-v01.py')).size});
add(import.meta.filename);
const prepare=add(path.join(R,'prepare-observation-wholeflow-v02.mjs')),execute=add(path.join(R,'execute-observation-wholeflow-v02.mjs'));
const inputPath=path.join(R,'wholeflow-input-contract-v05/summary.json');add(inputPath);
const input=read(inputPath),plan=descriptor(input.input_contract_candidate);
assert.equal(input.input_contract_candidate.sha256,'a390b432b1659434ed4d23338bafc1c11202469b4ecd2c53961d5f88388e613e');
assert.equal(plan.cases.length,26);assert.equal(plan.schedule.length,156);assert.equal(input.R02_confirmations,4);
assert.equal(plan.preparation_only,true);assert.equal(plan.execution_authority,false);
const oldFreeze=read(path.join(here,'../m1-completion-continuation-v08/fixed156-v01/freeze.json'));
assert.deepEqual(plan.schedule,oldFreeze.schedule);
assert.equal(new Set(plan.schedule.map(s=>s.slot_id)).size,156);
const adoption=path.join(here,'../m1-completion-continuation-v06/meaning18-adjudicated-adoption-v01.json');add(adoption);
const actual=path.join(R,'wholeflow-observation-actual-v01');assert.equal(fs.existsSync(actual),false);
const commands={verify:['node',path.join(W,verification.path)],prepare:['node',path.join(W,prepare.path),'--meaning-adoption',path.resolve(adoption)],execute:['node',path.join(W,execute.path)]};
const freeze={schema_version:'M1-OBSERVATION-FIXED156-FREEZE-0.1',status:'frozen_before_actual_preparation',spec_review:'passed',quality_review:'passed',
 reviewed_verdicts:{spec:'PASS',quality:'APPROVED'},review_refs:{spec:specRef,quality:qualityRef},reviewed_result_sha256:h.refs.result.sha256,handoff:handoffRef,
 files:[...files.values()].sort((a,b)=>a.path.localeCompare(b.path)),commands,command_files:{verify:verification,prepare,execute},capture_wrapper:wrapper,
 execute_sha256:execute.sha256,next_plan_sha256:input.input_contract_candidate.sha256,actual_directory:path.relative(W,actual).split(path.sep).join('/'),
 planned_cases:26,planned_conversations:156,repetitions:3,arms:['candidate','baseline'],schedule:plan.schedule,
 budget_mode:'record_only',whole_execution_deadline_ms:null,automatic_retries:0,
 stop_rule:'Stop on transport/shape/missing-check/intermediate/F01/current-control/preservation failures. Trustworthy complete FINAL quality violation or undetermined remains a failed/undetermined observation and permits the next independent case only; product adoption and delivery remain blocked.',
 prior_observations_stitched:false,old_trial_regraded:false,user_execution_authority:'existing instruction: 1차목표까지 진행하자',
 scoped_confirmation_is_not_execution_or_full_output_approval:true,observation_completion_is_quality_pass:false,
 new_independent_data_and_AC_judgment_still_required:true,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
const directory=path.join(here,'observation-fixed156-v01');fs.mkdirSync(directory);
fs.writeFileSync(path.join(directory,'freeze.json'),JSON.stringify(freeze,null,2)+'\n',{flag:'wx'});
const summary={schema_version:freeze.schema_version,status:freeze.status,freeze_sha256:sha(fs.readFileSync(path.join(directory,'freeze.json'))),files:freeze.files.length,
 reviewed_verdicts:freeze.reviewed_verdicts,planned_cases:26,planned_conversations:156,repetitions:3,arms:freeze.arms,budget_mode:freeze.budget_mode,whole_execution_deadline_ms:null,automatic_retries:0,
 stop_rule:freeze.stop_rule,actual_directory:freeze.actual_directory,command_files:freeze.command_files,capture_wrapper:wrapper,source_manifest:h.refs.source_manifest,
 local_proof:h.refs.local_proof,actual_model_calls:0,actual_prepare_executed:false,actual_auth_reads:0,actual_probe_calls:0,prior_observations_stitched:false,old_trial_regraded:false,
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
fs.writeFileSync(path.join(directory,'summary.json'),JSON.stringify(summary,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(summary));
