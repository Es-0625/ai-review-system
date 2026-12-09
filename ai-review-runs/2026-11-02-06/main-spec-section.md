### 13.14. 개정 0.5: 분류 기준·준비 단계·세부 출력 계약

이 절이 새 실행에 적용하는 최신 규약이다. 프롬프트는 **0.5**, 출력 스키마는 **0.2**다. 이전 절의 0.1 예시·추가 필드 허용 설명은 과거 규약으로 보존하며 새 실행에서는 아래 정의를 적용한다. 실제 원본은 [공통 JSON 계약](../../PUBLICATION.md#omitted-evidence), [전달용 공통 지침](../../PUBLICATION.md#omitted-evidence), [단계별 입력 작성기](../../PUBLICATION.md#omitted-evidence)다.

**대상과 검토 관점의 구분.** 대상은 지금 채택·변경·다음 단계 진입을 판단하는 것이다. 내부 기능·입력 매체·검토 활동·후속 제안을 자동으로 별도 대상으로 추가하지 않는다.

| 대상 유형 | 포함 조건 | 자동 추가하지 않는 경우 |
|---|---|---|
| 제품·서비스 | 후보의 고객 가치·제공 조건·채택·다음 단계 판단 | 내부에 업무·문서·조사 기능이 있음 |
| 개인 업무·자동화 | 기존 절차 자체와 그 변경·자동화 채택이 독립 결정으로 명시됨 | 서비스 효과를 재검색 시간·확인 부담으로 비교함 |
| 기술 설계·AI 시스템 | 식별된 후보의 처리 품질·데이터·인터페이스·접근/복구 수용 기준을 판단함 | AI라는 이름이나 추상적인 구현 가능성 질문만 있음 |
| 조사·분석 | 조사 설계·분석 산출물의 방법·근거·결론 자체를 채택·수정함 | 다른 대상을 판단하기 위해 근거를 읽거나 충돌을 대조함 |
| 문서·콘텐츠 | 문서의 내용·논리·표현·구성 자체를 판단함 | 서비스 입력·시험 자료가 PDF임 |
| 학습·실행 계획 | 제공된 계획 자체의 순서·자원·의존성·완료 조건을 평가함 | 다음 시험 진입을 판단하거나 후속 행동을 제안함 |

합성 사례의 식별된 후보도 명시된 시나리오 조건 안에서 분류할 수 있다. 모든 계획은 6개 `target_assessments`에 유형·선택 여부·이유·근거 참조를 순서대로 기록하고, `target_types`는 선택된 ID와 일치시킨다. 검증기는 이 연결을 검사하며 특정 사례의 정답 유형을 하드코딩하지 않는다.

**준비 단계의 구분.** 준비 판정은 다음 두 목적을 따로 기록한다. `artifact_inventory`는 각 입력의 제공 상태를 `provided / partial / not_provided`로 표시한다. 일부만 있으면 미충족이다. 그 제공 상태가 사실인지는 원문 대조가 필요하다.

| 준비 단계 | 필수 입력 | 추가 조건 |
|---|---|---|
| `validation_plan`: 검증 계획 작성 | 판단 범위, 수용·측정 기준 | 두 입력 제공. 근거 충돌은 검증 대상이므로 자체 차단 사유가 아님 |
| `implementation_prompt`: 서비스 구현 프롬프트 작성 | 위 두 입력 + 상세 구현 명세 + 실행 가능한 시험 자료 + 구체 실행 환경 명세 | 검증 계획 준비, 필수 검토 모두 유효한 수신·완료·충족, 전체 검토와 진행 결정 |

각 단계의 고정 필드는 `ready, purpose, required_inputs, missing_inputs, blocking_criteria, reason`이다. 누락 입력은 규약 순서로, 차단 기준은 기준 목록 순서로 기록한다. 최상위 `ready_for_implementation_prompt`는 구현 단계의 `ready`와 같아야 한다. 합성 관측이 현재의 제한 시험 진입 판단을 지지해도 실제 구현 자료가 없으면 구현 준비는 false다. 어느 준비 값도 실행 승인·구현 완료·출시 승인을 의미하지 않는다.

**세부 출력 형식.** 모든 표준 객체의 필드·자료형·필수 값·ID 배열을 공통 정의로 고정한다. 추가 내용은 선택적 `extensions` 객체에만 두고 자동 판정에는 사용하지 않는다.

| 위치 | 고정 필드 |
|---|---|
| 분류 항목 | target_type, selected, reason, basis_refs |
| 검토 next_checks | check_id, question, needed_inputs, method, decision_change, execution_status |
| 취합 conflicts | issue, criterion_ids, positions, resolution_status, resolution_reason, next_check |
| 충돌 positions | statement, result_refs, finding_refs, basis_refs, applicable_conditions |
| 충돌 next_check | question, needed_inputs, method, decision_change, source_check_refs, execution_status |
| 미해결 항목 | issue, criterion_ids, result_refs, finding_refs, basis_refs, blocks_current_decision, needed_inputs, next_step |
| 다음 행동 | owner_role, criterion_ids, action, needed_inputs, source_check_refs, execution_status |

`conflicts[].next_check`는 문자열로 바꾸지 않는다. 후속 확인·행동의 실행 상태는 분석 전용 실행에서 `proposed`다. 발견·확인 ID는 같은 사례·회차의 보고서 사이에서 유일하게 하고 배정 ID 접두 사용을 권장한다. 참조는 실제 원본 보고서·그 보고서의 발견·제안에 연결한다. `selection_reason`과 0.4의 시간 산술은 유지한다.

[형식·분류·준비·참조 검증기](../../PUBLICATION.md#omitted-evidence), [단계·전달 검증기](../../PUBLICATION.md#omitted-evidence), [시간·배정 검증기](../../PUBLICATION.md#omitted-evidence)가 같은 공통 계약을 읽는다. 제한된 스키마 문법을 지원하며 일반 JSON Schema 전체 구현은 아니다. 자연어 이유의 타당성, 근거의 진실성, 충돌의 실제 해소는 별도 의미 검토가 필요하다.

이번 두 사례는 C1–C6 모두 필수로 고정한다. 따라서 분류가 안정되어도 다양한 요청에서 역할을 동적으로 선택하는 일반성을 입증한 것은 아니다. 해소된 충돌에도 next_check 객체가 필요한 현재 표현의 한계는 후속 보완 대상으로 남긴다.


