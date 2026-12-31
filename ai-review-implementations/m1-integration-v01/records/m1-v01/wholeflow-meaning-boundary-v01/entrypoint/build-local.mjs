import assert from 'node:assert/strict';
import {prepareRun,read} from '../preparation.mjs';
import {isEntrypoint} from '../runtime/control-records.mjs';
if(isEntrypoint(import.meta.url)){
 try{
  assert.equal(process.argv.length,6,'Usage: build-local.mjs <new-owned-run-directory> <evidence-binding-path> <sha256> <bytes>');
  const evidenceBindingRef={record_ref:process.argv[3],sha256:process.argv[4],bytes:Number(process.argv[5])};
  const evidence=read(evidenceBindingRef);
  const prepared=prepareRun({runDirectory:process.argv[2],localProofRef:evidence.local_proof,evidenceBindingRef});
  process.stdout.write(JSON.stringify({status:prepared.status,coordinates_ref:prepared.coordinates_ref,actual_execution_authority:false})+'\n');
 }catch(error){process.stderr.write(JSON.stringify({status:'failed_local_preparation',message:error.message,actual_execution_authority:false})+'\n');process.exitCode=1;}
}
