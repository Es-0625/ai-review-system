import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';
import {verifyLocalBundle} from './index.mjs';
import {shapeErrors,strictParse} from '../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {validateReview} from './vendor/f01/review-record.mjs';
import {STAGE_POLICY,STAGE_POLICY_SHA256,assertStageReviewRequest} from './stage-policy.mjs';
const hash=b=>crypto.createHash('sha256').update(b).digest('hex'),obj=p=>({type:'object',properties:p,required:Object.keys(p),additionalProperties:false}),arr=items=>({type:'array',items});
const text={type:'string',minLength:1},digest={type:'string',pattern:'^[a-f0-9]{64}$'};
const ref=obj({source_id:text,line_start:{type:'integer',minimum:1},line_end:{type:'integer',minimum:1}});
export const meaningSchema=obj({slot_id:text,turn_id:text,event_number:{type:'integer',minimum:1},input_sha256:digest,output_sha256:digest,
 ai_rows:arr(obj({criterion_id:{enum:Array.from({length:8},(_,i)=>'M0'+(i+1))},expected_item_ids:{type:'array',items:text,maxItems:0},source_refs:arr(ref),output_refs:arr(text),ai_result:{enum:['provisionally_aligned','violation','undetermined']},reason:text,user_final_status:{const:'not_run'}}))});
export function makeReviewRequest(args,context,bundle){
 verifyLocalBundle(bundle);assert.ok(typeof context?.slot_id==='string'&&context.slot_id.trim());assert.ok(Number.isSafeInteger(context.event_number)&&context.event_number>0);
 const input=strictParse(args.inputBytes),output=strictParse(args.outputBytes),report=args.automaticReport;
 for(const [name,value]of [['input',input],['output',output]])assert.deepEqual(shapeErrors(JSON.parse(fs.readFileSync(new URL('./schema/'+name+'.json',import.meta.url),'utf8')),value),[],`${name} structure/version mismatch`);
 assert.equal(report?.automatic?.status,'passed','Meaning request requires automatic structural pass');assert.equal(report.profile,'model_output');
 for(const name of ['contract_version','request_id','turn_id','base_revision'])assert.equal(report[name],input[name]);
 assert.equal(report.input_sha256,hash(args.inputBytes));assert.equal(report.output_sha256,hash(args.outputBytes));
 const ruleBytes=fs.readFileSync(new URL('./prompts/meaning.txt',import.meta.url));
 const request={schema_version:'F01-STAGE-MEANING-0.1',kind:'model_semantic_review_request',phase:'semantic',reviewer_role:'ai',user_final_status:'not_run',
  slot_id:context.slot_id,event_number:context.event_number,turn_id:input.turn_id,input_sha256:hash(args.inputBytes),output_sha256:hash(args.outputBytes),
  input_bytes_base64:Buffer.from(args.inputBytes).toString('base64'),output_bytes_base64:Buffer.from(args.outputBytes).toString('base64'),input,output,
  automatic_report:structuredClone(report),current_checkpoint:{mandatory_semantics:[]},state:structuredClone(args.state),
  stage_policy:{policy_id:STAGE_POLICY.policy_id,sha256:STAGE_POLICY_SHA256},
  review_rules:{source_ref:'prompts/meaning.txt',sha256:hash(ruleBytes),text:ruleBytes.toString('utf8'),scope:'M01-M08 with explicit current-result/later-review relations; no new user approval.'},
  actual_user_delivery:false,actual_downstream_execution:false};
 assertStageReviewRequest(request);return request;
}
export function validateReviewResponse(request,response){assertStageReviewRequest(request);return validateReview(request,response);}
