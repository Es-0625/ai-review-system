import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';

async function helper() {
  const file = new URL('../observer/failure-recording.mjs', import.meta.url);
  try {
    return (await import(file)).recordAndRethrow;
  } catch (error) {
    if (error.code !== 'ERR_MODULE_NOT_FOUND' || error.url !== file.href) throw error;
    return (primary, writeRecord) => { writeRecord(); throw primary; };
  }
}

const failures = [
  ['write interruption', new Error('injected record write interruption'), error => { throw error; }],
  ['serialization', new Error('injected serialization interruption'), error => JSON.stringify({toJSON() { throw error; }})],
  ['fallback diagnostics', new Error('injected fallback interruption'), error => {
    try { throw new Error('injected logger interruption'); } catch { throw error; }
  }],
];

for (const [module, code] of [
  ['build-inputs.mjs', 'STATIC_INPUT_BUILD_FAILED'],
  ['build-inputs.mjs', 'revisionDir'],
  ['local-harness.mjs', 'AUTHORED_CHECK_FAILED'],
]) {
  test(`${module} ${code} records once and retains both errors`, async () => {
    const source = fs.readFileSync(new URL('../observer/' + module, import.meta.url), 'utf8');
    const catches = [...source.matchAll(/  } (catch \(error\) \{\r?\n[\s\S]*?\r?\n  \})/g)];
    const body = catches.find(([, block]) => block.includes(code))?.[1];
    assert.ok(body, 'Failure handler must be present');
    const invoke = new Function('primary', 'writeJSON', 'path', 'buildDir', 'revisionDir', 'directory',
      'changes', 'recordAndRethrow', 'try { throw primary; } ' + body);
    const recordAndRethrow = await helper();
    const primary = new Error('injected original operation failure');
    const run = writer => invoke(primary, writer, path, 'unused', 'unused', 'unused', [], recordAndRethrow);
    let count = 0;
    assert.throws(() => run(() => { count++; }), error => error === primary);
    assert.equal(count, 1);
    for (const [label, secondary, record] of failures) {
      count = 0;
      assert.throws(() => run(() => { count++; record(secondary); }), error => {
        assert.equal(error.cause, primary, label);
        assert.deepEqual(error.errors, [primary, secondary], label);
        return true;
      });
      assert.equal(count, 1, label);
    }
  });
}

test('direct API rethrows original when recording succeeds', async () => {
  const recordAndRethrow = await helper();
  const original = new Error('original');
  assert.throws(() => recordAndRethrow(original, () => {}), error => error === original);
});

for (const [label, secondary, record] of failures) {
  test(`direct API retains original and ${label} failure`, async () => {
    const recordAndRethrow = await helper();
    const original = new Error('original');
    assert.throws(() => recordAndRethrow(original, () => record(secondary)), error =>
      error instanceof AggregateError && error.cause === original &&
      error.errors[0] === original && error.errors[1] === secondary);
  });
}
