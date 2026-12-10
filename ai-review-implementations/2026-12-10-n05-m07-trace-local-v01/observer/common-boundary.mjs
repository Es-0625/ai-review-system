import {openSync, writeSync} from 'node:fs';
import {isAbsolute, resolve} from 'node:path';
import {isMainThread} from 'node:worker_threads';

const stale = 'latency worker stale result cannot authorize';
const mixed = 'latency worker mixed result cannot authorize';
let sink;
let sequence = 0;

function reportFailure(error, test_name, event, identity) {
  // A recorder error must leave the test's body and cleanup error path intact.
  // If stderr also fails, the absent/truncated marker still fails the audit.
  try {
    writeSync(2, 'M07_MD_COMMON_WRITE_FAILURE ' + JSON.stringify({
      ...identity, test_name, event, code: error.code ?? null, message: error.message,
    }) + '\n');
  } catch {
    // An unavailable fallback sink cannot replace the original test exception.
  }
}

export function recordCommonBoundary(test_name, event) {
  if (!isMainThread || (test_name !== stale && test_name !== mixed)) return;
  const file = process.env.M07_MD_COMMON_FILE;
  if (file === undefined) return;
  const entry = process.env.M07_MD_TARGET_ENTRY;
  const nonce = process.env.M07_MD_NONCE;
  const identity = {pid: process.pid, ppid: process.ppid, entry, nonce};
  try {
    if (process.env.NODE_TEST_CONTEXT === undefined || !process.argv[1] ||
        entry !== resolve(process.argv[1]) || process.env.M07_MD_RUNNER_PID !== String(process.ppid) ||
        !isAbsolute(file) || !nonce || (event !== 'body.start' && event !== 'after-hook.end')) {
      throw new Error('Invalid M/D boundary observer identity or event');
    }
    const monotonic_ns = process.hrtime.bigint().toString();
    sink ??= openSync(file, 'wx');
    const bytes = Buffer.from(JSON.stringify({
      event, test_name, ...identity, sequence: ++sequence, monotonic_ns,
    }) + '\n');
    if (writeSync(sink, bytes) !== bytes.length) throw new Error('Incomplete M/D boundary record write');
  } catch (error) {
    reportFailure(error, test_name, event, identity);
  }
}
