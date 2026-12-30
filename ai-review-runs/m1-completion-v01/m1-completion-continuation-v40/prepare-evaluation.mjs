/** Derived C39 preparation: activate only for the explicitly supplied new records. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {inspectPrepared, inspectEnvironment, inspectLiveAuthority} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/authority.mjs';
import {descriptor, verifyPin, read, bytes, INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
import {protectControl, failureError} from './control-restoration.mjs';
import {explicitDirectory, recordWriter, captureControl, restoreControl, isEntrypoint, writeResult, printFailure} from './evaluation-records.mjs';

/** Dependency seam isolates local tests; CLI always uses the unchanged Nv03 API. */
export async function prepareEvaluation({recordDirectory, preflightDirectory, authorizationQuote}, dependencies = {}) {
  const deps = {inspectPrepared, inspectEnvironment, inspectLiveAuthority, ...dependencies};
  const H = explicitDirectory(recordDirectory), P = explicitDirectory(preflightDirectory), save = recordWriter(H);
  const snapshot = captureControl(H), {before, original, controlFile} = snapshot;
  before.records.forEach(verifyPin);
  const prior = read(path.join(P, 'preflight-result-v01.json'));
  assert.equal(prior.status, 'passed_zero_turn_preflight');
  const priorReadiness = read(path.join(P, 'readiness-result-v01.json'));
  const preparationRef = priorReadiness.preparation, prepared = deps.inspectPrepared(preparationRef);
  const p = prepared.coordinates, environmentRef = prior.environment;
  assert.equal(path.resolve(p.evaluation_control), path.resolve(controlFile));
  deps.inspectEnvironment({environmentRef, prepared});
  assert.equal(fs.existsSync(p.run_directory), false); assert.equal(read(p.probe_control).authorized, false);
  assert.deepEqual(fs.readFileSync(controlFile), snapshot.originalBytes, 'Control changed after the original snapshot');
  const messageFile = path.join(H, 'captured-user-message.txt');
  assert.ok(typeof authorizationQuote === 'string' && authorizationQuote.trim(), 'Explicit authorization quote required');
  assert.ok(fs.readFileSync(messageFile, 'utf8').includes(authorizationQuote), 'Quote must match the captured user message');
  const grant = read(path.join(path.dirname(preparationRef.record_ref), 'evaluation-grant.template.json'));
  Object.assign(grant, {authorized: true, source_kind: 'explicit_new_user_message', user_message: descriptor(messageFile),
    authorization_quote: authorizationQuote, issued_at: new Date().toISOString(), environment: environmentRef});
  const grantRef = save('evaluation-grant-v01.json', grant);
  const control = {...original, action: 'run', authorized: true, grant: grantRef};
  save('evaluation-control-active-v01.json', control);
  const options = {preparationRef, grantRef, environmentRef};
  let readyResult;
  const outcome = await protectControl({
    retainOnSuccess: true,
    restore: () => restoreControl(snapshot),
    completion: () => readyResult === undefined ? undefined : deps.publishResult?.(readyResult),
    operation: () => {
      // Activation itself may partially write and throw, so it is inside protection.
      fs.writeFileSync(controlFile, bytes(control));
      deps.inspectLiveAuthority(options);
      save('evaluation-options-v01.json', options);
      save('host-session-v01.json', {host_id: 'codex-primary-host', session_id: 'C40-host-' + crypto.randomUUID(),
        identity_kind: 'locally_assigned_host_assessment_session', actual_chat_session_id: 'not_available', origin: 'live_host_ai'});
      const result = {status: 'passed_live_evaluation_readiness', preparation: preparationRef, environment: environmentRef, evaluation_grant: grantRef,
        source_closure_files: priorReadiness.source_closure_files, prior_local_tests: priorReadiness.prior_local_tests, prior_suite_rerun: false,
        planned_observations: 57, planned_max_dispatches: 84, original_records: before.records.length, probe_repeated: false,
        probe_authorized: false, evaluation_authorized: true, current_evaluation_control: descriptor(controlFile), actual_model_calls: 0, ...INVARIANTS};
      assert.deepEqual(globalThis.localForbiddenAttempts, []);
      save('readiness-result-v01.json', result);
      readyResult = result;
      return result;
    }
  });
  if (outcome.failures.length) throw failureError(outcome.failures);
  return outcome.value;
}

if (isEntrypoint(import.meta.url)) {
  try {
    assert.equal(process.argv.length, 5, 'Usage: prepare-evaluation.mjs <record-directory> <preflight-directory> <exact-authorization-quote>');
    await prepareEvaluation({recordDirectory: process.argv[2], preflightDirectory: process.argv[3], authorizationQuote: process.argv[4]}, {publishResult: writeResult});
  } catch (error) { printFailure(error); }
}
