import {prepareMeaningPayload, POLICY_VERSION} from '../d07-meaning-policy-v04/index.mjs';
import {isDeepStrictEqual as equal} from 'node:util';
import {strictParse,shapeErrors} from '../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {readArtifact,EvidenceError,clone} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {emptySemantic} from '../general-m07-candidate-proposal-v02/candidate/src/intake.mjs';
import {validateM07AssessmentV03 as validateM07Assessment} from '../general-m07-candidate-proposal-v02/candidate/src/m07-assessment-v03.mjs';
import {MEANING_PROTOCOL,MEANING_SCHEMA} from '../general-m07-candidate-proposal-v02/candidate/src/meaning-protocol.mjs';
const requireThat=(yes,message)=>{if(!yes)throw new EvidenceError(message);};
const rubric=Array.from({length:8},(_,i)=>'N05-M0'+(i+1));
export async function inspectSemantic({request_identity,inputRef,outputRef,reportRef=null,roots,evidence=null,trustedActors=[]}){
 const status=emptySemantic(),refs=[],issues=[];
 const read=d=>{const value=strictParse(readArtifact(d,{roots}));refs.push(d);return value;};
 let input=null;
 if(evidence){
  try{input=read(inputRef);}
  catch(e){return {status,check:{status:e.status??'failed',reason:e.message,evidence_refs:refs}};}
 }
 async function inspect(descriptor,actor,requestDescriptor=null){
  const r=read(descriptor);requireThat(shapeErrors(MEANING_SCHEMA.record,r).length===0&&r.rubric_version===MEANING_PROTOCOL.rubric,'현재 의미 확인 0.3 기록 형식/버전 불일치');
  requireThat(r.record_kind==='execution'&&r.actor===actor&&equal(r.request_identity,request_identity),'의미 확인 기록의 종류/행위자/요청 불일치');
  requireThat(equal(r.subjects.model_input,inputRef)&&equal(r.subjects.raw_model_output,outputRef),'의미 확인 대상 입력/출력 불일치');
  readArtifact(r.subjects.model_input,{roots});readArtifact(r.subjects.raw_model_output,{roots});
  if(actor==='user')requireThat(reportRef&&equal(r.subjects.published_report,reportRef),'사용자 확인의 보고서 버전이 다름');
  else requireThat(r.subjects.published_report===null||reportRef&&equal(r.subjects.published_report,reportRef),'AI 대조 보고서 연결 불일치');
  if(r.subjects.published_report){readArtifact(r.subjects.published_report,{roots});refs.push(r.subjects.published_report);}
  requireThat(Array.isArray(trustedActors)&&trustedActors.some(d=>equal(d,r.actor_record)),'신뢰된 실행 계층이 수신한 행위자 기록이 아님');
  const captured=read(r.actor_record);
  requireThat(captured.schema_version===MEANING_PROTOCOL.actor&&captured.actor===actor&&['local_fixture','user_message','model_transport'].includes(captured.source_kind),'행위자 기록 형식/출처 불일치');
  requireThat(actor!=='user'||captured.source_kind!=='model_transport','모델 출력은 사용자 확인이 아님');
  requireThat(actor!=='ai'||captured.source_kind!=='user_message','사용자 발언을 AI 응답으로 바꿀 수 없음');
  requireThat(equal(captured.request_identity,request_identity)&&captured.input_sha256===inputRef.sha256&&captured.output_sha256===outputRef.sha256&&captured.report_sha256===(r.subjects.published_report?.sha256??null),'행위자 기록의 확인 대상 불일치');
  requireThat(equal(captured.verdicts,r.verdicts),'행위자가 실제 남긴 판정 행과 가공 기록 불일치');
  requireThat(equal(captured.m07_assessment,r.m07_assessment),'행위자의 M07 상세 대조와 의미 기록 불일치');
  if(actor==='ai'){
   requireThat(requestDescriptor,'AI 대조 요청 기록 없음');
   const req=read(requestDescriptor);
   requireThat(req.schema_version===MEANING_PROTOCOL.request&&req.rubric_version===MEANING_PROTOCOL.rubric&&equal(req.request_identity,request_identity)&&equal(req.subjects,r.subjects)&&captured.request_sha256===requestDescriptor.sha256,'실제 AI 요청/응답 연결 불일치');
   const output=read(outputRef);
   const tested=validateM07Assessment({input,output,assessment:r.m07_assessment,verdicts:r.verdicts});
   requireThat(tested.status==='passed','M07 대조 유효성 오류: '+tested.reason);
   // P3 model-backed evidence depends on the exact raw response and wire receipt.
   // Keep these refs in the check so the final synchronous publication barrier reads them again.
   if(captured.source_kind==='model_transport'||captured.raw_response||captured.transport_record||req.data_artifact){
    requireThat(captured.raw_response&&captured.transport_record&&req.data_artifact&&captured.assessment_validation,'의미 원응답/전송/입력/검사 의존 자료 누락');
    const raw=read(captured.raw_response),wire=read(captured.transport_record),data=read(req.data_artifact),validation=read(captured.assessment_validation);
    requireThat(shapeErrors(MEANING_SCHEMA.output,raw).length===0&&equal(raw.verdicts,r.verdicts)&&equal(raw.m07_assessment,r.m07_assessment),'의미 원응답과 판정/상세 대조 불일치');
    requireThat(wire.status==='completed'&&wire.output_sha256===captured.raw_response.sha256&&(wire.received_input_sha256??wire.input_sha256)===req.data_artifact.sha256,'의미 원전송 입력/출력 불일치');
    requireThat(req.policy_version===POLICY_VERSION,'의미 대조 정책 버전 불일치');
    requireThat(equal(data,prepareMeaningPayload({input,output})),'의미 대조 원입력 내용/대상 불일치');
    requireThat(validation.schema_version===MEANING_SCHEMA.validation&&validation.status==='passed'&&equal(validation.subjects,r.subjects)&&equal(validation.raw_response,captured.raw_response)&&validation.derived_m07_status===tested.derived_m07_status,'M07 실제 관계 검사 연결 불일치');
   }
  }else requireThat(captured.request_sha256===null&&r.m07_assessment===null,'사용자 확인을 AI 요청/상세 대조로 연결할 수 없음');
  const ids=r.verdicts.map(x=>x.check_id);
  requireThat(ids.length>0&&new Set(ids).size===ids.length&&ids.every(x=>rubric.includes(x)),'의미 대조 항목 누락/중복/미등록');
  if(actor==='ai')requireThat(ids.length===8&&rubric.every(x=>ids.includes(x)),'AI 대조는 8개 기준의 판정이 필요함');
  for(const v of r.verdicts)for(const ref of v.source_refs){
   const map=input.source_id_map?.find(x=>x.entity==='source'&&x.internal_id===ref.source_id),src=input.sources?.find(x=>x.id===map?.original_id);
   requireThat(src&&ref.line_start<=ref.line_end&&ref.line_end-ref.line_start+1<=src.lines.length&&Array.from({length:ref.line_end-ref.line_start+1},(_,i)=>i+ref.line_start).every(n=>src.lines.some(l=>l.n===n)),'의미 대조 원문 Ref 연결 불가');
  }
  return {record:r,synthetic:captured.source_kind==='local_fixture'};
 }
 if(!evidence)return {status,check:{status:'passed',reason:'현재 N05 의미 대조와 사용자 확인은 미실시. 알려진 의미 차단 기록 없음.',evidence_refs:[]}};
 if(typeof evidence!=='object'||Array.isArray(evidence)||Object.keys(evidence).some(k=>!['ai','user'].includes(k)))return {status,check:{status:'failed',reason:'미지원 의미 근거 입력 형식',evidence_refs:refs}};
 if(evidence.ai){
  try{
   const r=await inspect(evidence.ai.response,'ai',evidence.ai.request),rows=r.record.verdicts;
   const derived=rows.some(v=>v.status==='violation')?'violation':rows.some(v=>v.status==='undetermined')?'undetermined':'provisionally_aligned';
   status.ai={status:derived,subject_sha256:outputRef.sha256,request_record:clone(evidence.ai.request),response_record:clone(evidence.ai.response),reason:(r.synthetic?'가상 연결 시험 기록. 실제 AI 의미 평가 아님. ':'')+'확인 대상·행위자·8개 행을 대조했으며 의미 판단은 잠정이다.'};
   if(derived==='violation')issues.push({status:'failed',reason:'알려진 AI 의미 위반'});
   if(derived==='undetermined')issues.push({status:'unavailable',reason:'의미 판단 유보'});
  }catch(e){status.ai={status:'unavailable',subject_sha256:outputRef.sha256,request_record:evidence.ai.request??null,response_record:evidence.ai.response??null,reason:e.message};issues.push({status:e.status??'failed',reason:e.message});}
 }
 if(evidence.user){
  try{
   const r=await inspect(evidence.user,'user'),rows=r.record.verdicts;
   const derived=rows.some(v=>v.status==='violation')?'rejected':rows.length===8&&rows.every(v=>v.status==='aligned')?'confirmed':rows.some(v=>v.status==='aligned')?'partially_confirmed':'not_run';
   status.user_final={status:derived,subject_sha256:derived==='not_run'?null:outputRef.sha256,record:derived==='not_run'?null:clone(evidence.user),reason:(r.synthetic?'가상 확인 입력의 연결 시험이며 실제 사용자가 확인한 결과가 아니다. ':'')+(derived==='not_run'?'명시 확인된 항목 없음. 판단 유보 원기록은 검사 근거로 보존하며 미확인 상태를 유지한다.':'현재 입력·원출력·보고서의 명시 확인 항목만 반영했다.')};
   if(derived==='rejected')issues.push({status:'failed',reason:'현재 버전에 대한 사용자 거부'});
  }catch(e){status.user_final.reason=e.message;issues.push({status:e.status??'failed',reason:e.message});}
 }
 const final=issues.some(x=>x.status==='failed')?'failed':issues.length?'unavailable':'passed';
 return {status,check:{status:final,reason:issues.map(x=>x.reason).join('; ')||'확인 기록의 대상/행위자 연결을 검사함. 의미 정확성 자체는 별도 확인.',evidence_refs:refs}};
}

