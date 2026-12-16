// Combine two new fixed suites with three unchanged proofs; never execute tests or models.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join, resolve, isAbsolute} from 'node:path';
import {ArtifactStore, readArtifact, readPath, sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectFormalCore, inspectSourceManifest, inspectLocalChecks} from '../wholeflow-controller-proposal-v10/preflight.mjs';

const here = import.meta.dirname, r = resolve(here, '..'), root = resolve(r, '../..'), workspace = resolve(root, '../..'), roots = [workspace];
const read = path => JSON.parse(fs.readFileSync(path));
const descriptor = path => readPath(path, {roots}).descriptor;
const save = (path, value) => fs.writeFileSync(path, JSON.stringify(value, null, 2) + '\n', {flag: 'wx'});
const integration = join(r, 'wholeflow-baseline-contract-integration-v01/proof-001');
const coupling = join(r, 'wholeflow-dispatch-coupling-local-v06/proof-001');
const boundary = join(r, 'wholeflow-n05-policy-runtime-local-v03/proof-001');
const focused = join(r, 'wholeflow-baseline-contract-integration-v01/contract-proof-001');
const dependencies = read(join(integration, 'runtime-dependencies.json'));
assert.ok(dependencies.files.length > 0);
assert.equal(new Set(dependencies.files.map(f => f.record_ref)).size, dependencies.files.length);
for (const file of dependencies.files) readArtifact(file, {roots});
const focusedPlan=read(join(focused,'plan.json')), focusedSummary=read(join(focused,'summary.json'));
assert.equal(focusedSummary.status,'passed');assert.equal(focusedSummary.exit_code,0);assert.equal(focusedSummary.source_unchanged,true);
assert.equal(focusedSummary.complete_fixed_suite,true);assert.equal(focusedSummary.actual_model_calls,0);
assert.deepEqual(focusedSummary.counts,{tests:9,suites:0,pass:9,fail:0,cancelled:0,skipped:0,todo:0});
assert.equal(focusedPlan.expected_tests,9);assert.equal(focusedPlan.repetitions,1);assert.equal(focusedPlan.automatic_retry,false);
for(const ref of focusedPlan.source_bindings)assert.deepEqual(descriptor(ref.record_ref),ref);
for(const [name,ref] of Object.entries(focusedSummary.artifacts))assert.deepEqual(descriptor(join(focused,name)),ref);
assert.deepEqual(read(join(focused,'runtime-dependencies.json')),dependencies);
const focusedTap=fs.readFileSync(join(focused,'stdout.tap'),'utf8').replaceAll('\r\n','\n');
assert.deepEqual([...focusedTap.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)].map(v=>v.slice(1)),focusedPlan.fixed_test_names.map((name,index)=>['ok',String(index+1),name]));
assert.deepEqual([...focusedTap.matchAll(/^1\.\.(\d+)\s*$/gm)].map(v=>v[1]),['9']);
for(const [key,n] of Object.entries(focusedSummary.counts))assert.deepEqual([...focusedTap.matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))].map(v=>Number(v[1])),[n]);
assert.ok(!/^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b/im.test(focusedTap));
const focusedContract={kind:'baseline_contract_wholeflow_and_material_boundaries',plan:descriptor(join(focused,'plan.json')),
  summary:descriptor(join(focused,'summary.json')),stdout:descriptor(join(focused,'stdout.tap')),tests:9,
  statement_coverage_claim:false,semantic_accuracy_claim:false};
const freeze = join(r, 'wholeflow-baseline-contract-source-v01');
assert.equal(fs.existsSync(freeze), false);
fs.mkdirSync(freeze);
const manifest = {schema_version: 'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1', files: dependencies.files,
  dependency_closure: descriptor(join(integration, 'runtime-dependencies.json')),
  scope: 'Actual new runtime import/material closure, including explicit N05 plan reads and dynamic F01 rules. Test/checker/raw files are excluded.',
  source_binding_is_not_statement_coverage: true, actual_model_calls: 0};
assert.equal(dependencies.baseline_instruction_readBound_materials.length,2);
for(const ref of dependencies.baseline_instruction_readBound_materials)assert.deepEqual(manifest.files.find(v=>v.record_ref===ref.record_ref),ref);
save(join(freeze, 'manifest.json'), manifest);
const sourceManifestRef = descriptor(join(freeze, 'manifest.json'));
save(join(freeze, 'descriptor.json'), sourceManifestRef);
const sourceInspection = inspectSourceManifest(sourceManifestRef, roots);

