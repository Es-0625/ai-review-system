import {FOCUS_NAMES, auditTargetContainment} from './vendor/exposure.mjs';

const events = ['body.start', 'after-hook.end'];
const schema = ['entry', 'event', 'monotonic_ns', 'nonce', 'pid', 'ppid', 'sequence', 'test_name'].join();
const positivePid = value => Number.isSafeInteger(value) && value > 0;
const stamp = value => typeof value === 'string' && /^[1-9]\d*$/.test(value) ? BigInt(value) : null;

export function auditCommon({jsonl, target, runnerPid, nonce, read_error} = {}) {
  const issues = [], rows = [], windows = [];
  if (read_error) issues.push({code: 'COMMON_READ_ERROR', message: read_error});
  if (typeof jsonl !== 'string' || jsonl.length === 0) {
    return {status: 'unavailable', rows, windows, issues: [...issues, {code: 'COMMON_EVIDENCE_MISSING'}]};
  }
  if (!jsonl.endsWith('\n')) issues.push({code: 'COMMON_UNTERMINATED_JSONL'});
  const lines = jsonl.split('\n');
  if (lines.at(-1) === '') lines.pop();
  if (lines.length !== 4) issues.push({code: 'COMMON_RECORD_COUNT', count: lines.length});

  let prior = null;
  for (const [index, line] of lines.entries()) {
    let row;
    try {
      row = JSON.parse(line);
    } catch (error) {
      issues.push({code: 'COMMON_INVALID_JSONL', index, message: error.message});
      continue;
    }
    if (!row || Object.keys(row).sort().join() !== schema) {
      issues.push({code: 'COMMON_RECORD_FIELDS', index});
      continue;
    }
    rows.push(row);
    if (!FOCUS_NAMES.includes(row.test_name) || !events.includes(row.event)) {
      issues.push({code: 'COMMON_UNEXPECTED_EVENT', index});
    }
    if (!positivePid(row.pid) || !positivePid(row.ppid) || row.pid === row.ppid ||
        row.pid !== target?.pid || row.ppid !== runnerPid || row.entry !== target?.entry ||
        typeof nonce !== 'string' || !nonce || row.nonce !== nonce) {
      issues.push({code: 'COMMON_IDENTITY_MISMATCH', index});
    }
    if (row.sequence !== index + 1) issues.push({code: 'COMMON_SEQUENCE_GAP', index});
    const now = stamp(row.monotonic_ns);
    if (now === null || prior !== null && now <= prior) issues.push({code: 'COMMON_CLOCK_ORDER', index});
    prior = now;
  }

  for (const test_name of FOCUS_NAMES) {
    const start = rows.filter(r => r.test_name === test_name && r.event === 'body.start');
    const end = rows.filter(r => r.test_name === test_name && r.event === 'after-hook.end');
    if (start.length !== 1 || end.length !== 1) {
      issues.push({code: 'COMMON_PAIR_COUNT', test_name, starts: start.length, ends: end.length});
      continue;
    }
    if (start[0].sequence >= end[0].sequence) issues.push({code: 'COMMON_PAIR_ORDER', test_name});
    windows.push({
      test_name, pid: start[0].pid, entry: start[0].entry,
      start_ns: start[0].monotonic_ns, end_ns: end[0].monotonic_ns,
    });
  }
  if (windows.length === 2) {
    const [first, second] = windows;
    const firstEnd = stamp(first.end_ns), secondStart = stamp(second.start_ns);
    if (firstEnd !== null && secondStart !== null && firstEnd >= secondStart) {
      issues.push({code: 'COMMON_FOCUS_TEST_ORDER'});
    }
  }
  const containment = auditTargetContainment({target, windows});
  issues.push(...containment.issues);
  return {status: issues.length ? 'partial' : 'complete', rows, windows, containment, issues};
}
