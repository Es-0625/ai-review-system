// Safe independent reinspection: read files only; no test/model/probe/runtime process is started.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join, resolve, isAbsolute} from 'node:path';
import {readArtifact, readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectFormalCore, inspectSourceManifest, inspectLocalChecks} from '../wholeflow-controller-proposal-v10/preflight.mjs';
const here = import.meta.dirname, r = resolve(here, '..'), root = resolve(r, '../..'), roots = [resolve(root, '../..')];
const read = path => JSON.parse(fs.readFileSync(path));
const decoded = ref => JSON.parse(readArtifact(ref, {roots}));
const descriptor = path => readPath(path, {roots}).descriptor;
const summary = read(join(here, 'summary.json')), sourceManifestRef = read(join(r, 'wholeflow-baseline-contract-source-v01/descriptor.json'));
assert.equal(summary.status, 'passed'); assert.deepEqual(summary.source_manifest, sourceManifestRef);
const source = inspectSourceManifest(sourceManifestRef, roots), local = inspectLocalChecks(summary.proof, sourceManifestRef, roots);
const proof = decoded(summary.proof), manifest = decoded(sourceManifestRef);
assert.equal(proof.additional_contract_checks.length,1);
const contract=proof.additional_contract_checks[0],contractPlan=decoded(contract.plan),contractSummary=decoded(contract.summary);
assert.equal(contractSummary.status,'passed');assert.equal(contractSummary.exit_code,0);assert.equal(contractSummary.source_unchanged,true);
assert.equal(contractSummary.complete_fixed_suite,true);assert.equal(contractPlan.expected_tests,9);
assert.equal(contractPlan.repetitions,1);assert.equal(contractPlan.automatic_retry,false);
assert.deepEqual(contractSummary.counts,{tests:9,suites:0,pass:9,fail:0,cancelled:0,skipped:0,todo:0});
for(const ref of contractPlan.source_bindings)assert.deepEqual(descriptor(ref.record_ref),ref);
const contractTap=readArtifact(contract.stdout,{roots}).toString('utf8').replaceAll('\r\n','\n');
assert.deepEqual([...contractTap.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)].map(v=>v.slice(1)),contractPlan.fixed_test_names.map((name,index)=>['ok',String(index+1),name]));
assert.deepEqual([...contractTap.matchAll(/^1\.\.(\d+)\s*$/gm)].map(v=>v[1]),['9']);
for(const [key,n] of Object.entries(contractSummary.counts))assert.deepEqual([...contractTap.matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))].map(v=>Number(v[1])),[n]);
for(const file of manifest.files)assert.equal(contractPlan.source_sha256[file.record_ref],file.sha256);
const snapshots=decoded(contractPlan.source_snapshot);
for(const row of snapshots){assert.deepEqual(descriptor(row.original.record_ref),row.original);readArtifact(row.snapshot,{roots});assert.equal(row.original.sha256,row.snapshot.sha256);}
const bases = {accounting: r, dispatch: root, dispatch_factory: r};
let reusedSourceEntries = 0;
for (const check of proof.checks) {
  const plan = decoded(check.plan), bound = new Map();
  for (const [key, digest] of Object.entries(plan.source_sha256)) {
    assert.ok(isAbsolute(key) || bases[check.role]);
    const path = isAbsolute(key) ? resolve(key) : resolve(bases[check.role], key), file = descriptor(path);
    assert.equal(file.sha256, digest); bound.set(path, file);
    if (bases[check.role]) reusedSourceEntries++;
  }
  for (const file of check.covered_sources) {
    assert.deepEqual(bound.get(resolve(file.record_ref)), file);
    assert.ok(manifest.files.some(item => item.record_ref === file.record_ref && item.sha256 === file.sha256 && item.bytes === file.bytes));
  }
}
assert.equal(reusedSourceEntries, 15);
const previousAudit = read(join(r, 'wholeflow-u04-local-proof-v01/reused-source-audit.json'));
assert.deepEqual(read(join(here, 'reused-source-audit.json')).checks, previousAudit.checks);
for (const entry of previousAudit.checks) assert.deepEqual(descriptor(entry.normalized_source.record_ref), entry.normalized_source);
assert.equal(proof.additional_boundary_checks.length, 1);
const boundary = proof.additional_boundary_checks[0], boundaryPlan = decoded(boundary.plan), boundarySummary = decoded(boundary.summary);
assert.equal(boundarySummary.status, 'passed'); assert.equal(boundarySummary.exit_code, 0); assert.equal(boundarySummary.source_unchanged, true);
assert.equal(boundarySummary.complete_fixed_suite, true); assert.equal(boundaryPlan.expected_tests, 11);
assert.equal(boundaryPlan.repetitions, 1); assert.equal(boundaryPlan.automatic_retry, false);
assert.deepEqual(boundarySummary.counts, {tests: 11, suites: 0, pass: 11, fail: 0, cancelled: 0, skipped: 0, todo: 0});
for (const [path, digest] of Object.entries(boundaryPlan.source_sha256)) {assert.ok(isAbsolute(path)); assert.equal(descriptor(path).sha256, digest);}
assert.deepEqual(boundarySummary.artifacts['plan.json'], boundary.plan); assert.deepEqual(boundarySummary.artifacts['stdout.tap'], boundary.stdout);
const raw = readArtifact(boundary.stdout, {roots}).toString('utf8').replaceAll('\r\n', '\n');
assert.deepEqual([...raw.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)].map(match => match.slice(1)), boundaryPlan.fixed_test_names.map((name, index) => ['ok', String(index + 1), name]));
assert.deepEqual([...raw.matchAll(/^1\.\.(\d+)\s*$/gm)].map(match => match[1]), ['11']);
for (const [key, expected] of Object.entries(boundarySummary.counts))
  assert.deepEqual([...raw.matchAll(new RegExp('^# ' + key + ' (\\d+)\\s*$', 'gm'))].map(match => Number(match[1])), [expected]);
assert.ok(!/^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b/im.test(raw));
for (const role of ['conversation', 'controller']) assert.deepEqual(proof.checks.find(check => check.role === role).additional_checks, [boundary]);
for (const file of boundary.covered_sources) {
  assert.equal(boundaryPlan.source_sha256[file.record_ref], file.sha256); assert.deepEqual(descriptor(file.record_ref), file);
}
// Verify the exact bytes retained before each new local execution, without rerunning cases.
for (const folder of ['wholeflow-baseline-contract-integration-v01', 'wholeflow-n05-policy-runtime-local-v03',
  'wholeflow-dispatch-coupling-local-v06']) {
  const directory = join(r, folder, 'proof-001'), plan = read(join(directory, 'plan.json'));
  const snapshots = decoded(plan.source_snapshot);
  for (const item of snapshots) {
    assert.deepEqual(descriptor(item.original.record_ref), item.original);
    readArtifact(item.snapshot, {roots});
    assert.equal(item.snapshot.sha256, item.original.sha256); assert.equal(item.snapshot.bytes, item.original.bytes);
  }
}
const formal = inspectFormalCore({root, planDirectory: join(r, 'formal-plan-09'), runDirectory: join(r, 'formal-run-09')});
console.log(JSON.stringify({status: 'passed_read_only_reinspection', source, local, boundary_tests: 11, reused_source_entries: reusedSourceEntries,
  formal: {status: formal.status, candidate_sha256: formal.candidate_sha256, scope: 'unchanged_original_core_only'},
  actual_model_calls: 0, actual_probe_calls: 0, tests_executed: 0, wholeflow_prepared: false, wholeflow_started: false}));
