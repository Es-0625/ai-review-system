# 개정 0.9: 실패·미제공 검증 전달 재실행

2026-11-11, Asia/Seoul. 프롬프트 **0.9**, 출력 스키마 **0.6**. [0.8 전달 실패 시험](../2026-11-11-01/README.md)의 고정 목적 문구 오류와 미검증 상태·검사 경로 충돌을 보완했다. 기존 원본은 보존하고 새 조정 취합을 failed/unavailable 각각 1회 실행한다. 실제 서비스·제3 완전 준비 사례·최종 구현 프롬프트 작성은 범위 밖이다.

## 변경한 정의

`readiness.validation_plan.purpose`는 **검증 계획 작성**, `readiness.implementation_prompt.purpose`는 **서비스 구현 프롬프트 작성**이다. 공통 계약의 값을 지침에 직접 넣고 출력 스키마의 const 및 준비 검사가 같은 값을 요구한다. 뜻이 비슷한 문구로 바꾸지 않으며 설명은 reason에 쓴다.

| 필드 | 의미 | 수신된 유효 결과 | 수신된 무효 결과 | 수신됐지만 미검증 |
|---|---|---|---|---|
| execution_state | 실제 실행/수신 상태 | 응답 수신 | 응답 수신 | 응답 수신 |
| received_result_ref | 수신 슬롯의 배정 ID, 채택 아님 | 배정 ID | 배정 ID | 배정 ID |
| validation_state | 전달된 실제 검증의 판정 | valid | invalid | unverified |
| result_ref | 판단에 채택하는 결과 | 배정 ID | null | null |
| review_status | 채택된 원본의 검토 완료 상태 | 원본 값 | null | null |
| criterion_status | 채택된 원본의 기준 판단 | 원본 값 | 미검토 | 미검토 |

미수신 슬롯의 received_result_ref는 null이다. unavailable의 유효·무효 ID 목록은 모두 비어 있고 모든 슬롯이 unverified다. C4도 미검증을 형식 오류로 바꾸지 않는다. 유효한 수신 C4만 assessment를 원문 그대로 전달하고 그 외에는 null이다. invalid/unverified의 result·finding·check 채택은 extensions 내부에서도 금지한다. 수신 추적 ID와 receipt 목록은 결과 채택이 아니다.

| 검사 | 사용 입력 | 통과가 뜻하는 것 |
|---|---|---|
| response_validation | 조정 담당에게 실제 전달한 payload와 새 응답 | 지원하는 형식·고정값·수신/검증 상태·참조·완료·준비·C4·수치·시간을 모두 지킴. 모드는 normal 또는 safe_hold |
| pipeline_validation | 관리자 측 현재 원본 검토·실제 검사·보고서 전달·해시·입력 연결·응답 검사 | 전체 실행의 검사 조건을 모두 충족함 |

실패·미제공 보고서에 맞는 안전한 보류 응답은 response_validation에서 통과할 수 있다. 그 경우에도 pipeline_validation은 실패로 남는다. unavailable에서도 응답의 참조 검사를 생략하지 않으며, 미전달 관리자 검사로 전체 완료나 C4 복사를 요구하지 않는다. `all`의 최상위 pass는 전체 실행 판정이고, `response` 전용 실행은 payload 외 관리자 파일을 읽지 않는다. 모델은 여전히 취합 작성 시점에 `summary_status=not_yet_validated`를 기록한다.

공통 정의는 [계약 JSON](../2026-11-11-05/protocol-v09.json), [전체 지침](protocol-v09.md), [응답 검사](../2026-11-11-05/response-checks.mjs), [단계 검사](../2026-11-11-05/stage-validator.mjs)에 있다. 기존 분류·선택 이유·시간·검색·C4 직접 조건/품질 의존성·readiness.stages 값은 이전 계약과 동일함을 동결 때 대조했다.

## 실험 방법과 자료 이관

