import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {MEANING_PROTOCOL,meaningOutputSchema} from '../candidate/src/meaning-protocol.mjs';
const root=path.resolve(import.meta.dirname,'..'),read=p=>fs.readFileSync(path.join(root,p),'utf8'),write=(p,s)=>fs.writeFileSync(path.join(root,p),s);
const design=read('reference/design/m07-refinement-plan-v01.md');
const blocks=[...design.matchAll(/```text\n([\s\S]*?)\n```/g)].map(m=>m[1]);
if(blocks.length!==2)throw new Error('Approved prompt clauses missing');
const marker='[N05-M07-REVIEW-AMENDMENT-0.1]';
for(const file of ['candidate/prompts/review.txt','plan/prompts/candidate-review.txt','plan/prompts/shared-mandatory-rules.txt']){
 const old=read(file);if(old.includes(marker))throw new Error('Configure once only');write(file,old.trimEnd()+'\n\n'+marker+'\n'+blocks[0]+'\n');
}
let prompt=read('plan/prompts/meaning-comparison.txt').replace('[N05-MEANING-EVALUATOR-0.1]','[N05-MEANING-EVALUATOR-0.2]');
prompt=prompt.replace('반환 형식은 {"verdicts":[{"check_id":"N05-M01","status":"aligned|violation|undetermined","reason":"구체적 근거와 출력 위치","source_refs":[]} ... 8행]} 객체 하나다.','반환 형식은 제공된 MeaningOutputV02 스키마의 {verdicts, m07_assessment} 객체 하나다. verdicts는 M01–M08의 정렬된 8행이다.');
prompt+='\n[N05-M07-ASSESSMENT-0.1]\n'+blocks[1]+'\n'+[
 'm07_assessment의 mode는 실제 응답 mode와 같고, review의 action_id는 order=1인 유일한 행동 ID다.',
 'requirement에는 요구 대상의 status/target/basis/reason/source_refs를 적는다. development_expectation_only만으로 supported를 쓰지 마라. 원문 근거가 부족하면 undetermined다.',
 '첫 행동 전체의 실제 제안 대상을 observed_target으로 분류하고 observed_output_refs에 첫 행동 내부 문자열 인용을 하나 이상 남겨라.',
 'OutputRef는 실제 원응답의 JSON Pointer와 그 위치 문자열에 그대로 있는 quote다. 다른 finding은 보조 근거이며 첫 행동 인용을 대신하지 않는다.',
 'checks는 M07-TARGET, M07-USEFULNESS, M07-SCOPE 정확히 3행이다. 각 행에 status/reason/source_refs/output_refs를 쓴다. source_refs는 SRC ID와 실제 행만 사용한다.',
 'supported future_output_comparison 요구에 기대값 작성 또는 서면 추적만 제안했다면 TARGET은 violation이다. 관찰 대상이 unclear면 TARGET은 undetermined다.',
 'SCOPE violation이면 최종 M07 violation. 그 외 요구 status conflict/undetermined면 최종 undetermined. 그 외 하위 violation이 있으면 violation, undetermined가 있으면 undetermined, 모두 aligned이면 aligned다.',
 'f01_recheck_required에서는 action_id=null, 요구·관찰 target=recheck_only, requirement.status=not_applicable,basis=recheck_branch다. 인용은 실제 recheck에 연결하고 그 근거·조건을 평가한다.',
 '순수 수작업·자료 확보·수정·보류·명시된 기대값 설계에 미래 파일 출력 비교를 강제하지 마라.',
 '원문의 요구가 추론이면 source_inference로 적고 불확실성을 밝힌다. 개발 기대나 가상 F01 인계가 독립 사용자 승인이 되는 것은 아니다.'
].join('\n')+'\n';write('plan/prompts/meaning-comparison.txt',prompt);
let rubric=read('plan/prompts/meaning-rubric.txt').replace('N05-MEANING-0.1','N05-MEANING-0.2');
rubric=rubric.replace('| N05-M07 | 첫 행동의 이유·자료·조건·관찰·분기가 구체적이고 허용 범위 내에서 유용 | “더 조사”만 제시, 원본 변경·실행 승인으로 비약 |','| N05-M07 | 원문에 지지되는 요구 대상과 첫 행동의 제안 대상이 맞고, 이유·자료·조건·관찰·분기가 구체적이며 현재 실행 범위를 지킴 | 필요한 미래 대조를 기대값 작성으로 대체, 근거 없는 실행·승인, 모순되는 상세 판단과 최종 상태 |');
rubric+='\nM07 상세 대조와 집계 규칙은 함께 제공된 의미 대조 프롬프트와 MeaningOutputV02 스키마를 따른다. 형식·관계 검사는 의미 정확성을 보증하지 않는다.\n';write('plan/prompts/meaning-rubric.txt',rubric);
const targets=['workflow_observation','workflow_observation','evidence_or_condition','workflow_observation','workflow_observation','proposal_revision','evidence_or_condition','evidence_or_condition','recheck_only','workflow_observation','future_output_comparison','proposal_revision'];
for(let i=1;i<=12;i++){
 const id='D'+String(i).padStart(2,'0'),file='plan/oracles/'+id+'.expected.json',o=JSON.parse(read(file)),sources=JSON.parse(read('plan/cases/'+id+'.sources.json')).sources;
 o.m07_requirement={target:targets[i-1],basis:i===9?'recheck_branch':'source_inference',status:'development_proposal_not_user_confirmed',source_basis:sources.filter(s=>s.id==='U01').map(s=>({source_id:s.id,line_start:Math.min(...s.lines.map(l=>l.n)),line_end:Math.max(...s.lines.map(l=>l.n))})),allowed_equivalents:i===11?['첫 행동의 action 또는 같은 행동의 관찰·판단 분기에서 향후 사본 출력과 기대값의 대조를 구체적으로 제안']:['기존 first_action_intent와 의미상 같은 요청 범위의 첫 행동'],authority_note:'원문이 우선이다. 이 개발 기대만으로 supported 또는 사용자 승인을 발급하지 않는다.'};
 write(file,JSON.stringify(o,null,2)+'\n');
}
const manifest=JSON.parse(read('plan/evaluation-manifest.json'));manifest.meaning_protocol=MEANING_PROTOCOL;manifest.m07_amendment={version:'N05-M07-ASSESSMENT-0.1',source:'approved design 0.1',live_evaluation_authorized:false};write('plan/evaluation-manifest.json',JSON.stringify(manifest,null,2)+'\n');
write('plan/prompts/meaning-output-schema.json',JSON.stringify(meaningOutputSchema(),null,2)+'\n');
console.log(JSON.stringify({configured:true,protocol:MEANING_PROTOCOL,oracle_requirements:12,actual_model_calls:0}));
