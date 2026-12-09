import {readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,EvidenceError,clone,jsonBytes,sha256,readArtifact} from '../src/artifacts.mjs';
import {strictParse,shapeErrors,SCHEMA} from '../src/contracts.mjs';
import {validateM07Assessment} from '../src/m07-assessment.mjs';
import {MEANING_PROTOCOL,meaningOutputSchema} from '../src/meaning-protocol.mjs';
const requireThat=(v,m,status='failed')=>{if(!v)throw new EvidenceError(m,status);};
const rubric=Array.from({length:8},(_,i)=>'N05-M0'+(i+1));

export function createMeaningProvider({planDirectory,oracle,transport,directory,roots,trustedActors,executionMode,beforeRequest,beforeDispatch,signal,onEvent}){
 if(!['live','simulation'].includes(executionMode))throw new TypeError('Explicit meaning execution mode required');
 if(!Array.isArray(trustedActors))throw new TypeError('Runner actor registry required');
 const store=new ArtifactStore(directory),allowed=[...roots,resolve(directory)],plan=resolve(planDirectory);
 const stats={actual_model_calls:0,simulated_model_calls:0,input_tokens:null,output_tokens:null,cached_input_tokens:null,reasoning_output_tokens:null,total_tokens:null,elapsed_ms:null,usage_source:null,cost:null,cost_reason:'실제 요금 미측정',attempts:0,assessment_validation:null};
 const captureUsage=u=>{for(const k of ['input_tokens','output_tokens','cached_input_tokens','reasoning_output_tokens','total_tokens','elapsed_ms'])stats[k]=Number.isFinite(u?.[k])&&u[k]>=0?u[k]:null;stats.usage_source=u?.usage_source??null;};
 let boundKey=null,pending=null;
 async function perform({request_identity,inputRef,outputRef}){
  let requestRef=null,rawRef=null;
  try{
   requireThat(typeof beforeRequest==='function'&&await beforeRequest()===true,'현재 제어/권한 때문에 의미 대조 호출 차단','unavailable');
   requireThat(!signal?.aborted,'현재 중단 신호 때문에 의미 대조 차단','unavailable');
   const input=strictParse(readArtifact(inputRef,{roots:allowed}));
   const output=strictParse(readArtifact(outputRef,{roots:allowed}));
   const blindInput=clone(input),blindOutput=clone(output);
   delete blindInput.request_identity;delete blindInput.source_binding;
   delete blindOutput.request_identity;delete blindOutput.input_sha256;
   const expectation=clone(oracle);delete expectation.case_id;delete expectation.evaluation_only_fields;
   const payload={sources:input.sources,n05_input:blindInput,actual_response:blindOutput,development_expectation:expectation,expectation_is_user_confirmation:false};
   const dataBytes=jsonBytes(payload),dataRef=store.writeBytes('meaning-input',dataBytes,'json');
   const subjects={model_input:inputRef,raw_model_output:outputRef,published_report:null};
   const request={schema_version:MEANING_PROTOCOL.request,rubric_version:MEANING_PROTOCOL.rubric,request_identity,subjects,data_artifact:dataRef,execution_mode:executionMode,blind_fields:['input.request_identity','input.source_binding','output.request_identity','output.input_sha256','oracle.case_id'],oracle_role:'development_expectation_not_user_confirmation'};
   requestRef=store.append('meaning-request',request);
   const system=readFileSync(join(plan,'prompts/meaning-comparison.txt'),'utf8')+'\n'+readFileSync(join(plan,'prompts/meaning-rubric.txt'),'utf8');
   const outputSchema=JSON.parse(readFileSync(join(plan,'prompts/meaning-output-schema.json'),'utf8'));
   requireThat(equal(outputSchema,meaningOutputSchema()),'의미 출력 스키마와 현재 계약 정의 불일치');
   requireThat(equal(JSON.parse(readFileSync(join(plan,'evaluation-manifest.json'),'utf8')).meaning_protocol,MEANING_PROTOCOL),'계획과 현재 의미 프로토콜 불일치');
   requireThat(transport?.kind===(executionMode==='live'?'live_model':'local_simulation'),'의미 전송 모드 불일치');
   requireThat(typeof beforeDispatch==='function'&&beforeDispatch()===true&&!signal?.aborted,'동기 현재 제어/권한 때문에 의미 대조 호출 차단','unavailable');
   stats.attempts++;
   let response;
   try{response=await transport.invoke({inputBytes:dataBytes,input_sha256:sha256(dataBytes),system,outputSchema,signal,onEvent:async e=>{
    if(e.type==='turn_started'){const count=Number.isSafeInteger(e.dispatch_count)?e.dispatch_count:1;if(executionMode==='live')stats.actual_model_calls=Math.max(stats.actual_model_calls,count);else stats.simulated_model_calls=Math.max(stats.simulated_model_calls,count);}
    store.append('meaning-event',{event:e,execution_mode:executionMode});await onEvent?.(e);
   }});}catch(e){
    const response=e.response;
    if(response?.outputBytes instanceof Uint8Array)rawRef=store.writeBytes('meaning-output',response.outputBytes,'bin');
    const key=executionMode==='live'?'actual_model_calls':'simulated_model_calls';
    if(stats[key]===0&&(!response||response[key]===null))stats[key]=null;
    captureUsage(response?.usage);
    throw e;
   }
   if(response?.outputBytes instanceof Uint8Array)rawRef=store.writeBytes('meaning-output',response.outputBytes,'bin');
   requireThat(rawRef&&response.status==='completed','의미 원응답/전송 확인 불가','unavailable');
   requireThat(response.received_input_sha256===dataRef.sha256,'의미 원응답/입력 연결 불일치');
   const receipt=strictParse(readArtifact(response.transport_record,{roots:allowed}));
   requireThat(receipt.status==='completed'&&receipt.kind===(executionMode==='live'?'codex_app_server_transport':'synthetic_app_server_transport')&&receipt.output_sha256===rawRef.sha256&&(receipt.received_input_sha256??receipt.input_sha256)===dataRef.sha256,'의미 원전송 기록 불일치');
   requireThat(receipt.turn_start_dispatch_count===1&&stats.actual_model_calls===(executionMode==='live'?1:0)&&stats.simulated_model_calls===(executionMode==='simulation'?1:0)&&receipt.actual_model_calls===stats.actual_model_calls&&receipt.simulated_model_calls===stats.simulated_model_calls&&response.actual_model_calls===stats.actual_model_calls&&response.simulated_model_calls===stats.simulated_model_calls,'의미 전송 시작 관측 불일치');
   captureUsage(response.usage);
   let parsed;
   try{parsed=strictParse(response.outputBytes);}
   catch(e){throw new EvidenceError('완료된 의미 원응답의 형식 오류: '+e.message,'failed');}
   const shape=shapeErrors('MeaningOutputV02',parsed);
   const tested=shape.length?{status:'failed',reason:'의미 대조 0.2 형식 오류',errors:shape,derived_m07_status:null}:validateM07Assessment({input,output,assessment:parsed.m07_assessment,verdicts:parsed.verdicts});
   const validationRef=store.append('meaning-validation',{schema_version:'N05-M07-VALIDATION-0.1',subjects,raw_response:rawRef,...tested});
   stats.assessment_validation={status:tested.status,record:validationRef};
   requireThat(tested.status==='passed','의미 대조 결과 유효성 오류: '+tested.reason);
   const captured={schema_version:MEANING_PROTOCOL.actor,actor:'ai',source_kind:executionMode==='simulation'?'local_fixture':'model_transport',request_identity,input_sha256:inputRef.sha256,output_sha256:outputRef.sha256,report_sha256:null,request_sha256:requestRef.sha256,verdicts:parsed.verdicts,m07_assessment:parsed.m07_assessment,assessment_validation:validationRef,raw_response:rawRef,transport_record:response.transport_record,actual_model_calls:stats.actual_model_calls,simulated_model_calls:stats.simulated_model_calls};
   const actor=store.append('meaning-actor',captured);
   const record={schema_version:MEANING_PROTOCOL.record,record_kind:'execution',request_identity,actor:'ai',rubric_version:MEANING_PROTOCOL.rubric,subjects,verdicts:parsed.verdicts,m07_assessment:parsed.m07_assessment,actor_record:actor};
   requireThat(shapeErrors('SemanticRecordV02',record).length===0,'AI 대조 행 스키마 불일치');
   const responseRef=store.append('meaning-record',record);trustedActors.push(actor);
   store.append('meaning-usage',{...stats,execution_mode:executionMode,cost:null,cost_reason:'미측정'});
   return {ai:{request:requestRef,response:responseRef}};
  }catch(e){
   const status=e.status??(e instanceof SyntaxError?'failed':'unavailable');
   const failure=store.append('meaning-failure',{status,message:e.message,request:requestRef,raw_response:rawRef,stats:clone(stats),execution_mode:executionMode});
   stats.result_failure={status,record:failure};
   throw new EvidenceError('의미 대조 확인 불가: '+e.message,status);
  }
 }
 const provider=args=>{
  const key=JSON.stringify([args.request_identity,args.inputRef,args.outputRef]);
  if(boundKey!==null&&boundKey!==key)return Promise.reject(new EvidenceError('의미 대조 대상 버전이 바뀜','unavailable'));
  if(!pending){boundKey=key;pending=perform(args);}
  return pending.then(evidence=>{
   try{
   const request=strictParse(readArtifact(evidence.ai.request,{roots:allowed}));
   readArtifact(request.data_artifact,{roots:allowed});
   const record=strictParse(readArtifact(evidence.ai.response,{roots:allowed}));
   const actor=strictParse(readArtifact(record.actor_record,{roots:allowed}));
   readArtifact(actor.raw_response,{roots:allowed});readArtifact(actor.transport_record,{roots:allowed});
   readArtifact(actor.assessment_validation,{roots:allowed});
   return evidence;
   }catch(e){
    const status=e.status??'failed';
    const failure=store.append('meaning-recheck-failure',{status,message:e.message,request:evidence.ai.request,response:evidence.ai.response,checkpoint:args.checkpoint??null,execution_mode:executionMode});
    stats.result_failure={status,record:failure};
    throw new EvidenceError('저장된 의미 근거 재검사 실패: '+e.message,status);
   }
  });
 };
 provider.stats=stats;
 return provider;
}

