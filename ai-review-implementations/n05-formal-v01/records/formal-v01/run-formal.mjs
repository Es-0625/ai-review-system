import fs from 'node:fs';import {join} from 'node:path';import assert from 'node:assert/strict';
import {executePlan} from '../../candidate/acceptance-v02/pipeline.mjs';
import {put} from '../../candidate/acceptance-v02/owned-run.mjs';
const HERE=import.meta.dirname,load=p=>JSON.parse(fs.readFileSync(p,'utf8'));
for(const p of ['formal-preflight.json','application-audit.json','original-preservation-check.json','local-run-01/summary.json'])assert.equal(load(join(HERE,p)).status,'passed',p);
const controller=new AbortController();process.once('SIGINT',()=>controller.abort(new Error('User stop')));
put(join(HERE,'execution-scope.json'),{kind:'one_fresh_formal_local_acceptance',fixed_cases:10,full_required_files:128,full_only_after_all_fixed_valid_and_quiescent:true,fixed_file_concurrency:1,full_file_concurrency:4,automatic_retry:false,automatic_policy_change:false,actual_model_calls_authorized:0,R3_B:'undetermined',approval_expanded:false});
const result=await executePlan({directory:join(HERE,'frozen-formal-01'),output:join(HERE,'actual-formal-01'),signal:controller.signal});
console.log(JSON.stringify({status:result.status,fixed:result.fixed?.cases?.map(r=>({id:r.id,status:r.status,quiescent:r.quiescent,functional:r.common_report?.functional?.status,performance:r.common_report?.performance?.status})),full_starts:result.full_starts,full_status:result.full_status,full_counts:result.full_counts,full_proof_issued:result.full_proof_issued,actual_model_calls:0}));process.exitCode=result.status==='passed'?0:1;
