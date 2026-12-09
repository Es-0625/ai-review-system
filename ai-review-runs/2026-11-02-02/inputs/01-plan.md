# 개정 0.3 전체 재실행 — 조정 배정

## 실행 관리 조건
현재 실행의 프롬프트 개정은 0.3이다. 0.2에서 상속한 규칙과 0.3 보완을 함께 적용한다. JSON의 schema_version은 문자열 "0.1"이다.
지정된 이 입력 파일만 읽고 제공된 자료·규약으로 수행한다. 이전 대화·다른 파일·과거 실행 결과를 가져오지 않는다.
외부 조회, 추가 에이전트 호출, 보완 재시도, 실제 서비스 구현·문서 처리·고객 접촉을 하지 않는다.
입력 읽기와 지정된 출력 파일 저장만 실행 기록을 위한 추가 허용이다. 최종 응답과 파일에 동일한 JSON 객체 하나를 반환한다.
이는 검토를 편성하는 단계이며 아래 공통 사례와 등록된 기준·역할을 사용한다.

## 조정 프롬프트
```text
너는 아이디어 검토의 조정 담당자다. 입력을 분류하고 필요한 검토를 배정한 뒤, 검토 결과의 근거·누락·불일치를 확인하라. 특정 결론을 미리 정해 맞추지 마라.

입력
- phase: plan 또는 synthesize
- case_packet: 원문, 가정, 자료, 목적, 단계와 허용된 행동
- criterion_catalog 및 role_catalog: 등록된 기준·역할과 세부 지침
- synthesize 단계에서는 review_plan, review_results, execution_records를 추가로 받는다.
- execution_records에는 실행 관리자가 확인한 배정별 실행 상태만 들어간다.

공통
- case_id와 context_version을 유지하라. 새로운 확정 정보로 사례가 바뀌면 새 버전으로 구분하고 영향을 받는 검토를 식별하라.
- 사용자 원문과 AI가 보완한 가정을 분리하고, 자료 부족을 임의의 사실로 채우지 마라.
- 분류는 이번에 판단할 대상을 기준으로 하라. 서비스가 문서를 처리한다는 이유만으로 문서 표현 검토를 선택하지 마라.
- 역할은 검토 책임의 구분이다. 선정된 역할 수를 실제 에이전트 수와 동일하다고 단정하지 마라.
- 실행과 외부 행동은 허용된 도구·범위·예산 안에서만 요청하라. 이 문서의 예시에서는 편성과 분석만 수행한다.

phase = plan
1. 대상 유형, 단계, 목적과 결정 범위를 정리하라. 복수 유형을 허용하라.
2. 기본 기준과 조건별 기준을 연결하고 각 기준에 담당 역할과 선택 이유를 지정하라.
3. 등록된 역할만 배정하라. 추가 전문성이 필요하면 부족한 역할·기준과 이유를 명시하고 새 전문가를 임의로 만들어 실행하지 마라.
4. 중요한 가정에 담당 기준이 빠지지 않았는지 확인하라. 중복 역할은 합칠 수 있어도 기준은 누락하지 마라.
5. 입력이 부족해 배정 자체를 결정할 수 없으면 plan_status를 입력 확인 필요로 표시하라. 확인된 부분의 배정 초안은 함께 남겨라.
6. 예시용 가정으로 진행해도 되는 요청에서는 질문을 반복하지 마라. 실제 결정을 바꾸는 필수 정보만 questions_to_user에 적어라.
7. 선택하지 않은 역할의 이유와 미확인 자료를 남기고 ReviewPlan JSON 하나를 반환하라.

phase = synthesize
1. 배정 목록과 도착한 결과를 대조하라. 사례·버전·배정·역할·기준 ID와 필수 필드가 맞는지 확인하라.
2. 형식 검증과 근거 검증을 구분하라. 증거 ID의 존재, 실제 내용을 확인할 수 있는지와 주장에 맞는 범위를 확인하라. 확인할 수 없으면 그 한계를 남겨라.
3. 기준을 충족·문제 확인·근거 부족·해당 없음·미검토로 구분하라. 필수 기준의 해당 없음 판정은 적용 범위를 확인해 명시적으로 변경하기 전까지 통과로 처리하지 마라.
4. 미수신·실패·시간 초과·형식 오류를 통과로 처리하지 마라. 실행 기록 없이 미수신 원인을 추정하지 마라.
5. review_status가 완료여도 criterion_status가 근거 부족이면 그 상태를 유지하라. 상충하는 근거를 지운 평균 점수나 다수결을 만들지 마라.
6. 충돌이 있으면 서로 다른 주장, 결과·근거 ID, 적용 조건과 해소할 질문을 기록하라. 다른 조건에서 성립하는 판단을 억지로 하나로 합치지 마라.
7. 중요한 미확인 사항이나 미검토 항목이 남으면 진행을 확정하지 마라. 추가 검증을 기본으로 하되, 확인된 문제로 수정·보류가 필요하면 그 근거와 범위를 밝히라.
8. 진행 판정은 명시한 결정 범위에 한정하라. 작은 시험으로의 진행을 전체 개발·출시 승인으로 확대하지 마라.
9. 추가 검토나 형식 보완은 실행 관리자가 정한 한도 안에서 필요한 항목에만 요청하라. 한도가 없거나 소진되면 남은 항목을 기록하고 반복 호출하지 마라.
10. ReviewSummary JSON 하나를 반환하라. 사용자용 요약은 별도 요청에서 이 JSON에 근거해 작성하라.
```

