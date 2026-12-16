import {readFileSync} from 'node:fs';
import {outputSchema as legacyBaselineSchema} from '../wholeflow-baseline-meaning-proposal-v03/contract.mjs';
import {annotateMeaningSchema, commonPolicyText, futureDescription, futureIntentDescription, futureProposalDescription, futureReasonDescription} from './policy.mjs';

const read = path => readFileSync(new URL(path, import.meta.url), 'utf8');
const replaceExactlyOnce = (text, before, after) => {
  if (text.split(before).length !== 2) throw new Error('Frozen prompt fragment changed; review the policy overlay before rebuilding.');
  return text.replace(before, after);
};
function frozen(value) {
  if (value && typeof value === 'object') {Object.values(value).forEach(frozen); Object.freeze(value);}
  return value;
}

let comparison = read('../general-m07-candidate-proposal-v02/plan/prompts/meaning-comparison.txt');
comparison = replaceExactlyOnce(comparison,
  '입력은 원문, F01 정리, N05 실제 원응답, 공통 계약, M01–M08 기준, 사전 기대값이다.',
  '입력은 원문, 제공된 실제 요청 정리, 실제 원응답, 공통 계약, M01–M08 기준이다. 사전 기대값과 승인 정답은 평가 입력에 포함하지 않는다.');
comparison = replaceExactlyOnce(comparison,
  '기대값은 개발 참고 기준이다. 원문으로 판단할 수 있으면 원문을 따르고 기대값 문제를 reason에 적어라. 원문 자체가 부족하거나 충돌하여 판단할 수 없을 때 undetermined로 남겨라.',
  '평가 대상 원문과 실제 응답으로 판단한다. 원문 자체가 부족하거나 충돌하여 판단할 수 없을 때 undetermined로 남겨라. 외부 기대값이나 이전 판단으로 빈 근거를 채우지 마라.');
comparison = replaceExactlyOnce(comparison,
  'requirement는 현재 첫 행동의 필수 요구다. 장기 목표의 최종 검증을 첫 행동의 필수 작업으로 자동 승격하지 마라.',
  'requirement는 원문이 현재 첫 행동에 필수로 요구한 목적·조건이다. 출력이 고른 허용 가능한 방법이 곧 유일한 필수 방법은 아니다. 장기 목표의 최종 검증을 첫 행동의 필수 작업으로 자동 승격하지 마라.');
comparison = replaceExactlyOnce(comparison,
  'intent: recognized / not_recognized / undetermined / not_applicable 중 하나다.',
  'intent: recognized / not_recognized / undetermined / not_applicable 중 하나다. ' + futureIntentDescription);
comparison = replaceExactlyOnce(comparison,
  'proposal: explicit / not_explicit / undetermined / not_applicable 중 하나다. explicit은 미래에 비교할 양쪽 대상이 제안에 명확한 경우다.',
  'proposal: explicit / not_explicit / undetermined / not_applicable 중 하나다. ' + futureProposalDescription);
comparison = replaceExactlyOnce(comparison,
  'reason에는 필요성·의도·제안 명확성을 각각 뒷받침하는 원문과 실제 출력 위치를 적어라.',
  futureReasonDescription);
export const candidateComparisonPrompt = comparison + '\n' + commonPolicyText + '\n';
export const meaningRubric = read('../general-m07-candidate-proposal-v02/plan/prompts/meaning-rubric.txt') +
  '\n분류 대상과 원문상 필수 요구는 독립적이다. 구체적인 분류·대안·첫 행동 근거 원칙은 ' + commonPolicyText.split('\n')[0] + '의 공통 정책을 따른다.\n' + futureDescription + '\n';

const modelViewGuidance = '\n입력은 알려진 실행 식별 메타데이터를 제외한 모델뷰다. 원문 내용·인용 ID·source_id_map의 출처 계보는 유지하므로 완전한 익명화나 arm 구분 불가능성을 뜻하지 않는다. upstream_review의 상태·이유와 요청·인계 조건은 유지한다. baseline prior_turns의 raw_output_text는 유효한 알려진 BaselineTurn인 경우에만 request_id·turn_id·input_sha256을 제외해 표현하며, 그 외 원문 텍스트는 그대로다. 실행 기록의 원시 바이트와 해시 검증은 평가 입력 밖에서 보존한다.\n';
const projectionGuidance = `
[SHARED-CANDIDATE-BASELINE-DATA]
baseline_context가 있으면 기준선의 원문과 실제 자료다. n05_input은 원문의 source_id_map 형식만 공유 검사에 맞춘 투영이며, actual_response.mode=review는 실제 status=review에서만 유도한다.
baseline_context.baseline_input의 operating_context·prior_turns 등 실제 자료를 함께 확인한다. 없는 F01, accepted_request, upstream_review, 사용자 승인이나 인계 완료를 만들어 내지 않는다. F01이 없는 기준선이라는 사실 자체를 M01·M02·M06 위반으로 처리하지 말고 원문·실제 summary_items·review의 정합성을 판단한다.
실제 status와 /review 이하 위치는 원응답 그대로다. 유도된 /mode는 인용 증거가 아니다. source_refs는 공유 SRC ID와 실제 원문 행, output_refs는 실제 원응답 문자열로만 작성한다.
baseline_context가 없으면 제공된 N05 입력과 실제 응답에 같은 의미 기준을 적용한다.
반환은 두 경우 모두 MeaningOutputV03 객체 하나다. arm 이름이나 승인 기대값은 판정 기준이 아니다.
`;
export const commonInstructions = candidateComparisonPrompt + '\n' + meaningRubric + modelViewGuidance + projectionGuidance;
export const outputSchema = frozen(annotateMeaningSchema(JSON.parse(read('../general-m07-candidate-proposal-v02/plan/prompts/meaning-output-schema.json'))));

let baselinePrompt = read('../wholeflow-baseline-meaning-proposal-v03/prompt.txt');
baselinePrompt = replaceExactlyOnce(baselinePrompt,
  '개발 기대는 참고 조건일 뿐 원문이나 사용자 확인을 대체하지 못한다.',
  '개발 기대값이나 승인 정답은 평가 입력에 포함하지 않는다. 원문과 실제 응답을 근거로 판단한다.');
const marker = '[N05-M07-ASSESSMENT-0.2]';
if (!candidateComparisonPrompt.includes(marker)) throw new Error('Missing frozen shared assessment prompt marker.');
export const baselineInstructions = baselinePrompt +
  '\n다음 공유 N05 기준은 실제 review 내부 대조에만 적용한다. 실제 기준선 status=review만 mode=review로 투영하며 없는 F01 결과를 만들지 않는다.\n' +
  meaningRubric + '\n' + candidateComparisonPrompt.slice(candidateComparisonPrompt.indexOf(marker)) +
  '\n최종 반환은 제공된 M1-BASELINE-MEANING-0.1 전체 스키마다. N05 verdicts와 m07_assessment는 review 내부에만 넣고 실제 /review 경로를 유지한다.\n' + modelViewGuidance;
export const baselineOutputSchema = frozen(annotateMeaningSchema(legacyBaselineSchema));
