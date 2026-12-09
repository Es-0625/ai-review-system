import assert from 'node:assert/strict';
import { mkdirSync, readFileSync, readdirSync } from 'node:fs';
import { join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { ArtifactStore, sha256 } from '../src/artifacts.mjs';
import { validateModelOutput } from '../src/contract.mjs';
import { createWorkflow } from '../src/workflow.mjs';
import { initialState } from './fixtures.mjs';

export const projectRoot = fileURLToPath(new URL('../', import.meta.url));
export const definitionPath = join(projectRoot, 'fixtures/evidence-cases.json');
export const definitionBytes = readFileSync(definitionPath);
export const evidenceDefinition = JSON.parse(definitionBytes.toString('utf8'));
const jsonBytes = value => Buffer.from(JSON.stringify(value, null, 2) + '\n', 'utf8');
const clone = value => structuredClone(value);

export function fixtureBytes(spec) {
  if (Object.hasOwn(spec, 'value')) return jsonBytes(spec.value);
  const path = resolve(projectRoot, spec.file);
  assert.ok(path.startsWith(resolve(projectRoot) + sep), 'Archived fixture must stay inside this candidate');
  const raw = readFileSync(path);
  assert.equal(sha256(raw), spec.sha256, `Exact archived bytes changed: ${spec.file}`);
  return raw;
}

function observedConditions(report, result, counters) {
  return {
    automatic: report.automatic.status,
    failed_checks: report.automatic.checks.filter(c => c.result === 'failed').map(c => c.id),
    V02: report.automatic.checks.find(c => c.id === 'V02').result,
    V03: report.automatic.checks.find(c => c.id === 'V03').result,
    adoption: report.adoption.accepted,
    revision: result.state.revision,
    handoff_eligible: report.handoff.eligible,
    delivery_sink_calls: counters.deliveries,
    actual_user_deliveries: 0,
    actual_handoffs: 0,
    semantic: report.semantic.status
  };
}

/** Real validator/workflow/store, fixed synthetic adapter, no network or retry. */
export async function runEvidenceCase(caseSpec, directory) {
  mkdirSync(directory); // Exclusive directory creation; never resume or overwrite a recording.
  const store = new ArtifactStore(directory);
  const inputBytes = fixtureBytes(caseSpec.input);
  const outputBytes = fixtureBytes(caseSpec.output);
  const provenance = store.append('case-definition', caseSpec);
  const runtimeDefinition = store.append('runtime-fixture', clone(evidenceDefinition.runtime_fixture));
  const runtimeSnapshot = clone(evidenceDefinition.runtime_fixture);
  runtimeSnapshot.record_ref = runtimeDefinition.record_ref;
  // This literal fixture is independent of both input.runtime and model output.
  const pureReport = validateModelOutput({ inputBytes, outputBytes, runtimeSnapshot: clone(runtimeSnapshot), state: initialState() });
  const pureRecord = store.append('standalone-report', pureReport);
  const counters = { adapterInvocations: 0, deliveries: 0, validatorInvocations: 0 };
  const workflow = createWorkflow({
    store,
    model: async ({ inputBytes: supplied }) => {
      counters.adapterInvocations++;
      assert.deepEqual(supplied, inputBytes);
      return {
        outputBytes: Buffer.from(outputBytes),
        transport: { kind: 'synthetic_evidence_replay_adapter', actual_model_calls: 0, output_origin: caseSpec.provenance.output_kind },
        usage: { unavailable_reasons: { input_tokens: 'No model call in this replay.', output_tokens: 'No model call in this replay.', cached_input_tokens: 'No model call in this replay.', total_tokens: 'No model call in this replay.', cost_usd: 'No provider charge was observed in this replay.' } }
      };
    },
    validator: args => { counters.validatorInvocations++; return validateModelOutput(args); },
    runtimeProvider: async () => clone(runtimeSnapshot),
    deliverySink: async () => { counters.deliveries++; return { status: 'not_sent', kind: 'synthetic_evidence_sink', detail: 'No actual user delivery exists in this harness.' }; }
  });
  const result = await workflow.process(inputBytes, { eventId: `evidence-${caseSpec.id}` });
  const modelReport = result.modelReport ?? result.report;
  const observed = observedConditions(modelReport, result, counters);
  const outcome = {
    case_id: caseSpec.id,
    provenance: caseSpec.provenance,
    expected: caseSpec.expected,
    observed,
    match: JSON.stringify(observed) === JSON.stringify(caseSpec.expected),
    workflow_kind: result.kind,
    adapter_invocations: counters.adapterInvocations,
    workflow_validator_invocations: counters.validatorInvocations,
    actual_model_calls: result.usage.actual_model_calls,
    semantic_status: 'not_run',
    automatic_retries: 0,
    input_sha256: sha256(inputBytes),
    output_sha256: sha256(outputBytes),
    conditions_ref: provenance,
    independent_runtime_ref: runtimeDefinition,
    standalone_report_ref: pureRecord,
    workflow_artifacts: result.artifacts
  };
  const outcomeRecord = store.append('evidence-outcome', outcome);
  return { caseSpec, inputBytes, outputBytes, pureReport, modelReport, result, counters, outcome, outcomeRecord };
}

export function assertEvidenceCase(run) {
  const { caseSpec, inputBytes, outputBytes, pureReport, modelReport, result, counters, outcome } = run;
  assert.deepEqual(outcome.observed, caseSpec.expected, `${caseSpec.id}: workflow expectations`);
  assert.equal(pureReport.automatic.status, caseSpec.expected.automatic);
  assert.deepEqual(pureReport.automatic.checks.filter(c => c.result === 'failed').map(c => c.id), caseSpec.expected.failed_checks);
  for (const id of ['V02', 'V03']) assert.equal(pureReport.automatic.checks.find(c => c.id === id).result, caseSpec.expected[id]);
  for (const report of [pureReport, modelReport]) {
    assert.equal(report.semantic.status, 'not_run');
    assert.equal(report.input_sha256, sha256(inputBytes));
    assert.equal(report.output_sha256, sha256(outputBytes));
    assert.equal(report.automatic.checks.length, 16);
    assert.ok(!report.automatic.checks.some(c => c.result === 'unavailable'));
  }
  assert.equal(counters.adapterInvocations, 1);
  assert.equal(counters.validatorInvocations, 1);
  assert.equal(result.usage.actual_model_calls, 0);
  assert.equal(result.usage.adapter_invocations, 1);
  assert.equal(result.usage.input_tokens, null);
  assert.equal(result.usage.output_tokens, null);
  assert.equal(result.usage.cost_usd, null);
  assert.equal(counters.deliveries, 0);
  assert.deepEqual(modelReport.delivery, []);
  assert.deepEqual(readFileSync(result.artifacts.input.record_ref), inputBytes);
  assert.deepEqual(readFileSync(result.artifacts.output.record_ref), outputBytes);
  assert.deepEqual(JSON.parse(readFileSync(result.artifacts.modelReport.record_ref, 'utf8')), modelReport);
  assert.equal(JSON.parse(readFileSync(result.artifacts.call.record_ref, 'utf8')).automatic_retries, 0);
  assert.equal(JSON.parse(readFileSync(result.artifacts.checkerObservation.record_ref, 'utf8')).checker_ran, true);
  for (const id of ['V13', 'V14', 'V15', 'V16']) assert.equal(modelReport.automatic.checks.find(c => c.id === id).result, 'passed');
  if (caseSpec.expected.adoption) {
    assert.equal(result.kind, 'model_output');
    assert.equal(result.state.effective_status, 'ready_for_review');
    assert.deepEqual(result.state.accepted_output, JSON.parse(outputBytes.toString('utf8')));
    assert.ok(result.artifacts.acceptance);
  } else {
    assert.equal(result.kind, 'control_notice');
    assert.equal(result.notice.reason_code, 'validation_failed');
    assert.equal(result.notice.handoff_eligible, false);
    assert.equal(result.report.adoption.accepted, false);
    assert.equal(result.report.handoff.eligible, false);
    assert.equal(result.state.accepted_output, null);
    assert.equal(result.state.effective_status, null);
    assert.equal(result.artifacts.acceptance, undefined);
  }
}

function fileHashes(directory, root = directory) {
  return readdirSync(directory, { withFileTypes: true }).flatMap(entry => {
    const path = join(directory, entry.name);
    if (entry.isDirectory()) return fileHashes(path, root);
    const raw = readFileSync(path);
    return [{ path: relative(root, path).split(sep).join('/'), sha256: sha256(raw), bytes: raw.length }];
  });
}

export async function recordEvidenceCases(outputDirectory) {
  const directory = resolve(outputDirectory);
  // Parent must exist. EEXIST is intentional even for an empty output directory.
  mkdirSync(directory);
  const store = new ArtifactStore(directory);
  const promptPath = join(projectRoot, 'basis/f01-contract-v03/prompts.md');
  const conditions = store.append('run-conditions', {
    kind: 'synthetic_evidence_boundary_recording', candidate_id: evidenceDefinition.candidate_id,
    prompt_version: evidenceDefinition.prompt_version, contract_version: evidenceDefinition.contract_version,
    date: '2026-11-27', timezone: 'Asia/Seoul', started_at: new Date().toISOString(),
    node_version: process.version, fixture_sha256: sha256(definitionBytes), prompt_sha256: sha256(readFileSync(promptPath)),
    source_hashes: { src: fileHashes(join(projectRoot, 'src')), transport: fileHashes(join(projectRoot, 'transport')) },
    actual_model_calls: 0, actual_user_deliveries: 0, actual_handoffs: 0, semantic_status: 'not_run', automatic_retries: 0,
    note: 'Fixed synthetic adapter outputs exercise the existing real validator/workflow/ArtifactStore. Legacy outputs retain exact bytes and lineage. No prompt/model quality claim is made.'
  });
  const results = [];
  for (const caseSpec of evidenceDefinition.cases) {
    const run = await runEvidenceCase(caseSpec, join(directory, caseSpec.id));
    assertEvidenceCase(run);
    results.push({ ...run.outcome, record_ref: run.outcomeRecord.record_ref });
  }
  const manifest = {
    kind: 'evidence_boundary_manifest', conditions_ref: conditions, cases: results.length,
    expected_matches: results.filter(r => r.match).length,
    automatic_passed: results.filter(r => r.observed.automatic === 'passed').length,
    expected_rejections: results.filter(r => r.observed.automatic === 'failed').length,
    actual_model_calls: 0, actual_user_deliveries: 0, actual_handoffs: 0, semantic_status: 'not_run',
    results, artifacts_before_manifest: fileHashes(directory)
  };
  return { manifest, artifact: store.append('evidence-manifest', manifest) };
}
