import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';
test('scoped adjudication has a production inspection entry point', async () => {
  const module = new URL('../adoption.mjs', import.meta.url);
  assert.ok(existsSync(module), 'Missing scoped-adjudication gate implementation');
  const {inspectEvidence} = await import(module);
  const result = await inspectEvidence();
  assert.equal(result.original_trial_passed, false);
  assert.equal(result.counts.historical_matched, 24);
  assert.equal(result.counts.scoped_user_adjudicated, 3);
});
