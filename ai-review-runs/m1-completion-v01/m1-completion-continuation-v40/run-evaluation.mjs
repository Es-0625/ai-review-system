/** Derived C39 execution: one controller invocation and restoration on every exit. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {runLive} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/index.mjs';
import {inspectLiveAuthority} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/authority.mjs';
import {descriptor, read, INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
import {protectControl, failureError, failureRecords} from './control-restoration.mjs';
import {explicitDirectory, recordWriter, captureControl, restoreControl, isEntrypoint, printFailure} from './evaluation-records.mjs';

/** Local tests replace only authority/runtime boundaries; no injection reaches runLive. */
export async function runEvaluation({recordDirectory}, dependencies = {}) {
  const deps = {inspectLiveAuthority, runLive, ...dependencies};
  const H = explicitDirectory(recordDirectory), save = recordWriter(H), snapshot = captureControl(H);
  let report = null, authority = null, signalHandlersInstalled = false;
  const abort = new AbortController(), stop = () => abort.abort();
  const outcome = await protectControl({
    operation: async () => {
      assert.equal(read(path.join(H, 'readiness-result-v01.json')).status, 'passed_live_evaluation_readiness');
      const options = read(path.join(H, 'evaluation-options-v01.json'));
      authority = deps.inspectLiveAuthority(options);
      assert.equal(path.resolve(authority.coordinates.evaluation_control), path.resolve(snapshot.controlFile), 'Authority and original control locations differ');
      process.once('SIGINT', stop); process.once('SIGTERM', stop); signalHandlersInstalled = true;
      save('execution-start-v01.json', {started_at: new Date().toISOString(), options: descriptor(path.join(H, 'evaluation-options-v01.json')),
        entrypoint: descriptor(fileURLToPath(import.meta.url)), automatic_retries: 0, ...INVARIANTS});
      report = await deps.runLive({...options, signal: abort.signal});
      return report;
    },
    completion: () => save('evaluation-control-at-completion-v01.json', read(snapshot.controlFile)),
    restore: () => restoreControl(snapshot)
  });
  if (signalHandlersInstalled) { process.off('SIGINT', stop); process.off('SIGTERM', stop); }
  const failures = outcome.failures;
  let details = {};
  try {
    if (outcome.restored && authority) assert.equal(read(authority.coordinates.probe_control).authorized, false);
    const reportFile = authority ? path.join(authority.coordinates.run_directory, 'report.json') : null;
    details = {report: reportFile && fs.existsSync(reportFile) ? descriptor(reportFile) : null,
      observed: report?.rows.filter(r => r.observed).length ?? null, valid: report?.rows.filter(r => r.status === 'valid').length ?? null,
      failed: report?.rows.filter(r => r.status === 'failed').length ?? null, unavailable: report?.rows.filter(r => r.status === 'unavailable').length ?? null,
      not_run: report?.rows.filter(r => r.status === 'not_run').length ?? null, stop: report?.stop ?? null, accounting: report?.accounting ?? null};
  } catch (error) { failures.push({phase: 'result-inspection', error}); }
  const makeResult = () => ({status: failures.length ? 'failed_execution_wrapper' : report?.status ?? 'failed_before_report',
    error: failureRecords(failures)[0] ?? null, errors: failureRecords(failures), report_status: report?.status ?? null, ...details,
    completed_at: new Date().toISOString(), planned_observations: 57, evaluation_authorized: outcome.restored ? false : null,
    evaluation_control_restored: outcome.restored, restoration_attempted: outcome.restorationAttempted, automatic_retries: 0, ...INVARIANTS});
  let result = makeResult();
  try { save('execution-result-v01.json', result); }
  catch (error) { failures.push({phase: 'execution-result', error}); result = makeResult(); }
  if (failures.length) throw failureError(failures, result);
  return result;
}

if (isEntrypoint(import.meta.url)) {
  try {
    assert.equal(process.argv.length, 3, 'Usage: run-evaluation.mjs <record-directory>');
    const result = await runEvaluation({recordDirectory: process.argv[2]});
    console.log(JSON.stringify(result));
    if (result.status !== 'finished_provisional_live_regression') process.exitCode = 1;
  } catch (error) { printFailure(error); }
}
