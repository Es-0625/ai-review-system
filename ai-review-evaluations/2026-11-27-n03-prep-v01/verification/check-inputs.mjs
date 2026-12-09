// Input-only compatibility check against the byte-frozen real validator. No model calls.
import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { validateInput, measureInitialIntake } from '../candidate/src/contract.mjs';
const root = fileURLToPath(new URL('..', import.meta.url));
if (process.argv.length !== 3) throw new Error('Usage: node verification/check-inputs.mjs NEW_REPORT_PATH');
const pack = JSON.parse(await readFile(path.join(root, 'private/cases.json'), 'utf8'));
// A separate literal synthetic host fixture; not an observation of live service authorization.
const runtime = {
  control: 'none', control_refs: [],
  authorization: { clarify: true, next_review: true, external_lookup: false, execute_changes: false, new_sessions: false },
  budget: { mode: 'record_only', policy_id: null, status: 'not_applicable' }, input_status: 'complete'
};
const results = [];
for (const c of pack.cases) {
  const inputBytes = await readFile(path.join(root, c.input_ref));
  const report = validateInput({ inputBytes,
    runtimeSnapshot: { runtime: structuredClone(runtime), record_ref: 'synthetic:n03-preparation-runtime-fixture', mandatory_limits: false },
    state: { revision: 0, effective_status: null, accepted_output: null, question_log: [], used_turn_ids: [] }
  });
  const intake = report.input?.sources ? measureInitialIntake(report.input.sources) : null;
  results.push({ case_id: c.case_id, input_ref: c.input_ref, report, intake });
}
const passed = results.length === 10 && results.every(r => r.report.automatic.status === 'passed' && r.intake.documents <= 5 && r.intake.code_points <= 12000);
const result = { kind: 'n03_preparation_real_input_validator', date: '2026-11-27', timezone: 'Asia/Seoul',
  status: passed ? 'passed' : 'failed', actual_model_observations: 0, runtime_fixture_is_live_authorization: false,
  model_outputs_validated: 0, semantic_final: 'not_run', followup_inputs: 'not_constructed_before_actual_accepted_state', results };
await writeFile(path.resolve(process.argv[2]), JSON.stringify(result, null, 2) + '\n', { flag: 'wx' });
console.log(JSON.stringify({ status: result.status, initial_inputs: results.length, passed: results.filter(r => r.report.automatic.status === 'passed').length, actual_model_observations: 0 }));
if (!passed) process.exitCode = 1;
