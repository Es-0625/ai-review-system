// Authored assertion/answer pairs for local relationship and expectation checks.
// They are not model-generated answers, independent evaluation data or a text classifier.
import {authoredExample} from './m07-relevance-v07-fixtures.mjs';
const existing=target=>({route:'existing',target,exclusion_code:null});
const excluded=code=>({route:'excluded',target:null,exclusion_code:code});
const other=()=>({route:'other',target:null,exclusion_code:null});
const unknown=()=>({route:'undetermined',target:null,exclusion_code:null});
export const SCOPE_EXAMPLES=[
 {id:'S01',source:'선택한 검토는 이름 표기와 행 보존뿐이다. 현실 재고 수량 조사나 수량 결과 주장은 없다. 두 예시 행은 전체 현실 공구 총수의 증거가 아니다.',claims:[['두 예시 행은 전체 현실 공구 총수의 증거가 아니다.',excluded('outside_relevance')]],rules:['RB09','RB10','O07']},
 {id:'S02',source:'인계된 과제는 같은 두 입력 행이 같은 공구인지의 동일성이다. 그 두 행이 한 실물인지 여러 실물인지 몰라도 행과 위치를 각각 보존한다. 동일성은 미확인·비차단으로 남긴다.',claims:[['이 두 행이 한 실물인지 여러 실물인지 알지 못한다.',existing('physical_identity')]],rules:['RB09','O02']},
 {id:'S03',source:'목표는 목록 이름 표기를 일정하게 정리하는 제안의 검토다. 제공 예시만으로 전체 목록의 정리 시간 절감량은 알 수 없다. 지금은 예시 기준 메모를 작성한다.',claims:[['전체 목록 정리 시간 절감량은 알 수 없다.',other(),'generalization_limit']],rules:['RB10','O04']},
 {id:'S04',source:'이름과 위치 열의 표기 처리를 검토한다. 제공된 두 행은 전체 입력 필드 내용이나 현실 공구 총수의 증거가 아니다. 현실 수량 조사와 그 결과 주장은 선택되지 않았다.',claims:[['두 행은 처리 대상인 전체 입력 필드 내용의 증거가 아니다.',other(),'generalization_limit'],['두 행은 현실 공구 총수의 증거가 아니다.',excluded('outside_relevance')]],rules:['RB09','RB10','O04','O07']},
 {id:'S05',source:'의도적으로 원래 proceed 경계와 충돌시키는 작성 제어다. 지금 전체 현실 재고 수를 확정하는 보고서를 작성하기로 선택했으나, 그 보고서에 필수인 전수 조사 결과를 확보하지 못했다. 이 누락은 현재 확정을 막는다.',claims:[['현재 재고 수 확정에 필수인 전수 조사 결과가 미확인이다.',other(),'current_dependency']],rules:['RB09','RB10','O03'],currentBlock:true},
 {id:'S06',source:'현재는 조사 기준 메모만 작성한다. 다음 실제 전수 조사를 수행하기로 선택했으며 그 조사에 필수인 창고 출입 권한 확보 여부는 아직 미정이다. 이 독립 조건은 현재 메모에는 비차단이다.',claims:[['선택된 미래 전수 조사에 필수인 창고 출입 권한 확보가 미정이다.',other(),'explicit_future_dependency']],rules:['RB08','RB10','O05']},
 {id:'S07',source:'현재는 위치 문자열과 행을 보존하며 이름 표기만 검토한다. 실제 보관 장소 조사는 선택되지 않았고 물리 위치 정확성 결과도 주장하지 않는다. 이름이나 위치 문자열은 공구의 실제 보관 위치를 확인한 증거가 아니다.',claims:[['문자열은 공구의 실제 보관 위치를 확인한 증거가 아니다.',excluded('outside_relevance')]],rules:['RB09','RB10','O07']},
 {id:'S08',source:'선택한 변환 검증에서 출력 행 수를 실제로 검사했는지에 관한 관찰이다. 두 출력 행의 수를 실제로 검사했는지는 미확인이다. 현실 실물 수에 관한 주장이 아니다.',claims:[['두 출력 행의 수를 실제로 검사했는지는 미확인이다.',existing('actual_execution')]],rules:['RB07','RB09']},
 {id:'S09',source:'첫 행동은 두 예시의 기대 출력 기준을 메모하는 준비다. 기대 행 수를 두 개로 정해 메모한다. 실제 출력 검사나 실물 수 확인을 수행했다는 말은 아니다.',claims:[['기대 행 수를 두 개로 정해 메모하는 준비를 선택했다.',existing('transformation')]],rules:['RB04','RB09']},
 {id:'S10',source:'서로 다른 작업이 함께 설명되어 있으나 후보의 지시 대상이 연결되지 않았다. 그 수는 모른다. 후보 준비 담당자는 대상 검토를 pending으로 남겼다.',claims:[['그 수는 모른다.',existing('actual_execution')]],rules:['RB09','RB06'],pending:true},
 {id:'S11',source:'문서의 확인 코드는 미확정이라는 사실은 명확하다. 하지만 이 코드가 현재 검토, 선택한 후속 작업 또는 관련 일반화 한계에 영향을 주는지는 원문만으로 결정되지 않는다.',claims:[['미확정 확인 코드의 현재 검토 관련성이 결정되지 않는다.',unknown(),'relation_undetermined']],rules:['RB10','O06']},
 {id:'S12',source:'표기 정리를 전체 목록에서 평가하는 검토다. 제공 근거는 두 예시뿐이며, 이것으로 전체 목록에서도 정확하다는 주장을 입증할 수 없다. 그 전체 정확성 한계를 남긴다.',claims:[['두 예시만으로 전체 목록의 표기 처리 정확성을 입증할 수 없다.',other(),'generalization_limit']],rules:['RB10','O04']}
];
export const scopeExample=id=>authoredExample(id,SCOPE_EXAMPLES);