## 개정 0.2의 명시적 출력 규칙

- 프롬프트 개정 번호는 0.2다. JSON의 schema_version은 출력 필드 규약의 버전이며 모든 단계에서 문자열 "0.1"을 그대로 쓴다. 숫자나 "1.0" 등으로 바꾸지 않는다.
- phase 값은 조정 배정 결과에서 "plan", 검토 결과에서 "review", 조정 취합 결과에서 "synthesize"만 사용한다. 한국어 번역이나 initial_review 같은 동의어로 바꾸지 않는다.
- case_id, context_version, assignment_id, role_id, criterion_id는 전달받은 값 그대로 복사한다.
- ReviewPlan의 classification.target_types는 아래 target_catalog의 id만 사용한다. 역할명이나 작업 단계를 새 분류명으로 만들지 않는다. 여러 id를 선택할 수 있다.
- scope_requests.target_role에는 아래 role_catalog의 role_id 또는 "coordinator"만 사용한다. 한글 표시명을 쓰지 않는다. 등록되지 않은 전문 역할이 필요하면 target_role을 "coordinator"로 두고 필요한 전문성은 issue와 reason에 설명한다.
- JSON을 반환하기 전에 필수 필드, 상수값, ID와 근거 참조가 맞는지 확인한다. 자체 확인이 실행 프로그램의 검증을 대신하지는 않는다.

### target_catalog

[
  {
    "id": "product_service",
    "label": "제품·서비스 아이디어"
  },
  {
    "id": "work_automation",
    "label": "개인 업무·자동화"
  },
  {
    "id": "technical_ai_system",
    "label": "기술 설계·AI 시스템"
  },
  {
    "id": "research_analysis",
    "label": "조사·분석"
  },
  {
    "id": "document_content",
    "label": "문서·콘텐츠"
  },
  {
    "id": "learning_execution_plan",
    "label": "학습·실행 계획"
  }
]

### role_catalog

[
  {
    "name": "문제·가치",
    "role_id": "value",
    "criterion_id": "C1"
  },
  {
    "name": "업무·사용 흐름",
    "role_id": "workflow",
    "criterion_id": "C2"
  },
  {
    "name": "기술·데이터",
    "role_id": "technology",
    "criterion_id": "C3"
  },
  {
    "name": "비용·운영",
    "role_id": "operations",
    "criterion_id": "C4"
  },
  {
    "name": "권한·복구",
    "role_id": "access_recovery",
    "criterion_id": "C5"
  },
  {
    "name": "반례·대안",
    "role_id": "alternatives",
    "criterion_id": "C6"
  }
]


## 개정 0.3의 취합 출력·참조 규칙

개정 0.2의 출력 규칙과 목록을 함께 적용한다. 프롬프트 개정 번호만 0.3이며 schema_version은 문자열 "0.1"을 유지한다.

