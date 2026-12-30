/** Shared record I/O; no activation, runtime or filesystem access on import. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {bytes, descriptor, hash, read, verifyPin} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
import {failureRecords} from './control-restoration.mjs';

export function explicitDirectory(directory) {
  assert.ok(typeof directory === 'string' && directory.trim(), 'Explicit record directory required');
  const resolved = path.resolve(directory);
  assert.equal(fs.statSync(resolved).isDirectory(), true, 'Record directory must already exist');
  return resolved;
}

export function recordWriter(directory) {
  return (name, value) => {
    const file = path.join(directory, name);
    fs.writeFileSync(file, bytes(value), {flag: 'wx'});
    return descriptor(file);
  };
}

/** Read only the minimum trustworthy restoration context before entering protection. */
export function captureControl(directory) {
  const before = read(path.join(directory, 'preservation-before.json'));
  verifyPin(before.control_snapshot);
  const originalBytes = fs.readFileSync(before.control_snapshot.record_ref);
  assert.equal(hash(originalBytes), before.control_snapshot.sha256, 'Snapshot changed while being captured');
  assert.equal(originalBytes.length, before.control_snapshot.bytes);
  const controlFile = before.evaluation_control?.record_ref;
  assert.ok(typeof controlFile === 'string' && path.isAbsolute(controlFile), 'Original control location required');
  assert.notEqual(path.resolve(controlFile), path.resolve(before.control_snapshot.record_ref), 'Snapshot must be separate from the live control');
  assert.equal(before.evaluation_control.sha256, before.control_snapshot.sha256);
  assert.equal(before.evaluation_control.bytes, before.control_snapshot.bytes);
  const original = JSON.parse(originalBytes.toString('utf8'));
  assert.equal(original.action, 'pause'); assert.equal(original.authorized, false); assert.equal(original.grant, null);
  // Bind the restoration target to the descriptor already carried by the original
  // control, without depending on later readiness/options or current active bytes.
  assert.equal(original.schema_version, 'F01-REGRESSION-CONTROL-0.1', 'Original control schema cannot bind preparation');
  const preparationRef = original.preparation;
  assert.ok(preparationRef && typeof preparationRef.record_ref === 'string' && path.isAbsolute(preparationRef.record_ref), 'Snapshot preparation descriptor required');
  verifyPin(preparationRef);
  const preparationBytes = fs.readFileSync(preparationRef.record_ref);
  assert.equal(hash(preparationBytes), preparationRef.sha256, 'Preparation changed while being captured');
  assert.equal(preparationBytes.length, preparationRef.bytes);
  const coordinates = JSON.parse(preparationBytes.toString('utf8'));
  assert.equal(coordinates.schema_version, 'F01-REGRESSION-PREPARATION-0.1', 'Pinned preparation schema required');
  assert.ok(typeof original.run_id === 'string' && original.run_id.trim(), 'Original control run_id required for preparation binding');
  assert.equal(coordinates.run_id, original.run_id, 'Original control run_id differs from pinned preparation');
  assert.ok(typeof coordinates.evaluation_control === 'string' && path.isAbsolute(coordinates.evaluation_control), 'Pinned preparation evaluation control target required');
  const expectedControl = path.join(path.dirname(path.resolve(preparationRef.record_ref)), 'evaluation-control.json');
  assert.equal(path.resolve(coordinates.evaluation_control), expectedControl, 'Preparation coordinates must use their own evaluation control target');
  assert.equal(path.resolve(controlFile), path.resolve(coordinates.evaluation_control), 'Original control target differs from pinned preparation coordinates');
  return {before, controlFile, original, originalBytes};
}

export function restoreControl({controlFile, originalBytes}) {
  fs.writeFileSync(controlFile, originalBytes);
  assert.deepEqual(fs.readFileSync(controlFile), originalBytes, 'Restored control differs from original bytes');
}

export const isEntrypoint = url => Boolean(process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(url));
/** Wait for this write's completion; keep the error listener for a failed
 * Writable callback's corresponding error event so it cannot escape cleanup. */
export function writeResult(result, stream = process.stdout) {
  return new Promise((resolve, reject) => {
    const onError = error => reject(error);
    stream.once('error', onError);
    try {
      stream.write(JSON.stringify(result) + '\n', error => {
        if (error) { reject(error); return; }
        stream.off('error', onError);
        resolve();
      });
    } catch (error) { stream.off('error', onError); reject(error); }
  });
}
export function printFailure(error) {
  const failures = error?.failures ?? [{phase: 'initialization', error}];
  console.error(JSON.stringify({status: 'failed_execution_wrapper', errors: failureRecords(failures), execution_result: error?.executionResult ?? null, automatic_retries: 0}));
  process.exitCode = 1;
}
