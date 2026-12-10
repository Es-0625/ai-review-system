import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {auditMdCell} from './md-audit.mjs';
import {readJSON, writeJSON} from './vendor/io.mjs';
import {evidenceFaults} from './evidence-regressions.mjs';

function commonMutation(label, rows) {
  return rows.map(row => JSON.stringify(row)).join('\n') + (label === 'unterminated' ? '' : '\n');
}

export function verifyScenario(suite, state, cells) {
  const last = cells.at(-1)?.audit;
  assert.equal(state.active, null);
  if (suite === 'normal') {
    assert.equal(state.blocked, false);
    assert.equal(cells.length, 4);
    for (const {audit} of cells) {
      assert.equal(audit.execution_outcome, 'passed');
      assert.equal(audit.common_evidence_status, 'complete');
      assert.equal(audit.exposure, 'concurrent_overlap_valid');
      assert.equal(audit.common.rows.length, 4);
      assert.equal(audit.tap.passed, 43);
      assert.equal(audit.lifecycle.file_lifetimes.length, 4);
      if (audit.mode === 'M') {
        assert.equal(audit.detail_trace_status, 'not_collected_by_design');
      } else {
        assert.equal(audit.detail_trace_status, 'complete');
        assert.equal(audit.detail.trace.strict.workers.length, 26);
        assert.ok(audit.detail.trace.strict.workers.every(worker => worker.exits.length === 1 && worker.exits[0].code === 1));
      }
    }
    return;
  }

  assert.equal(state.blocked, true);
  assert.equal(last?.can_continue, false);
  assert.equal(cells.length, suite === 'detail_missing' ? 2 : 1);
  assert.ok(state.cells.slice(cells.length).every(cell => cell.status === 'not_run'));
  const tapIssues = last.tap.issues.map(issue => issue.code);
  const target = last.lifecycle.file_lifetimes.find(file => file.role === 'target');
  switch (suite) {
    case 'target_exit7':
      assert.equal(target.exit?.code, 7);
      assert.equal(last.execution_outcome, 'failed');
      assert.equal(last.common_evidence_status, 'partial');
      assert.ok(last.tap.file_wrappers.some(wrapper => wrapper.exit_code === 7));
      break;
    case 'insufficient':
      assert.equal(last.execution_outcome, 'passed');
      assert.equal(last.common_evidence_status, 'complete');
      assert.equal(last.exposure, 'insufficient');
      assert.ok(last.exposure_audit.windows.every(window => window.fully_spanning_peer_pids.length === 1));
      break;
    case 'skip':
      assert.equal(last.tap.summary.skipped, 1);
      assert.ok(tapIssues.includes('DIRECTIVE_NOT_EXECUTED'));
      break;
    case 'cancel':
      assert.equal(last.tap.summary.cancelled, 1);
      assert.equal(last.execution_outcome, 'failed');
      assert.equal(last.common_evidence_status, 'partial');
      break;
    case 'missing':
      assert.equal(last.tap.missing.length, 1);
      assert.ok(tapIssues.includes('MISSING_CASES'));
      break;
    case 'duplicate':
      assert.equal(last.tap.duplicates.length, 1);
      assert.ok(tapIssues.includes('DUPLICATE_CASES'));
      break;
    case 'preservation':
      assert.equal(last.execution_outcome, 'passed');
      assert.ok(last.preservation.issues.some(issue => issue.code === 'PRESERVATION_PIN_MISMATCH' &&
        issue.stage === 'after' && issue.changed.some(file => file.endsWith('/preservation-canary.txt'))));
      break;
    case 'detail_missing':
      assert.equal(last.execution_outcome, 'passed');
      assert.equal(last.common_evidence_status, 'complete');
      assert.equal(last.detail_trace_status, 'unavailable');
      assert.equal(last.tap.passed, 43);
      break;
    default:
      throw new Error('Unknown authored check');
  }
}

function copyTraceForReplay({root, label, raw, traceSource, rebindIdentity = false}) {
  const directory = path.join(root, label);
  const trace = path.join(directory, 'target-trace');
  const native = path.join(directory, 'native-reports');
  fs.mkdirSync(directory);
  fs.mkdirSync(native);
  fs.cpSync(path.join(traceSource, 'target-trace'), trace, {recursive: true, errorOnExist: true, force: false});
  const identity = readJSON(path.join(traceSource, 'target-identity.json'));
  if (rebindIdentity) identity.trace_directory = trace;
  writeJSON(path.join(directory, 'target-identity.json'), identity);
  return {raw: {...raw, directory}, trace};
}