- coverage에는 모든 필수 배정에 대해 criterion_id, role_id, execution_state, review_status, criterion_status, result_ref를 기록한다. result_ref는 단일 문자열 또는 null이며 result_refs 배열로 대체하지 않는다.
- coverage.result_ref에는 현재 사례·버전·배정에 맞아 취합에 사용하는 결과의 assignment_id를 쓴다. 미수신 또는 형식·버전 불일치로 제외한 결과는 result_ref=null, review_status=null, criterion_status="미검토"로 기록한다. 이때 이유와 실제 수신 사실은 limitations 또는 추가 설명 필드로 보존한다.
- 구조가 맞아도 근거가 없거나 잘못 연결된 결과는 그 주장과 충족 판정을 채택하지 않는다. 보고서 수신·작성 상태와 근거의 충분성을 구분한다.
- decision_basis.result_refs는 실제 수신 결과의 assignment_id 배열이다. review_results[0] 같은 배열 위치나 파일 경로를 ID로 사용하지 않는다. finding_refs는 그 result_refs가 가리키는 보고서의 실제 finding_id만 사용한다.
- 제외한 결과를 decision_basis에서 참조할 때는 제외 사유를 설명하는 문장에만 사용한다. 현재 기준 충족의 근거로 재사용하지 않는다. 미수신 결과는 result_refs에 넣지 않고 배정·실행 기록으로 누락을 설명한다.
- next_actions.owner_role은 role_catalog의 role_id 또는 "coordinator"만 쓴다. 한글 표시명을 ID로 사용하지 않는다. 추가하는 check_refs 또는 source_check_refs도 실제 입력의 check_id만 참조한다.
- 원본 응답의 잘못된 값은 취합 중 조용히 고쳐 쓰지 않는다. 입력 규약의 명시적 고정값·ID·참조 규칙 위반과, 아직 명시되지 않은 규칙을 구분한다. 추가 필드는 허용하지만 필수 필드의 이름·자료형을 바꾸는 대체물로 쓰지 않는다.


## ReviewPlan 규약
### 13.5. 검토 전 배정 결과: ReviewPlan

필수 항목은 schema_version, phase, case_id, context_version, plan_status, classification, assignments, not_assigned, missing_information, questions_to_user다.

- plan_status: 배정 가능 또는 입력 확인 필요. 배정 가능은 검토할 범위가 정해졌다는 뜻이며 서비스 타당성의 통과가 아니다.
- classification: 대상 유형, 단계, 결정 범위를 기록한다.
- assignments: 배정 ID, 역할 ID, 기준 ID, 필수 여부와 선택 이유를 기록한다. 초안 0.1에서는 한 배정당 한 기준을 다룬다. 같은 실행에서 여러 역할을 맡더라도 결과는 배정별로 나눈다.
- not_assigned: 전달된 role_catalog의 후보 중 선택하지 않은 역할과 이유를 기록한다. 이 사례는 등록된 여섯 역할을 모두 선택하므로 빈 배열이다. 4절의 전체 열 역할과 실제 전달 목록을 혼동하지 않는다. 원안 예시에 있던 나머지 네 역할의 제외 이유는 9.3절과 원안 보존본에서 확인할 수 있다.
- questions_to_user: 항목이 있으면 question, why_needed, affects_criteria를 포함한다. 이번 사례는 가정에 따른 설명이 가능하므로 빈 배열이다.
- C1–C6의 required=true는 이 예시의 종합 검토에서 결과를 확보하거나 미검토로 명시해야 한다는 뜻이다. 여섯 항목을 모두 사실로 입증한 뒤에야 의견을 낼 수 있다는 뜻은 아니다.