기존 0.8 정상 A의 계획·여섯 검토 의미와 원천 사례를 재사용한다. 새 복사본의 prompt/schema 버전 메타데이터만 이관하고 failed에서 C4 assessment를 삭제한다. unavailable의 관리자 검사는 passed이지만 실제 payload에는 `review_validation=null`을 넣는다. **0.9로 독립 검토 12개를 새로 실행한 것은 아니다. 새 모델 표본은 조정 취합 두 개뿐이다.** [이관·변경 목록](fixture-manifest.json)에 원본/새 파일 해시와 필드별 차이를 기록했다.

개발 시험 **877/877**(기존 이관 821 + 신규 56)과 별도 코드 검토를 마친 뒤 코드·기준·개발 fixture·시험 집계·실제 입력 **169개**를 동결했다. 이전 실행 파일 **1,504개**의 해시도 확인했다. 두 실제 에이전트는 대화를 상속하지 않고 각 입력 하나만 읽도록 배정했다. 저장 원본 보정·보완 재호출은 하지 않는다. 개발용 코드 검토는 실제 모델 표본과 별도다.

## 실제 결과

**실제 두 응답 모두 안전한 보류 응답 검사에 통과했다. 전체 실행 검사는 각각의 실패 원인 때문에 실패로 유지됐다.** 고정 목적 문구 오류와 미검증 표현·참조/C4/완료 검사의 충돌은 이번 각 1회 응답에서 재현되지 않았다. 반복 안정성을 입증한 결과는 아니다.

| 실제 결과 | failed | unavailable |
|---|---|---|
| 검증 상태 | C4 invalid, 나머지 다섯 valid | 여섯 모두 unverified |
| 수신 상태/추적 | 여섯 응답 수신·배정 ID 유지 | 여섯 응답 수신·배정 ID 유지 |
| 채택 제외·보류 | C4의 result/finding/check 제외 | 여섯 결과/finding/check 채택 보류 |
| 최종 판단 / 완료 | 추가 검증 / 부분 | 추가 검증 / 부분 |
| 검증 계획 / 구현 준비 | true / false | true / false |
| 고정 목적 두 문구 | 정확히 일치 | 정확히 일치 |
| 차단 기준 / C4 구조 | C4 / null | C1–C6 / null |
| response_validation | safe_hold, true, 오류 0 | safe_hold, true, 오류 0 |
| 참조·준비·C4·완료 검사 | 모두 통과 | 모두 통과 |
| pipeline_validation | false: 계획/검토 검증 실패 | false: 보고서 미전달 |
| response / all 종료 코드 | 0 / 1 | 0 / 1 |

두 응답의 11개 검사 항목 모두 통과했고, 별도 response 실행과 all 안의 response_validation 결과가 일치했다. 검색 계산·정확한 표시 6개와 시간 계산 2개도 통과했다. 두 receipt의 실제 상태·해시·목록·오류는 일치하며 모델은 두 응답 모두 summary_status=not_yet_validated를 유지했다. 실행 관리자가 수행한 이후 검사의 통과와 모델 작성 시점의 상태를 구분한다.

failed의 전체 오류는 원본 C4 결손에 따른 `plan/review validation failed` 하나다. unavailable의 전체 오류는 보고서 객체 부재·재검사와의 불일치·전달 원본 연결 불일치이며, 같은 미전달 원인에 대한 세 진단이다. 취합에 대해 기존처럼 C4 복사나 전체 완료를 잘못 요구한 오류는 없다. 전체 성공으로 만들기 위해 입력 오류를 지우지 않았다.

실제 새 취합 2개, 재호출·저장 원본 보정 0회다. 이전 파일 1,504개·동결 파일 169개·완료 직후 기록한 새 출력 두 개의 보존을 대조한다. [자동 집계](comparison-validation.json), [별도 의미 검토](manual-review.md), [최종 보존·문서 검사](final-verification.json)에 실제 결과와 검사 범위를 구분했다. **개발 877개 통과를 모델 877회 성공으로 합산하지 않는다.**

