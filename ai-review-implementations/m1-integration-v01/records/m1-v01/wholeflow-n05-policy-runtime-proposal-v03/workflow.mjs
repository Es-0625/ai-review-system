import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,EvidenceError,clone,jsonBytes,readArtifact,sha256,row,aggregate,makeCheck,resultOf,notRun} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {SCHEMA,VERSIONS,strictParse,shapeErrors} from '../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {receive,buildModelInput,emptySemantic,inspectControl} from '../general-m07-candidate-proposal-v02/candidate/src/intake.mjs';
import {inspectSemantic} from './semantic.mjs';
import {validateReview} from '../general-m07-candidate-proposal-v02/candidate/src/review-validator.mjs';
import {renderReview,validateRendering,renderNotice,validateNotice} from '../general-m07-candidate-proposal-v02/candidate/src/render.mjs';

const assertThat=(yes,message)=>{if(!yes)throw new EvidenceError(message);};
const ids=(letter,count)=>Array.from({length:count},(_,i)=>'N05-'+letter+String(i+1).padStart(2,'0'));
function assertRows(rows,letter,count,recheck=false){
 assertThat(Array.isArray(rows)&&rows.length===count,'필수 검사 행 수 불일치');
 const expected=ids(letter,count);
 for(let i=0;i<count;i++){
  const r=rows[i],required=!(letter==='V'&&recheck&&i>=3&&i<=10);
  assertThat(shapeErrors('CheckRow',r).length===0&&r.check_id===expected[i]&&r.required===required,'검사 ID/순서/필수 여부 불일치');
 }
}
export function checkPreparedInput({bundle,inputRef,admissionRef,roots}){
 try{
  const bytes=readArtifact(inputRef,{roots}),input=strictParse(bytes),admission=strictParse(readArtifact(admissionRef,{roots}));
  assertThat(shapeErrors('ModelInput',input).length===0,'모델 입력 스키마 불일치');
  assertThat(shapeErrors('CheckRecord',admission).length===0,'admission 형식 불일치');
  assertRows(admission.rows,'G',9);
  assertThat(admission.record_kind==='execution'&&admission.phase==='gate'&&admission.checkpoint==='admission'&&admission.status==='passed'&&aggregate(admission.rows)==='passed','실제 admission 필수 통과 기록이 아님');
  assertThat(equal(admission.request_identity,bundle.manifest.request_identity),'admission 대상 불일치');
  assertThat(equal(input,buildModelInput(bundle,admissionRef)),'저장 입력과 수신 원본/매핑/실제 gate 연결 불일치');
  for(const d of admission.subjects)readArtifact(d,{roots});
  return row('N05-G10','passed','저장 입력·원형·실제 admission·출력 전용 계약을 확인',[inputRef,admissionRef]);
 }catch(e){return row('N05-G10',e.status??'failed',e.message,[inputRef,admissionRef].filter(Boolean));}
}