const roles = [
  ['conversation', integration, 55, null],
  ['accounting', join(r, 'wholeflow-conversation-audit-local-v03'), 12, r],
  ['dispatch', join(r, 'wholeflow-dispatch-local-v01'), 10, root],
  ['dispatch_factory', join(r, 'wholeflow-dispatch-connection-local-v01'), 6, r],
  ['dispatch_coupling', coupling, 3, null],
  ['controller', integration, 55, null],
  ['inspection', integration, 55, null],
  ['environment', integration, 55, null],
];
const reuseAudit = [], checks = [], planCache = new Map();
for (const [role, folder, count, relativeBase] of roles) {
  let saved = planCache.get(folder);
  if (!saved) {
    const plan = read(join(folder, 'plan.json')), summary = read(join(folder, 'summary.json'));
    assert.equal(summary.status, 'passed'); assert.equal(summary.exit_code, 0); assert.equal(summary.source_unchanged, true);
    assert.equal(summary.counts.tests, count); assert.equal(summary.counts.pass, count);
    for (const key of ['fail', 'cancelled', 'skipped', 'todo']) assert.equal(summary.counts[key], 0);
    assert.equal(plan.expected_tests, count); assert.equal(plan.repetitions, 1); assert.equal(plan.automatic_retry, false);
    assert.equal(summary.actual_model_calls, 0);
    for (const name of ['plan.json', 'stdout.tap', 'stderr.txt']) {
      const actual = descriptor(join(folder, name)), recorded = summary.artifacts[name];
      assert.equal(actual.sha256, recorded.sha256); assert.equal(actual.bytes, recorded.bytes);
      if (recorded.record_ref) assert.equal(actual.record_ref, resolve(recorded.record_ref));
    }
    const normalized = new Map();
    for (const [originalKey, expectedHash] of Object.entries(plan.source_sha256)) {
      assert.ok(isAbsolute(originalKey) || relativeBase, 'The original relative source base must be explicit');
      const path = isAbsolute(originalKey) ? resolve(originalKey) : resolve(relativeBase, originalKey);
      const actual = descriptor(path);
      assert.equal(actual.sha256, expectedHash, originalKey);
      assert.equal(normalized.has(path), false, 'Duplicate normalized plan source');
      normalized.set(path, actual);
      if (relativeBase) reuseAudit.push({role, plan: descriptor(join(folder, 'plan.json')), original_key: originalKey,
        relative_base: relativeBase, normalized_source: actual, status: 'unchanged'});
    }
    saved = {normalized, plan: descriptor(join(folder, 'plan.json')), summary: descriptor(join(folder, 'summary.json')),
      stdout: descriptor(join(folder, 'stdout.tap'))};
    planCache.set(folder, saved);
  }
  const covered = manifest.files.filter(file => {
    const bound = saved.normalized.get(resolve(file.record_ref));
    if (!bound) return false;
    assert.deepEqual(bound, file, 'Path, digest, and byte count must all identify the executed source');
    return true;
  });
  assert.ok(covered.length > 0, role);
  checks.push({role, plan: saved.plan, summary: saved.summary, stdout: saved.stdout, covered_sources: covered});
}
assert.equal(reuseAudit.length, 15);
assert.deepEqual(reuseAudit, read(join(r, 'wholeflow-u04-local-proof-v01/reused-source-audit.json')).checks,
  'All fifteen reused plan entries must keep their original exact path, SHA-256 and byte count');
// A separate fixed boundary proof complements conversation/controller without inventing a ninth role.
const boundaryPlan = read(join(boundary, 'plan.json')), boundarySummary = read(join(boundary, 'summary.json'));
assert.equal(boundarySummary.status, 'passed'); assert.equal(boundarySummary.exit_code, 0); assert.equal(boundarySummary.source_unchanged, true);
assert.equal(boundarySummary.complete_fixed_suite, true); assert.equal(boundarySummary.actual_model_calls, 0);
assert.deepEqual(boundarySummary.counts, {tests: 11, suites: 0, pass: 11, fail: 0, cancelled: 0, skipped: 0, todo: 0});
assert.equal(boundaryPlan.expected_tests, 11); assert.equal(boundaryPlan.repetitions, 1); assert.equal(boundaryPlan.automatic_retry, false);
const boundaryBindings = new Map();
for (const [path, digest] of Object.entries(boundaryPlan.source_sha256)) {
  assert.ok(isAbsolute(path)); const actual = descriptor(path); assert.equal(actual.sha256, digest);
  boundaryBindings.set(resolve(path), actual);
}
for (const name of ['plan.json', 'stdout.tap', 'stderr.txt']) assert.deepEqual(descriptor(join(boundary, name)), boundarySummary.artifacts[name]);
const rawBoundary = fs.readFileSync(join(boundary, 'stdout.tap'), 'utf8').replaceAll('\r\n', '\n');
assert.deepEqual([...rawBoundary.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)].map(match => match.slice(1)),
  boundaryPlan.fixed_test_names.map((name, index) => ['ok', String(index + 1), name]));