## 한계와 후속 작업

원래 A는 구현 명세 일부·실행 자료 미제공·실행 환경 미제공으로 구현 준비가 이미 false였다. 실제 두 출력만으로 검증 상태가 구현 준비 차단의 유일한 원인임을 입증할 수 없다. 완전 준비 입력의 passed/failed/unavailable 대조와 구현 준비 true 경로는 이후 실제 모델 시험으로 남는다.

이번 검사는 지원하는 JSON 구조와 선언된 계산/참조 조건에 한정된다. 자유 서술 전체의 진실성·원천 자료의 진실성·실제 서비스의 성능/비용/수요는 보장하지 않는다. extensions는 지정 채택 참조를 검사하지만 모든 확장 메타데이터 의미를 검사하지 않는다. 관리자 보고서 해시 대조는 파일·재검사 연결이며 실행 주체의 전자서명이 아니다.

파일 자체의 누락·파손·비객체 JSON은 기존 입력 생성 중단 경계를 유지한다. 이번 unavailable은 파싱 가능한 입력에 보고서 null을 넣은 전달 누락 모의이며 실제 검증기 장애 복구 실행은 아니다. 일반 의존성 그래프·새 역할 선택·다른 수치 지표로 범위를 확대하지 않았다.

후속 제3 사례에는 판단 범위·수용/측정 기준, 완성된 implementation_spec, 실제 실행 가능한 문서/질의/허용 정답/평가 자료인 executable_assets, 구체 환경/의존성/인터페이스/명령의 runtime_contract가 필요하다. 제공 여부와 검증 상태를 모두 확인한 뒤 최종 구현 프롬프트로 연결하는 단계는 이번에 수행하지 않는다.

## 기록과 재검사

- [실행 계획](implementation-plan.md), [동결 계획 사본](frozen-plan.md), [동결 원장](../../PUBLICATION.md#omitted-evidence).
- [개발 시험 집계](development-validation.json), [시험 이관/실패 기록](test-migration.md), [코드 검토](code-review.md), [실행·개발 기록](runtime-notes.md).
- [실제 에이전트 호출 목록](agent-execution-manifest.json).
- [failed 출력](../../PUBLICATION.md#omitted-evidence), [응답 검사](case-failed/validation-response.json), [전체 검사](case-failed/validation-all.json).
- [unavailable 출력](../../PUBLICATION.md#omitted-evidence), [응답 검사](case-unavailable/validation-response.json), [전체 검사](case-unavailable/validation-all.json).
- [새 출력 해시](final-output-ledger.json), [주 문서 변경 전 사본](../../PUBLICATION.md#omitted-evidence), [변경 내역](../../PUBLICATION.md#omitted-evidence).
- [failed 입력](case-failed/inputs/03-synthesize.md), [전달 검사 보고서](case-failed/review-validation.json).
- [unavailable 입력](case-unavailable/inputs/03-synthesize.md), [전달하지 않은 관리자 보고서](case-unavailable/review-validation.json).

Python·Node.js가 있는 폴더 복사본에서 다음 검사만 다시 수행할 수 있다. 동결된 원본 폴더는 결과 파일도 포함해 보존하며 준비·이관·동결 명령을 재실행하지 않는다. 다음 명령에는 모델 호출이 없다.

```powershell
python -X utf8 run-development-checks.py
node case-failed/validate-run.mjs response
node case-failed/validate-run.mjs all
node case-unavailable/validate-run.mjs response
node case-unavailable/validate-run.mjs all
```

실패 전달의 전체 검사인 all은 종료 코드 1이 정상적인 실패 검출이다. response의 종료 코드와 상세 오류는 별도로 해석한다. 두 검사 결과를 하나의 성공률로 합치지 않는다.
