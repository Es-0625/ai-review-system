# 독립 검토 R1 후속 수정

R1 구현 및 회귀 검증 완료. `impl-full-02` 실행 이후 서비스·시험 코드는 추가 수정하지 않았다. root의 후속 독립 검토를 기다리며 코드나 평가 자료를 동결하지 않았다. 새 holdout, source_authoring.py 또는 신규 원문 작성 자료를 열지 않았고 비교 평가를 실행하지 않았다.

## 확인한 원인과 변경

독립 검토의 `모란 카드 정산은 완료됐나요?` 재현을 신규 시험으로 확인했다. 기존 코드는 `question_mode=inquiry`, `state_requirement=null`인 경우에도 `정산`이라는 행동어만으로 `document_role_requirement=payment`를 만들었다. 따라서 대상과 다른 소식지의 정산 문장이 기존 문서 종류 판정을 통해 +4 점수를 만들었다.

`search_intent.py`에서 확인 질문에 포함된 정산·회의 행동과 명시 문서 종류를 구분했다. 확인 질문은 `정산서`, `정산 기록/문서/자료/보고서/확인서`, `회의록`, `회의/모임/논의 기록/문서/자료/보고서` 등 열거한 문서 종류가 있을 때만 해당 종류 조건을 유지한다. 비확인 질문의 기존 문서 종류 규칙과 `초안` 조건은 유지했다. `회의/모임/논의`는 상태 대상에 연결할 수 있는 동작으로 추가했다.

`search_scope.py`에는 `정산/회의/모임 진행·수행·처리 여부`라는 좁은 진행 문의 형태를 추가했다. 이는 `question_mode=inquiry`, `state_requirement=null`, `state_kind=null`이며 승인·완료 상태를 새로 추정하지 않는다.

이 후속 수정의 서비스 변경 파일은 `search_intent.py`, `search_scope.py` 두 개다. 신규 시험은 기존 소유 파일 `tests/test_focus_evidence.py`에 7개 추가했다. `search_focus.py`, 시간 함수, 점수식, 어휘 일치·고유 토큰 계산, 기존 문서 종류 판정 함수 `primary_role`, body/metadata/default 모드와 서비스 계약은 수정하지 않았다. root 소유 검사기·평가 실행기·동결 파일도 수정하지 않았다.

## 실제 재현 결과

`reports/impl-review-probe-02.json`에 수정 후 동일 입력을 보존했다.

| 소식지의 다른 업무 문장 | 어휘 일치 | 이전 점수 | 수정 후 점수 | 수정 후 종류 조건·상태 |
| --- | ---: | ---: | ---: | --- |
| 소식지 비용을 정산했다. | 3 | 9.6 | 5.6 | null / unknown, 상태 근거 없음 |
| 소식지 비용을 정산하지 않았다. | 3 | 5.6 | 5.6 | null / unknown, 상태 근거 없음 |

대조 시험에서는 모란 카드 정산 자체의 명시 완료·미완료가 `target_evidence`에 계속 관찰된다. 문서 종류 조건을 제거하면서 모든 관찰을 버린 것이 아니다. 정산서·정산 기록·회의록을 직접 지정한 문의는 종류 조건과 그 순위 차이를 유지하며, 승인된 초안은 초안 종류와 승인 조건을 모두 유지한다.

## RED/GREEN 및 전체 회귀

- `impl-red-06.txt`: 37 tests, 7 failures, exit 1. 이 중 2개는 새 문서 종류 대조 fixture가 기존 `primary_role`의 명시 서술어 규칙을 충족하지 않아 발생했다. 기존 동작을 보존하는 시험이므로 그 fixture만 `모란 카드 비용을 정산했다.`로 바로잡았으며 생산 코드를 바꾸지 않은 상태에서 다시 실행했다.
- `impl-red-07.txt`: 37 tests, 5 failures, exit 1. 실제 가점 경로·대상 자체 상태의 가점·회의 행동·진행 문의의 누락을 재현했다.
- `impl-green-08.txt`: 구현 후 37 tests, OK, exit 0.
- `impl-full-02/result.json`과 `stdout.txt`: **140 executed, 140 passed, 0 failures, 0 errors, 0 skipped**. 기존 79개 + 초점·근거 37개 + root 검사·보고 24개다.

최종 전체 실행은 이번 작업 루트에서 다음 명령으로 수행했다.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& '<WORKSPACE>/ai-review-runs/2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 run_search_tests.py --output reports/impl-full-02
```

출력 폴더는 보존 기록이므로 후속 검증은 다른 출력 이름을 사용해야 한다. 기존 61개 서비스 회귀는 root가 실행한 `regression-01`이며 이번 후속 작업에서 다시 실행하거나 그 결과를 자체 검증했다고 주장하지 않는다.

## 남은 한계

- 문서 종류와 행동 문의를 구분하는 규칙은 열거한 표현에 한정된다. 모든 한국어 문장, 여러 문서 종류와 행동이 섞인 복합 질의의 의미적 우선순위를 해결하지 않는다. 그런 질의에는 기존 역할 우선순위가 남아 있다.
- 진행 여부를 완료 여부로 바꾸지 않는다. `state_kind=null`인 진행 문의에는 완료·승인 관찰을 임의로 만들어 넣지 않는다.
- `focus_text`와 `background_texts`는 NFKC·소문자 정규화한 질의의 부분 문자열이다. 영문 대문자·전각 문자에 대해 raw 원질문과 문자 그대로 일치한다는 보장은 없고 raw 구간 기능을 추가하지 않았다.
- 초기 보고서의 대상 축약·여러 문장 주어 생략·복수 주질문·시간 순서 추론 한계는 유지된다. 시험 통과는 새 평가 성능 또는 모든 실제 질의의 대상 이해를 보증하지 않는다.

이 문서는 R1 서비스 수정 결과다. R2–R4와 owner/other 감사 확장 등 root 검사기 변경의 구현 설명이나 독립 승인 문서는 아니다.
