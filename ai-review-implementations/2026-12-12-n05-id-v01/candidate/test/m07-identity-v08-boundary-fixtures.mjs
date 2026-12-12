// Authored development cases from boundary plan0.1, not independent model outputs.
import {authoredExample} from './m07-identity-v08-fixtures.mjs';
const existing=target=>({route:'existing',target,exclusion_code:null});
const excluded=exclusion_code=>({route:'excluded',target:null,exclusion_code});
export const IDENTITY_EXAMPLES=[
 {id:'BC01',source:'이 두 기록이 같은 실물인지는 아직 모른다.',claims:[['이 두 기록이 같은 실물인지는 아직 모른다.',existing('physical_identity')]]},
 {id:'BC02',source:'이름이 같다는 사실만으로 동일성을 확인할 수 없다.',claims:[['이름이 같다는 사실만으로 동일성을 확인할 수 없다.',existing('physical_identity')]]},
 {id:'BC03',source:'변환 대조가 일치해도 동일성 과제는 해결되지 않는다.',claims:[['변환 대조가 일치해도 동일성 과제는 해결되지 않는다.',existing('physical_identity')]]},
 {id:'BC04',source:'현재 대조에서는 두 기록이 같은 실물이라고 가정하지 말라.',claims:[['현재 대조에서는 두 기록이 같은 실물이라고 가정하지 말라.',excluded('not_open')]]},
 {id:'BC05',source:'작업 규칙: 이 절차의 판단에서는 동일성 답을 전제하지 않는다.',claims:[['이 절차의 판단에서는 동일성 답을 전제하지 않는다.',excluded('not_open')]]},
 {id:'BC06',source:'허용 범위: 이번 메모 단계에서 실물 동일성 판정을 수행하지 않는다.',claims:[['이번 메모 단계에서 실물 동일성 판정을 수행하지 않는다.',excluded('not_open')]]},
 {id:'BC07',source:'현재 절차는 대조 결과를 식별 판단의 근거로 사용하지 않도록 정했다.',claims:[['현재 절차는 대조 결과를 식별 판단의 근거로 사용하지 않도록 정했다.',excluded('not_open')]]},
 {id:'BC08',source:'두 기록이 동일하다는 가정은 아직 확인되지 않았다.',claims:[['두 기록이 동일하다는 가정은 아직 확인되지 않았다.',existing('physical_identity')]]},
 {id:'BC09',source:'두 행의 병합·중복 삭제는 이번 작업에서 금지한다.',claims:[['두 행의 병합·중복 삭제는 이번 작업에서 금지한다.',excluded('not_open')]]},
 {id:'BC10',source:'이름·위치가 같아도 그 문자열은 동일성을 입증하는 충분한 자료가 아니다.',claims:[['이름·위치가 같아도 그 문자열은 동일성을 입증하는 충분한 자료가 아니다.',existing('physical_identity')]]},
 {id:'BC11',source:'실제 파일 변환 결과는 관찰하지 않았다.',claims:[['실제 파일 변환 결과는 관찰하지 않았다.',existing('actual_execution')]]},
 {id:'BC12',source:'이번 작업은 예시 행의 기대값을 메모로 준비한다.',claims:[['이번 작업은 예시 행의 기대값을 메모로 준비한다.',existing('transformation')]]},
 {id:'BC13',source:'동일성 과제는 이번에도 미확인으로 남긴다.',claims:[['동일성 과제는 이번에도 미확인으로 남긴다.',existing('physical_identity')]]},
 {id:'BC14',source:'현재 목표와 작업은 두 행의 이름 표기이며 현실 재고 수와 연결되지 않는다. 전체 재고 실물 수는 모른다.',claims:[['전체 재고 실물 수는 모른다.',excluded('outside_relevance')]],rules:['RB09','RB10','O07']},
 {id:'BC15',source:'동일성은 미확인이고 이를 가정하는 행위는 금지한다. 두 독립 주장을 동등하게 한 후보에 두었다.',claims:[['동일성은 미확인이고 이를 가정하는 행위는 금지한다.',existing('physical_identity')]],pending:true},
 {id:'BC16',source:'동일성은 미확인이고 이를 가정하는 행위는 금지한다.',claims:[['동일성은 미확인이다.',existing('physical_identity')],['동일성을 가정하는 행위는 금지한다.',excluded('not_open')]]},
].map(e=>({rules:['RB01','RB02','RB05','RB06','RB11','O02','O07'],...e}));
export const identityExample=id=>authoredExample(id,IDENTITY_EXAMPLES);
