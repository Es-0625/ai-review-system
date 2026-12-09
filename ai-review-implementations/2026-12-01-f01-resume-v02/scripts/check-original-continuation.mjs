/** Read-only diagnostic of the actual preserved source; does not invoke a model. */
import {readFile,writeFile} from 'node:fs/promises';
import path from 'node:path';
import {sha256} from '../candidate/src/artifacts.mjs';
import {loadContinuation,verifyContinuation} from '../controller/continuation.mjs';
const label=process.argv[2];if(!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(label??''))throw Error('Unique label required');
const sourceRoot=path.resolve('../../ai-review-evaluations/2026-11-30-presentation-handoff-live-v01');
const record={schema_version:'F01-RESUME-0.1',kind:'f01_transport_resume_authorization',source_root:sourceRoot,source_manifest_ref:'records/final-artifact-manifest.json',source_manifest_sha256:sha256(await readFile(path.join(sourceRoot,'records/final-artifact-manifest.json'))),source_batch_ref:'execution/batch-summary.json',slot_id:'MT02-R2',event_number:3,attempt_id:'A02',new_turn_id:'T003-A02'};
const recordPath=path.resolve('records/original-continuation-'+label+'.resume-record.json'),bytes=JSON.stringify(record,null,2)+'\n';
await writeFile(recordPath,bytes,{flag:'wx'});
const implementationFiles=[];
for(const file of ['candidate/src/checkpoint.mjs','candidate/src/workflow.mjs','controller/continuation.mjs','controller/session.mjs','controller/live.mjs'])implementationFiles.push({path:file,sha256:sha256(await readFile(file))});
let result;
try{const capability=await loadContinuation({rootDirectory:process.cwd(),resumeRecordPath:recordPath,expectedResumeRecordSha256:sha256(bytes)});await verifyContinuation(capability);result={status:'passed',target_model_calls:0,source_manifest_sha256:record.source_manifest_sha256,capability_consumed:false};}
catch(e){result={status:'failed',target_model_calls:0,error:e.stack};process.exitCode=1;}
result.implementation_files=implementationFiles;
await writeFile('records/original-continuation-'+label+'.result.json',JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(result));