export function checkAuditReplays({directory, minimal, detailed, save}) {
  const checked = [];
  const rows = minimal.audit.common.rows;
  const variants = [
    ['missing', rows.slice(0, 3), 'COMMON_PAIR_COUNT'],
    ['duplicate', [...rows, rows[0]], 'COMMON_RECORD_COUNT'],
    ['pid', [{...rows[0], pid: rows[0].ppid}, ...rows.slice(1)], 'COMMON_IDENTITY_MISMATCH'],
    ['parent_pid', [{...rows[0], ppid: rows[0].pid}, ...rows.slice(1)], 'COMMON_IDENTITY_MISMATCH'],
    ['entry', [{...rows[0], entry: minimal.raw.files[1].entry}, ...rows.slice(1)], 'COMMON_IDENTITY_MISMATCH'],
    ['unterminated', rows, 'COMMON_UNTERMINATED_JSONL'],
  ];
  const record = (label, audit) => {
    save('replayed-' + label + '.json', audit);
    assert.equal(audit.can_continue, false);
    checked.push(label);
  };
  for (const [label, markers, issue] of variants) {
    const audit = auditMdCell({...minimal.raw, common_jsonl: commonMutation(label, markers)});
    record(label, audit);
    assert.equal(audit.common_evidence_status, 'partial');
    assert.ok(audit.common.issues.some(row => row.code === issue));
  }

  const {raw} = minimal;
  const contaminated = copyTraceForReplay({
    root: directory, label: 'm-contamination', raw, traceSource: detailed.raw.directory,
  });
  const contamination = auditMdCell(contaminated.raw);
  record('m-contamination', contamination);
  assert.equal(contamination.detail_trace_status, 'contaminated');
  assert.ok(contamination.capture.issues.some(issue => issue.code === 'CAPTURE_SLOT_IDENTITY'));

  const incomplete = copyTraceForReplay({
    root: directory, label: 'd-incomplete-worker', raw: detailed.raw,
    traceSource: detailed.raw.directory, rebindIdentity: true,
  });
  const main = fs.readdirSync(incomplete.trace).find(file => file.endsWith('-thread-0.jsonl'));
  const trace = path.join(incomplete.trace, main);
  const detailRows = fs.readFileSync(trace, 'utf8').trimEnd().split('\n');
  const settlement = detailRows.findIndex(line => JSON.parse(line).event === 'worker.terminate.settled');
  assert.ok(settlement >= 0);
  detailRows.splice(settlement, 1);
  fs.writeFileSync(trace, detailRows.join('\n') + '\n');
  const incompleteWorker = auditMdCell(incomplete.raw);
  record('d-incomplete-worker', incompleteWorker);
  assert.equal(incompleteWorker.detail_trace_status, 'partial');
  assert.equal(incompleteWorker.execution_outcome, 'passed');
  assert.ok(incompleteWorker.detail.issues.some(issue => issue.code === 'MISSING_TERMINATE_SETTLEMENT'));

  const events = structuredClone(raw.clock.events);
  events[2].raw.sequence = 7;
  const invalidClock = auditMdCell({...raw, clock: {...raw.clock, events, complete: true}});
  record('clock-identity', invalidClock);
  assert.equal(invalidClock.exposure, 'unavailable');
  assert.ok(invalidClock.clock.issues.some(issue => issue.code === 'CLOCK_RAW_SUMMARY_MISMATCH'));

  for (const [label, tampered, code] of evidenceFaults(minimal.raw, detailed.raw)) {
    const audit = auditMdCell(tampered);
    record(label, audit);
    assert.ok(audit.capture.issues.some(issue => issue.code === code), label);
    assert.equal(audit.common_evidence_status, 'partial');
    if (label === 'truncated-pins') assert.equal(audit.preservation.complete, false);
    if (label === 'contradictory-streams') {
      assert.deepEqual(audit.capture.issues.filter(issue => issue.code === code).map(issue => issue.stream), ['stdout', 'stderr']);
    }
  }
  const badWriter = auditMdCell({...raw, stderr_text: raw.stderr_text +
    'M07_MD_COMMON_WRITE_FAILURE {"message":"authored failure report"}\n'});
  record('common-marker-writer', badWriter);
  assert.ok(badWriter.common.issues.some(issue => issue.code === 'COMMON_WRITE_FAILURE'));
  return checked;
}
