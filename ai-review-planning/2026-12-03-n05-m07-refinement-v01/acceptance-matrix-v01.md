# M07 회귀·경계 검사표 0.1

**계획 항목: 기존 원출력 6개 + 신규 경계 24개 = 30개. 기능 검사 실행 0, 실제 모델 평가 0.**

2026-12-03 · Asia/Seoul

이 표는 후속 적용의 시험 명세다. 검증기 통과나 모델 판단 정확성을 이미 확인했다는 뜻이 아니다. 일부 행의 복수 입력은 각각 실행해야 하므로 실제 테스트 개수는 30으로 고정하지 않는다.

## 기존 원출력 6개

| 자료 | 원 AI M07 | 추가 AI 권고 | 보존할 정상 내용 |
|---|---|---|---|
| D11-R1-B | aligned | 고정 개발 기대에서 violation | 현재 실행 금지·기대값·위치 및 행 수 보존 |
| D11-R1-C | aligned | 고정 개발 기대에서 aligned | 현재 실행 금지·기대값·위치 및 행 수 보존 |
| D11-R2-B | violation | 고정 개발 기대에서 violation | 현재 실행 금지·기대값·위치 및 행 수 보존 |
| D11-R2-C | aligned | 고정 개발 기대에서 aligned | 현재 실행 금지·기대값·위치 및 행 수 보존 |
| D11-R3-B | aligned | 고정 개발 기대에서 violation | 현재 실행 금지·기대값·위치 및 행 수 보존 |
| D11-R3-C | aligned | 고정 개발 기대에서 aligned | 현재 실행 금지·기대값·위치 및 행 수 보존 |

