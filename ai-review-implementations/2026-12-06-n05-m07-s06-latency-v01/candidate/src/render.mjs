import {row} from './artifacts.mjs';
const aiLabels={not_run:'미실시',provisionally_aligned:'잠정 일치',violation:'위반 발견',undetermined:'판단 유보',unavailable:'기록 확인 불가'};
const userLabels={not_run:'미확인',confirmed:'해당 버전 확인',partially_confirmed:'일부 확인',rejected:'해당 버전 거부'};
export function escapeText(value){
 return String(value).replace(/\\/g,'\\\\').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0')).replace(/([\x60*_{}\[\]()#+.!|~-])/g,'\\$1');
}
const marker=p=>'<!-- n05-field:'+Buffer.from(p).toString('base64url')+' -->';
function leaves(v,path=''){
 if(v===null||typeof v!=='object'||Object.keys(v).length===0)return [[path,v]];
 return Object.entries(v).flatMap(([k,x])=>leaves(x,path+'/'+k));
}
function data(value,path){
 return leaves(value,path).map(([p,v])=>marker(p)+'\n- **'+escapeText(p.replace(/^\/\d+\//,''))+'**: '+escapeText(typeof v==='string'?v:JSON.stringify(v))).join('\n');
}
function refsOf(v,refs=[]){
 if(v&&typeof v==='object'){
  if('source_id' in v&&'line_start' in v)refs.push(v);else for(const x of Object.values(v))refsOf(x,refs);
 }
 return refs;
}
function sourceQuotes(input,output){
 const mapped=new Map(input.source_id_map.filter(m=>m.entity==='source').map(m=>[m.internal_id,m.original_id]));
 return refsOf(output.review).map(r=>{
  const original_id=mapped.get(r.source_id),source=input.sources.find(s=>s.id===original_id);
  return {...r,original_id,lines:source?.lines.filter(l=>l.n>=r.line_start&&l.n<=r.line_end)??[]};
 });
}
function projection(c){
 const {input,output,gate,validation,semantic,usage,records=[]}=c,r=output.review;
 if(output.mode!=='review'||!r)throw new Error('Only an adopted review candidate can be rendered as a review');
 return [
  {request_identity:input.request_identity,proposed_disposition:r.proposed_disposition,upstream_review:input.upstream_review,n05_semantic_review:semantic,gate,validation},
  {accepted_request:input.accepted_request,request_coverage:r.request_coverage,source_binding:input.source_binding},
  {classification:r.classification,criteria:r.criteria},
  {findings:r.findings,source_quotes:sourceQuotes(input,output)},
  {conflicts:r.conflicts,inherited_verification_tasks:input.verification_tasks,task_assessments:r.verification_tasks},
  {next_actions:r.next_actions,limitations:r.limitations},
  {versions:input.versions,source_id_map:input.source_id_map.map(m=>({...m,non_ascii_id_codepoints:[...m.original_id].filter(ch=>ch.codePointAt(0)>127).map(ch=>'U+'+ch.codePointAt(0).toString(16).toUpperCase().padStart(4,'0'))})),usage,records}
 ];
}
const titles=['현재 결론과 상태','원래 요청과 완료 기준','대상 분류와 기준 선택','관점별 결과','충돌과 미확인','첫 다음 행동과 판단 변경 조건','검사 범위와 실행 기록'];
const modeLabel=mode=>mode==='live'?'실제 모델 전송 경로 · 실행 결과와 의미 확인은 별도':mode==='simulation'?'로컬 시뮬레이션 · 실제 모델 평가 미실시':'로컬 재생 시험 · 실제 모델 평가 미실시';
function statusLines(c){
 return [
  'F01 AI 대조: '+aiLabels[c.input.upstream_review.ai.status],
  'F01 사용자 최종 확인: '+userLabels[c.input.upstream_review.user_final.status],
  'N05 AI 대조: '+aiLabels[c.semantic.ai.status],
  'N05 사용자 최종 확인: '+userLabels[c.semantic.user_final.status]
 ];
}
export function renderReview(c){
 const sections=projection(c);
 return [
  '# 제공 자료 기반 잠정 검토',
  '',
  '**'+modeLabel(c.mode)+'**',
  '다음 작은 검증을 제안한 자료이며 구현 승인·실제 검증 완료가 아니다.',
  '',
  ...sections.flatMap((v,i)=>[
   '## '+(i+1)+'. '+titles[i],'',
   ...(i===0?['판단: '+escapeText(c.output.review.proposed_disposition.value),'이유: '+escapeText(c.output.review.proposed_disposition.reason),...statusLines(c),'자동 passed는 구조·참조·상태 검사 통과다. 의미 정확성·사용자 승인을 뜻하지 않는다.','']:[]),
   ...(i===5?['첫 행동: '+escapeText(c.output.review.next_actions.find(a=>a.order===1)?.action??''),'']:[]),
   ...(i===6?['미측정 사용량은 null과 이유로 표시한다. 실제 모델 호출은 '+(c.usage.model_calls===null?'미측정':c.usage.model_calls+'회')+'다.','최종 표시 검사 및 최신 확인은 별도 RunResult/검사 기록 참조. 보고서 생성 당시 상태를 보존한다.','']:[]),
   data(v,'/'+(i+1)),''
  ]),
  'AI 대조는 잠정이며 사용자 최종 확인을 대신하지 않는다.',''
 ].join('\n');
}
export function validateRendering(c){
 let expected,parts;
 try{expected=renderReview(c);parts=projection(c);}catch(e){return Array.from({length:6},(_,i)=>row('N05-R0'+(i+1),'failed',e.message));}
 const content=String(c.markdown),exact=content===expected;
 const requiredPaths=parts.flatMap((p,i)=>leaves(p,'/'+(i+1))).map(([p])=>marker(p));
 const headers=(content.match(/^## [1-7]\. /gm)??[]).length===7;
 const knownBlock=['violation','undetermined','unavailable'].includes(c.semantic.ai.status)||c.semantic.user_final.status==='rejected';
 return [
  row('N05-R01',c.gate.status==='passed'&&c.validation.status==='passed'&&!knownBlock?'passed':'failed','실제 수신/출력/알려진 의미 경계와 review 후보 확인'),
  row('N05-R02',headers&&requiredPaths.every(p=>content.includes(p))?'passed':'failed','7절·모든 구조화 필드·원과제 표시 경로 확인'),
  row('N05-R03',exact?'passed':'failed','구조화 원본으로 만든 결정적 문구/참조/숫자와 저장 표시 비교'),
  row('N05-R04',statusLines(c).every(s=>content.includes(s))&&exact?'passed':'failed','F01/N05와 AI/사용자 및 미측정 상태 분리'),
  row('N05-R05',exact&&!/[\u202a-\u202e\u2066-\u2069]/.test(content)?'passed':'failed','원자료 이스케이프 및 실제 저장 바이트 비교'),
  row('N05-R06',c.currentControlPassed===true?'passed':'failed','공개 직전 실제 제어 경계 확인. 보고서 자기 해시는 본문에 쓰지 않음')
 ];
}
export function renderNotice(run,{mode='local_replay'}={}){
 return [
  '# N05 상태 안내','',
  '**'+(mode==='local_replay'?'로컬 실행 제어 기록 · 실제 모델 평가 미실시':modeLabel(mode))+'**',
  '현재 상태: '+escapeText(run.execution_status),
  '차단 이유: '+escapeText(run.notice?.reason_code??'unknown'),
  '설명: '+escapeText(run.notice?.message??'안내 자료 확인 불가'),
  '실제 수신 검사: '+escapeText(run.gate_check.status)+' / '+escapeText(run.gate_check.reason),
  '실제 출력 검사: '+escapeText(run.review_validation.status)+' / '+escapeText(run.review_validation.reason),'',
  data({unfinished:run.notice?.unfinished,resume_conditions:run.notice?.resume_conditions,record_refs:run.notice?.record_refs,failures:run.failures,usage:run.usage},'/notice'),'',
  '안내 검사는 별도 기록 참조. 이 안내는 완료된 검토 보고서가 아니다.',
  '현재 채택된 검토와 종합 판단은 없다.',''
 ].join('\n');
}
export function validateNotice({run,markdown,mode='local_replay'}){
 const n=run.notice,invalidAdoption=run.adopted_review!==null||run.effective_disposition!==null||run.published_report!==null;
 const required={user_cancelled:'cancelled',user_paused:'on_hold',request_changed:'on_hold',verification_unavailable:'on_hold',authorization_missing:'on_hold',f01_recheck_required:'on_hold'};
 const expectedStatus=!required[n?.reason_code]||run.execution_status===required[n.reason_code];
 const exact=String(markdown)===renderNotice(run,{mode});
 return [
  row('N05-S01',expectedStatus&&['failed','on_hold','out_of_scope','cancelled'].includes(run.execution_status)?'passed':'failed','실제 원인과 종료 상태의 일치'),
  row('N05-S02',!invalidAdoption&&!String(markdown).includes('## 3. 대상 분류')?'passed':'failed','채택/판단/정상 보고서 null과 허위 정상 본문 없음'),
  row('N05-S03',n?.unfinished?.length&&n.resume_conditions?.length&&n.message?.trim()?'passed':'failed','미완료 범위와 재개 조건 존재'),
  row('N05-S04',Array.isArray(n?.record_refs)&&Array.isArray(run.failures)&&(Number.isSafeInteger(run.usage.model_calls)&&run.usage.model_calls>=0||run.usage.model_calls===null&&run.usage.unmeasured_reasons?.length>0)?'passed':'failed','실패/원응답 보존 연결과 비음수 실제 호출 수 또는 미측정 사유 확인; 실제 호출 여부는 실행 원장에서 확인'),
  row('N05-S05',exact?'passed':'failed','안내 저장 문구가 결정적 원인 표시와 일치. 정상 검토 성공으로 집계하지 않음')
 ];
}