// Providers and hooks are trusted local runner code, never fields read from source/model data.
// Execution mode and callbacks come only from trusted runner code, never model/source data.
export async function runReviewCore(options){
 const executionMode=options.executionMode??'local_replay';
 if(!['local_replay','live','simulation'].includes(executionMode))throw new TypeError('Unsupported execution mode');
 const abortController=new AbortController();
 const forwardAbort=()=>abortController.abort(options.signal?.reason);
 options.signal?.addEventListener('abort',forwardAbort,{once:true});if(options.signal?.aborted)forwardAbort();
 let modelCalls=0,simulatedCalls=0,dispatches=0,generationUsage={input_tokens:null,output_tokens:null},transportUsage=null;
 const {controlProvider,transport,semanticProvider=null,trustedActors=[],validator=validateReview,renderer=renderReview,hooks={},storeFactory=d=>new ArtifactStore(d)}=options;
 const started=performance.now(),manifest=clone(options.manifest),history=[];
 let store,result,artifact=null,diagnostic=null,candidateReport=null,noticeArtifact=null,admissionRef=null,bundle=null,input=null,output=null;
 let replayInvocations=0,phase='gate',latestGate=null,semantic={status:emptySemantic(),check:{status:'passed',reason:'의미 확인 미실시',evidence_refs:[]}};
 let effectiveRoots=options.roots,semanticEvidence=null;
 const failure=(code,p,reason,record=null)=>result?.failures.push({code,phase:p,reason,record});
 const save=(kind,value)=>{const ref=store.append(kind,value);history.push(ref);return ref;};
 const saveBytes=(kind,bytes,ext)=>{const ref=store.writeBytes(kind,bytes,ext);history.push(ref);return ref;};
 const total=(a,b)=>a===null||b===null?null:a+b;
 const counts=()=>({actual:total(modelCalls,semanticProvider?.stats?.actual_model_calls===null?null:semanticProvider?.stats?.actual_model_calls??0),simulated:total(simulatedCalls,semanticProvider?.stats?.simulated_model_calls===null?null:semanticProvider?.stats?.simulated_model_calls??0)});
 const measure=()=>{
  result.usage.elapsed_ms=Math.max(0,Math.round(performance.now()-started));
  result.usage.model_calls=counts().actual;
  if(executionMode!=='local_replay')for(const k of ['input_tokens','output_tokens'])result.usage[k]=semanticProvider?.stats?.attempts?total(generationUsage[k],semanticProvider.stats[k]):generationUsage[k];
 };
 function checked(phaseName,checkpoint,rows,subjects){
  const record=makeCheck(result.request_identity,phaseName,checkpoint,rows,subjects);
  assertThat(shapeErrors('CheckRecord',record).length===0,'실행 계층 검사 기록 형식 오류');
  const ref=save(phaseName+'-check',record);
  for(const r of rows.filter(r=>r.required&&['failed','unavailable'].includes(r.status)))failure(r.check_id,phaseName,r.reason,ref);
  return resultOf(record,ref);
 }
 async function observe(checkpoint){
  let control=null,error=null;
  try{if(typeof controlProvider!=='function')throw new EvidenceError('현재 제어 관측기 없음','unavailable');control=clone(await controlProvider({checkpoint,request_identity:clone(result.request_identity)}));}
  catch(e){error=e.message;failure('CONTROL_UNAVAILABLE','control',error);}
  const ref=save('control-observation',{schema_version:'N05-CONTROL-OBSERVATION-0.1',request_identity:result.request_identity,checkpoint,received_at:new Date().toISOString(),control,error,mode:executionMode});
  result.provenance.current_control_records.push(ref);
  return control;
 }
 async function gate(checkpoint){
  const control=await observe(checkpoint);
  let found;
  try{found=await receive({manifest,roots:effectiveRoots,currentControl:control,executionMode});}
  catch(e){found={bundle:null,control:null,subjects:[],rows:ids('G',9).map((id,i)=>row(id,i===1?(e.status??'failed'):'not_run',i===1?'수신 자료 처리 오류: '+e.message:'선행 수신 오류로 미실시'))};}
  // Keep a current cancel/pause decision even if malformed original data aborted intake.
  if(!found.control){const {inspectControl}=await import('../general-m07-candidate-proposal-v02/candidate/src/intake.mjs');found.control=await inspectControl({manifest,control,roots:effectiveRoots,executionMode});found.rows[7]=found.control.row;}
  if(found.bundle){bundle=found.bundle;result.upstream_review=clone(bundle.upstream_review??emptySemantic());}
  if(checkpoint!=='admission')found.rows.push(found.bundle?checkPreparedInput({bundle:found.bundle,inputRef:result.provenance.model_input,admissionRef,roots:effectiveRoots}):row('N05-G10','not_run','원본 재수신 실패로 입력 확인 미실시'));
  assertRows(found.rows,'G',checkpoint==='admission'?9:10);
  result.gate_check=checked('gate',checkpoint,found.rows,[result.provenance.received_input,...found.subjects,...result.provenance.current_control_records.slice(-1)]);
  latestGate=found;return found;
 }
 function syncControl(checkpoint){
  assertThat(typeof options.finalControlProvider==='function','동기 현재 제어 관측기 없음');
  const value=options.finalControlProvider({checkpoint,request_identity:clone(result.request_identity)});
  assertThat(!value?.then,'동기 제어 관측기는 Promise를 반환할 수 없음');
  const current=clone(value),control=inspectControl({manifest,control:current,roots:effectiveRoots,executionMode});
  const observed=save('control-observation',{request_identity:result.request_identity,checkpoint:checkpoint+'_sync',mode:executionMode,control:current,received_at:new Date().toISOString()});
  result.provenance.current_control_records.push(observed);latestGate.control=control;latestGate.rows[7]=control.row;
  result.gate_check=checked('gate',checkpoint,latestGate.rows,[...latestGate.subjects,observed,...control.row.evidence_refs]);
  return control.row.status==='passed';
 }
 const gateBlock=()=>{
  const c=latestGate?.control,b=latestGate?.bundle?.f01_block;
  const controlPriority=['user_cancelled','user_paused','request_changed','authorization_missing','policy_blocked'];
  if(c?.execution_status&&controlPriority.includes(c.reason_code))return {status:c.execution_status,code:c.reason_code,message:c.row.reason};
  if(b&&['cancelled','out_of_scope'].includes(b.execution_status))return {status:b.execution_status,code:b.reason_code,message:b.reason};
  // Not-ready G05 is a negative entry condition. Other failed rows remain actual failures.
  const failed=latestGate?.rows.some(r=>r.required&&r.status==='failed'&&!(b&&r.check_id==='N05-G05'));
  if(failed)return {status:'failed',code:'input_invalid',message:result.gate_check.reason};
  if(b)return {status:b.execution_status,code:b.reason_code,message:b.reason};
  return {status:'on_hold',code:'verification_unavailable',message:result.gate_check.reason};
 };
 async function inspectCurrentSemantic(checkpoint,reportRef=null){
  try{
   const evidence=semanticProvider?await semanticProvider({checkpoint,request_identity:clone(result.request_identity),inputRef:clone(result.provenance.model_input),outputRef:clone(result.provenance.raw_model_output),reportRef:clone(reportRef)}):null;
   // No new evidence is not a withdrawal of an already observed, version-bound record.
   if(evidence!==null&&evidence!==undefined){
    if(typeof evidence==='object'&&!Array.isArray(evidence))semanticEvidence={...(semanticEvidence??{}),...clone(evidence)};
    else semanticEvidence=clone(evidence);
   }
   const inspected=await inspectSemantic({request_identity:result.request_identity,inputRef:result.provenance.model_input,outputRef:result.provenance.raw_model_output,reportRef,roots:effectiveRoots,evidence:semanticEvidence,trustedActors});
   assertThat(shapeErrors('SemanticStatus',inspected.status).length===0,'의미 상태 표시 형식 오류');
   semantic=inspected;result.semantic_review=clone(inspected.status);
  }catch(e){
   semantic={status:emptySemantic('의미 자료를 확인하지 못함'),check:{status:e.status??'unavailable',reason:e.message,evidence_refs:[]}};
   semantic.status.ai={status:'unavailable',subject_sha256:result.provenance.raw_model_output.sha256,request_record:null,response_record:null,reason:e.message};
   result.semantic_review=clone(semantic.status);
  }
 }
 function outputCheck(){
  if(typeof validator!=='function'){result.review_validation={status:'unavailable',record:null,reason:'필수 N05 출력 검사기 없음'};failure('CHECKER_UNAVAILABLE','review',result.review_validation.reason);return;}
  try{
   const inputBytes=readArtifact(result.provenance.model_input,{roots:effectiveRoots}),outputBytes=readArtifact(result.provenance.raw_model_output,{roots:effectiveRoots});
   const tested=validator({input:clone(input),inputBytes,outputBytes,semanticCheck:clone(semantic.check)});
   try{
    assertRows(tested?.rows,'V',13,tested?.output?.mode==='f01_recheck_required');
    if(tested.output!==null)assertThat(equal(tested.output,strictParse(outputBytes)),'검사기가 원응답을 바꾸어 반환함');
   }catch(e){throw new EvidenceError('유효한 실제 검사 결과를 얻지 못함: '+e.message,'unavailable','CHECK_PROFILE_INVALID');}
   output=tested.output;
   result.review_validation=checked('review','output_validation',tested.rows,[result.provenance.model_input,result.provenance.raw_model_output,...semantic.check.evidence_refs]);
  }catch(e){result.review_validation={status:e.status??'unavailable',record:null,reason:'출력 검사 수행/기록 오류: '+e.message};failure('CHECKER_ERROR','review',result.review_validation.reason);}
 }
 function persist(measureUsage=true){
  if(measureUsage)measure();assertThat(shapeErrors('RunResult',result).length===0,'최종 RunResult 형식 오류: '+shapeErrors('RunResult',result).join('; '));
  artifact=save('run-result',result);
  return {result:clone(result),artifact,candidate_report:candidateReport,notice_artifact:noticeArtifact,diagnostic,actual_model_calls:counts().actual,simulated_model_calls:counts().simulated,generation_model_calls:modelCalls,semantic_model_calls:semanticProvider?.stats?.actual_model_calls===null?null:semanticProvider?.stats?.actual_model_calls??0,transport_usage:transportUsage,replay_invocations:replayInvocations};
 }
 async function stop({status,code,message}){
  result.execution_status=status;result.adopted_review=null;result.effective_disposition=null;result.published_report=null;
  if(candidateReport)result.provenance.revokes.push(save('revocation',{request_identity:result.request_identity,candidate_report:candidateReport,raw_output:result.provenance.raw_model_output,reason_code:code,reason:message,revoked_at:new Date().toISOString()}));
  measure();result.notice={reason_code:code,message,unfinished:['검토 결과의 현재 채택·정상 보고서 공개',...(result.provenance.raw_model_output?[]:['N05 검토 응답 수신'])],resume_conditions:[
   code==='user_cancelled'?'사용자의 새 명시 요청이 있을 때만 새 run_id로 시작한다.':code==='f01_recheck_required'?'해당 원문·F01 요약 불일치를 확인하고 새 채택 revision으로 다시 접수한다.':code==='request_changed'?'변경된 조건을 F01에서 새 revision으로 채택하고 후속 권한을 확인한다.':code==='authorization_missing'?'현재 revision에 대한 명시적인 후속 검토 권한 기록이 필요하다.':code==='semantic_blocked'?'같은 입력·출력·보고서 버전의 의미 대조 문제를 확인하고 필요한 새 자료 또는 명시 판단을 기록한다.':code==='user_paused'?'사용자가 재개를 요청하면 현재 제어와 자료를 다시 검사한다.':'실패 검사와 누락 자료·표시 원인을 복구한 후 새 run_id로 모든 필수 검사를 다시 수행한다.',
   '기존 원응답과 실패 기록을 보존하며 자동 재호출하지 않는다.'
  ],record_refs:clone(history)};
  try{
   noticeArtifact=saveBytes('notice',renderNotice(result,{mode:executionMode}),'md');
   const text=readArtifact(noticeArtifact,{roots:effectiveRoots}).toString('utf8');
   const rows=validateNotice({run:result,markdown:text,mode:executionMode});assertRows(rows,'S',5);
   result.notice_validation=checked('notice','notice_validation',rows,[noticeArtifact,...result.notice.record_refs]);
  }catch(e){result.notice_validation={status:e.status??'unavailable',record:null,reason:'안내 확인도 완료하지 못함: '+e.message};failure('NOTICE_UNAVAILABLE','notice',result.notice_validation.reason);}
  return persist(false);
 }
 try{
  store=storeFactory(options.runDirectory);effectiveRoots=[...new Set([...(options.roots??[]),resolve(options.runDirectory)])];
  const received=save('received-input',manifest);
  if(shapeErrors('Identity',manifest?.request_identity).length){diagnostic=save('invalid-identity',{status:'failed',reason:'원본 식별자를 만들거나 교정하지 않음',received_input:received,actual_model_calls:0});return {result:null,artifact:null,diagnostic,actual_model_calls:0,replay_invocations:0};}
  result={schema_version:'N05-RUN-0.1',record_kind:'execution',request_identity:clone(manifest.request_identity),versions:clone(VERSIONS),execution_status:'running',gate_check:notRun('수신 검사 전'),review_validation:notRun('출력 수신 전'),adopted_review:null,effective_disposition:null,upstream_review:emptySemantic('상위 자료 검사 전'),semantic_review:emptySemantic(),rendering_validation:notRun('정상 보고서 생성 전'),notice_validation:notRun('안내 경로 미실시'),published_report:null,notice:null,provenance:{received_input:received,model_input:null,raw_model_output:null,current_control_records:[],revokes:[]},usage:{model_calls:0,input_tokens:null,output_tokens:null,elapsed_ms:0,cost:null,currency:null,unmeasured_reasons:[executionMode==='local_replay'?'로컬 재생: 토큰·요금 측정 및 실제 모델 평가 미실시. 경과 시간만 관측한다.':executionMode==='simulation'?'로컬 시뮬레이션: 실제 모델 호출·토큰·요금 측정 없음.':'전송 사용량 관측 전. 측정하지 않은 비용은 null로 유지한다.']},failures:[]};
  save('execution-mode',{mode:executionMode,actual_model_calls:0,network_transport:executionMode==='live',automatic_retry:false,request_identity:result.request_identity});
  await gate('admission');admissionRef=result.gate_check.record;
  if(result.gate_check.status!=='passed')return await stop(gateBlock());
  input=buildModelInput(bundle,admissionRef);result.provenance.model_input=saveBytes('model-input',jsonBytes(input),'json');
  const prompt=options.promptText??readFileSync(new URL('../general-m07-candidate-proposal-v02/candidate/prompts/review.txt',import.meta.url),'utf8');
  const outputSchema={$schema:SCHEMA.$schema,$ref:'#/definitions/ModelOutput',definitions:clone(SCHEMA.definitions)};
  save('prompt-package',{schema_version:'N05-PROMPT-PACKAGE-0.1',mode:executionMode,system:prompt,output_schema:outputSchema,input_sha256:result.provenance.model_input.sha256,data_artifact:result.provenance.model_input,hash_scope:'Exact saved ModelInput bytes, excluding this wrapper'});
  if(hooks.afterInput)await hooks.afterInput({inputRef:clone(result.provenance.model_input),admissionRef:clone(admissionRef),store});
  await gate('before_call');if(result.gate_check.status!=='passed')return await stop(gateBlock());
  const expectedKind=executionMode==='local_replay'?'local_replay':executionMode==='live'?'live_model':'local_simulation';
  if(transport?.kind!==expectedKind||typeof transport.invoke!=='function')return await stop({status:'on_hold',code:'verification_unavailable',message:'요청된 실행 모드와 일치하는 전송 어댑터가 없음.'});
  if(abortController.signal.aborted)return await stop({status:'cancelled',code:'user_cancelled',message:'호출 전 중단 신호를 확인했다.'});
  phase='review';
  save(executionMode==='local_replay'?'replay-start':'transport-start',{request_identity:result.request_identity,input:result.provenance.model_input,status:'prepared',mode:executionMode,actual_model_calls:0});
  const outgoingBytes=Buffer.from(readArtifact(result.provenance.model_input,{roots:effectiveRoots}));
  const onEvent=async event=>{
   if(event.type==='turn_started'){
    dispatches=Math.max(dispatches,Number.isSafeInteger(event.dispatch_count)?event.dispatch_count:1);
    if(executionMode==='live')modelCalls=dispatches;else if(executionMode==='simulation')simulatedCalls=dispatches;
    result.usage.model_calls=modelCalls;
   }
   save('transport-event',{mode:executionMode,event,request_identity:result.request_identity});
   await options.onEvent?.(event);
   if(event.type==='turn_started'){
    const current=await observe('inflight');
    const {inspectControl}=await import('../general-m07-candidate-proposal-v02/candidate/src/intake.mjs');
    const check=await inspectControl({manifest,control:current,roots:effectiveRoots,executionMode});
    if(check.row.status!=='passed')abortController.abort(check.reason_code);
   }
  };
  let response,transportError=null;
  if(executionMode!=='local_replay'&&!syncControl('before_call'))return await stop(gateBlock());
  try{
   if(executionMode==='local_replay')replayInvocations++;
   response=await transport.invoke({inputBytes:outgoingBytes,input_sha256:result.provenance.model_input.sha256,system:prompt,outputSchema:clone(outputSchema),signal:abortController.signal,onEvent});
  }catch(e){transportError=e;response=e.response??null;failure(executionMode==='local_replay'?'REPLAY_ERROR':'TRANSPORT_ERROR','review',e.message,e.response?.transport_record??null);}
  transportUsage=clone(response?.usage??null);
  if(response?.outputBytes instanceof Uint8Array)result.provenance.raw_model_output=saveBytes('raw-output',response.outputBytes,'bin');
  let wireRecord=null;
  if(response?.transport_record){try{wireRecord=strictParse(readArtifact(response.transport_record,{roots:effectiveRoots}));history.push(response.transport_record);}catch(e){transportError??=e;failure('TRANSPORT_RECORD_INVALID','review',e.message);}}
  if(executionMode!=='local_replay'&&dispatches===0&&(transportError&&!wireRecord||wireRecord?.start_uncertain===true||wireRecord?.actual_model_calls===null||wireRecord?.simulated_model_calls===null)){
   if(executionMode==='live')modelCalls=null;else simulatedCalls=null;
  }
  if(executionMode!=='local_replay'){
   const measured=response?.usage??{};
   for(const k of ['input_tokens','output_tokens'])generationUsage[k]=result.usage[k]=Number.isSafeInteger(measured[k])&&measured[k]>=0?measured[k]:null;
   result.usage.model_calls=modelCalls;
   result.usage.unmeasured_reasons=[executionMode==='simulation'?'시뮬레이션이며 실제 모델 사용량이 아니다.':'실제 모델 호출은 turn/start 관측에 따른다.','비용 미측정: 실제 과금 금액을 보고받지 못함.',...(['input_tokens','output_tokens'].filter(k=>result.usage[k]===null).map(k=>k+' 미측정'))];
  }
  const receipt=save(executionMode==='local_replay'?'replay-receipt':'transport-receipt',{request_identity:result.request_identity,mode:executionMode,received_input_sha256:response?.received_input_sha256??null,actual_model_calls:response?.actual_model_calls??null,simulated_model_calls:response?.simulated_model_calls??null,observed_dispatches:dispatches,transport:response?.transport??null,transport_record:response?.transport_record??null,raw_output:result.provenance.raw_model_output});
  let receiptValid=result.provenance.raw_model_output&&response?.received_input_sha256===result.provenance.model_input.sha256;
  if(executionMode==='local_replay')receiptValid&&=response?.actual_model_calls===0&&response?.transport==='local_replay';
  else receiptValid&&=response?.status==='completed'&&response?.transport===(executionMode==='live'?'codex_app_server_transport':'synthetic_app_server_transport')&&response?.actual_model_calls===modelCalls&&response?.simulated_model_calls===simulatedCalls&&dispatches===1&&wireRecord?.status==='completed'&&wireRecord?.kind===response.transport&&wireRecord?.actual_model_calls===modelCalls&&wireRecord?.simulated_model_calls===simulatedCalls&&wireRecord?.turn_start_dispatch_count===dispatches&&wireRecord?.output_sha256===result.provenance.raw_model_output.sha256&&(wireRecord?.received_input_sha256??wireRecord?.input_sha256)===result.provenance.model_input.sha256;
  if(!receiptValid||transportError){
   failure('RECEIPT_INVALID','review','전송 기록 또는 원응답 확인 실패',receipt);
   await gate('before_adoption');if(result.gate_check.status!=='passed')return await stop(gateBlock());
   if(abortController.signal.aborted)return await stop({status:'cancelled',code:'user_cancelled',message:'전송 중 중단 신호. 수신된 자료는 보존하고 채택하지 않음.'});
   return await stop({status:'failed',code:'review_execution_failed',message:'전송 관측/원응답 확인 실패. '+(result.provenance.raw_model_output?'수신한 원응답 바이트는 보존했으며 채택하지 않는다.':'확인 가능한 원응답 바이트가 없다. 전송 관측과 실패만 보존했다.')+' 자동 재시도하지 않는다.'});
  }
  if(executionMode!=='local_replay'){
   await gate('before_adoption');if(result.gate_check.status!=='passed')return await stop(gateBlock());
   if(abortController.signal.aborted)return await stop({status:'cancelled',code:'user_cancelled',message:'의미 대조 호출 전 중단 신호를 확인했다.'});
  }
  await hooks.beforeOutputValidation?.({inputRef:result.provenance.model_input,outputRef:result.provenance.raw_model_output});
  await inspectCurrentSemantic('output_validation');outputCheck();
  await gate('before_adoption');if(result.gate_check.status!=='passed')return await stop(gateBlock());
  if(result.review_validation.status!=='passed')return await stop({status:result.review_validation.status==='failed'?'failed':'on_hold',code:semantic.check.status!=='passed'?'semantic_blocked':result.review_validation.status==='failed'?'review_invalid':'verification_unavailable',message:result.review_validation.reason});
  if(output.mode==='f01_recheck_required')return await stop({status:'on_hold',code:'f01_recheck_required',message:output.recheck.reason+' / '+output.recheck.required_resolution});
  phase='render';measure();
  const context={input:clone(input),output:clone(output),gate:clone(result.gate_check),validation:clone(result.review_validation),semantic:clone(result.semantic_review),usage:clone(result.usage),records:clone(history),mode:executionMode};
  candidateReport=saveBytes('candidate-report',renderer(context),'md');
  if(hooks.afterRender)await hooks.afterRender({reportRef:clone(candidateReport),store});
  // A later bound semantic record is visible in RunResult; immutable report keeps its creation snapshot.
  await inspectCurrentSemantic('before_publication',candidateReport);outputCheck();
  // Observe publication control after the last asynchronous semantic inspection.
  await gate('before_publication');if(result.gate_check.status!=='passed')return await stop(gateBlock());
  if(result.review_validation.status!=='passed')return await stop({status:result.review_validation.status==='failed'?'failed':'on_hold',code:'semantic_blocked',message:result.review_validation.reason});
  if(abortController.signal.aborted)return await stop({status:'cancelled',code:'user_cancelled',message:'공개 전 중단 신호를 확인했다.'});
  if(executionMode!=='local_replay'&&!syncControl('before_publication'))return await stop(gateBlock());
  // No await from final synchronous control observation through validation and commit.
  let renderingRows;
  try{
   // Final synchronous verification closes mutations made during the last awaited observation.
   for(const ref of [result.provenance.model_input,result.provenance.raw_model_output,result.gate_check.record,result.review_validation.record,...semantic.check.evidence_refs])readArtifact(ref,{roots:effectiveRoots});
   const markdown=readArtifact(candidateReport,{roots:effectiveRoots}).toString('utf8');renderingRows=validateRendering({...context,markdown,currentControlPassed:true});
  }
  catch(e){renderingRows=ids('R',6).map((id,i)=>row(id,i===4?(e.status??'failed'):'not_run',i===4?e.message:'저장 보고서 확인 실패로 미실시'));}
  assertRows(renderingRows,'R',6);result.rendering_validation=checked('render','render_validation',renderingRows,[candidateReport,result.gate_check.record,result.review_validation.record]);
  if(result.rendering_validation.status!=='passed')return await stop({status:result.rendering_validation.status==='failed'?'failed':'on_hold',code:'render_invalid',message:result.rendering_validation.reason});
  result.execution_status='completed';result.adopted_review=clone(result.provenance.raw_model_output);result.effective_disposition=output.review.proposed_disposition.value;result.published_report=clone(candidateReport);
  return persist();
 }catch(e){
  if(result){
   failure(e.code??'EXECUTION_ERROR',phase,e.message);result.execution_status=e.status==='failed'?'failed':'on_hold';result.adopted_review=null;result.effective_disposition=null;result.published_report=null;
   try{return await stop({status:result.execution_status,code:e.status==='failed'?(phase==='render'?'render_invalid':'input_invalid'):'verification_unavailable',message:'실행/저장 확인 미완료: '+e.message});}catch(finalError){
    result.notice_validation={status:'unavailable',record:null,reason:'안내/최종 기록 저장도 실패: '+finalError.message};failure('FINAL_STORAGE_UNAVAILABLE','notice',finalError.message);
   }
  }
  return {result:result?clone(result):null,artifact:null,diagnostic,candidate_report:candidateReport,notice_artifact:noticeArtifact,actual_model_calls:counts().actual,simulated_model_calls:counts().simulated,generation_model_calls:modelCalls,semantic_model_calls:semanticProvider?.stats?.actual_model_calls===null?null:semanticProvider?.stats?.actual_model_calls??0,transport_usage:transportUsage,replay_invocations:replayInvocations,persistence_error:e.message};
 }finally{options.signal?.removeEventListener('abort',forwardAbort);}
}

export function runLiveReview(options){
 if(!['live','simulation'].includes(options.executionMode))throw new TypeError('Explicit live or simulation executionMode required');
 return runReviewCore(options);
}
