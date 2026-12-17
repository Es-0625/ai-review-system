// Strengthens (never replaces) the original eight-role inspector with exact paths.
import assert from 'node:assert/strict';
import {resolve,isAbsolute} from 'node:path';
import {readArtifact,readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
export const ROLES=['conversation','accounting','dispatch','dispatch_factory','dispatch_coupling','controller','inspection','environment'];
export function inspectExactCheck(check,manifestFiles,roots){
 const read=ref=>JSON.parse(readArtifact(ref,{roots})),plan=read(check.plan),summary=read(check.summary);
 assert.equal(summary.status,'passed');assert.equal(summary.exit_code,0);assert.equal(summary.source_unchanged,true);assert.equal(summary.actual_model_calls,0);
 assert.ok(Number.isSafeInteger(plan.expected_tests)&&plan.expected_tests>0);assert.equal(plan.repetitions,1);assert.equal(plan.automatic_retry,false);
 assert.equal(summary.counts.tests,plan.expected_tests);assert.equal(summary.counts.pass,plan.expected_tests);
 for(const key of ['fail','cancelled','skipped','todo'])assert.equal(summary.counts[key],0);
 for(const [name,ref]of [['plan.json',check.plan],['stdout.tap',check.stdout]]){
  const recorded=summary.artifacts[name];assert.equal(recorded.sha256,ref.sha256);assert.equal(recorded.bytes,ref.bytes);if(recorded.record_ref)assert.deepEqual(recorded,ref,'Exact artifact path binding required');readArtifact(ref,{roots});
 }
 const normalized=new Map();
 for(const [key,digest]of Object.entries(plan.source_sha256)){
  assert.ok(isAbsolute(key)||isAbsolute(check.relative_base??''),'Historical relative path requires its explicit original base');
  const file=isAbsolute(key)?resolve(key):resolve(check.relative_base,key);assert.equal(normalized.has(file),false,'Duplicate normalized source path');
  const actual=readPath(file,{roots}).descriptor;assert.equal(actual.sha256,digest,'Check source hash differs: '+file);normalized.set(file,actual);
 }
 for(const source of plan.source_bindings??[])assert.deepEqual(normalized.get(resolve(source.record_ref)),source,'Check source path/hash/byte binding differs');
 for(const binding of check.covered_sources){
  assert.deepEqual(manifestFiles.find(f=>f.record_ref===binding.record_ref),binding,'Manifest exact source path/hash/bytes differ');
  assert.deepEqual(normalized.get(binding.record_ref),binding,'Executed source path/hash/bytes absent');readArtifact(binding,{roots});
 }
 assert.ok(check.covered_sources.length>0);
 const raw=readArtifact(check.stdout,{roots}).toString('utf8').replaceAll('\r\n','\n');assert.ok(raw.startsWith('TAP version 13\n'));
 for(const key of ['tests','pass','fail','cancelled','skipped','todo'])assert.deepEqual([...raw.matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))].map(m=>Number(m[1])),[summary.counts[key]],'Raw TAP count differs');
 assert.deepEqual([...raw.matchAll(/^1\.\.(\d+)\s*$/gm)].map(m=>Number(m[1])),[plan.expected_tests]);assert.ok(!/^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b/im.test(raw));
 const names=plan.planned_scenarios?.map(x=>x.name)??plan.fixed_test_names;
 if(names){
  const rows=[...raw.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)].map(m=>m.slice(1));
  assert.deepEqual(rows.map(r=>r.slice(0,2)),names.map((_,i)=>['ok',String(i+1)]),'Every named test must pass exactly once with continuous TAP numbering');
  if(plan.planned_scenarios)assert.deepEqual(rows.map(r=>r[2]).sort(),[...names].sort(),'Planned scenario multiset differs');
  else assert.deepEqual(rows.map(r=>r[2]),names,'Fixed single-suite test order differs');
 }
 return {tests:plan.expected_tests,source_bindings:[...normalized.values()],plan:check.plan};
}
export function inspectExactProof(proofRef,sourceManifestRef,roots){
 const read=ref=>JSON.parse(readArtifact(ref,{roots})),proof=read(proofRef),manifest=read(sourceManifestRef);
 assert.equal(proof.schema_version,'M1-WHOLEFLOW-LOCAL-PROOF-0.1');assert.deepEqual(proof.source_manifest,sourceManifestRef);assert.deepEqual(proof.checks.map(c=>c.role).sort(),[...ROLES].sort());
 const covered=new Set(),unique=new Map();
 for(const check of [...proof.checks,...(proof.additional_checks??[])]){
  const tested=inspectExactCheck(check,manifest.files,roots);unique.set(check.plan.record_ref,tested.tests);
  if(proof.checks.includes(check))for(const source of check.covered_sources)covered.add(source.record_ref);
 }
 assert.ok(manifest.files.every(f=>covered.has(f.record_ref)),'Every frozen source requires executed main-role coverage');
 return {status:'passed',checks:8,unique_suites:[...unique].map(([plan,tests])=>({plan,tests})),source_files:manifest.files.length,source_binding_is_not_statement_coverage:true};
}
