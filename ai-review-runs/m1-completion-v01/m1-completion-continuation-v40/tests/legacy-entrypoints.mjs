/** Test-only reproduction of C39's exception boundaries; never a live entrypoint.
 * Inputs/outputs are adapted to temporary records. The defective try/finally
 * placement is kept: prepare protects only inspectLiveAuthority; run performs
 * startup outside finally and completion-save before restoration in finally.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {descriptor, verifyPin, read, bytes, INVARIANTS} from '../../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
const save = (directory, name, value) => {
  const file = path.join(directory, name);
  fs.writeFileSync(file, bytes(value), {flag: 'wx'});
  return descriptor(file);
};

export async function prepareEvaluation({recordDirectory: H, preflightDirectory: P, authorizationQuote}, deps) {
  const before = read(path.join(H, 'preservation-before.json'));
  before.records.forEach(verifyPin); verifyPin(before.control_snapshot);
  const prior = read(path.join(P, 'preflight-result-v01.json'));
  assert.equal(prior.status, 'passed_zero_turn_preflight');
  const preparationRef = read(path.join(P, 'readiness-result-v01.json')).preparation;
  const prepared = deps.inspectPrepared(preparationRef), p = prepared.coordinates, environmentRef = prior.environment;
  deps.inspectEnvironment({environmentRef, prepared});
  assert.equal(fs.existsSync(p.run_directory), false); assert.equal(read(p.probe_control).authorized, false);
  const original = read(p.evaluation_control);
  assert.equal(original.action, 'pause'); assert.equal(original.authorized, false); assert.equal(original.grant, null);
  const grant = read(path.join(path.dirname(preparationRef.record_ref), 'evaluation-grant.template.json'));
  Object.assign(grant, {authorized: true, source_kind: 'explicit_new_user_message', user_message: descriptor(path.join(H, 'captured-user-message.txt')), authorization_quote: authorizationQuote, issued_at: new Date().toISOString(), environment: environmentRef});
  const grantRef = save(H, 'evaluation-grant-v01.json', grant), control = {...original, action: 'run', authorized: true, grant: grantRef};
  save(H, 'evaluation-control-active-v01.json', control);
  const options = {preparationRef, grantRef, environmentRef};
  fs.writeFileSync(p.evaluation_control, bytes(control));
  try { deps.inspectLiveAuthority(options); }
  catch (error) { fs.writeFileSync(p.evaluation_control, fs.readFileSync(before.control_snapshot.record_ref)); throw error; }
  save(H, 'evaluation-options-v01.json', options);
  save(H, 'host-session-v01.json', {host_id: 'codex-primary-host', session_id: 'legacy-local-only'});
  const result = {status: 'passed_live_evaluation_readiness', ...INVARIANTS};
  save(H, 'readiness-result-v01.json', result);
  return result;
}

export async function runEvaluation({recordDirectory: H}, deps) {
  assert.equal(read(path.join(H, 'readiness-result-v01.json')).status, 'passed_live_evaluation_readiness');
  const options = read(path.join(H, 'evaluation-options-v01.json')), authority = deps.inspectLiveAuthority(options);
  const before = read(path.join(H, 'preservation-before.json')); verifyPin(before.control_snapshot);
  save(H, 'execution-start-v01.json', {automatic_retries: 0, ...INVARIANTS});
  let report = null, error = null;
  try { report = await deps.runLive({...options, signal: new AbortController().signal}); }
  catch (e) { error = {code: e.code ?? null, message: String(e.message)}; }
  finally {
    save(H, 'evaluation-control-at-completion-v01.json', read(authority.coordinates.evaluation_control));
    fs.writeFileSync(authority.coordinates.evaluation_control, fs.readFileSync(before.control_snapshot.record_ref));
  }
  const result = {status: report?.status ?? 'failed_before_report', error, evaluation_control_restored: true, automatic_retries: 0, ...INVARIANTS};
  save(H, 'execution-result-v01.json', result);
  return result;
}
