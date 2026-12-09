import {readFile,writeFile} from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
import {sha256} from '../candidate/src/artifacts.mjs';
import {loadContinuation,inspectContinuation,verifyContinuation} from '../controller/continuation.mjs';
const root=process.cwd(),recordPath=path.join(root,'records/resume-record.json');
let result;
try{
 const token=await loadContinuation({rootDirectory:root,resumeRecordPath:recordPath,expectedResumeRecordSha256:sha256(await readFile(recordPath))});
 await verifyContinuation(token);
 const continuation=inspectContinuation(token);
 assert.equal(continuation.slot_id,'MT08-R2');assert.equal(continuation.event_number,2);assert.equal(continuation.new_turn_id,'T002-A02');
 assert.equal(continuation.metadata.inherited_model_outputs,48);assert.equal(continuation.metadata.original_adapter_invocations,51);assert.equal(continuation.metadata.original_transport_failures,3);
 assert.deepEqual(continuation.metadata.this_run_planned,{model:18,control:12});
 assert.equal(continuation.inherited_failed_outputs.length,1);assert.equal(continuation.inherited_failed_outputs[0].automatic,'failed');assert.equal(continuation.inherited_failed_outputs[0].adopted,false);
 result={status:'passed',actual_model_calls:0,continuation};
}catch(error){result={status:'failed',actual_model_calls:0,error:error.message,stack:error.stack};process.exitCode=1;}
await writeFile('records/current-source-eligibility.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(result.status==='passed'?{status:result.status,actual_model_calls:0,slot:result.continuation.slot_id,event:result.continuation.event_number,source_runs:3,inherited_outputs:48,remaining:result.continuation.metadata.this_run_planned}:result));

