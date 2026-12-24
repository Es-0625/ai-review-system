import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import assert from 'node:assert/strict';
import * as legacy from '../general-m07-candidate-proposal-v02/candidate/vendor/f01/contract.mjs';
import * as current from './vendor/f01/contract.mjs';
import {shapeErrors,strictParse} from '../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {createWorkflow} from './vendor/f01/workflow.mjs';
import {STAGE_POLICY,STAGE_POLICY_SHA256,renderStageRules} from './stage-policy.mjs';
const ROOT=import.meta.dirname,hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const read=name=>fs.readFileSync(path.join(ROOT,name));
export function getContract(version){
 assert.ok(['F01-CONTRACT-0.3',STAGE_POLICY.contract_version].includes(version),'Explicit supported contract version required');
 return version==='F01-CONTRACT-0.3'?legacy:current;
}
export function prepareLocalBundle({contractVersion,executionMode}={}){
 getContract(contractVersion);assert.equal(contractVersion,STAGE_POLICY.contract_version,'This local package requires version 0.4');
 assert.equal(executionMode,'local_replay','Only local_replay is connected in this package');
 const bytes=read('source-lock.json'),lock=JSON.parse(bytes);
 const bundle={schema_version:'F01-STAGE-LOCAL-BUNDLE-0.1',contract_version:contractVersion,execution_mode:executionMode,
  source_manifest:{record_ref:path.join(ROOT,'source-lock.json'),sha256:hash(bytes),bytes:bytes.length},
  stage_policy:{policy_id:STAGE_POLICY.policy_id,sha256:STAGE_POLICY_SHA256},files:structuredClone(lock.files),
  actual_model_calls:0,live_execution_authority:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
 verifyLocalBundle(bundle);return bundle;
}
export function verifyLocalBundle(bundle){
 assert.equal(bundle?.schema_version,'F01-STAGE-LOCAL-BUNDLE-0.1');assert.equal(bundle.contract_version,STAGE_POLICY.contract_version);
 assert.equal(bundle.execution_mode,'local_replay');assert.deepEqual(bundle.stage_policy,{policy_id:STAGE_POLICY.policy_id,sha256:STAGE_POLICY_SHA256});
 assert.equal(bundle.source_manifest.record_ref,path.join(ROOT,'source-lock.json'));
 const bytes=read('source-lock.json');assert.equal(bytes.length,bundle.source_manifest.bytes);assert.equal(hash(bytes),bundle.source_manifest.sha256,'Local source manifest hash differs');
 const lock=JSON.parse(bytes);assert.equal(lock.contract_version,STAGE_POLICY.contract_version);assert.deepEqual(bundle.files,lock.files,'Bundle source digest list differs');
 for(const ref of lock.files){const raw=read(ref.path);assert.equal(raw.length,ref.bytes,`Source size differs: ${ref.path}`);assert.equal(hash(raw),ref.sha256,`Source hash differs: ${ref.path}`);}
 for(const [key,value]of Object.entries({actual_model_calls:0,live_execution_authority:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false}))assert.equal(bundle[key],value);
 return true;
}
export function buildGenerationRequest({inputBytes,bundle}){
 verifyLocalBundle(bundle);const input=strictParse(inputBytes),inputSchema=JSON.parse(read('schema/input.json'));
 assert.deepEqual(shapeErrors(inputSchema,input),[],'Input schema/version mismatch');
 const instructions=read('prompts/generation.txt').toString('utf8');assert.ok(instructions.includes(renderStageRules()));
 return {contract_version:STAGE_POLICY.contract_version,input,input_sha256:hash(inputBytes),input_bytes_base64:Buffer.from(inputBytes).toString('base64'),
  instructions,output_schema:JSON.parse(read('schema/output.json')),stage_policy:structuredClone(bundle.stage_policy),
  actual_model_calls:0,live_execution_authority:false,approval_expanded:false};
}
/** Local integration only. Callables are explicitly supplied trusted test capabilities. */
export function createLocalWorkflow({contractVersion,executionMode,bundle,model,validator,...options}){
 getContract(contractVersion);assert.equal(contractVersion,STAGE_POLICY.contract_version,'Local workflow version mismatch');
 assert.equal(executionMode,'local_replay','Only local_replay is connected');verifyLocalBundle(bundle);
 assert.equal(typeof model,'function');assert.equal(typeof validator,'function','An explicit bound meaning validator is required');
 return createWorkflow({...options,
  model:args=>{verifyLocalBundle(bundle);const prepared=buildGenerationRequest({inputBytes:args.inputBytes,bundle});return model({...args,instructions:prepared.instructions,outputSchema:prepared.output_schema,generationRequest:prepared});},
  validator:args=>{verifyLocalBundle(bundle);return validator(args);}});
}
