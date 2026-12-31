// Read-only current-runtime reinspection of the existing formal core proof.
// This is not a fresh execution of its 2108 historical tests.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {inspectFormalCore} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-controller-proposal-v10/preflight.mjs';

const W=path.resolve(import.meta.dirname,'../../..');
const B=path.join(W,'ai-review-implementations/m1-integration-v01/records/m1-v01');
const context={root:path.resolve(B,'../..'),planDirectory:path.join(B,'formal-plan-09'),runDirectory:path.join(B,'formal-run-09')};
const result=inspectFormalCore(context);
assert.equal(result.status,'passed');
fs.writeFileSync(path.join(import.meta.dirname,'formal-runtime-check-v01','inspection.json'),JSON.stringify({
  schema_version:'M1-C45-FORMAL-CORE-REINSPECTION-0.1',
  status:'passed_current_runtime_reinspection_of_existing_proof',
  context,result,full_formal_test_suite_rerun:false,runtime_sampler_substituted:false,
  model_task_requested:false,app_server_requested:false,actual_execution_authority:false,
  R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false
},null,2)+'\n',{flag:'wx'});
process.stdout.write(JSON.stringify({status:result.status,candidate_sha256:result.candidate_sha256,
  prior_formal_tests:result.summary.full_counts.test_count,full_formal_test_suite_rerun:false,
  runtime_sampler_substituted:false})+'\n');
