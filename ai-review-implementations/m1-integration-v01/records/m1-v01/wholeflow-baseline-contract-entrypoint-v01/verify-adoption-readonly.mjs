// Read-only check: does not invoke a wholeflow entrypoint, runtime selection or environment/model code.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join, resolve} from 'node:path';
import {inspectMeaningAdoption} from '../wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs';
const here = import.meta.dirname, r = resolve(here, '..');
const prerequisite = JSON.parse(fs.readFileSync(join(r, 'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json')));
assert.equal(fs.existsSync(join(r, 'wholeflow-baseline-contract-actual-v01')), false);
const original = JSON.parse(fs.readFileSync(join(r, 'wholeflow-policy05-actual-v01/driver-summary.json')));
assert.deepEqual(original.counts, {valid:17,invalid:1,unavailable:0,not_run:138,missing_record:0});
assert.equal(original.actual_model_calls,85);assert.equal(original.execution_completed,false);
const result = await inspectMeaningAdoption(prerequisite.adoption.record_ref);
console.log(JSON.stringify({status: 'passed_read_only_reinspection', adoption: result.adoptionRef,
  prerequisite: result.prerequisiteRef, boundary: result.boundaryRef,
  historical_matched: result.record.evidence.counts.historical_matched,
  historical_mismatched: result.record.evidence.counts.historical_mismatched,
  scoped_user_adjudicated: result.record.evidence.counts.scoped_user_adjudicated,
  unresolved: result.record.evidence.counts.unresolved,
  original_trial_passed: false, independent_accuracy_proof: false,
  raw_next_stage_ready: result.record.evidence.original_driver_flags.next_stage_ready,
  actual_model_calls: 0, actual_probe_calls: 0, tests_executed: 0,
  wholeflow_prepared: false, wholeflow_started: false, M1_complete: false}));
