/** Local proof preload only. No product CLI flags or runtime authority override. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {captureEvaluationControl} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01/runtime/control-records.mjs';
import {syncBuiltinESMExports} from 'node:module';
import assert from 'node:assert/strict';

assert.ok(Array.isArray(globalThis.localForbiddenAttempts),'The no-model guard must load first');
const run=path.resolve(process.env.TASK06_COLD_RUN),output=path.resolve(process.env.TASK06_COLD_OUTPUT),missing=process.env.TASK06_COLD_MISSING;
assert.ok(['source-manifest.json','prepared-plan.json','runtime/preparation-inputs.json'].includes(missing));
const N=path.resolve(import.meta.dirname,'../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01');
assert.equal(path.dirname(path.dirname(run)),N,'Cold CLI must target only the new isolated source');
assert.equal(path.basename(path.dirname(run)),'execution-runs');
assert.match(path.basename(run),/^task06-cold-[rg]\d{3}-[ep]-[0-2]-[a-f0-9]{8}$/);
const captured=captureEvaluationControl(path.join(run,'runtime-records'));
const originalRead=fs.readFileSync,originalWrite=fs.writeFileSync;
const target=path.join(N,missing),preservation=path.join(run,'runtime-records/preservation-before.json');
const active=originalRead(captured.controlFile),events=[],writes=[];let preservationReads=0,faultReads=0;
const filePath=value=>typeof value==='number'?null:path.resolve(value instanceof URL?fileURLToPath(value):String(value));
fs.readFileSync=function(file,...args){
 const resolved=filePath(file);
 if(resolved===preservation){preservationReads++;events.push({kind:'preservation-read',path:resolved});}
 if(resolved===target){faultReads++;events.push({kind:'injected-read-fault',path:resolved,preservation_reads:preservationReads});throw Object.assign(new Error('TASK06_COLD_READ_FAULT: '+target),{code:'ENOENT'});}
 return originalRead.call(this,file,...args);
};
fs.writeFileSync=function(file,...args){writes.push(filePath(file));return originalWrite.call(this,file,...args);};
syncBuiltinESMExports();
process.on('exit',exitCode=>{
 const current=originalRead(captured.controlFile),resultFile=path.join(run,'runtime-records/execution-result-v01.json');
 const result=fs.existsSync(resultFile)?JSON.parse(originalRead(resultFile,'utf8')):null;
 const observation={scope:'Actual direct Node CLI with guarded local synthetic owned coordinates; injected read failure; no product source mutation or execution grant',
  entrypoint:process.argv[1],argv:process.argv,missing:target,run_directory:run,record_directory:captured.recordDirectory,owned_context_verified_before_fault:true,
  cli_exit_code:exitCode,wrapper_preservation_reads:preservationReads,fault_reads:faultReads,events,writes,
  restored:current.equals(captured.originalBytes),active_control_unchanged:current.equals(active),restore_writes:writes.filter(p=>p===captured.controlFile).length,
  execution_result:result,model_directory_exists:fs.existsSync(path.join(run,'evaluation')),bound_directory_exists:fs.existsSync(path.join(run,'bound')),
  forbidden_attempts:globalThis.localForbiddenAttempts,automatic_retries:0,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,
  synthetic_fixture_only:true,new_real_execution_grant:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
 originalWrite(path.join(output,'observation.json'),JSON.stringify(observation,null,2)+'\n',{flag:'wx'});
});