assert.deepEqual([...rawBoundary.matchAll(/^1\.\.(\d+)\s*$/gm)].map(match => match[1]), ['11']);
for (const [key, expected] of Object.entries(boundarySummary.counts))
  assert.deepEqual([...rawBoundary.matchAll(new RegExp('^# ' + key + ' (\\d+)\\s*$', 'gm'))].map(match => Number(match[1])), [expected]);
assert.ok(!/^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b/im.test(rawBoundary));
const companion = {kind: 'POLv05_exact_model_view_boundary', plan: descriptor(join(boundary, 'plan.json')),
  summary: descriptor(join(boundary, 'summary.json')), stdout: descriptor(join(boundary, 'stdout.tap')),
  covered_sources: manifest.files.filter(file => {
    const bound = boundaryBindings.get(resolve(file.record_ref)); if (!bound) return false;
    assert.deepEqual(bound, file); return true;
  })};
assert.ok(companion.covered_sources.some(file => file.record_ref === join(r, 'wholeflow-n05-policy-runtime-proposal-v03/semantic.mjs')));
for (const check of checks.filter(check => ['conversation', 'controller'].includes(check.role))) check.additional_checks = [companion];
save(join(here, 'reused-source-audit.json'), {status: 'passed', source_entries: 15, checks: reuseAudit,
  note: 'Original plans remain byte-identical. Accounting/factory paths are relative to records; dispatch paths are relative to integration root.'});
const store = new ArtifactStore(join(here, 'records'));
const proof = {schema_version: 'M1-WHOLEFLOW-LOCAL-PROOF-0.1', source_manifest: sourceManifestRef, checks,
  executed_new_suites: [{plan: descriptor(join(integration, 'plan.json')), tests: 55}, {plan: descriptor(join(coupling, 'plan.json')), tests: 3}],
  additional_boundary_checks: [companion],
  additional_contract_checks: [focusedContract],
  one_55_case_suite_is_reused_for_four_roles: true, source_binding_is_not_statement_coverage: true,
  exact_path_binding_audit: descriptor(join(here, 'reused-source-audit.json')),
  actual_model_calls: 0, actual_environment_checked: false, formal_core_proof_issued: false,
  M1_complete: false, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false};
const proofRef = store.append('local-proof', proof), localInspection = inspectLocalChecks(proofRef, sourceManifestRef, roots);
const formalCore = {root, planDirectory: join(r, 'formal-plan-09'), runDirectory: join(r, 'formal-run-09')};
const formal = inspectFormalCore(formalCore);
save(join(here, 'formal-core-reuse.json'), {status: formal.status, candidate_sha256: formal.candidate_sha256,
  original_plan: descriptor(join(formalCore.planDirectory, 'plan.json')), original_bindings: descriptor(join(formalCore.planDirectory, 'bindings.json')),
  original_summary: descriptor(join(formalCore.runDirectory, 'summary.json')), original_proof: descriptor(join(formalCore.runDirectory, 'full-local-proof.json')),
  reinspection_only: true, tests_executed: 0, new_formal_proof_issued: false,
  scope: 'Original unchanged formal core only; this proof does not certify the new separately versioned policy runtime adapter.'});
const result = {status: 'passed', source_manifest: sourceManifestRef, proof: proofRef, source_files: manifest.files.length,
  checks: localInspection.checks, source_inspection: sourceInspection, local_inspection: localInspection,
  new_fixed_suites: [55, 3], separate_boundary_suite: 11, boundary_proof: companion,
  focused_contract_suite: focusedContract, separate_boundary_suite_reused_unchanged: true,
  reused_fixed_suites: [12, 10, 6], old_plan_source_entries_verified: 15,
  formal_core_reuse: descriptor(join(here, 'formal-core-reuse.json')), actual_model_calls: 0, actual_probe_calls: 0,
  actual_environment_checked: false, wholeflow_prepared: false, wholeflow_started: false,
  M1_complete: false, R3_B: 'undetermined', user_final: 'not_run', approval_expanded: false};
save(join(here, 'summary.json'), result);
console.log(JSON.stringify({status: result.status, source_files: result.source_files, checks: result.checks,
  reused_source_entries: reuseAudit.length, actual_model_calls: 0}));
