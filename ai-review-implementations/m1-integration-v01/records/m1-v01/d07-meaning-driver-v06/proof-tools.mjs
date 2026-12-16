// Local evidence bookkeeping only; never prepares a run or launches a runtime.
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {capturePlan, verifyEvidence, finalizeEvidence} from '../d07-meaning-policy-v05/proof-tools.mjs';
import {HOME, WORKSPACE, IMPLEMENTATION_FILES} from './core.mjs';
import {TEST_FILES, EXPECTED_TEST_COUNT, inspectTap} from './checks.mjs';
const config = {home: HOME, workspace: WORKSPACE, files: IMPLEMENTATION_FILES, testFiles: TEST_FILES, expected: EXPECTED_TEST_COUNT,
  oldTap: resolve(HOME, '../d07-meaning-driver-v05/local-checks/proof-001/stdout.tap'), inspect: inspectTap};
if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) {
  const action = {capture: capturePlan, verify: verifyEvidence, finalize: finalizeEvidence}[process.argv[2]];
  assert.ok(action, 'Usage: node proof-tools.mjs capture|verify|finalize');
  console.log(JSON.stringify(action(config), null, 2));
}
