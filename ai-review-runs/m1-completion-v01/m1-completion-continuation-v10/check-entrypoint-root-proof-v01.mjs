import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';

const here=path.dirname(fileURLToPath(import.meta.url));
const workspace=path.resolve(here,'../../..');
const records=path.join(workspace,'ai-review-implementations/m1-integration-v01/records/m1-v01');
const entry=path.join(records,'wholeflow-observation-entrypoint-v01');
const cache=new Map();
const digest=raw=>crypto.createHash('sha256').update(raw).digest('hex');
const raw=file=>{const key=path.resolve(file);if(!cache.has(key))cache.set(key,fs.readFileSync(key));return cache.get(key);};
const checked=ref=>{assert.equal(path.isAbsolute(ref.record_ref),true);const bytes=raw(ref.record_ref);assert.equal(digest(bytes),ref.sha256,ref.record_ref);assert.equal(bytes.length,ref.bytes,ref.record_ref);return bytes;};
const parse=ref=>JSON.parse(checked(ref).toString('utf8'));
const handoffFile=path.join(entry,'handoff.json');
assert.equal(digest(raw(handoffFile)),'403a1b672425af6e65543dd2eb84b7d0425c7cc0792e716da8dff53e57d989ed');
const handoff=JSON.parse(raw(handoffFile));
for(const ref of Object.values(handoff.refs))checked(ref);
for(const row of handoff.owned_production){checked(row.source);if(row.basis)checked(row.basis);}
const result=parse(handoff.refs.result), plan=parse(handoff.refs.final_plan), proof=parse(handoff.refs.final_result);
const inventory=parse(handoff.refs.inventory), scenarios=parse(handoff.refs.scenarios);
assert.equal(proof.status,'passed');assert.equal(proof.exit_code,0);assert.equal(proof.signal,null);assert.equal(proof.error,null);
assert.equal(proof.source_unchanged,true);assert.equal(proof.scenario_names_match,true);
assert.deepEqual(proof.counts,{tests:53,suites:0,pass:53,fail:0,cancelled:0,skipped:0,todo:0});
assert.deepEqual(result.counts,proof.counts);
for(const key of ['actual_model_calls','actual_probe_calls','actual_auth_reads'])assert.equal(proof[key],0);
assert.equal(proof.real_actual_directory_created,false);
assert.equal(plan.expected_tests,53);assert.equal(plan.repetitions,1);assert.equal(plan.automatic_retry,false);
assert.equal(plan.actual_execution_authority,false);
assert.deepEqual(plan.planned_scenarios,scenarios);
assert.deepEqual(plan.source_inventory,handoff.refs.inventory);assert.deepEqual(plan.scenario_plan,handoff.refs.scenarios);
assert.deepEqual(plan.source_bindings,inventory.files);assert.deepEqual(plan.reference_only,inventory.reference_only);
assert.equal(inventory.files.length,954);assert.equal(inventory.entries.length,954);
assert.equal(new Set(inventory.files.map(x=>x.record_ref)).size,954);
assert.equal(Object.keys(plan.source_sha256).length,954);assert.equal(proof.after.length,954);
const inventoryMap=new Map(inventory.files.map(ref=>[ref.record_ref,ref]));
for(let i=0;i<inventory.files.length;i++){
  const ref=inventory.files[i];checked(ref);assert.equal(plan.source_sha256[ref.record_ref],ref.sha256);
  assert.deepEqual(inventory.entries[i].file,ref);assert.deepEqual(proof.after[i].before,ref);assert.deepEqual(proof.after[i].after,ref);
}
assert.equal(plan.snapshots.length,341);assert.equal(inventory.reference_only.length,613);
for(const binding of plan.snapshots){assert.deepEqual(inventoryMap.get(binding.source.record_ref),binding.source);assert.deepEqual(checked(binding.source),checked(binding.snapshot));}
for(const ref of inventory.reference_only){assert.deepEqual(inventoryMap.get(ref.record_ref),ref);assert.equal(plan.snapshots.some(x=>x.source.record_ref===ref.record_ref),false);}
assert.equal(checked(handoff.refs.stderr).length,0);
assert.deepEqual(proof.artifacts['plan.json'],handoff.refs.final_plan);
assert.deepEqual(proof.artifacts['stdout.tap'],handoff.refs.stdout);
assert.deepEqual(proof.artifacts['stderr.txt'],handoff.refs.stderr);
const tap=checked(handoff.refs.stdout).toString('utf8').replaceAll('\r\n','\n');
const names=[...tap.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)].map(m=>m.slice(1));
assert.deepEqual(names,scenarios.map((s,i)=>['ok',String(i+1),s.name]));
assert.equal(new Set(names.map(x=>x[2])).size,53);
assert.deepEqual([...tap.matchAll(/^1\.\.(\d+)\s*$/gm)].map(m=>Number(m[1])),[53]);
for(const [key,value]of Object.entries(proof.counts))assert.deepEqual([...tap.matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))].map(m=>Number(m[1])),[value]);
assert.equal(/^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b/im.test(tap),false);
const after=parse(handoff.refs.preservation_after),before=parse(after.before);
assert.equal(after.status,'passed');assert.equal(after.compared,841);assert.equal(after.unchanged,true);
assert.deepEqual(before.files,after.files);assert.equal(after.files.length,841);
assert.equal(new Set(after.files.map(r=>r.record_ref)).size,841);for(const ref of after.files)checked(ref);
const manifest=parse(handoff.refs.source_manifest);assert.equal(manifest.files.length,249);
for(const ref of manifest.files){checked(ref);assert.deepEqual(inventoryMap.get(ref.record_ref),ref);}
const packaged=parse(handoff.refs.local_proof),packaging=parse(handoff.refs.local_proof_summary);
assert.equal(packaging.status,'passed');assert.equal(packaging.source_inspection.status,'passed');assert.equal(packaging.local_inspection.status,'passed');assert.equal(packaging.exact_inspection.status,'passed');
assert.deepEqual(packaged.source_manifest,handoff.refs.source_manifest);assert.deepEqual(packaging.proof,handoff.refs.local_proof);
assert.deepEqual(packaged.checks.map(c=>c.role).sort(),['conversation','accounting','dispatch','dispatch_factory','dispatch_coupling','controller','inspection','environment'].sort());
assert.equal(packaging.exact_inspection.unique_suites.length,8);assert.equal(packaging.fresh_tests,53);assert.equal(packaging.historical_counts_not_added,true);
const admission=parse(handoff.refs.admission_refs);const admissionFiles=admission.files;
assert.equal(admissionFiles.length,631);for(const ref of admissionFiles)checked(ref);
for(const doc of [handoff,result,packaged,packaging]){assert.equal(doc.R3_B,'undetermined');assert.equal(doc.user_final,'not_run');assert.equal(doc.approval_expanded,false);assert.equal(doc.M1_complete,false);}
assert.equal(fs.existsSync(path.join(records,'wholeflow-observation-actual-v01')),false);
const named=new Set(after.files.map(x=>x.record_ref)),current=new Set(inventory.files.map(x=>x.record_ref));
const overlap=[...named].filter(x=>current.has(x)).length;
const checkedPaths=cache.size;
const report={status:'passed_readonly_authentication',handoff_sha256:digest(raw(handoffFile)),direct_handoff_refs:Object.keys(handoff.refs).length,
  fixed_tests:53,fixed_suite_rerun:false,counts:proof.counts,exit_code:proof.exit_code,stderr_bytes:0,
  current_inventory:954,byte_snapshots:341,reference_only:613,source_manifest:249,admission_only:631,
  named_originals_unchanged:841,named_inventory_overlap:overlap,named_inventory_union:new Set([...named,...current]).size,
  logical_roles:8,unique_proof_suites:8,new_suites:1,historical_unique_counts:[53,12,10,6,3,11,9],
  packaging_gate_results_authenticated:true,packaging_gates_reexecuted_by_this_script:false,
  bounded_unique_paths_read:checkedPaths,full_record_tree_or_descriptor_graph_walk:false,
  new_tests:0,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,real_actual_directory_exists:false,
  semantic_accuracy_claim:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
fs.writeFileSync(path.join(here,'observation-entrypoint-root-proof-readcheck-v01.json'),JSON.stringify(report,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(report));