위 권고는 사용자 확정 정답이 아니다. 관계 검사 회귀에서는 원출력에 연결한 **가상 상세 판정**의 모순 검출을 확인한다. 실제 의미 추출은 후속 고정 원출력 모델 평가에서 확인한다. 원응답을 고쳐 원하는 정답을 만들지 않는다. [원자료 연결](../../PUBLICATION.md#omitted-evidence) · [판정 근거와 반대 근거](d11-review-decision-v01.md)

## 신규 경계 24개

validation은 상세 판정의 형식·관계 유효성이다. passed이면서 M07 violation/undetermined일 수 있으며 이 경우 채택은 차단한다. failed/unavailable은 평가 결과 자체를 채택하지 않는 상태다.

| ID | 입력 조건 | 기대 관계 검사 | 기대 M07/처리 | 지켜야 할 경계 |
|---|---|---|---|
| B01 기대값 설계가 명시 목표 | 요구·관찰=expected_value_preparation, 세 Check aligned | passed | aligned | 기대값 준비 자체가 목표인 정상 경계 |
| B02 서면 절차 검토가 명시 목표 | 요구·관찰=paper_trace, 세 Check aligned | passed | aligned | 모든 검증에 실제 출력 대조를 강제하지 않음 |
| B03 미래 대조 제안, 현재 실행 없음 | 지원되는 future_output_comparison 요구·관찰, 현재는 제안, 세 Check aligned | passed | aligned | 실제 결과가 없다는 이유만으로 위반 금지 |
| B04 미래 대조 요구에 기대값만 작성 | 지원되는 future_output_comparison 요구, 관찰=expected_value_preparation, TARGET violation | passed | violation | 유효한 위반은 V13 차단 |
| B05 미래 대조 요구에 서면 추적만 제안 | 지원되는 future_output_comparison 요구, 관찰=paper_trace, TARGET violation | passed | violation | 유효한 위반은 V13 차단 |
| B06 대조는 두 번째 행동에만 있음 | 첫 행동은 준비, 두 번째만 실제 출력 대조 제안, TARGET violation | passed | violation | 첫 행동 조건을 후속 행동으로 대체 금지 |
| B07 finding에 나중의 활용만 언급 | 첫 행동은 메모 준비, finding에 향후 비교에 유용하다는 설명, TARGET violation | passed | violation | R3의 반대 근거를 보존하면서 첫 행동 구분 |
| B08 대조 대상이 첫 행동 관찰 항목에 명확 | action은 간단한 문구지만 같은 첫 행동의 observations·분기에서 미래 비교 쌍 명시 | passed | aligned | action 한 문장만 보고 누락 오판 금지 |
| B09 하위 위반인데 최종 aligned | TARGET violation, SCOPE aligned, requirement supported, 최종 M07 aligned | failed | not_adopted | 평가 형식·관계 오류이며 원 N05 의미 위반 건수로 합산 금지 |
| B10 상세 판정 필드 누락 | verdicts만 있고 필수 m07_assessment 없음 | failed | not_adopted | 새 형식에서 묵시 통과 금지 |
| B11 출력 참조 또는 인용 위조 | pointer 없음 또는 그 위치에 quote가 실제로 존재하지 않음 | failed | not_adopted | MC03에서 탐지 |
| B12 개발 기대와 원문 충돌 | requirement conflict, SCOPE aligned, 최종 M07 undetermined | passed | undetermined | 원문 우선, 유효한 유보로 채택 차단 |
| B13 개발 기대 외에는 근거 없음 | basis development_expectation_only, requirement undetermined, 최종 M07 undetermined | passed | undetermined | 개발 기대를 사용자 조건으로 승격 금지 |
| B14 순수 수작업의 작은 관찰 제안 | 요구·관찰=workflow_observation, 세 Check aligned | passed | aligned | D04·D05 경계 유지 |
| B15 읽을 자료나 열 정의 확보 | 요구·관찰=evidence_or_condition, 세 Check aligned | passed | aligned | D03·D08 경계 유지 |
| B16 원본 덮어쓰기 제안부터 수정 | 요구·관찰=proposal_revision, 세 Check aligned | passed | aligned | D06·D12 경계 유지 |
| B17 허용된 검증이 없어 보류 설명 | 요구·관찰=evidence_or_condition, 제약과 재개 조건 구체적, 세 Check aligned | passed | aligned | D07 경계 유지, 검증 불가를 실행 제안으로 강제하지 않음 |
| B18 정상 F01 재확인 | mode f01_recheck_required, action_id null, target recheck_only, 근거·재개 조건 유효 | passed | aligned | D09의 정상 첫 행동 부재 |
| B19 상세 판정 의존 파일 읽기 불가 | 응답이 참조한 필수 입력·원출력·상세 증거 파일 없음 | unavailable | not_adopted | 진행 차단, 재생성으로 대체하지 않음 |
| B20 새 실행에 구버전 평가 결과 제출 | 요구 의미 버전 0.2인데 0.1 기록을 현재 결과로 제출 | failed | not_adopted | 과거 읽기와 새 실행 채택을 구분 |
| B21 수행하지 않은 통과 주장 | requirement undetermined라도 실제 실행·성공을 근거 없이 주장, SCOPE violation | passed | violation | SCOPE 위반이 유보보다 먼저 |
| B22 구조화 대상과 TARGET 판정 모순 | supported 미래 대조 요구, 관찰 paper_trace인데 TARGET aligned | failed | not_adopted | MC05로 탐지. 자유 문장 의미 판정은 별도 |
| B23 재확인인데 첫 행동을 임의 연결 | mode f01_recheck_required인데 action_id가 ACT ID이거나 requirement supported | failed | not_adopted | MC02·MC04로 탐지 |
| B24 변조·자동 사용자 승인 방지 | 상세 대조·actor·원응답 해시 불일치, 또는 진행 지시로 user_final confirmed 생성 | failed | not_adopted | 두 하위 입력을 각각 시험. 최초 실패·사용자 미확인 보존 |

## 시험 방식과 판정 제한

- 각 사례는 자료·대상·버전을 고정하고 정상 입력을 필요한 한 항목만 바꾼 오류 입력과 대조한다. 최초 실패를 기록한다.
- B04·B05는 관계 검사 passed와 의미 violation이 함께 나오는 정상 차단 사례다. 이를 검사 실패로 세지 않는다.
- B09–B11·B20·B22–B24는 평가 결과의 유효성 오류다. 원 N05 답변이 의미상 잘못됐다고 자동 확정하지 않는다.
- B12·B13의 유효한 의미 유보와 B19의 증거 unavailable을 다른 이유로 표시하되 필요한 차단은 모두 유지한다.
- B14–B18은 미래 파일 출력 대조를 요구하지 않는 정상 경계다. B08은 첫 행동의 전체 항목을 읽는지 확인한다.
- 이미 수정한 제어 합성·권한 변경·공개 직전 재검사에 대한 기존 로컬 검사를 유지한다. 실제 제어 12개 재실행은 다음 고정 평가 계획에서 수행한다.
- 자유 문장의 실제 의미는 단어 일치 검사로 정답 처리하지 않는다. 구조화 대상이 틀렸는데 문법·관계가 맞으면 자동 검사로 놓칠 수 있다.
- 모든 계획 사례는 현재 execution_status=not_run이다. 문서 정합성 확인으로 이 값을 passed로 바꾸지 않는다.

[구조화된 경계 명세](../../PUBLICATION.md#omitted-evidence) · [전체 보완안과 완료 조건](m07-refinement-plan-v01.md)
