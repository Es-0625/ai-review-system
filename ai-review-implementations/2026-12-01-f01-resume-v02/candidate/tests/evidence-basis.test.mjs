import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve, sep } from 'node:path';
import { evidenceDefinition, fixtureBytes, projectRoot, runEvidenceCase, assertEvidenceCase, recordEvidenceCases } from './evidence-fixtures.mjs';

const testRoot = join(projectRoot, 'tests');
function temporaryDirectory(t) {
  const directory = mkdtempSync(join(testRoot, '.evidence-test-'));
  t.after(() => {
    assert.ok(resolve(directory).startsWith(resolve(testRoot) + sep));
    rmSync(directory, { recursive: true });
  });
  return directory;
}

for (const caseSpec of evidenceDefinition.cases) {
  test(`evidence ${caseSpec.id}: ${caseSpec.title} — validator and workflow`, async t => {
    const run = await runEvidenceCase(caseSpec, join(temporaryDirectory(t), caseSpec.id));
    assertEvidenceCase(run);
    const persisted = JSON.parse(readFileSync(run.outcomeRecord.record_ref, 'utf8'));
    assert.deepEqual(persisted.observed, caseSpec.expected);
    assert.equal(persisted.match, true);
  });
}

test('evidence definitions preserve 14 boundaries, exact legacy lineage and independent runtime', () => {
  assert.deepEqual(evidenceDefinition.cases.map(c => c.id), ['P01', 'P02', 'P03', 'P04', 'P05', 'P06', 'N01', 'N02', 'N03', 'N04', 'N05', 'N06', 'N07', 'N08']);
  assert.equal(evidenceDefinition.candidate_id, 'N02-F01-0.2');
  assert.equal(evidenceDefinition.prompt_version, 'F01-PROMPT-0.3.1');
  assert.equal(evidenceDefinition.contract_version, 'F01-CONTRACT-0.3');
  assert.equal(evidenceDefinition.runtime_fixture.kind, 'synthetic_independent_runtime_fixture');
  assert.deepEqual(evidenceDefinition.runtime_fixture.runtime, {
    control: 'none', control_refs: [],
    authorization: { clarify: true, next_review: true, external_lookup: false, execute_changes: false, new_sessions: false },
    budget: { mode: 'record_only', policy_id: null, status: 'not_applicable' }, input_status: 'complete'
  });
  for (const [id, legacy] of [['N01', 'd08'], ['P05', 'd12']]) {
    const c = evidenceDefinition.cases.find(item => item.id === id);
    for (const kind of ['input', 'output']) assert.deepEqual(fixtureBytes(c[kind]), readFileSync(join(projectRoot, `fixtures/legacy-${legacy}/${kind}.raw.json`)));
    assert.equal(c.provenance.output_kind, 'legacy_actual_model_output_exact_bytes_replay');
  }
  const original = JSON.parse(fixtureBytes(evidenceDefinition.cases.find(c => c.id === 'N01').output));
  const split = JSON.parse(fixtureBytes(evidenceDefinition.cases.find(c => c.id === 'P03').output));
  assert.equal(split.summary.background.length, 2);
  assert.deepEqual(split.summary.background.map(item => item.basis), ['user_explicit', 'provided_claim']);
  assert.deepEqual(split.summary.background[0].refs, [{ source_id: 'D08-U01', line_start: 1, line_end: 1 }]);
  assert.deepEqual(split.summary.background[1].refs, [{ source_id: 'D08-D01', line_start: 1, line_end: 2 }]);
  split.summary.background = original.summary.background;
  assert.deepEqual(split, original, 'D08 derived fixture changes only the split background items');
  for (const c of evidenceDefinition.cases) {
    assert.equal(c.provenance.actual_model_calls_in_this_run, 0);
    assert.equal(c.expected.semantic, 'not_run');
    assert.ok(JSON.parse(fixtureBytes(c.input)).sources.every(source => source.synthetic === true));
  }
});

test('evidence recorder refuses an existing output directory without overwriting or appending', async t => {
  const directory = join(temporaryDirectory(t), 'already-recorded');
  mkdirSync(directory);
  const marker = join(directory, 'preserved.txt');
  writeFileSync(marker, 'preserve exact bytes\r\n', { flag: 'wx' });
  await assert.rejects(recordEvidenceCases(directory), { code: 'EEXIST' });
  assert.equal(readFileSync(marker, 'utf8'), 'preserve exact bytes\r\n');
  assert.deepEqual(readdirSync(directory), ['preserved.txt']);
});
