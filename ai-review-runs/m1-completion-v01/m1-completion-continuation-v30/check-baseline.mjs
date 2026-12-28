import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import {validateInput,validateModelOutput} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs';
import {prepareLocalBundle,buildGenerationRequest} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01/index.mjs';
import {makeReviewRequest,meaningSchema} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01/meaning.mjs';
import {preparePrompt} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-attribution-diagnostics-v01/prompt.mjs';

const H=import.meta.dirname;
const B=path.resolve(H,'../m1-completion-continuation-v29/regression-v01');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const bytes=x=>Buffer.from(JSON.stringify(x,null,2)+'\n');
const expected=read(path.join(B,'checker-expectations.json'));
const bundle=prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'});
const rows=[];
for(const item of expected.generation){
 const inputBytes=fs.readFileSync(path.join(B,item.input.path));
 const context=read(path.join(B,'checker-context',item.case_id+'.json'));
 const report=validateInput({inputBytes,...context});
 assert.equal(report.automatic.status,'passed');
 const generated=buildGenerationRequest({inputBytes,bundle});
 const prepared=preparePrompt({role:'f01_generation',request:{inputBytes,input_sha256:hash(inputBytes),system:generated.instructions,outputSchema:generated.output_schema}});
 assert.equal(prepared.request.system,fs.readFileSync(path.join(B,'materials/generation-system.txt'),'utf8'));
 assert.deepEqual(prepared.request.outputSchema,read(path.join(B,'materials/generation-schema.json')));
 rows.push({case_id:item.case_id,input_structure:'passed',frozen_prompt_and_schema:'matched'});
}
for(const item of expected.calibration){
 const inputBytes=fs.readFileSync(path.join(B,item.input.path));
 const inputCase=path.basename(item.input.path,'.json');
 const outputBytes=fs.readFileSync(path.join(B,item.output.path));
 const context=read(path.join(B,'checker-context',inputCase+'.json'));
 const report=validateModelOutput({inputBytes,outputBytes,...context});
 assert.equal(report.automatic.status,'passed');
 assert.equal(report.semantic.status,'not_run');
 assert.equal(report.adoption.accepted,false);
 const request=makeReviewRequest({inputBytes,outputBytes,automaticReport:report,state:context.state},{slot_id:item.case_id,event_number:1},bundle);
 assert.deepEqual(bytes(request),fs.readFileSync(path.join(B,'materials/meaning-requests',item.case_id+'.json')));
 assert.deepEqual(meaningSchema,read(path.join(B,'materials/meaning-schema.json')));
 rows.push({case_id:item.case_id,output_structure:'passed',frozen_meaning_request_bytes:'matched',semantic_accuracy:'not_evaluated'});
}
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
const result={status:'passed_baseline_structure_and_bytes_only',checks:rows.length,passed:rows.length,failed:0,rows,
 actual_model_calls:0,actual_probe_calls:0,forbidden_attempts:globalThis.localForbiddenAttempts,
 semantic_accuracy:'not_evaluated',R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
fs.writeFileSync(path.join(H,'baseline-result-v01.json'),bytes(result),{flag:'wx'});
console.log(JSON.stringify({status:result.status,checks:result.checks,passed:result.passed,actual_model_calls:0}));
