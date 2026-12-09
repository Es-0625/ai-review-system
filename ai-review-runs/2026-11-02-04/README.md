# 개정 0.4 — 선택 이유·시간 계산 보완과 두 사례 재실행

**결과: A는 진행, B는 추가 검증. 선택 이유 12개와 필수 시간 계산 6개가 모두 새 규약과 일치했다.** 두 사례 각각 새 배정 → 독립 검토 6개 → 새 취합을 수행한 실제 출력 16건의 검사를 통과했다.

- 실행일: 2026-11-02 (Asia/Seoul), 실행 기록 ID: 2026-11-02-04.
- 세션 ID: <SESSION_ID_REDACTED>.
- 프롬프트 개정: 0.4. 공통 schema_version: 문자열 "0.1".
- 사례: DOC-201·DOC-202, context_version=3. 이전 0.3 사례의 관측값·기준 임계값·범위는 보존하고 E0.C2.time_metric만 추가했다.
- 전부 새 문맥의 실제 하위 에이전트이며 모델을 별도로 지정하지 않았다. 상대 사례·사전 기대·다른 최초 검토 결과는 전달하지 않았다. 보완 재시도·출력 사후 정규화는 0회다.
- 자료는 모두 가상이다. 후속 시험 1회 진입에 대한 조건부 판단이며 실제 서비스의 수요·성능·원가·보안, 개발·출시·실제 문서 반입을 검증하거나 승인한 결과가 아니다.

## 바꾼 규약

1. assignments[].selection_reason을 비어 있지 않은 문자열로 고정했다. reason 별칭·공백·숫자·null로 대체할 수 없다. [공유 정의](../2026-11-02-05/round-3/protocol-v04.json)를 프롬프트와 [검증기](../2026-11-02-05/round-3/protocol-checks.mjs)가 함께 읽는다.
2. 시간 비율은 참여자별 다섯 시간 성분 합계 → 방식별 중앙값 → 후보 중앙값 / 비교 방식 중앙값 순서다. 개인별 비율의 중앙값과 혼용하지 않는다. 개인별 비악화와 검색 품질은 각각 별도 조건이다.
3. E0가 이 지표를 지정한 사례의 C2·C6 및 취합은 time_calculation을 남긴다. 실제 시간 입력이 계산 불가일 때만 null과 이유를 남긴다. 품질 기록 충돌만으로 계산 가능한 시간을 삭제하지 않는다.

전체 규칙은 [입력용 0.4 문서](protocol-v04.md), 반영된 설계는 [주 문서 13.13·17절](../../ai-review-system-design.md)에 있다.

## 실제 판단

| 항목 | A: 충분한 합성 근거 | B: 충돌하는 합성 근거 |
| --- | --- | --- |
| 분류 | product_service·work_automation·technical_ai_system | 동일 |
| C1 문제·가치 | 충족 | 충족 |
| C2 업무·사용 흐름 | 충족 | 근거 부족 |
| C3 기술·데이터 | 충족 | 근거 부족 |
| C4 비용·운영 | 충족 | 충족 |
| C5 권한·복구 | 충족 | 충족 |
| C6 반례·대안 | 충족 | 근거 부족 |
| 검토 작성 범위 | 전체 | 전체 |
| 종합 결정 | 진행 | 추가 검증 |
| 입력 기록 충돌 | 없음 | 1건·25개 과제 |
| 구현 프롬프트 준비 | false | false |

두 사례의 시간은 동일하다. 총시간 중앙값은 현재 1,365초·단순 규칙 1,165초·후보 810초이고, 비율은 각각 0.5934065934065934와 0.6952789699570815다. 두 상한 0.8 및 12명 전원 비악화를 만족한다. B의 검색 정답 70/72 대 45/72 충돌은 별도로 남았다.

[A 취합 원본](../../PUBLICATION.md#omitted-evidence) · [B 취합 원본](../../PUBLICATION.md#omitted-evidence) · [판단 근거와 한계 대조](manual-review.md)

## 보완 해결 확인

| 검사 | 결과 |
| --- | --- |
| 선택 이유 필드명·자료형·비어 있지 않음 | 12/12 통과. 원본 키 변환·검사 예외 없음 |
| C2·C6 4개와 취합 2개의 시간 계산 | 6/6 통과. 같은 집계법·중앙값·비율·개인별 조건 |
| 실제 출력의 필드·ID·참조·전달 검사 | 16/16 통과 |
| 규약·계산 회귀 시험 | 9/9 통과. 다른 집계법이면 0.7 대 0.9로 판정이 갈리는 숫자 예, 상한·개인별 악화·누락·0인 분모 포함 |
| 줄바꿈 비교 회귀 시험 | 3/3 통과. 변경·누락된 규칙은 계속 거부 |
| 이전 사례와의 조건 대조 | 관측값·임계값·기존 지침 유지, 사례 버전과 시간 명세 추가만 확인 |
| 취합 전후 원본 보존 | 배정 2개·검토 12개, 총 14개 해시 일치 |
| 이전 실행 01·02·03의 보존 | 152개 파일 해시 일치 |

개별 검사: [A](case-a/validation-all.json) · [B](case-b/validation-all.json). 종합 검사: [comparison-validation.json](comparison-validation.json). 회귀 기록: [규약·계산 9개](../../PUBLICATION.md#omitted-evidence) · [줄바꿈 3개](comparison-text-green.json).

실행 간 비교의 첫 실행에는 CRLF/LF를 구분한 거짓 실패가 있었다. 비교 함수만 수정했으며 실패 기록과 검증 내역은 [실행 메모](runtime-notes.md)에 남겼다. 이를 에이전트의 규약 위반이나 원본 출력 보정으로 세지 않는다.

## 재검사와 기록 위치

다음 명령은 Node가 있는 환경에서 이 디렉터리를 실행 위치로 사용한다. 저장된 결과를 다시 검사하고 검사 JSON을 갱신한다. 에이전트·서비스·고객 대상 시험을 다시 실행하지 않는다.

```powershell
node --test .\protocol-checks.test.mjs .\comparison-text.test.mjs
node .\case-a\validate-run.mjs all
node .\case-b\validate-run.mjs all
node .\compare-run.mjs
```

- [실행 목록](agent-execution-manifest.json): 16개 에이전트와 입력·출력 위치, 문맥 분리와 재시도 정보.
- [시험 설계](test-design.md) · [사전 기대](oracle.json) · [사전 조건 대조](preflight.json).
- 각 case-a·case-b의 inputs는 실제 전달 MD, payloads는 전달 객체, outputs는 원본 JSON이다. run-config.json에는 실제 사용한 0.3 지침과 0.4 추가 규약을 함께 보존했다.
- [이전 기록 해시](../../PUBLICATION.md#omitted-evidence), 각 사례의 handoff-ledger.json, [완료 계획](implementation-plan.md).
- [문서·링크·기록 보존 최종 검사](document-verification.json) · [주 문서 변경 내역](../../PUBLICATION.md#omitted-evidence).

이번 한 쌍의 재실행에서 두 보완점은 해결된 동작을 보였다. 각 조건 1회이므로 다른 입력·분야·모델·반복 실행의 신뢰도로 일반화하지 않는다. 검증기는 완전한 범용 JSON Schema나 실제 실행 권한 통제 장치가 아니다.