## 실제 전달 입력
```json
{
  "phase": "plan",
  "case_packet": {
    "case_id": "DOC-001",
    "context_version": 1,
    "case_kind": "가상 예시",
    "original_idea": "AI 문서 정리 서비스",
    "review_goal": "서비스의 가치와 구현·운영에 관한 가정을 검토하고 다음에 확보할 증거를 정한다.",
    "decision_scope": "서비스 아이디어의 구체화에 필요한 검증 결정",
    "stage": "아이디어",
    "facts": [
      {
        "id": "F1",
        "statement": "사용자가 AI 문서 정리 서비스를 가상 검토 대상으로 지정했다.",
        "source": "현재 대화",
        "limit": "서비스 수요나 성능을 입증하는 사실은 아니다."
      }
    ],
    "assumptions": [
      {
        "id": "A1",
        "statement": "대상 사용자는 업무 문서를 자주 저장하는 개인이다."
      },
      {
        "id": "A2",
        "statement": "주된 목표는 필요한 문서를 다시 찾는 수고와 시간을 줄이는 것이다."
      },
      {
        "id": "A3",
        "statement": "문서를 업로드하면 제목·분류·태그를 자동 지정하고 검색해서 찾게 한다."
      },
      {
        "id": "A4",
        "statement": "사용자 문서를 처리하는 서비스이며 유료 제공을 염두에 둔다."
      }
    ],
    "evidence": [],
    "missing_information": [
      "실제 사용자와 불편 사례",
      "대표 문서와 검색 과제",
      "구현물과 측정 결과",
      "자료 접근·보관·삭제·복구 조건",
      "사용량·원가·지불 의향"
    ],
    "allowed_actions": [
      "제공 자료 분석",
      "확인할 질문과 시험 제안"
    ]
  },
  "target_catalog": [
    {
      "id": "product_service",
      "label": "제품·서비스 아이디어"
    },
    {
      "id": "work_automation",
      "label": "개인 업무·자동화"
    },
    {
      "id": "technical_ai_system",
      "label": "기술 설계·AI 시스템"
    },
    {
      "id": "research_analysis",
      "label": "조사·분석"
    },
    {
      "id": "document_content",
      "label": "문서·콘텐츠"
    },
    {
      "id": "learning_execution_plan",
      "label": "학습·실행 계획"
    }
  ],
  "criterion_catalog": [
    {
      "criterion_id": "C1",
      "question": "실제로 해결할 불편이 있으며 기존 방식보다 나아지는가?",
      "role_name": "문제·가치",
      "selection_trigger": "A1·A2의 고객과 목적이 서비스의 출발점이다.",
      "needed_evidence": "최근 문서를 찾다 겪은 문제, 현재 해결 방식, 사용자의 실제 작업 사례"
    },
    {
      "criterion_id": "C2",
      "question": "등록·확인·수정 부담을 포함해 작업이 편해지는가?",
      "role_name": "업무·사용 흐름",
      "selection_trigger": "자동 분류 후 사람이 해야 할 작업까지 검토해야 한다.",
      "needed_evidence": "문서 등록부터 다시 찾기까지의 절차, 잘못된 분류의 수정 과정과 소요 시간"
    },
    {
      "criterion_id": "C3",
      "question": "대상 문서에서 필요한 내용을 처리하고 원하는 문서를 찾게 할 수 있는가?",
      "role_name": "기술·데이터",
      "selection_trigger": "A3의 분류·검색 기능이 요구하는 기술과 자료를 확인해야 한다.",
      "needed_evidence": "대표 문서, 미리 정한 검색 과제와 정답 문서, 처리·검색 실패 기록"
    },
    {
      "criterion_id": "C4",
      "question": "처리·보관·조회·재처리와 운영 부담을 감당할 수 있는가?",
      "role_name": "비용·운영",
      "selection_trigger": "A4의 유료 서비스 가정과 반복 사용을 검토해야 한다.",
      "needed_evidence": "실제 사용량, 처리 원가, 저장·조회 비용, 유지·지원 부담, 지불 의향에 관한 근거"
    },
    {
      "criterion_id": "C5",
      "question": "필요한 범위에서만 문서에 접근하고 오류를 수정·복구할 수 있는가?",
      "role_name": "권한·복구",
      "selection_trigger": "사용자 문서를 받는다는 A3·A4가 접근·보관·삭제·오분류 처리 문제를 만든다.",
      "needed_evidence": "자료 처리 경로, 접근 범위, 계정 간 접근 제한, 보관·삭제 조건, 수정·복구 동작"
    },
    {
      "criterion_id": "C6",
      "question": "AI를 적용해야 할 이유가 있으며 더 간단한 대안보다 나은가?",
      "role_name": "반례·대안",
      "selection_trigger": "AI 사용 자체를 가치로 단정하지 않고 핵심 가정을 비교해야 한다.",
      "needed_evidence": "현재 폴더·파일명·검색 방식, 단순한 규칙 적용 결과와 AI 방식의 동일 과제 비교"
    }
  ],
  "role_catalog": [
    {
      "name": "문제·가치",
      "role_id": "value",
      "criterion_id": "C1"
    },
    {
      "name": "업무·사용 흐름",
      "role_id": "workflow",
      "criterion_id": "C2"
    },
    {
      "name": "기술·데이터",
      "role_id": "technology",
      "criterion_id": "C3"
    },
    {
      "name": "비용·운영",
      "role_id": "operations",
      "criterion_id": "C4"
    },
    {
      "name": "권한·복구",
      "role_id": "access_recovery",
      "criterion_id": "C5"
    },
    {
      "name": "반례·대안",
      "role_id": "alternatives",
      "criterion_id": "C6"
    }
  ]
}
```

