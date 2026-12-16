import assert from 'node:assert/strict';
import {mkdirSync,readFileSync} from 'node:fs';
import {dirname,resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readArtifact,jsonBytes,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectControl} from '../general-m07-candidate-proposal-v02/candidate/src/intake.mjs';
import {measureInitialIntake} from '../general-m07-candidate-proposal-v02/candidate/vendor/f01/contract.mjs';
import {strictParse,shapeErrors,SCHEMA} from '../wholeflow-baseline-proposal-v02/contracts.mjs';
import {validateBaseline} from '../wholeflow-baseline-proposal-v02/baseline-validator.mjs';
import {createReceiptBoundModelAdapter} from '../wholeflow-baseline-workflow-proposal-v06/bound-transport.mjs';
import {renderBaseline,validateBaselineRendering} from '../wholeflow-baseline-workflow-proposal-v06/render.mjs';
import {verifyControlContinuation} from '../wholeflow-baseline-workflow-proposal-v06/control-continuation.mjs';
import {readBaselineMeaning} from '../wholeflow-baseline-meaning-proposal-v06/provider.mjs';

const clone=structuredClone;
const count=n=>Number.isSafeInteger(n)&&n>=0?n:null;
const prompt=readFileSync(new URL('../wholeflow-baseline-proposal-v02/baseline-prompt.txt',import.meta.url),'utf8');
const outputSchema={$ref:'#/definitions/BaselineTurn',definitions:SCHEMA.definitions};
const fail=(message,code='BASELINE_INVALID',status='failed')=>Object.assign(new Error(message),{code,status});

export function readBaselineOutcome(ref,roots){
 const value=strictParse(readArtifact(ref,{roots}));
 assert.equal(value.schema_version,'M1-BASELINE-OUTCOME-0.3');
 assert.equal(value.accepted,true,'A blocked or failed output cannot supply conversation history');
 assert.ok(Array.isArray(value.history_refs));
 const input=strictParse(readArtifact(value.input_ref,{roots}));
 const raw=readArtifact(value.raw_output_ref,{roots}),output=strictParse(raw);
 const check=strictParse(readArtifact(value.check_ref,{roots}));
 assert.equal(check.status,'passed');assert.equal(check.input_sha256,value.input_ref.sha256);
 assert.equal(check.output_sha256,value.raw_output_ref.sha256);assert.deepEqual(check.output,output);
 assert.deepEqual(check.rows.map(r=>r.check_id),Array.from({length:6},(_,i)=>'M1-B0'+(i+1)));
 assert.ok(check.rows.every(r=>r.status==='passed'));
 readArtifact(value.report_ref,{roots});
 assert.equal(strictParse(readArtifact(value.render_check_ref,{roots})).status,'passed');
 for(const ref of [value.transport_ref,...value.control_refs])readArtifact(ref,{roots});
 assert.equal(value.user_final,'not_run');assert.equal(value.semantic_accuracy,'not_evaluated');
 assert.equal(typeof value.semantic_review.required,'boolean');
 if(value.execution_mode==='live')assert.equal(value.semantic_review.required,true);
 if(value.semantic_review.required){
  const meaning=readBaselineMeaning({artifact:value.semantic_review.artifact,inputRef:value.input_ref,outputRef:value.raw_output_ref,roots,executionMode:value.execution_mode});
  assert.equal(meaning.result.can_adopt,true);assert.equal(value.semantic_review.ai_status,meaning.result.semantic_status);
  assert.equal(value.semantic_review.actual_model_calls,meaning.result.actual_model_calls);assert.equal(value.semantic_review.simulated_model_calls,meaning.result.simulated_model_calls);
 }else{assert.equal(value.semantic_review.ai_status,'not_run');assert.equal(value.semantic_review.artifact,null);}

 let delivery=null;
 if(value.delivery_ref){
  delivery=strictParse(readArtifact(value.delivery_ref,{roots}));
  assert.equal(delivery.kind,'evaluation_question_delivery');assert.equal(delivery.status,'sent');
  assert.equal(delivery.request_id,input.request_id);assert.equal(delivery.turn_id,input.turn_id);
  assert.equal(delivery.input_sha256,value.input_ref.sha256);assert.equal(delivery.output_sha256,value.raw_output_ref.sha256);
  assert.deepEqual(delivery.questions,output.questions);assert.equal(delivery.actual_user_delivery,false);
 }
 assert.deepEqual(value.delivered_question_ids,delivery?output.questions.map(q=>q.id):[]);
 assert.equal(value.state,{review:'completed',clarifying:'waiting_user',on_hold:'on_hold',out_of_scope:'out_of_scope'}[output.status]);
 if(value.state==='waiting_user')assert.ok(delivery&&output.status==='clarifying');
 return {value,input,output,raw,check,delivery};
}

