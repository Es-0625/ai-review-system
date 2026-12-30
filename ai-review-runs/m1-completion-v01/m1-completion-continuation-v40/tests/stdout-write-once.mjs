/** Local stream test only: no evaluation, authority inspection, or control writes. */
import assert from 'node:assert/strict';
import {writeResult} from '../evaluation-records.mjs';
const listenersBefore = process.stdout.listenerCount('error');
let observed;
try { await writeResult({kind: 'local_closed_stdout_test'}); }
catch (error) { observed = error; }
await new Promise(resolve => setImmediate(resolve));
assert.equal(observed?.code, 'EPIPE', 'A closed stdout reader must report the real pipe error');
assert.equal(process.stdout.listenerCount('error'), listenersBefore, 'Write error listener must be consumed');
assert.deepEqual(globalThis.localForbiddenAttempts, []);
process.stderr.write(JSON.stringify({status: 'passed_local_closed_stdout_test', error_code: observed.code,
  retained_error_listener_count: 0, actual_model_calls: 0, actual_probe_calls: 0, forbidden_attempts: []}) + '\n');
