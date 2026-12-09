/** Exact wire values shared by SummaryItem validation and the frozen prompt. */
export const SUMMARY_BASIS_VERSION='F01-BASIS-0.1';
export const SUMMARY_BASIS_VALUES=Object.freeze(['user_explicit','user_confirmed','provided_claim','assistant_proposal']);

export function renderSummaryBasisRules(){
 return [
  `[근거 분류 출력 규칙 — ${SUMMARY_BASIS_VERSION}]`,
  `basis 허용값 = ${JSON.stringify(SUMMARY_BASIS_VALUES)}`,
  'summary의 여덟 배열에 속하는 모든 항목의 basis는 위 네 값 중 하나와 정확히 같은 문자열이어야 한다. 대소문자와 언더스코어를 포함한 전체 값을 사용하며, 접두사 생략·축약·번역·공백 추가·새 값 생성을 하지 않는다.',
  '이전 유효 요약에서 새 근거에 따른 변경이 없는 기존 항목은 기존 보존 규칙에 따라 text, basis, critical, refs, confirmation_refs와 summary 필드를 그대로 복사한다. 후속 답변이 왔다는 사실만으로 basis를 새로 작성하거나 user_confirmed로 바꾸지 않는다.',
  'basis는 실제 근거 종류와 확인 범위로 선택한다. user_explicit은 직접 사용자 발언, user_confirmed는 사용자의 실제 확인·채택, provided_claim은 제공 자료의 주장, assistant_proposal은 AI 제안이다. 형식을 맞추기 위해 이 의미를 바꾸거나 confirmation_refs를 만들어내지 않는다.',
  'JSON을 반환하기 전에 모든 summary 항목의 basis가 허용값과 일치하고 기존 항목 보존 규칙을 지켰는지 점검한다. 이 자체 점검은 실제 검증기 통과나 사용자 최종 확인을 대신하지 않는다.',
  '출력 수신 후 시스템은 허용되지 않은 basis를 자동 치환하지 않는다. 실제 검증에 실패하면 그 원출력을 보존하고 채택·질문 전달·인계를 차단한다.',
  `[근거 분류 출력 규칙 끝 — ${SUMMARY_BASIS_VERSION}]`
 ].join('\n');
}
