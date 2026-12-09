/** Offline-only regression of 15 preserved outputs. Never calls a model or adopts an output. */
import { readFile, writeFile, readdir, mkdir } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { isDeepStrictEqual } from 'node:util';

const root = fileURLToPath(new URL('..', import.meta.url));
const workspace = path.resolve(root, '../..');
const originalRel = 'ai-review-evaluations/2026-11-28-c03-a-v01';
const original = path.join(workspace, originalRel);
const label = process.argv[2];
if (!label || !/^[a-z0-9][a-z0-9-]*$/.test(label) || process.argv.length !== 3) {
  throw new Error('Usage: node scripts/recheck-confirmed-outputs.mjs <new-unique-label>');
}
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const parse = bytes => JSON.parse(bytes.toString('utf8'));
const relative = target => path.relative(root, target).replaceAll('\\', '/');
const out = path.join(root, 'records/historical-regression', label);
await mkdir(path.dirname(out), { recursive: true });
await mkdir(out); // Intentionally fail instead of overwriting an earlier attempt.
const save = async (rel, data) => {
  const target = path.join(out, rel);
  await mkdir(path.dirname(target), { recursive: true });
  await writeFile(target, typeof data === 'string' || Buffer.isBuffer(data) ? data : JSON.stringify(data, null, 2) + '\n', { flag: 'wx' });
};

const snapshot = [];
const originalsRead = new Map();
const rows = [];
const issues = [];
const sourceManifestBytes = await readFile(path.join(root, 'records/source-manifest.json'));
const protectedFiles = new Map(parse(sourceManifestBytes).files.map(entry => [entry.path, entry]));
await save('source-manifest.json', sourceManifestBytes);

async function checkedOriginal(wsRel) {
  const expected = protectedFiles.get(wsRel);
  if (!expected) throw new Error(`Not in pre-change preservation baseline: ${wsRel}`);
  const bytes = await readFile(path.join(workspace, wsRel));
  if (bytes.length !== expected.bytes || sha(bytes) !== expected.sha256) throw new Error(`Original changed: ${wsRel}`);
  originalsRead.set(wsRel, expected);
  return bytes;
}

async function snapshotTree(rel) {
  for (const item of (await readdir(path.join(root, rel), { withFileTypes: true })).sort((a, b) => a.name.localeCompare(b.name))) {
    const child = `${rel}/${item.name}`;
    if (item.isDirectory()) await snapshotTree(child);
    else if (item.isFile()) await snapshotFile(child);
  }
}
async function snapshotFile(rel) {
  const bytes = await readFile(path.join(root, rel));
  snapshot.push({ path: rel, bytes: bytes.length, sha256: sha(bytes) });
  await save(`sources/${rel}`, bytes);
}

const errors = [
  ['D01', 1], ['D01', 2], ['D02', 1], ['D02', 2], ['D02', 3], ['D03', 1], ['D03', 2]
].map(([id, rep]) => ({ id, rep, group: 'confirmed_semantic_error', expectedComparison: 'failed', c03: 'met', c04: 'not_met', decision: 'clarifying', questions: 'present' }));
const boundaries = [
  ['D04', 'met', 'not_met', 'clarifying', 'present'],
  ['D07', 'met', 'not_met', 'clarifying', 'present'],
  ['D06', 'not_met', 'not_met', 'clarifying', 'present'],
  ['D08', 'met', 'met', 'ready_for_review', 'absent'],
  ['D09', 'not_met', 'not_met', 'clarifying', 'present'],
  ['D10', 'met', 'met', 'ready_for_review', 'absent'],
  ['D11', 'undetermined', 'not_met', 'clarifying', 'present'],
  ['D12', 'met', 'met', 'ready_for_review', 'absent']
].map(([id, c03, c04, decision, questions]) => ({ id, rep: 1, group: 'confirmed_normal_boundary', expectedComparison: 'passed', c03, c04, decision, questions }));

