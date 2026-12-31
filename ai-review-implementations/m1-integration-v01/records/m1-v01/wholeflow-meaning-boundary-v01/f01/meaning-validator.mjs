import assert from 'node:assert/strict';
import {readFileSync,mkdirSync} from 'node:fs';
import {dirname,resolve} from 'node:path';
import {ArtifactStore,readArtifact,jsonBytes,sha256} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {strictParse} from '../../wholeflow-baseline-proposal-v02/contracts.mjs';
import {validateModelOutput} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs';
import {inspectReviewEvidence} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/review-status.mjs';
import {createReceiptBoundModelAdapter} from '../../wholeflow-baseline-workflow-proposal-v03/bound-transport.mjs';
import {meaningSchema} from '../../wholeflow-f01-stage-contract-v01/meaning.mjs';
import {verifyLocalBundle} from '../../wholeflow-f01-stage-contract-v01/index.mjs';
import {verifyWiringSources} from '../../wholeflow-f01-n05-stage-wiring-v01/binding.mjs';
import {makeBoundReviewRequest,assertBoundReviewRequest,validateBoundReview} from '../policy/request-binding.mjs';
export {meaningSchema};
const clone=structuredClone;
const system=readFileSync(new URL('../../wholeflow-f01-stage-contract-v01/prompts/meaning.txt',import.meta.url),'utf8');
const count=x=>Number.isSafeInteger(x)&&x>=0?x:null;

export function makeRequest(args,context,bundle){
 verifyWiringSources();verifyLocalBundle(bundle);
 assert.ok(Array.isArray(context?.mandatory_semantics)&&context.mandatory_semantics.every(x=>typeof x.item_id==='string'&&x.item_id.trim()&&typeof x.description==='string'&&x.description.trim()));
 assert.equal(new Set(context.mandatory_semantics.map(x=>x.item_id)).size,context.mandatory_semantics.length);
 return makeBoundReviewRequest(args,context,bundle);
}

// The vendor inspector checks byte/row bindings, but permits extra policy fields.
// Revalidate this exact policy envelope on every saved-evidence adoption/replay.
async function inspectBoundEvidence({report,inputBytes,outputBytes,roots}){
 const request=strictParse(readArtifact(report.review_evidence.request_record,{roots}));
 const response=strictParse(readArtifact(report.review_evidence.response_record,{roots}));
 const bound=validateBoundReview(request,response);
 const status=await inspectReviewEvidence({report,inputBytes,outputBytes});
 assert.equal(status.ai.status,bound.ai_result,'Saved F01 policy-bound review differs');
 return status;
}