// One immutable baseline turn. Current control comes from trusted external providers,
// through the unchanged shared review-control predicate. No F01 evidence is synthesized.
export async function runBaselineTurn({inputBytes,revision=1,historyRefs=[],continuationRef=null,
 directory,roots,executionMode,transportFactory,currentProvider,finalCurrentProvider,deliverySink,
 validator=validateBaseline,renderer=renderBaseline,hooks={},semanticProvider=null,semanticRequired=executionMode==='live',signal}){
 assert.ok(['live','simulation'].includes(executionMode));
 for(const fn of [transportFactory,currentProvider,finalCurrentProvider])assert.equal(typeof fn,'function');
 assert.ok(Number.isSafeInteger(revision)&&revision>0);
 directory=resolve(directory);mkdirSync(dirname(directory),{recursive:true});mkdirSync(directory);
 const store=new ArtifactStore(directory),allowed=[...roots,directory];
 const bytes=Buffer.from(inputBytes),inputRef=store.writeBytes('input',bytes,'json');
 const result={schema_version:'M1-BASELINE-OUTCOME-0.3',execution_mode:executionMode,revision,
  state:'on_hold',accepted:false,input_ref:inputRef,history_refs:clone(historyRefs),continuation_ref:clone(continuationRef),raw_output_ref:null,check_ref:null,delivery_ref:null,
  delivered_question_ids:[],report_ref:null,render_check_ref:null,control_refs:[],transport_ref:null,
  adapter_invocations:0,actual_model_calls:0,simulated_model_calls:0,usage:null,automatic_retries:0,
  semantic_accuracy:'not_evaluated',semantic_review:{required:semanticRequired,ai_status:'not_run',artifact:null,actual_model_calls:0,simulated_model_calls:0,usage:null},user_final:'not_run',approval_expanded:false,f01_evidence_created:false,error:null};
 let input=null,gate=null,response=null,output=null,check=null,delivery=null;
 const controller=new AbortController();
 const abort=()=>controller.abort(signal?.reason);if(signal?.aborted)abort();signal?.addEventListener('abort',abort);
 const saveOutcome=()=>({result:clone(result),artifact:store.append('outcome',result)});
 const verifyRefs=()=>{
  for(const ref of [inputRef,...historyRefs,continuationRef,result.raw_output_ref,result.check_ref,result.delivery_ref,result.transport_ref].filter(Boolean))readArtifact(ref,{roots:allowed});
  for(const ref of historyRefs)readBaselineOutcome(ref,allowed);
  if(result.semantic_review.artifact&&result.semantic_review.ai_status==='provisionally_aligned')readBaselineMeaning({artifact:result.semantic_review.artifact,inputRef,outputRef:result.raw_output_ref,roots:allowed,executionMode});
 };
 function inspect(current,phase){
  const inspected=inspectControl({manifest:{request_identity:{request_id:input.request_id,accepted_revision:revision}},
   control:current,roots:allowed,executionMode});
  const record=store.append('current-control',{schema_version:'M1-BASELINE-CONTROL-OBSERVATION-0.1',
   phase,input_sha256:inputRef.sha256,shared_predicate:'inspectControl',result:inspected});
  result.control_refs.push(record);gate={...inspected,record};
  if(inspected.row.status!=='passed')throw fail(inspected.row.reason,inspected.reason_code,inspected.execution_status);
  if(current.budget.mode!==input.operating_context.budget_mode)throw fail('Current budget mode differs from exact baseline input');
  if(controller.signal.aborted)throw fail('Current operation was cancelled','CANCELLED','cancelled');
  verifyRefs();return true;
 }
 const observe=async phase=>inspect(await currentProvider({phase,input:clone(input),inputRef:clone(inputRef),revision}),phase);
 try{
  input=strictParse(bytes);assert.deepEqual(shapeErrors('BaselineInput',input),[]);
  assert.equal(typeof semanticRequired,'boolean');if(executionMode==='live')assert.equal(semanticRequired,true,'Live baseline requires actual semantic comparison');
  if(semanticRequired)assert.equal(typeof semanticProvider,'function','Required semantic provider is missing');
  const map=input.sources.map((s,i)=>({internal_source_id:'SRC-'+String(i+1).padStart(4,'0'),original_id:s.id}));
  assert.deepEqual(input.source_id_map,map);assert.equal(new Set(input.sources.map(s=>s.id)).size,input.sources.length);
  for(const s of input.sources)assert.equal(new Set(s.lines.map(l=>l.n)).size,s.lines.length);
  assert.ok(!input.prior_turns.some(t=>t.turn_id===input.turn_id),'Turn ID cannot be reused');
  const past=historyRefs.map(ref=>readBaselineOutcome(ref,allowed));
  assert.deepEqual(input.prior_turns,past.map(p=>({turn_id:p.input.turn_id,output_sha256:p.value.raw_output_ref.sha256,
   raw_output_text:p.raw.toString('utf8'),delivered_question_ids:p.value.delivered_question_ids})));
  assert.ok(past.every((p,i)=>p.input.request_id===input.request_id&&p.value.revision<=revision&&(i===0||p.value.revision>=past[i-1].value.revision)));
  for(let i=0;i<past.length;i++){
   assert.deepEqual(past[i].value.history_refs,historyRefs.slice(0,i),'Historical chain cannot omit or reorder accepted turns');
   assert.deepEqual(past[i].input.prior_turns,past.slice(0,i).map(p=>({turn_id:p.input.turn_id,output_sha256:p.value.raw_output_ref.sha256,raw_output_text:p.raw.toString('utf8'),delivered_question_ids:p.value.delivered_question_ids})));
  }
  const controlContinuation=continuationRef?strictParse(readArtifact(continuationRef,{roots:allowed})):null;
  if(controlContinuation?.schema_version==='M1-BASELINE-CONTROL-CONTINUATION-0.1'){
   verifyControlContinuation({continuation:controlContinuation,input,inputHash:inputRef.sha256,historyRefs,revision,roots:allowed,readBaselineOutcome});
  }else
  if(!past.length){
   assert.equal(continuationRef,null);const size=measureInitialIntake(input.sources);
   assert.ok(size.documents<=5&&size.code_points<=12000,'Initial input exceeds the unchanged M1 boundary; no truncation');
  }else{
   assert.ok(continuationRef,'New input requires an actual routed answer receipt');
   const prior=past.at(-1),continuation=strictParse(readArtifact(continuationRef,{roots:allowed}));
   assert.equal(prior.value.state,'waiting_user');assert.equal(prior.value.revision,revision);assert.equal(continuation.schema_version,'M1-BASELINE-CONTINUATION-0.1');
   assert.deepEqual(continuation.previous_outcome_ref,historyRefs.at(-1));assert.equal(continuation.next_input_sha256,inputRef.sha256);
   assert.equal(continuation.delivery.action,'deliver_known_answers');assert.ok(continuation.delivery.new_sources.length>0);
   assert.deepEqual(input.sources,[...prior.input.sources,...continuation.delivery.new_sources]);
   assert.deepEqual(input.operating_context,prior.input.operating_context);
   assert.equal(continuation.delivery.user_final,'not_run');assert.equal(continuation.delivery.product_state_override,null);
   assert.ok(continuation.delivery.new_sources.every(s=>s.kind==='user_message'),'New documents need a new intake decision');
  }
  await observe('before_model');
  const adapter=createReceiptBoundModelAdapter({executionMode,instructions:prompt,outputSchema,
   transportFactory,readArtifact,roots:allowed,store,assertCurrent:ctx=>observe(ctx.phase)});
  result.adapter_invocations=1;
  try{response=await adapter({inputBytes:bytes,signal:controller.signal});}
  catch(error){
   response={outputBytes:error.outputBytes,transport:error.transport,usage:error.usage};
   // A monitor interruption may mean unavailable observation, not user cancellation.
   // Reobserve synchronously while retaining the original transport failure.
   try{
    const current=finalCurrentProvider({phase:'after_transport_failure_sync',input:clone(input),inputRef:clone(inputRef),revision});
    assert.ok(!current?.then,'Final control observation must be synchronous');inspect(current,'after_transport_failure_sync');
   }catch(controlError){controlError.original_transport_error={code:error.code??'MODEL_TRANSPORT_INVALID',message:error.message};throw controlError;}
   throw error;
  }
  finally{
   if(response?.outputBytes instanceof Uint8Array)result.raw_output_ref=store.writeBytes('raw-output',response.outputBytes,'bin');
   const t=response?.transport;
   result.actual_model_calls=t?count(t.actual_model_calls):null;
   result.simulated_model_calls=t?count(t.simulated_model_calls):null;
   if(t?.record_ref)result.transport_ref={record_ref:t.record_ref,sha256:t.record_sha256,bytes:readFileSync(t.record_ref).length};
   result.usage={input_tokens:count(response?.usage?.input_tokens),output_tokens:count(response?.usage?.output_tokens),cost:null,
    unmeasured_reason:'Missing token observations and actual billed cost are not replaced with zero.'};
  }
  await observe('before_validation');
  try{check=await validator({inputBytes:readArtifact(inputRef,{roots:allowed}),outputBytes:readArtifact(result.raw_output_ref,{roots:allowed})});}
  catch(error){throw fail('Checker unavailable: '+error.message,'CHECK_UNAVAILABLE','on_hold');}
  result.check_ref=store.append('output-check',check??{status:'unavailable',reason:'Missing checker result'});
  if(!check||!['passed','failed','unavailable'].includes(check.status))throw fail('Checker result unavailable','CHECK_UNAVAILABLE','on_hold');
  if(check.status!=='passed')throw fail('Actual output checker: '+check.status,'CHECK_'+check.status.toUpperCase(),check.status==='failed'?'failed':'on_hold');
  assert.equal(check.input_sha256,inputRef.sha256);assert.equal(check.output_sha256,result.raw_output_ref.sha256);
  assert.deepEqual(check.rows.map(r=>r.check_id),Array.from({length:6},(_,i)=>'M1-B0'+(i+1)));
  assert.ok(check.rows.every(r=>r.status==='passed'));output=strictParse(readArtifact(result.raw_output_ref,{roots:allowed}));
  assert.deepEqual(check.output,output);assert.equal(check.user_final,'not_run');assert.equal(check.f01_evidence_created,false);
  if(semanticRequired){
   await observe('before_semantic');let meaning;
   try{meaning=await semanticProvider({inputRef,outputRef:result.raw_output_ref,signal:controller.signal});}
   catch(error){throw fail('Semantic comparison unavailable: '+error.message,'MEANING_UNAVAILABLE','on_hold');}
   finally{
    result.semantic_review.actual_model_calls=count(semanticProvider.stats?.actual_model_calls);
    result.semantic_review.simulated_model_calls=count(semanticProvider.stats?.simulated_model_calls);
    result.semantic_review.usage=clone(semanticProvider.stats?.usage??null);
   }
   result.semantic_review.artifact=meaning?.artifact??null;
   if(meaning?.result?.status!=='passed')throw fail('Actual semantic validity: '+(meaning?.result?.status??'unavailable'),'MEANING_'+(meaning?.result?.status??'unavailable').toUpperCase(),meaning?.result?.status==='failed'?'failed':'on_hold');
   const verified=readBaselineMeaning({artifact:meaning.artifact,inputRef,outputRef:result.raw_output_ref,roots:allowed,executionMode});
   assert.deepEqual(verified.result,meaning.result);
   result.semantic_review.ai_status=verified.result.semantic_status;
   result.semantic_review.actual_model_calls=verified.result.actual_model_calls;result.semantic_review.simulated_model_calls=verified.result.simulated_model_calls;
   if(!verified.result.can_adopt)throw fail('Actual AI meaning: '+verified.result.semantic_status,'MEANING_'+verified.result.semantic_status.toUpperCase(),verified.result.semantic_status==='violation'?'failed':'on_hold');
  }
  await observe('before_delivery');
  if(output.status==='clarifying'){
   assert.equal(typeof deliverySink,'function','Confirmed evaluation delivery is required');
   const ref=await deliverySink({request_id:input.request_id,turn_id:input.turn_id,input_sha256:inputRef.sha256,
    output_sha256:result.raw_output_ref.sha256,questions:clone(output.questions)});
   result.delivery_ref=ref;delivery=strictParse(readArtifact(ref,{roots:allowed}));
   assert.equal(delivery.kind,'evaluation_question_delivery');assert.equal(delivery.status,'sent');assert.equal(delivery.actual_user_delivery,false);
   assert.equal(delivery.request_id,input.request_id);assert.equal(delivery.turn_id,input.turn_id);
   assert.equal(delivery.input_sha256,inputRef.sha256);assert.equal(delivery.output_sha256,result.raw_output_ref.sha256);
   assert.deepEqual(delivery.questions,output.questions);result.delivered_question_ids=output.questions.map(q=>q.id);
  }
  await observe('before_report');
  const context={input,output,check,gate,usage:result.usage,delivery,executionMode,semanticReview:clone(result.semantic_review)};
  const reportRef=store.writeBytes('candidate-report',renderer(context),'md');
  await hooks.afterRender?.({store,reportRef,result:clone(result)});
  await observe('before_publication');
  const final=finalCurrentProvider({phase:'final_sync',input:clone(input),inputRef:clone(inputRef),revision});
  assert.ok(!final?.then,'Final control observation must be synchronous');inspect(final,'final_sync');
  // No await between final current control, exact artifact checks and adoption.
  const rendering=validateBaselineRendering(context,readArtifact(reportRef,{roots:allowed}).toString('utf8'));
  result.render_check_ref=store.append('render-check',rendering);assert.equal(rendering.status,'passed');
  result.report_ref=reportRef;result.accepted=true;
  result.state={review:'completed',clarifying:'waiting_user',on_hold:'on_hold',out_of_scope:'out_of_scope'}[output.status];
  return saveOutcome();
 }catch(error){
  result.accepted=false;result.report_ref=null;
  result.state=gate&&gate.row.status!=='passed'?gate.execution_status:controller.signal.aborted?'cancelled':error.status??'failed';
  result.error={code:error.code??'BASELINE_INVALID',message:error.message,original_transport_error:error.original_transport_error??null};
  // This notice contains no unvalidated model content. Raw bytes and failure stay local.
  result.notice_ref=store.writeBytes('notice','# 기준선 진행 보류\n\n상태: '+result.state+'\n이유 코드: '+result.error.code+
   '\n새 결과를 채택하지 않았다. 실제 원응답·검사 기록은 보존한다. 자동 재시도는 없다.\n','md');
  return saveOutcome();
 }finally{signal?.removeEventListener('abort',abort);}
}