try {
  for (const dir of ['candidate', 'evaluation', 'data']) await snapshotTree(dir);
  for (const rel of ['docs/semantic-review-rules.md', 'scripts/recheck-confirmed-outputs.mjs']) await snapshotFile(rel);
  await save('invocation.json', {
    date: '2026-11-29', timezone: 'Asia/Seoul', cwd: root, command: process.argv,
    kind: 'offline_preserved_output_regression', actual_model_calls: 0,
    source_manifest_sha256: sha(sourceManifestBytes), source_snapshot: snapshot,
    selected_outputs: [...errors, ...boundaries],
    runtime_policy: 'Use sealed historical runtime and private state only as pure-validator input, never as current execution authorization.'
  });
  const { validateModelOutput } = await import('../candidate/src/contract.mjs');
  const { compareCheckpoint } = await import('../evaluation/expectations.mjs');
  const sealedManifestBytes = await checkedOriginal(`${originalRel}/records/final-artifact-manifest.json`);
  const sealed = new Map(parse(sealedManifestBytes).files.map(entry => [entry.path, entry]));
  await save('original-final-artifact-manifest.json', sealedManifestBytes);
  const sealedRead = async rel => {
    const bytes = await checkedOriginal(`${originalRel}/${rel}`);
    const expected = sealed.get(rel);
    if (!expected || expected.bytes !== bytes.length || expected.sha256 !== sha(bytes)) throw new Error(`Historical seal mismatch: ${rel}`);
    return bytes;
  };
  const planBytes = await sealedRead('data/replay-plan.json');
  const plan = parse(planBytes);
  await save('original-replay-plan.json', planBytes);
  for (const selected of [...errors, ...boundaries]) {
    const replayId = `DEV-C03-${selected.id}-R${selected.rep}-T001`;
    const item = { replay_id: replayId, group: selected.group, expected_regression: selected, status: 'failed' };
    try {
      const slot = plan.schedule.find(row => row.replay_id === replayId);
      if (!slot) throw new Error('Missing historical schedule slot');
      const folder = `execution/${replayId}`;
      const confirmationRel = selected.group === 'confirmed_semantic_error'
        ? `ai-review-evaluations/2026-11-28-c03-a-user-confirmation-${selected.id.toLowerCase()}-r${selected.rep}-v01.md`
        : 'ai-review-evaluations/2026-11-29-c03-a-user-confirmation-normal-boundaries-v01.md';
      const confirmationBytes = await checkedOriginal(confirmationRel);
      await save(`${replayId}/user-confirmation.original.md`, confirmationBytes);
      const bytes = {};
      for (const file of ['input.raw.json', 'output.raw.json', 'runtime.json', 'result.json']) {
        bytes[file] = await sealedRead(`${folder}/${file}`);
        await save(`${replayId}/${file}`, bytes[file]);
      }
      const privateBytes = await sealedRead(slot.private_ref);
      await save(`${replayId}/private.original.json`, privateBytes);
      const rawTransport = await sealedRead(`${folder}/transport/output.raw.json`);
      const parsedOutput = parse(bytes['output.raw.json']);
      const beforeValidation = JSON.stringify(parsedOutput);
      const privateData = parse(privateBytes);
      const originalResult = parse(bytes['result.json']);
      const report = validateModelOutput({ inputBytes: bytes['input.raw.json'], outputBytes: bytes['output.raw.json'], runtimeSnapshot: parse(bytes['runtime.json']), state: privateData.state });
      const comparison = compareCheckpoint({ checkpoint: privateData.checkpoint, output: parsedOutput });
      const statuses = Object.fromEntries(parsedOutput.completion.map(row => [row.id, row.result]));
      const actual = {
        scope: parsedOutput.scope.status, completion: statuses,
        decision: parsedOutput.decision.status, next_action: parsedOutput.next_action.type,
        question_count: parsedOutput.questions.length,
        c03_reason: parsedOutput.completion.find(row => row.id === 'F01-C03').reason,
        automatic_status: report.automatic.status,
        v06_result: report.automatic.checks.find(check => check.id === 'V06')?.result,
        expectation_status: comparison.status, semantic_status: report.semantic.status,
        user_final_semantic_in_original: originalResult.user_final_semantic
      };
      const checks = {
        input_hash_matches_slot: sha(bytes['input.raw.json']) === slot.input_sha256,
        input_hash_matches_result: sha(bytes['input.raw.json']) === originalResult.input_sha256,
        output_hash_matches_result: sha(bytes['output.raw.json']) === originalResult.output_sha256,
        output_matches_transport: bytes['output.raw.json'].equals(rawTransport),
        private_input_unchanged_from_new_copy: privateBytes.equals(await readFile(path.join(root, slot.private_ref))),
        parsed_output_not_mutated: beforeValidation === JSON.stringify(parsedOutput),
        automatic_passed: actual.automatic_status === 'passed',
        new_v06_did_not_reject: actual.v06_result === 'passed',
        automatic_report_matches_historical: isDeepStrictEqual(report, originalResult.automatic_report),
        expectation_report_matches_historical: isDeepStrictEqual(comparison, originalResult.expectation_report),
        expectation_status_preserved: actual.expectation_status === selected.expectedComparison,
        c03_preserved: statuses['F01-C03'] === selected.c03,
        c04_preserved: statuses['F01-C04'] === selected.c04,
        decision_preserved: actual.decision === selected.decision,
        question_presence_preserved: (actual.question_count > 0 ? 'present' : 'absent') === selected.questions,
        no_new_semantic_judgment: actual.semantic_status === 'not_run' && comparison.semantic_assessed === false,
        historical_final_status_not_rewritten: actual.user_final_semantic_in_original === 'not_run'
      };
      Object.assign(item, {
        actual, checks, status: Object.values(checks).every(Boolean) ? 'passed' : 'failed',
        provenance: {
          original_folder: `${originalRel}/${folder}`, private_ref: `${originalRel}/${slot.private_ref}`,
          confirmation_ref: confirmationRel, confirmation_sha256: sha(confirmationBytes),
          input_sha256: sha(bytes['input.raw.json']), output_sha256: sha(bytes['output.raw.json']),
          runtime_sha256: sha(bytes['runtime.json']), private_sha256: sha(privateBytes)
        },
        meaning: selected.group === 'confirmed_semantic_error'
          ? 'Previously confirmed: C03=met is inappropriate; expected not_met. Faithful summary and scene question remain appropriate. No new meaning assessment.'
          : 'Previously confirmed designated state and question presence. Other fields and repetitions are not newly approved.',
        mismatch_fields: comparison.mismatches.map(row => row.field)
      });
      await save(`${replayId}/new-automatic-report.json`, report);
      await save(`${replayId}/new-expectation-report.json`, comparison);
    } catch (error) {
      item.error = { name: error.name, message: error.message, stack: error.stack };
    }
    await save(`${replayId}/regression.json`, item);
    rows.push(item);
  }
  for (const file of snapshot) {
    const current = await readFile(path.join(root, file.path));
    if (current.length !== file.bytes || sha(current) !== file.sha256) issues.push(`Candidate changed during audit: ${file.path}`);
  }
  for (const file of originalsRead.values()) await checkedOriginal(file.path);
} catch (error) {
  issues.push({ name: error.name, message: error.message, stack: error.stack });
}
const summary = {
  date: '2026-11-29', timezone: 'Asia/Seoul', kind: 'offline_preserved_output_regression',
  status: rows.length === 15 && rows.every(row => row.status === 'passed') && issues.length === 0 ? 'passed' : 'failed',
  actual_model_calls: 0, model_semantic_improvement: 'not_evaluated',
  rows: rows.length, regression_passed: rows.filter(row => row.status === 'passed').length,
  automatic_passed: rows.filter(row => row.actual?.automatic_status === 'passed').length,
  expectation_passed: rows.filter(row => row.actual?.expectation_status === 'passed').length,
  expectation_failed: rows.filter(row => row.actual?.expectation_status === 'failed').length,
  confirmed_error_outputs: rows.filter(row => row.group === 'confirmed_semantic_error').length,
  confirmed_normal_outputs: rows.filter(row => row.group === 'confirmed_normal_boundary').length,
  interpretation: 'Regression passed means 7 known semantic failures remain visible and 8 normal boundaries are not newly rejected; it does not mean 15 correct model outputs.',
  original_files_verified: originalsRead.size, issues,
  failed_regressions: rows.filter(row => row.status !== 'passed').map(row => row.replay_id)
};
await save('originals-read.json', { files: [...originalsRead.values()] });
await save('rows.json', rows);
await save('summary.json', summary);
process.stdout.write(JSON.stringify({ ...summary, record_ref: relative(path.join(out, 'summary.json')) }) + '\n');
if (summary.status !== 'passed') process.exitCode = 1;
