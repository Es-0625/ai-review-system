import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {prepareRun} from './prepare.mjs';
import {preflightRun, executeRun, collectRun} from './execution.mjs';
import {errorInfo, need} from './core.mjs';
export {prepareRun, preflightRun, executeRun, collectRun};
export {inspectTap, EXPECTED_TEST_COUNT, TEST_FILES} from './checks.mjs';

if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) {
  const controller = new AbortController();
  const cancel = () => controller.abort(new Error('User interrupted this driver'));
  process.on('SIGINT', cancel); process.on('SIGTERM', cancel);
  try {
    const [command, target, ...rest] = process.argv.slice(2);
    let result;
    if (command === 'prepare') {
      need(rest.length === 2 && rest[0] === '--proof', 'Usage: node driver.mjs prepare NEW_NAME --proof local-checks/PROOF_NAME');
      result = await prepareRun({name: target, executionMode: 'live', proofDirectory: rest[1]});
    } else if (command === 'prepare-simulation') {
      need(rest.length === 0, 'Usage: node driver.mjs prepare-simulation NEW_NAME');
      result = await prepareRun({name: target, executionMode: 'simulation'});
    } else {
      need(rest.length === 0, 'Unexpected CLI arguments');
      const fn = {preflight: preflightRun, execute: executeRun, collect: collectRun}[command];
      need(fn, 'Commands: prepare, prepare-simulation, preflight, execute, collect');
      result = await fn({runDirectory: target, ...(command !== 'collect' ? {signal: controller.signal} : {})});
    }
    // Detailed immutable evidence is in the run folder; avoid flooding the terminal.
    console.log(JSON.stringify({directory: result.directory ?? target, status: result.status ?? 'prepared', execution_mode: result.execution_mode,
      counts: result.counts, actual_model_calls: result.actual_model_calls ?? null, simulated_model_calls: result.simulated_model_calls ?? null,
      stop_reason: result.stop_reason ?? result.failure ?? null, next_stage_ready: result.next_stage_ready ?? false, M1_complete: false}, null, 2));
    if (result.status === 'failed' || result.status === 'stopped') process.exitCode = 1;
  } catch (error) { console.error(JSON.stringify(errorInfo(error))); process.exitCode = 1; }
  finally { process.off('SIGINT', cancel); process.off('SIGTERM', cancel); }
}
