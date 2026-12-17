import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),workspace=path.resolve(here,'../../..');
const directory=path.join(workspace,'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-observation-integration-v02');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const descriptor=p=>{const b=fs.readFileSync(p);return {record_ref:path.resolve(p),sha256:hash(b),bytes:b.length};};
function checked(ref){const b=fs.readFileSync(ref.record_ref);assert.equal(hash(b),ref.sha256,ref.record_ref);assert.equal(b.length,ref.bytes,ref.record_ref);return b;}
const parse=ref=>JSON.parse(checked(ref));
const readcheckRef=descriptor(path.join(directory,'final-readcheck.json'));
assert.equal(readcheckRef.sha256,'6afb28099a855aa145050eafb75a231037637445164c78aebfc18adb6323cdaa');
const readcheck=parse(readcheckRef),proof=parse(readcheck.proof),plan=parse(readcheck.plan),inventory=parse(readcheck.fixed_inventory.inventory);
assert.equal(readcheck.proof.sha256,'6151068102a04357552391b634232aad3db14390d79334e02bbd7ed3663b375b');
assert.equal(readcheck.plan.sha256,'d6d76ab092bbdf51c7f029e11fd23b2c5a2efe3465d8594adb33200fb90df468');
assert.equal(proof.status,'passed');assert.equal(proof.exit_code,0);assert.equal(proof.signal,null);assert.equal(proof.error,null);
assert.equal(proof.source_unchanged,true);assert.equal(plan.expected_tests,53);assert.equal(plan.repetitions,1);assert.equal(plan.automatic_retry,false);
assert.deepEqual(proof.counts,{tests:53,pass:53,fail:0,cancelled:0,skipped:0,todo:0});
for(const ref of Object.values(proof.artifacts))checked(ref);
assert.deepEqual(proof.artifacts['plan.json'],readcheck.plan);
const tap=checked(readcheck.stdout).toString('utf8');
assert.equal(readcheck.stdout.sha256,'a9310daefd420e566758bf9118e535e0ae880a84fb3fb9280faa7bfa3d333446');
const names=[...tap.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)];assert.equal(names.length,53);assert.ok(names.every(x=>x[1]==='ok'));
assert.deepEqual(names.map(x=>x[3]).sort(),plan.planned_scenarios.map(x=>x.name).sort());
for(const [key,n] of Object.entries(proof.counts))assert.deepEqual([...tap.matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))].map(x=>Number(x[1])),[n]);
assert.ok(!/^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b/im.test(tap));
assert.equal(checked(readcheck.stderr).length,0);
const journal=checked(readcheck.journal).toString('utf8').trim().split('\n').map(JSON.parse);
assert.equal(journal.length,243);assert.ok(journal.every(x=>x.actual_model_calls===0&&x.local_runner_invocations===1&&x.origin==='explicit authored simulation through original conversations/providers/factory'));
assert.equal(inventory.files.length,268);assert.equal(proof.after.length,268);
for(const ref of inventory.files){checked(ref);assert.equal(plan.source_sha256[ref.record_ref],ref.sha256);}
assert.equal(Object.keys(plan.source_sha256).length,268);
for(const row of proof.after){assert.deepEqual(row.before,row.after);assert.deepEqual(inventory.files.find(f=>f.record_ref===row.before.record_ref),row.before);}
assert.equal(plan.snapshots.length,251);assert.equal(plan.reference_only.length,17);
for(const row of plan.snapshots){assert.deepEqual(checked(row.source),checked(row.snapshot));assert.deepEqual(inventory.files.find(f=>f.record_ref===row.source.record_ref),row.source);}
for(const ref of plan.reference_only){checked(ref);assert.deepEqual(inventory.files.find(f=>f.record_ref===ref.record_ref),ref);}
assert.equal(new Set([...plan.snapshots.map(x=>x.source.record_ref),...plan.reference_only.map(x=>x.record_ref)]).size,268);
const before=parse(readcheck.preservation.before),after=parse(readcheck.preservation.after);
assert.deepEqual(before.files,after.files);assert.deepEqual(before.historical_source_bindings,after.historical_source_bindings);
assert.equal(before.files.length,600);assert.equal(new Set(before.files.map(x=>x.record_ref)).size,600);assert.equal(after.unchanged,true);
for(const ref of before.files)checked(ref);
assert.equal(before.historical_source_bindings.length,259);
for(const row of before.historical_source_bindings){checked(row.snapshot);assert.equal(row.snapshot.sha256,row.source.sha256);assert.equal(row.snapshot.bytes,row.source.bytes);}
// Historical snapshots attest the earlier source bytes, not the current version of those source paths.
const overlap=before.files.filter(f=>inventory.files.some(i=>i.record_ref===f.record_ref)).length;
assert.equal(overlap,244);assert.equal(new Set([...before.files,...inventory.files].map(x=>x.record_ref)).size,624);
for(const ref of Object.values(readcheck.preservation.review_refs))checked(ref);
const oldObservation=parse(readcheck.correction.old_observation),newObservation=parse(readcheck.correction.final_observation);
assert.equal(oldObservation.source_version,'v01');assert.equal(oldObservation.worker_creations,1);assert.match(oldObservation.error,/fixed_live156/);
assert.equal(newObservation.source_version,'v02');assert.match(newObservation.error,/Live simulationEvidenceRef forbidden/);
assert.equal(newObservation.worker_creations,0);
for(const v of [oldObservation,newObservation]){assert.equal(v.auth_accesses,0);assert.equal(v.directory_created,false);assert.equal(v.local_dispatches,0);assert.equal(v.actual_model_calls,0);}
const changes=parse(readcheck.correction.change_map);
for(const row of changes.files){const a=checked(row.before),b=checked(row.after);assert.equal(a.equals(b),row.byte_identical);}
const env=changes.files.find(x=>x.file==='environment.mjs');
const added=" assert.equal(original.simulationEvidenceRef,undefined,'Live simulationEvidenceRef forbidden');\n";
assert.equal(checked(env.after).toString('utf8').replace(added,''),checked(env.before).toString('utf8'));
assert.ok(changes.files.filter(x=>x.file.endsWith('.mjs')&&x.file!=='environment.mjs').every(x=>x.byte_identical));
const result={status:'authenticated_fixed_local_proof',readcheck:readcheckRef,proof:readcheck.proof,plan:readcheck.plan,
 tests:53,passed:53,actual_model_calls_in_recorded_suite:0,authored_local_runner_entries:243,source_refs_current:268,
 snapshots_verified:251,reference_only_verified:17,named_originals_unchanged:600,historical_snapshot_bindings:259,
 historical_sources_not_misrepresented_as_current:true,overlap:244,combined_unique_named_plus_inventory_files:624,
 old_forbidden_option_reached_worker:true,new_forbidden_option_rejected_before_worker_auth_and_directory:true,
 production_delta:'one environment assert; other owned mjs bytes unchanged',suite_rerun:false,new_runtime_tests:0,
 independent_spec_review:'pending',independent_quality_review:'pending',live_authority_verified:false,
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
fs.writeFileSync(path.join(here,'observation-wiring-root-proof-readcheck-v02.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:result.status,tests:53,current:268,snapshots:251,reference_only:17,named_preserved:600,historical_snapshots:259,new_tests:0}));
