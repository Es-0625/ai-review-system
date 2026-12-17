import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),workspace=path.resolve(here,'../../..');
const directory=path.join(workspace,'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-integration-v01');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const descriptor=p=>{const b=fs.readFileSync(p);return {record_ref:path.resolve(p),sha256:hash(b),bytes:b.length};};
function checked(ref){const b=fs.readFileSync(ref.record_ref);assert.equal(hash(b),ref.sha256,ref.record_ref);assert.equal(b.length,ref.bytes,ref.record_ref);return b;}
const parse=ref=>JSON.parse(checked(ref));
const handoffRef=descriptor(path.join(directory,'handoff.json'));
assert.equal(handoffRef.sha256,'93b03e8eafbc23e2cb9b42f365c88f174c56ae857ee99b3f23b2cba8e2ee13cb');
const handoff=parse(handoffRef);for(const ref of Object.values(handoff.refs))checked(ref);
const integration=parse(handoff.refs.integration_result),readcheck=parse(handoff.refs.final_readcheck);
const proof=parse(readcheck.final_proof),plan=parse(readcheck.final_plan),inventory=parse(readcheck.inventory);
assert.equal(readcheck.final_proof.sha256,'d0c8aab60b02670c793247213b023659927e5f6e46f3501e4fa5645118ebb29c');
assert.equal(readcheck.final_plan.sha256,'9c7aa8b74df3984d62ab700857c9843e6f25cd62d79a506bf2094efffb539b94');
assert.equal(proof.status,'passed');assert.equal(proof.exit_code,0);assert.equal(proof.signal,null);assert.equal(proof.error,null);
assert.equal(proof.source_unchanged,true);assert.equal(plan.expected_tests,51);assert.equal(plan.repetitions,1);assert.equal(plan.automatic_retry,false);
assert.deepEqual(proof.counts,{tests:51,pass:51,fail:0,cancelled:0,skipped:0,todo:0});
for(const ref of Object.values(proof.artifacts))checked(ref);
assert.deepEqual(proof.artifacts['plan.json'],readcheck.final_plan);
const tap=checked(proof.artifacts['stdout.tap']).toString('utf8');
assert.equal(proof.artifacts['stdout.tap'].sha256,'37f200298a62f8fc590ee7508578ee948540f50bf5694cc56353f15f0d1a510e');
const names=[...tap.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)];assert.equal(names.length,51);assert.ok(names.every(x=>x[1]==='ok'));
assert.deepEqual(names.map(x=>x[3]).sort(),plan.planned_scenarios.map(x=>x.name).sort());
for(const [key,n] of Object.entries(proof.counts))assert.deepEqual([...tap.matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))].map(x=>Number(x[1])),[n]);
assert.ok(!/^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b/im.test(tap));
assert.equal(checked(proof.artifacts['stderr.txt']).length,0);
const journal=checked(proof.artifacts['local-call-journal.jsonl']).toString('utf8').trim().split('\n').map(JSON.parse);
assert.equal(journal.length,243);assert.ok(journal.every(x=>x.actual_model_calls===0&&x.local_runner_invocations===1&&x.origin==='explicit authored simulation through original conversations/providers/factory'));
assert.equal(inventory.files.length,267);assert.equal(proof.after.length,267);
for(const ref of inventory.files){checked(ref);assert.equal(plan.source_sha256[ref.record_ref],ref.sha256);}
assert.equal(Object.keys(plan.source_sha256).length,267);
for(const row of proof.after){assert.deepEqual(row.before,row.after);assert.deepEqual(inventory.files.find(f=>f.record_ref===row.before.record_ref),row.before);}
assert.equal(plan.snapshots.length,250);assert.equal(plan.reference_only.length,17);
for(const row of plan.snapshots){assert.deepEqual(checked(row.source),checked(row.snapshot));assert.deepEqual(inventory.files.find(f=>f.record_ref===row.source.record_ref),row.source);}
for(const ref of plan.reference_only){checked(ref);assert.deepEqual(inventory.files.find(f=>f.record_ref===ref.record_ref),ref);}
assert.equal(new Set([...plan.snapshots.map(x=>x.source.record_ref),...plan.reference_only.map(x=>x.record_ref)]).size,267);
const before=parse(readcheck.preservation_before),after=parse(readcheck.preservation_after);
assert.deepEqual(before.files,after.files);assert.equal(before.files.length,51);assert.equal(after.unchanged,true);for(const ref of before.files)checked(ref);
const overlap=before.files.filter(f=>inventory.files.some(i=>i.record_ref===f.record_ref)).length;
assert.equal(overlap,41);assert.equal(new Set([...before.files,...inventory.files].map(x=>x.record_ref)).size,277);
for(const value of [handoff,integration]){assert.equal(value.R3_B,'undetermined');assert.equal(value.user_final,'not_run');assert.equal(value.approval_expanded,false);assert.equal(value.M1_complete,false);}
const result={status:'authenticated_fixed_local_proof',handoff:handoffRef,proof:readcheck.final_proof,plan:readcheck.final_plan,
 tests:51,passed:51,actual_model_calls_in_recorded_suite:0,authored_local_runner_entries:243,source_refs_current:267,
 snapshots_verified:250,reference_only_verified:17,named_originals_unchanged:51,overlap:41,combined_unique_refs:277,
 suite_rerun:false,new_runtime_tests:0,production_changed:false,known_static_note:handoff.refs.review_note,
 independent_spec_review:'pending',independent_quality_review:'pending',live_authority_verified:false,
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
fs.writeFileSync(path.join(here,'observation-wiring-root-proof-readcheck-v01.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:result.status,tests:51,current:267,snapshots:250,reference_only:17,named_preserved:51,new_tests:0}));
