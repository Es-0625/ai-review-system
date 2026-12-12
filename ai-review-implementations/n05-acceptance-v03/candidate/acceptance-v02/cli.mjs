import {freezePlan,executePlan} from './pipeline.mjs';
const [command,directory,output]=process.argv.slice(2);
if(command==='freeze'&&directory&&!output){const r=freezePlan({directory});console.log(JSON.stringify({status:'frozen_not_executed',resume_status:r.resumeCheck.status,resume_missing:r.resumeCheck.missing,directory:r.directory,required_files:r.plan.files.length,candidate_sha256:r.bindings.candidate_sha256,actual_model_calls:0}));}
else if(command==='execute'&&directory&&output){const controller=new AbortController();process.once('SIGINT',()=>controller.abort(new Error('User stop')));const r=await executePlan({directory,output,signal:controller.signal});console.log(JSON.stringify({status:r.status,full_starts:r.full_starts,full_proof_issued:r.full_proof_issued,actual_model_calls:0}));process.exitCode=r.status==='passed'?0:1;}
else throw new Error('Usage: cli.mjs freeze <new-plan-directory> | execute <frozen-plan-directory> <new-result-directory>');
