// Read-only eligibility probe. No model adapter, execution directory or approval is created.
import assert from 'node:assert/strict';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadContinuation,inspectContinuation,verifyContinuation } from '../controller/continuation.mjs';

const args=process.argv.slice(2),options={};
for(let i=0;i<args.length;i+=2){assert.ok(['--resume-record','--sha256'].includes(args[i])&&args[i+1]&&!options[args[i]],'Use --resume-record PATH --sha256 SHA256 exactly once');options[args[i]]=args[i+1];}
assert.ok(options['--resume-record']&&options['--sha256'],'Pinned resume record and SHA256 are required');
const rootDirectory=fileURLToPath(new URL('..',import.meta.url));
const token=await loadContinuation({rootDirectory,resumeRecordPath:path.resolve(options['--resume-record']),expectedResumeRecordSha256:options['--sha256']});
await verifyContinuation(token);
const continuation=inspectContinuation(token);
assert.equal(continuation.metadata.usage_scope,'read_only_probe','Probe requires an explicitly read-only preparation record');
process.stdout.write(JSON.stringify({schema_version:'F01-RESUME-PROBE-0.2',mode:'read_only_preparation',status:'eligible',actual_model_evaluation:'not_run',actual_adapter_invocations:0,execution_approval_created:false,original_files_modified:0,user_final_semantic:'not_run',continuation},null,2)+'\n');
