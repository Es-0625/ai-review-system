# 실행 관리 코드의 보완 기록

## 규약·계산 검증기 작성

기존 0.3의 원본 출력·검증기를 바꾸지 않고 새 0.4 공유 정의와 검사 함수를 작성했다. [먼저 실행한 9개 시험의 실패 기록](regression-red.json)은 새 검사 함수가 아직 구현되지 않았다는 명시적 검사의 실패를 포함한다. 이것을 0.3에서 서로 다른 실제 버그 9개를 발견했다는 뜻으로 세지 않는다. 구현 후 [9개 시험 모두 통과](../../PUBLICATION.md#omitted-evidence)했다.

## 실행 간 비교의 줄바꿈 거짓 실패

- 발견 시점: 두 사례의 개별 전체 검사와 실제 출력 16건은 통과한 뒤, compare-run.mjs를 처음 실행했을 때다.
- 관찰: shared_definition_in_every_input만 A·B 모두 false였다. 공유 JSON 정의, 수치 검사, 원본 전달, 이전 152개 파일 해시는 모두 일치했다.
- 원인: run-config.json 안의 rules04 문자열은 LF 줄바꿈이고 Python으로 저장된 Windows 입력 MD는 CRLF였다. 원래의 문자열 includes 비교가 같은 규약 본문을 찾지 못했다.
- 확인: 실제 16개 입력 모두 CRLF를 LF로 해석한 비교에서는 규약 본문이 그대로 존재했다. 실제 입력이나 규약 내용을 누락·변경한 문제가 아니었다.
- 수정: [comparison-text.mjs](../2026-11-02-05/round-3/comparison-text.mjs)에서 비교할 때만 CRLF를 LF로 바꾼다. 그 외 공백·필드명·계산법·문구는 유지하며 파일 자체는 다시 쓰지 않는다. [compare-run.mjs](compare-run.mjs)가 이 함수를 사용한다.
- 회귀 확인: [3개 시험](../2026-11-02-05/round-3/comparison-text.test.mjs) 중 줄바꿈 혼합 시험이 수정 전 실패한 [기록](comparison-text-red.json)을 남겼다. 수정 후 LF·CRLF 동일 본문 수용, 기존 LF 수용, 키·계산법 변경 또는 규칙 누락 거부가 [모두 통과](comparison-text-green.json)했다.
- 재검증: 최종 [comparison-validation.json](comparison-validation.json)은 통과다. 최초 [실패 결과](comparison-validation-before-newline-fix.json)와 [당시 비교 코드](compare-run-before-newline-fix.mjs)도 보존했다.

이 수정은 실행 관리용 텍스트 비교의 수정이다. protocol-v04.json, 실제 입력 16개, 실제 출력 16개, 이전 0.3 기록을 수정하거나 에이전트에게 재답변을 요청하지 않았다. 판단 보완 재시도는 0회다. 프롬프트 개정 번호는 0.4로 유지한다.
