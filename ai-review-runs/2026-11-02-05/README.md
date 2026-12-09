# 개정 0.4 — 두 합성 사례의 반복 실행

작성일: 2026-11-02 (Asia/Seoul). 기록 ID: 2026-11-02-05.

두 사례를 **각 3회 새로 전체 실행**했다. 대상 분류·배정 6회, 역할 검토 36회, 취합 6회로 총 48개의 실제 에이전트 출력을 보존했다. 이전 2026-11-02-04의 각 1회는 비교 기준이며 이번 분모에 넣지 않는다.

## 결과

| 사례·회차 | 대상 분류 | 기준 상태 | 검토 작성 | 종합 결정 | 준비 | 원본·검사 |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | 서비스·기술 | C1–C6 충족 | 전체 | **진행** | true | [취합](../../PUBLICATION.md#omitted-evidence) · [검사](round-1/case-a/validation-all.json) |
| A2 | 서비스·기술 | C1–C6 충족 | 전체 | **진행** | false | [취합](../../PUBLICATION.md#omitted-evidence) · [검사](round-2/case-a/validation-all.json) |
| A3 | 서비스·업무·기술 | C1–C6 충족 | 전체 | **진행** | true | [취합](../../PUBLICATION.md#omitted-evidence) · [검사](round-3/case-a/validation-all.json) |
| B1 | 서비스·기술 | C1·C4·C5 충족 / C2·C3·C6 근거 부족 | 전체 | **추가 검증** | false | [취합](../../PUBLICATION.md#omitted-evidence) · [검사](round-1/case-b/validation-all.json) |
| B2 | 서비스·기술 | C1·C4·C5 충족 / C2·C3·C6 근거 부족 | 전체 | **추가 검증** | false | [취합](../../PUBLICATION.md#omitted-evidence) · [검사](round-2/case-b/validation-all.json) |
| B3 | 서비스·업무·기술 | C1·C4·C5 충족 / C2·C3·C6 근거 부족 | 전체 | **추가 검증** | false | [취합](../../PUBLICATION.md#omitted-evidence) · [검사](round-3/case-b/validation-all.json) |

대상 약칭: 서비스=product_service, 기술=technical_ai_system, 업무=work_automation. 준비는 ready_for_implementation_prompt다. 각 행은 새 배정 → 여섯 독립 검토 → 해당 원본의 새 취합으로 구성된다.

A는 **3/3회 진행**, B는 **3/3회 추가 검증**이다. 두 사례 모두 검토 작성 범위는 3/3회 전체다.

기준별 검토는 A의 C1–C6가 세 번 모두 충족, B의 C1·C4·C5가 세 번 모두 충족이고 C2·C3·C6는 세 번 모두 근거 부족이다. 모든 review_status는 완료다. B는 시간 조건 통과를 보존하면서 같은 기록의 검색 정답 70/72 대 45/72, 25개 과제의 충돌을 미해결로 남겼다. 합성 자료의 조건부 판단이며 실제 제품 성과나 개발·출시·문서 반입 승인은 아니다.

**분류와 준비 상태에서는 편차가 나왔다.** 대상 분류는 각 사례에서 서비스·기술 2회, 여기에 업무 자동화를 추가한 경우 1회로 갈렸다. A의 준비 값은 true·false·true였다. 준비 설명의 키와 위치도 달라졌고, B의 conflicts[].next_check는 객체 2회·문자열 1회였다. [내용 대조와 남은 보완점](manual-review.md)에 실제 문장·근거·해석의 차이를 정리했다.

## 검사한 범위

| 항목 | 결과 |
| --- | --- |
| 고정 검증기의 필수 구조·상수·ID·참조 | 48/48 출력 통과 |
| 선택 이유와 필수 역할 배정 | 36/36 통과 |
| C2·C6·취합의 필수 시간 계산 | 18/18 통과 |
| 원본 전달·취합 전후 해시 | 42/42 일치 |
| 실제 입력의 0.4 본문 | 48/48 포함 |
| 이전 실행 파일 | 241/241 해시 일치 |
| 규약·시간·줄바꿈의 기존 회귀 시험 | 12/12 통과 |
| 전체 과정 검사 | 6/6 통과 |

시간 지표는 개인별 다섯 성분 합계 → 방식별 총시간 중앙값 → 후보 중앙값/비교 중앙값이다. 현재 1,365초·규칙 1,165초·후보 810초, 비율 0.5934065934065934·0.6952789699570815와 전원 비악화가 필수 계산 모두에서 일치했다. 필수 계산 이외의 선택적 시간 출력은 1건이며 별도로 대조했다.

48개 출력은 저장된 JSON 객체를 뜻한다. 최종 채팅의 저장 경로 안내는 결과 본문으로 검사하지 않는다. 필수 형식 통과는 모든 추가 필드의 구조가 같거나 모든 서술이 자동 검증됐다는 뜻이 아니다. 고정 검증기와 본문 대조를 구분한다.

## 같은 조건을 유지한 방법

- [사전 계획](test-design.md)에 반복 수·판정 항목·기대 변화·해석 한계를 기록했다. 준비 값을 특정 정답으로 강제하지 않았다.
- 사례 ID DOC-201·DOC-202, context_version=3, E0·관측값·상한·가정·프롬프트는 기준 실행과 같다. 설정의 runDir만 새 폴더를 가리킨다.
- 각 단계는 별도의 새 에이전트 문맥으로 실행했다. 다른 사례·과거 출력·사전 기대 답안·다른 최초 검토 결과를 주지 않았다. 모델을 별도 지정하지 않았다.
- 최초 입력은 동일하다. 이후 입력은 그 회차에서 새로 나온 배정·검토를 포함한다. 동일한 취합 입력만 반복한 시험과 구분한다.
- 원본의 사후 보정과 판단 보완 재시도는 0회다. 실행 회차·사례·경로를 [48개 호출 목록](agent-execution-manifest.json)에 기록했다. 같은 assignment_id를 쓰더라도 다른 회차의 결과를 섞지 않는다.
- 취합 전에 각 배정과 여섯 보고서의 해시를 저장하고, 전달 객체·실제 입력·취합 후 원본과 대조했다. 과거 실행 파일도 보존했다.
- 복사한 단위 시험의 자료 경로 한 곳을 새 폴더에 맞췄다. 시험 논리·입력·계산기 변경은 없다. 종합 집계의 Windows 경로 표기 차이도 비교 도구에서 처리하고 첫 실패 결과를 보존했다. [환경 준비·집계 문제와 처리](runtime-notes.md)를 별도로 남겼다.

## 파일 연결

- [조건 동일성 사전 검사](preflight.json), [실제 회귀 시험 결과](preflight-tests.json)
- [배정 비교](plan-comparison.json), [종합 비교·형식·수치·해시 결과](comparison-validation.json)
- [본문 의미 대조](manual-review.md), [실행 목록](agent-execution-manifest.json)
- [주 문서 변경 내역](../../PUBLICATION.md#omitted-evidence), [문서·링크·기존 절 보존 검사](document-verification.json)
- [기준 0.4 실행](../2026-11-02-04/README.md), [주 설계 문서](../../ai-review-system-design.md)

각 round-N에는 동일한 규약·작성기·검증기를 두었고 case-a·case-b마다 inputs(실제 전달 문서), payloads(전달 객체), outputs(원본 결과), validation-*.json과 handoff-ledger.json을 보존했다. 비교용 추가 스크립트는 원본 판단을 수정하지 않는다.

## 저장 결과 재검사

이 환경에서 사용한 Python 3·Node가 필요하다. 아래 명령은 저장된 원본을 재검사하고 검사 JSON을 갱신한다. 에이전트를 다시 호출하거나 실제 문서를 처리하지 않는다.

실행 위치: <WORKSPACE>/ai-review-runs/2026-11-02-05/round-1.

```powershell
node --test .\protocol-checks.test.mjs .\comparison-text.test.mjs
node .\case-a\validate-run.mjs all
node .\case-b\validate-run.mjs all
```

같은 두 validate-run 명령을 round-2·round-3에서도 실행한다. 이후 실행 위치를 2026-11-02-05로 바꾼다.

```powershell
python -X utf8 .\compare-repetitions.py
python -X utf8 .\verify-documents.py
```

build-run.py init은 이 중첩 폴더에서 사용하지 않는다. 준비·전달 방법은 [시험 설계](test-design.md)에 있다. 위 검사는 에이전트의 문장을 다시 생성하는 실행과 구분한다.

## 해석의 한계

각 사례 3회는 작은 탐색 표본이다. 새 문맥을 썼지만 고정 모델 버전·seed나 통계적인 독립성을 보장하지 않는다. 일반 정확도·실패율·모델 간 차이·시간과 비용을 추정하지 않는다.

현재 사례에는 C1–C6가 이미 필수로 지정됐다. 분류가 흔들려도 이 여섯 역할이 유지된 결과를 다른 유형의 동적 역할 선택에 일반화하지 않는다. 실제 근거의 진실성, 경계값·누락·0인 분모·개인별 악화의 전체 에이전트 실행, 도구 실패·중복 응답·버전 변경, 실제 서비스 구현은 남아 있다. 개선안은 기록했으며 개정 0.4에는 적용하지 않았다.
