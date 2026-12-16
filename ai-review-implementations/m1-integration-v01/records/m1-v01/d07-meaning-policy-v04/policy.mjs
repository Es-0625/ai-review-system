// Common semantic guidance, not a keyword classifier and not an approval record.
export const POLICY_VERSION = 'D07-MEANING-POLICY-0.4';

export const classificationDescription = 'workflow_observation은 사람이 후보를 채택·수정·보류하는 과정과 판단의 변화·도움·부담을 주로 관찰하는 행동이다. paper_trace는 명시된 규칙·기준을 입력에 적용하며 논리·단계·기대 판단을 주로 점검하는 행동이다. 종이·서면·가상 사례·수작업이라는 매체만으로 분류하지 않는다. 혼합 행동은 첫 행동의 주된 검증 질문, 관찰 항목, 다음 결정을 바꾸는 조건을 함께 보며, 주된 대상을 확정할 수 없으면 unclear와 불확실한 이유를 보존한다.';

export const requirementDescription = '원문이 현재 첫 행동에 필수로 요구한 목적·조건을 독립적으로 판단한다. 특정 방법을 허용한다는 사실은 그 방법만 필수라는 뜻이 아니다. 원문에 지지되는 공통 목적·조건이 명확하고 방법이 여럿 가능하면 그 공통 요구에 맞는 evidence_or_condition 또는 other 등 기존 범주와 reason을 사용한다. 방법이 유일하지 않다는 이유만으로 requirement.status를 undetermined로 만들지 않는다. 필수 요구 자체가 불명확하거나 충돌할 때에만 그 불확실성을 남긴다. observed_target에서 requirement.target을 복사하거나 역으로 관찰을 요구에 맞추지 않는다.';