// One exact output validation and one evaluator invocation. Attach evidence only after
// the actual wire, rows and current control pass. Late valid-looking raw on a failed
// transport remains evidence of that failure and cannot become a passed review record.
export function createF01SemanticValidator({directory,roots,executionMode,transportFactory,assertCurrent,assertCurrentSync,context,signal,bundle}){
 verifyWiringSources();verifyLocalBundle(bundle);
 assert.ok(['simulation','live'].includes(executionMode));for(const f of [transportFactory,assertCurrent,assertCurrentSync])assert.equal(typeof f,'function');
 directory=resolve(directory);mkdirSync(dirname(directory),{recursive:true});mkdirSync(directory);
 const store=new ArtifactStore(directory),allowed=[...roots,directory];let binding=null,pending=null;
 const stats={actual_model_calls:0,simulated_model_calls:0,usage:null,automatic_retries:0};let latest=null;
 async function perform(args){
  const report=validateModelOutput(args);
  const result={schema_version:'M1-F01-MEANING-RESULT-0.2',execution_mode:executionMode,status:'not_run',ai_status:'not_run',
   input_ref:store.writeBytes('f01-input',args.inputBytes,'json'),output_ref:store.writeBytes('f01-output',args.outputBytes,'json'),
   automatic_status:report.automatic.status,expectation_coverage:'checker_side_pending_source_comparison',checker_expectations_ref:store.append('checker-expectations',{slot_id:context.slot_id,event_number:context.event_number,mandatory_semantics:clone(context.mandatory_semantics),model_visible:false,user_final:'not_run',approval_expanded:false}),request_ref:null,raw_ref:null,wire_bridge_ref:null,response_evidence_adopted:false,validation_ref:null,
   actual_model_calls:0,simulated_model_calls:0,usage:null,automatic_retries:0,user_final:'not_run',approval_expanded:false,error:null};
  let response=null;
  const verify=()=>{verifyWiringSources();verifyLocalBundle(bundle);readArtifact(result.input_ref,{roots:allowed});readArtifact(result.output_ref,{roots:allowed});if(result.request_ref)assertBoundReviewRequest(strictParse(readArtifact(result.request_ref,{roots:allowed})));};
  if(report.automatic.status==='passed'){
   // An explicit missing response makes the existing core display unavailable and block.
   report.review_evidence={request_record:null,response_record:null};
   try{
    const request=makeRequest({...args,automaticReport:report},context,bundle);
    result.request_ref=store.writeBytes('review-request',jsonBytes(request),'json');report.review_evidence.request_record=result.request_ref;
    const adapter=createReceiptBoundModelAdapter({executionMode,instructions:system,outputSchema:meaningSchema,transportFactory,readArtifact,roots:allowed,store,
     assertCurrent:async phase=>{verify();return await assertCurrent(phase);}});
    try{response=await adapter({inputBytes:readArtifact(result.request_ref,{roots:allowed}),signal:args.signal??signal});}
    catch(error){response={outputBytes:error.outputBytes,transport:error.transport,usage:error.usage};throw error;}
    finally{
     if(response?.outputBytes instanceof Uint8Array)result.raw_ref=store.writeBytes('review-raw',response.outputBytes,'bin');
     result.actual_model_calls=response?.transport?count(response.transport.actual_model_calls):null;result.simulated_model_calls=response?.transport?count(response.transport.simulated_model_calls):null;
     result.usage={input_tokens:count(response?.usage?.input_tokens),output_tokens:count(response?.usage?.output_tokens),cost:null};
     if(response?.transport?.record_ref)result.wire_bridge_ref={record_ref:response.transport.record_ref,sha256:response.transport.record_sha256,bytes:readFileSync(response.transport.record_ref).length};
    }
    let checked;
    try{checked=validateBoundReview(request,strictParse(readArtifact(result.raw_ref,{roots:allowed})));}
    catch(error){result.status='failed';result.validation_ref=store.append('review-validation',{status:'failed',message:error.message,input_sha256:result.input_ref.sha256,output_sha256:result.output_ref.sha256,raw_sha256:result.raw_ref.sha256});throw error;}
    result.validation_ref=store.append('review-validation',{status:'passed',ai_result:checked.ai_result,input_sha256:result.input_ref.sha256,output_sha256:result.output_ref.sha256,raw_sha256:result.raw_ref.sha256});
    verify();const current=assertCurrentSync();if(current?.then){Promise.resolve(current).catch(()=>{});throw new Error('Final meaning control must be synchronous');}assert.equal(current,true);
    for(const descriptor of [result.raw_ref,result.wire_bridge_ref,result.validation_ref])readArtifact(descriptor,{roots:allowed});
    report.review_evidence.response_record=result.raw_ref;
    const status=await inspectBoundEvidence({report,inputBytes:args.inputBytes,outputBytes:args.outputBytes,roots:allowed});
    assert.equal(status.ai.status,checked.ai_result);assert.equal(status.user_final.status,'not_run');
    verify();assert.equal(assertCurrentSync(),true);
    result.status='passed';result.ai_status=checked.ai_result;result.response_evidence_adopted=true;
    report.semantic=checked.ai_result==='violation'?{status:'failed',reviewer:'AI provisional comparison; user final not_run',findings:checked.response.ai_rows.filter(r=>r.ai_result==='violation').map(r=>({id:r.criterion_id,result:'failed',refs:r.source_refs,detail:r.reason}))}:
     {status:checked.ai_result==='undetermined'?'unavailable':'not_run',reviewer:'AI provisional comparison; user final not_run',findings:[]};
   }catch(error){
    if(result.status!=='failed')result.status='unavailable';result.response_evidence_adopted=false;report.review_evidence.response_record=null;
    report.semantic={status:'unavailable',reviewer:'Actual evaluator evidence unavailable; user final not_run',findings:[]};result.error={code:error.code??'F01_MEANING_UNAVAILABLE',message:error.message};
   }
  }
  Object.assign(stats,{actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,usage:clone(result.usage)});
  latest={result:clone(result),artifact:store.append('meaning-result',result),report:clone(report)};
  return report;
 }
 const validator=args=>{
  const key=JSON.stringify([sha256(args.inputBytes),sha256(args.outputBytes)]);
  if(binding!==null&&key!==binding)return Promise.reject(new Error('F01 semantic validator bound to a different turn'));
  if(!pending){binding=key;pending=perform(args);}
  return pending.then(async report=>{
   for(const descriptor of [latest.artifact,latest.result.input_ref,latest.result.output_ref,latest.result.checker_expectations_ref,latest.result.request_ref,latest.result.raw_ref,latest.result.wire_bridge_ref,latest.result.validation_ref].filter(Boolean))readArtifact(descriptor,{roots:allowed});
   verifyWiringSources();verifyLocalBundle(bundle);
   if(latest.result.request_ref)assertBoundReviewRequest(strictParse(readArtifact(latest.result.request_ref,{roots:allowed})));
   if(latest.result.response_evidence_adopted){const checked=await inspectBoundEvidence({report,inputBytes:args.inputBytes,outputBytes:args.outputBytes,roots:allowed});assert.equal(checked.ai.status,latest.result.ai_status);}
   return clone(report);
  });
 };
 validator.stats=stats;validator.getEvidence=()=>clone(latest);return validator;
}
