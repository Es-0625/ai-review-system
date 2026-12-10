import fs from 'node:fs';
import path from 'node:path';
import {auditClockBrackets} from './vendor/exposure.mjs';
import {stable} from './vendor/io.mjs';

const expectedOrder = ['spawn', 'request', 'reply', 'request', 'reply', 'exit', 'close'];
const stamp = value => typeof value === 'string' && /^\d+$/.test(value) ? BigInt(value) : null;
const terminal = row => row && Object.hasOwn(row, 'code') && Object.hasOwn(row, 'signal')
  ? {code: row.code, signal: row.signal} : null;

function readEventRows(directory) {
  const filename = path.join(directory, 'clock-events.jsonl');
  if (!fs.lstatSync(filename).isFile()) throw new Error('Clock evidence must be a regular file');
  const text = fs.readFileSync(filename, 'utf8');
  if (!text.endsWith('\n')) throw new Error('Missing or unterminated clock event JSONL');
  const rows = text.slice(0, -1).split('\n').map(line => JSON.parse(line));
  if (rows.some(row => !row || typeof row.event !== 'string')) throw new Error('Invalid clock event JSONL');
  return rows;
}

export function auditLocalClockCapture(directory, summary, nonce, observerPid) {
  const issues = [], samples = [];
  let events;
  try {
    events = readEventRows(directory);
  } catch (error) {
    return {complete: false, samples, issues: [{code: 'CLOCK_RAW_EVENT_READ_ERROR', message: error.message}]};
  }
  if (stable(events.map(row => row.event)) !== stable(expectedOrder)) issues.push({code: 'CLOCK_EVENT_SEQUENCE'});
  if (stable(events) !== stable(summary?.events)) issues.push({code: 'CLOCK_RAW_SUMMARY_MISMATCH'});
  let prior = null;
  for (const [index, event] of events.entries()) {
    const now = stamp(event.monotonic_ns);
    if (now === null || prior !== null && now < prior) issues.push({code: 'CLOCK_RAW_TIMESTAMPS_INVALID', index});
    prior = now;
  }
  const childPid = events[0]?.child_pid;
  const exit = terminal(events[5]), close = terminal(events[6]);
  if (!Number.isSafeInteger(childPid) || childPid <= 0 || childPid === observerPid ||
      exit?.code !== 0 || exit.signal !== null || close?.code !== 0 || close.signal !== null) {
    issues.push({code: 'CLOCK_CHILD_LIFECYCLE'});
  }
  for (const [index, requestIndex] of [1, 3].entries()) {
    const request = events[requestIndex], reply = events[requestIndex + 1], raw = reply?.raw;
    if (request?.sequence !== index + 1 || raw?.sequence !== index + 1 || raw?.event !== 'clock.reply' ||
        raw?.parent_pid !== observerPid || raw?.child_pid !== childPid) {
      issues.push({code: 'CLOCK_REPLY_IDENTITY_OR_ORDER', index});
    }
    const sent = stamp(request?.sent_ns), received = stamp(reply?.received_ns);
    const requestAt = stamp(request?.monotonic_ns), replyAt = stamp(reply?.monotonic_ns);
    if (sent === null || received === null || requestAt === null || replyAt === null ||
        sent > requestAt || requestAt > received || received > replyAt) {
      issues.push({code: 'CLOCK_RAW_BRACKET_TIMESTAMPS_INVALID', index});
    }
    samples.push({
      nonce: raw?.nonce, parent_pid: raw?.parent_pid, child_pid: raw?.child_pid,
      parent_send_ns: request?.sent_ns, child_ns: raw?.child_ns, parent_receive_ns: reply?.received_ns,
    });
  }
  const brackets = auditClockBrackets({samples, nonce});
  issues.push(...brackets.issues);
  // Check the stored projection only after the source rows yielded valid samples.
  if (brackets.complete &&
      (stable(samples) !== stable(summary?.samples) || stable(exit) !== stable(summary?.exit) ||
      stable(close) !== stable(summary?.close) || summary?.nonce !== nonce ||
      summary?.spawn_error !== null || summary?.synthetic !== true)) {
    issues.push({code: 'CLOCK_RAW_SUMMARY_PROJECTION_MISMATCH'});
  }
  return {...brackets, issues, complete: issues.length === 0, raw_event_count: events.length};
}