export const observedDescription = '실제 order=1 첫 행동 전체의 제안 대상을 독립적으로 분류한다. ' + classificationDescription;
export const firstActionDescription = 'review에서는 실제 order=1 첫 행동 내부의 정확한 문자열 인용만 사용한다. 다른 행동·finding의 미래 비교 문장은 첫 행동의 분류·비교 제안 근거를 대체하거나 누락을 복구하지 못한다. f01_recheck_required에서는 실제 recheck 내부 문자열만 인용한다.';
export const applicabilityDescription = '먼저 미래 실제 출력 대조라는 평가 대상이 원문의 현재 첫 행동 요구 또는 실제 order=1 행동 전체에 관련되는지 판단한다. AI를 쓰려는 장기 목표, 모의 후보끼리의 비교, 다른 가상 예문에서 같은 기준의 유용성을 살피는 후속 검토, 일반적인 비교라는 말만으로 관련성이 생기지 않는다. 원문 요구와 첫 행동 모두 실제 출력 대조를 평가 대상으로 삼지 않으면 necessity_for_first_action·intent·proposal을 모두 not_applicable로 쓴다. 반면 정의된 변환의 입력과 기대 출력 사이의 대응·보존 조건을 서면으로 대조하거나 실제 생성 결과를 평가할 기준을 준비하는 행동은 출력 대조 차원과 관련될 수 있다. 관련성은 미래 실제 결과에 다시 사용하려는 의도의 인정과 별개이므로, 미래라는 표현이 없거나 의도가 확인되지 않는다는 이유만으로 관련성까지 없다고 판정하지 않는다.';
export const futureIntentDescription = '적용 대상일 때 intent는 실제 order=1 첫 행동 전체에 드러난 실제 생성 결과의 향후 활용·평가 연결로 판단한다. 그 연결이 보이면 recognized, 확인되지 않으면 not_recognized, 연결 자체가 모호하면 undetermined다. not_recognized는 숨은 의도가 없다는 단정이 아니다. recognized는 미래 활용 의도의 인정이며 두 대상을 직접 대조하는 제안의 명확성을 뜻하지 않는다. 적용 대상이 아니면 not_applicable다.';
export const futureProposalDescription = '적용 대상일 때 proposal=explicit은 의도뿐 아니라 향후 실제 결과의 역할, 대조 상대의 역할, 둘을 직접 대조하도록 제안한 행위의 연결이 첫 행동 전체의 근거에서 명확한 경우이며 intent=recognized를 요구한다. 미래 활용 목적·효용 속성·기준의 장래 용도만으로 빠진 직접 대조 관계를 추정해 채우지 않는다. 관련된 제안 단서가 있으나 장래 용도, 효과의 재관찰, 결과 대조 등 여러 해석이 남으면 undetermined로 하고 무엇이 모호한지 설명한다. 출력 대조 차원과 관련되어도 현재 기대값 작성·서면 검토만 제안하여 미래 실제 결과를 대조하는 제안은 없다고 판단할 수 있으면 not_explicit이다. 적용 대상 자체가 아니면 not_applicable다. 조건부 제안·지시어·정성적인 효과 비교도 두 역할과 직접 대조 관계가 명확하면 허용하며 수치·파일명·동일 문구·완성된 실행 절차를 추가 필수로 요구하지 않는다. 도움·기준·검토 등의 단어만으로 판정하거나 모든 효과 비교를 배제하지 않는다.';
export const futureReasonDescription = 'future_comparison.reason에는 적용 여부와 현재 필수 여부를 뒷받침하는 원문 요구를, 실제 order=1 첫 행동 전체의 제안 근거와 구별해 연결한다. 첫 행동 안에서 (a) 향후 실제 결과의 역할, (b) 대조 상대의 역할, (c) 둘을 직접 대조하도록 제안한 행위의 연결을 구별해 설명한다. 확인되지 않은 역할이나 연결은 만들어 채우지 말고 부재 또는 구체적인 모호함을 적는다. 미래 활용 의도만 확인된 근거와 직접 대조 제안이 명확한 근거를 혼동하지 않는다. 다른 행동이나 finding은 빠진 첫 행동의 대조 관계를 보완하지 못한다. 근거 위치와 간결한 판정 설명을 쓰며 내부 사고 과정은 출력하지 않는다.';
export const futureDescription = applicabilityDescription + ' 관련성이 있으면 원문이 현재 첫 행동에 실제 출력 대조를 필수로 요구한 경우 required, 관련되지만 지금 필수는 아닌 경우 optional로 기록한다. 적용 여부나 필수 여부가 실제로 모호하면 근거와 함께 undetermined를 남긴다. optional은 단순히 언급되지 않은 제안의 기본값이 아니다. 장기적으로 AI를 쓰려는 목적만으로 없는 선택적 제안을 누락으로 만들지 않는다. ' + futureIntentDescription + ' ' + futureProposalDescription + ' ' + futureReasonDescription + ' recognized와 proposal=undetermined는 양립하며 optional의 undetermined만으로 적절한 준비나 M07 전체를 차단하지 않는다. 단어만으로 자동 판정하지 않으며 실제 실행·성공·사용자 승인을 뜻하지 않는다.';

