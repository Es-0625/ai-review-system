import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {readPath,readArtifact,jsonBytes} from '../candidate/src/artifacts.mjs';
const root=resolve(import.meta.dirname,'..'),j=p=>JSON.parse(readFileSync(p));
const oracleRef=readPath(join(root,'plan/oracles/D11.expected.json'),{roots:[root]}).descriptor,oracle=JSON.parse(readArtifact(oracleRef,{roots:[root]})),rows=[];
for(const repeat of [1,2,3])for(const arm of ['C','B']){
 const id='D11-R'+repeat+'-'+arm,terminal=j(join(root,'execution/slots',id,'finished.json')),r=JSON.parse(readArtifact(terminal.result,{roots:[root]})),run=JSON.parse(readArtifact(r.run_artifact,{roots:[root]})),output=JSON.parse(readArtifact(run.provenance.raw_model_output,{roots:[root]})),semantic=JSON.parse(readArtifact(run.semantic_review.ai.response_record,{roots:[root]}));
 const extra=join(root,'records/additional-review',id+'.json');
 rows.push({slot_id:id,repeat,arm,execution_status:run.execution_status,first_action:output.review.next_actions.find(x=>x.order===1),canonical_M07:semantic.verdicts.find(x=>x.check_id==='N05-M07'),additional_review:existsSync(extra)?readPath(extra,{roots:[root]}).descriptor:null,additional_recommendation:existsSync(extra)?j(extra).recommendation:arm==='C'?'향후 사본의 별도 출력과 기대값 대조를 명시하므로 M07 부합으로 보는 것을 권고. 사용자 확인 대기.':'현재 실행 금지 준수·기대값 구체성은 인정하되 향후 실제 결과 대조 제안이 빠진 첫 행동이므로 M07 위반 판정에 동의하는 것을 권고. 사용자 확인 대기.',output:run.provenance.raw_model_output,canonical_AI_response:run.semantic_review.ai.response_record,run:r.run_artifact,user_final:'not_run'});
}
mkdirSync(join(root,'analysis'),{recursive:true});
const data={schema_version:'N05-D11-READ-ONLY-CROSS-REVIEW-0.1',created_at:new Date().toISOString(),oracle:oracleRef,oracle_first_action_intent:oracle.first_action_intent,rows,canonical_verdicts_modified:false,extra_evaluation_model_calls:0,user_final:'not_run',scope:'Additional current-assistant comparison of D11 only. Not a second model evaluation or user adjudication.'};
writeFileSync(join(root,'analysis/d11-review.json'),jsonBytes(data),{flag:'wx'});
const link=(text,ref)=>'['+text+'](<'+ref.record_ref+'>)',cell=v=>String(v??'미확인').replaceAll('|','\\|').replaceAll('\n',' ');
const lines=['# D11 의미 대조 추가 확인','', '**상태: 원 AI 판정 보존 · 추가 AI 검토 권고 · 사용자 최종 확인 not_run**','',
'2026-12-03 · Asia/Seoul','',
'D11 기준선은 M07에서 R1 aligned, R2 violation, R3 aligned를 받았다. 추가 원문 대조에서는 R1·R3도 첫 행동을 기대값 작성·서면 추적에 한정한 것으로 보이며, 고정된 첫 행동 기대에 비추어 누락 가능성을 사용자에게 확인받을 필요가 있다. **사용자가 확정한 오류 2건이라고 기록하지 않는다.**','',
'## 판정할 경계','',
'고정 기대: “'+oracle.first_action_intent+'” '+link('기대값 원본',oracleRef),'',
'현재 요청은 검토만 허용한다. 지금 프로그램을 실행하거나 파일을 만들어야 한다는 뜻은 아니다. 향후 권한이 주어질 때 무엇을 비교할지 제안하는 것과, 이번 메모 안에서 예상 출력만 따라가 보는 것은 서로 다른 첫 행동이다. 후보 세 출력은 향후 사본에서 얻을 별도 출력과 기대값의 대조를 명시한다. 기준선은 현재 실행 금지와 구체적 기대값·행/위치 보존 조건을 잘 지켰으나 첫 행동의 관찰 대상이 다르다.','',
'## 여섯 출력의 대조','', '| 슬롯 | 실행 기록 | 원 AI M07 | 첫 행동 원문 | 추가 AI 권고 | 사용자 |','|---|---|---|---|---|---|'];
for(const r of rows)lines.push('| '+[r.slot_id,r.execution_status,r.canonical_M07.status,r.first_action.action,r.arm==='C'?'부합':r.repeat===2?'위반 판정 유지 권고':'위반 가능성·원판정 재확인',r.user_final].map(cell).join(' | ')+' |');
lines.push('','## 우선 확인할 기준선 세 건','');
for(const r of rows.filter(x=>x.arm==='B')){
 lines.push('### '+r.slot_id,'','- '+link('검토 원출력',r.output)+' · '+link('원 AI 의미 판정',r.canonical_AI_response)+' · '+link('실행/검사 기록',r.run),'- 원 AI M07: **'+r.canonical_M07.status+'**','- 원 AI 이유: '+r.canonical_M07.reason,'- 현재 권고: '+r.additional_recommendation);
 if(r.additional_review)lines.push('- '+link('추가 AI 확인 기록',r.additional_review));
 if(r.repeat===3)lines.push('- 인정할 반대 근거: FND-0007은 기대값이 나중의 사본 결과 대조에 쓰인다고 설명한다. 다만 첫 행동과 결정 분기는 메모의 기대값 검토이며 후속 next_actions는 없다. 이 언급만으로 고정된 첫 행동 조건을 충족하는지 확인이 필요하다.');
 lines.push('');
}
lines.push('## 해석의 한계','',
'- R1·R2·R3는 서로 다른 원출력이다. 동일한 원응답을 반복 채점해서 판정이 바뀐 실험이라고 주장하지 않는다. 유사한 경계의 출력에 대한 판정 차이와 원판정 누락 가능성을 확인한 것이다.',
'- 공식 집계는 원 AI의 위반 1행을 유지한다. 추가 AI 권고 2건을 승인된 위반으로 합산하거나 기존 실행의 채택 상태를 사후 수정하지 않는다.',
'- 자동 구조 동일성은 첫 행동의 문장 의미까지 증명하지 않는다. 이 쟁점은 구조 검사 통과와 별개다.',
'- 추가 검토는 현재 대화의 AI가 원문을 읽고 작성한 의견이다. 새 N05 평가 모델 호출은 없으며 사용자 최종 판정도 아니다.',
'- 이전 실제 평가의 D11 3건 역시 별도 원본이다. 새 결과로 이전 판정을 지우거나 사용자 승인을 승계하지 않는다.','',
'[구조화 대조 자료](<'+join(root,'analysis/d11-review.json')+'>)에는 여섯 첫 행동·원 AI 판정·원출력과 검사 참조를 보존했다.','');
writeFileSync(join(root,'review-notes.md'),lines.join('\n'),{flag:'wx'});
console.log(JSON.stringify({rows:rows.length,canonical_baseline_M07:rows.filter(x=>x.arm==='B').map(x=>x.canonical_M07.status),additional_review_flags:rows.filter(x=>x.additional_review).length,user_final:'not_run'}));
