// Read-only prerequisite for both wrappers. Calibration evidence never enters a model payload.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join, resolve, isAbsolute} from 'node:path';
import {pathToFileURL} from 'node:url';
import {readPath, readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

const here = import.meta.dirname, r = resolve(here, '..'), workspace = resolve(r, '../../../..'), roots = [workspace];
const prerequisitePath = join(here, 'adoption-prerequisites.json');
const prerequisiteHash = '3509e228962574ab452d13417f26410646c8cbabf6e79c1c03af3ee5ce6de9a7';
const descriptor = file => readPath(file, {roots}).descriptor;
const decoded = ref => JSON.parse(readArtifact(ref, {roots}));
const absoluteRef = ref => ({record_ref: resolve(workspace, ref.record_ref), sha256: ref.sha256, bytes: ref.bytes});

function inspectGateProof(prerequisite) {
  const refs = prerequisite.required_gate_refs, gate = prerequisite.gate_directory;
  const proof = decoded(refs['proof/final-001/summary.json']);
  const plan = decoded(refs['fixed-suite-plan.json']), exit = decoded(refs['proof/final-001/exit.json']);
  assert.equal(proof.status, 'passed'); assert.equal(proof.complete_fixed_suite, true);
  assert.equal(proof.source_unchanged, true); assert.equal(proof.scenario_order_verified, true);
  assert.deepEqual(proof.errors, []); assert.equal(proof.scenario_count, 27);
  assert.deepEqual(proof.counts, {tests: 27, suites: 0, pass: 27, fail: 0, cancelled: 0, skipped: 0, todo: 0});
  assert.deepEqual(proof.launch, exit);
  assert.equal(exit.exit_code, 0); assert.equal(exit.normal_exit, true); assert.equal(exit.signal, null); assert.equal(exit.error, null);
  assert.equal(plan.expected_tests, 27); assert.equal(plan.repetitions, 1); assert.equal(plan.automatic_retry, false);
  const inventory = new Map(prerequisite.files.map(ref => [ref.record_ref, ref]));
  const bound = ref => {
    const absolute = absoluteRef(ref);
    assert.deepEqual(inventory.get(absolute.record_ref), absolute, 'Gate reference absent from pinned prerequisite');
    readArtifact(absolute, {roots});
  };
  for (const ref of Object.values(proof.artifacts)) bound(ref);
  for (const ref of decoded(refs['proof-manifest.json']).files) bound(ref);
  for (const ref of decoded(refs['dependency-manifest.json']).files) bound(ref);
  for (const ref of decoded(refs['source-manifest.json']).files)
    bound({record_ref: join(gate, ref.path), sha256: ref.sha256, bytes: ref.bytes});
  for (const ref of plan.sources) bound({record_ref: join(gate, ref.path), sha256: ref.sha256, bytes: ref.bytes});
  for (const ref of decoded(refs['proof/final-001/source-snapshot.json']).files) bound(ref);
  const raw = readArtifact(refs['proof/final-001/stdout.tap'], {roots}).toString('utf8').replaceAll('\r\n', '\n');
  assert.ok(raw.startsWith('TAP version 13\n'));
  assert.deepEqual([...raw.matchAll(/^(ok|not ok) (\d+) - (.+)$/gm)].map(match => match.slice(1)),
    plan.scenarios.map((name, index) => ['ok', String(index + 1), name]));
  assert.deepEqual([...raw.matchAll(/^1\.\.(\d+)\s*$/gm)].map(match => match[1]), ['27']);
  for (const [key, expected] of Object.entries(proof.counts))
    assert.deepEqual([...raw.matchAll(new RegExp('^# ' + key + ' (\\d+)\\s*$', 'gm'))].map(match => Number(match[1])), [expected]);
  assert.ok(!/^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b/im.test(raw));
}

/** Always re-read proof bindings, then freshly invoke the reviewed verifier. No override seam. */
export async function inspectMeaningAdoption(adoptionPath) {
  assert.ok(typeof adoptionPath === 'string' && isAbsolute(adoptionPath), 'Meaning adoption requires an absolute path');
  const prerequisiteRef = descriptor(prerequisitePath);
  assert.equal(prerequisiteRef.sha256, prerequisiteHash, 'Adoption prerequisite manifest changed');
  const prerequisite = decoded(prerequisiteRef);
  assert.equal(prerequisite.schema_version, 'M1-POLICY05-ADOPTION-PREREQUISITE-0.1');
  assert.equal(adoptionPath, prerequisite.adoption.record_ref, 'Only the real root adoption is permitted');
  assert.equal(fs.realpathSync(adoptionPath), adoptionPath, 'Adoption path aliases are forbidden');
  assert.deepEqual(descriptor(adoptionPath), prerequisite.adoption, 'Root adoption changed');
  for (const ref of prerequisite.files) readArtifact(ref, {roots});
  inspectGateProof(prerequisite);
  // Import only after the gate program, all 601 dependencies and completed 27-case proof are verified.
  const {verifyAdoption} = await import(pathToFileURL(join(prerequisite.gate_directory, 'adoption.mjs')));
  const verified = await verifyAdoption({adoptionPath});
  assert.deepEqual(absoluteRef(verified.adoptionRef), prerequisite.adoption);
  const record = verified.record;
  assert.equal(record.schema_version, 'M1-D07-ADJUDICATED-DEVELOPMENT-ADOPTION-0.1');
  assert.equal(record.status, 'adopted_for_development_comparison_after_scoped_adjudication');
  assert.equal(record.scope, 'policy05_for_next_fixed_development_comparison_only_not_user_final_or_M1');
  assert.equal(record.original_trial_passed, false); assert.equal(record.retrospective, true);
  assert.equal(record.pre_registered_success, false); assert.equal(record.independent_accuracy_proof, false);
  assert.equal(record.M1_complete, false); assert.equal(record.R3_B, 'undetermined');
  assert.equal(record.user_final, 'not_run'); assert.equal(record.approval_expanded, false);
  assert.equal(resolve(workspace, record.evidence.actual_run_directory), join(r, 'd07-meaning-driver-v06/runs/actual18-001'));
  assert.deepEqual(record.evidence.original_driver_flags,
    {final_adoption: true, exact_approved_field_match: false, next_stage_ready: false});
  assert.deepEqual(record.evidence.refs, verified.refs);
  // Detect changes during the asynchronous verification as well as between prepare and execute.
  assert.deepEqual(descriptor(prerequisitePath), prerequisiteRef);
  for (const ref of prerequisite.files) readArtifact(ref, {roots});
  return {adoptionRef: prerequisite.adoption, record,
    refs: Object.fromEntries(Object.entries(verified.refs).map(([name, ref]) => [name, absoluteRef(ref)])),
    prerequisiteRef, boundaryRef: descriptor(import.meta.filename)};
}