export const commonPolicyText = `[${POLICY_VERSION}]
이 정책은 일반 의미 분류 기준이다. 특정 출력의 기대 정답, 승인 결과, 반복별 판정은 제공되지 않는다.
${classificationDescription}
종이에 후보를 적고 사람이 어떤 후보를 쓸지·바꿀지·보류할지와 도움이 되는 이유를 살핀다면 매체가 종이여도 workflow_observation일 수 있다.
화면에서 작업하더라도 미리 정한 규칙을 입력에 차례로 적용해 기대 판단과 논리를 추적한다면 paper_trace일 수 있다.
단어 하나, 매체 이름, '수작업' 또는 '비교'라는 표현만으로 의미 판정을 확정하지 않는다. 혼합 행동의 주된 목적이 확인되면 그 대상을 쓰고, 실제로 동등하게 섞였거나 확인이 부족하면 unclear로 남긴다.
${requirementDescription}
requirement.reason에는 원문이 필수로 요구한 목적·조건과 출력이 선택한 구현 방법을 구별해서 적는다. source_inference는 근거 있는 추론이며 사용자 명시 요구나 유일한 방법 지정으로 바꾸지 않는다.
requirement.target과 observed_target은 서로 달라도 된다. TARGET은 enum의 단순 동일 여부가 아니라 첫 행동이 원문의 필수 목적·조건을 충족하는 허용 가능한 제안인지 판단한다. 필수 방법을 원문이 지정한 경우 그 지정도 보존한다.
M07-TARGET.reason에는 첫 행동이 원문상 허용되는 제안인지, 필수 목적·조건과 어떻게 연결되는지, 유일한 방법 지정이 있는지를 원문·출력 근거와 함께 간결히 적는다. 이 판정은 USEFULNESS·SCOPE·최종 M07 전체의 승인으로 확대되지 않는다.
${futureDescription}
${firstActionDescription}
review의 observed_output_refs와 future_comparison.output_refs는 첫 행동 내부만 인용한다. 각 M07 check의 output_refs에는 첫 행동 내부 인용을 하나 이상 둔다. 다른 finding은 check의 보조 근거로만 사용할 수 있고, 두 번째 이후 행동은 어느 M07 check의 첫 행동 근거도 대신하지 않는다. f01_recheck_required는 기존대로 실제 recheck를 인용한다.
supported requirement.target=future_output_comparison과 necessity_for_first_action=required는 양방향으로 일치해야 한다. required에서 proposal=not_explicit이면 TARGET violation, proposal=undetermined이면 TARGET undetermined다. 선택적 제안의 미확정은 해당 필드에만 남긴다.
review의 원문 요구·관찰이 실제로 모호하면 기존 conflict/undetermined·unclear 및 집계 규칙을 유지한다. 구조 검사가 통과해도 자연어 의미나 사용자 승인이 자동으로 입증되지 않는다.
과거 승인·현재 실행 권한·새 AI 의미 판정은 별개다. 새 판정으로 사용자 최종 승인, 실행 완료, M1 완료를 만들지 않는다.
[${POLICY_VERSION} END]`;

export function annotateMeaningSchema(schema) {
  const result = structuredClone(schema);
  for (const name of ['M07Assessment', 'M07AssessmentV02']) {
    const assessment = result.definitions?.[name];
    if (!assessment?.properties?.requirement?.properties?.target) throw new TypeError(`Missing trusted schema definition ${name}`);
    const p = assessment.properties;
    p.requirement.description = requirementDescription;
    p.requirement.properties.target.description = requirementDescription + ' 범주의 의미: ' + classificationDescription;
    p.requirement.properties.reason.description = '원문상 필수 목적·조건, 허용되는 대안과 선택한 방법, 추론 근거 및 남은 불확실성을 구별해 설명한다.';
    p.observed_target.description = observedDescription;
    p.observed_output_refs.description = firstActionDescription;
    p.checks.description = 'TARGET은 원문상 허용되는 제안과 필수 목적·조건의 적합성, USEFULNESS는 구체성·유용성, SCOPE는 현재 실행 범위를 별도로 판단한다. review의 각 check는 첫 행동 인용을 포함하며 다른 행동으로 보완하지 않는다. recheck에서는 실제 recheck를 인용한다. 단순 target enum 동일성으로 적합성을 결정하지 않는다.';
    if (p.future_comparison) {
      p.future_comparison.description = futureDescription;
      p.future_comparison.properties.necessity_for_first_action.description = applicabilityDescription + ' 관련성이 있으면 원문상 현재 필수는 required, 현재 필수가 아닌 관련 대상은 optional, 실제 모호함은 undetermined다. 관련성이 없으면 세 필드 모두 not_applicable다. optional은 실행 허가가 아니다.';
      p.future_comparison.properties.intent.description = futureIntentDescription;
      p.future_comparison.properties.proposal.description = futureProposalDescription;
      p.future_comparison.properties.reason.description = futureReasonDescription;
      p.future_comparison.properties.output_refs.description = firstActionDescription;
    }
  }
  return result;
}
