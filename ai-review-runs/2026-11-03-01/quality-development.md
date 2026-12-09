# 0.6 수치 검증 모듈 개발 기록

작성일: 2026-11-03, Asia/Seoul. 이 기록은 개발 하위 작업이며 독립 실험 에이전트의 응답이나 표본이 아니다.

## 구현 범위

`quality-checks.mjs`는 같은 폴더의 `protocol-v06.json`에서 quality_metric과 quality_calculation/quality_conflict 정의를 읽는다. 계산 기대 정답은 코드에 넣지 않았다. 공개 API는 다음과 같다.

- `calculateQuality(packet)` → `{ calculations, conflicts, input_issues }`. source_specs와 각 arms의 순서로 원문 `task_ids`와 문자열 마스크를 검사하고 계산한다. E2-A 세 방식은 항상 유지하며 E2-B는 원문에 있을 때 포함한다.
- `renderQuality(item)` → 정해진 표시 문자열. 정상 수치의 비율 표시는 정수 분자/분모에서 다시 구해 소수 여섯 자리로 만든다. 잘못된 렌더링 입력에는 TypeError를 던진다.
- `validateQuality(output, packet)` → `{ pass, errors, input_issues, expected: { calculations, conflicts } }`. 모든 review/synthesize의 두 품질 배열을 요구하고 수치·고정 필드·단위·표시·순서·누락·중복·충돌·명시적 참조를 검사한다. plan은 두 배열을 요구하지 않는다. 전체 review/synthesize 스키마 검증은 별도 format 검사기의 역할이다.

`input_issues`의 각 항목은 `{ source_ref, arm, reason_code, reason }`이다. 올바르게 기록한 계산 불가 출력은 통과할 수 있으며, 원문의 문제를 출력 산술 오류와 섞지 않는다. 계산 불가의 세 수치는 모두 null이다. 이유 코드가 원문과 맞아야 하고 설명은 비어 있지 않아야 하지만 설명 문장을 생성기의 문장과 바이트 단위로 같게 만들 필요는 없다.

원문 실패 우선순위는 source missing/ambiguous → task_ids missing/type/empty/duplicate/invalid ID → mask missing/type 또는 nonbinary/length다. 따라서 빈 문자열 ID가 두 번 있으면 duplicate_task_ids가 먼저 나온다. 빈 문자열 마스크는 금지 문자가 없는 문자열이므로, 유효한 비어 있지 않은 과제 목록과의 길이 불일치로 처리한다. 숫자·배열 마스크는 invalid_mask다.

동일한 완전한 identity와 동일 과제 집합을 가진 같은 방식의 기록은 ID별 결과로 대조한다. 합계가 같아도 과제별 결과가 다르면 미해결 충돌을 남기며 두 계산을 보존한다. 순서만 달라 결과가 같은 경우와 identity/과제 집합이 다른 경우를 같은 충돌로 분류하지 않는다. identity 각 키에는 비어 있지 않은 문자열이 있어야 동일 기록으로 확인한다.

## TDD 실행과 확인

테스트 파일을 먼저 작성한 뒤 import 가능한 최소 stub을 만들고 RED를 실행했다. 최초 실행은 211개 중 181개 실패, 30개 통과였다. 181개 실패는 모두 ERR_ASSERTION이며 모듈 import 오류가 아니었다. `quality-tests-red.txt`에 최초 출력을 보존했다.

구현 후 최초 211개가 모두 통과했다. 이어 두 경계 문제를 테스트로 추가하고 각 실패를 RED 로그 뒤에 추가했다.

1. 희소 `task_ids` 배열에서 `Array.every`가 빈 슬롯을 건너뛰어 ID 검증을 통과시킨 뒤 Map 생성에서 예외가 났다. 배열을 펼친 후 모든 값을 검사하여 빈 슬롯을 invalid_task_ids로 분류했다.
2. `[ quality:E2-A/current]`가 명시적 참조 시도로 인식되지 않았다. 시도 탐지는 여는 괄호 뒤 공백도 포함하고, 유효 문법 검사는 공백 없는 정식 문법을 그대로 요구하도록 수정했다.

최종 `quality-tests-green.txt`는 **213개 통과, 0개 실패, 0개 skip**이다. 실행 환경은 Node.js v24.18.0이며 실행 위치는 이 문서와 같은 폴더다.

```powershell
node --test --test-reporter=tap ./quality-checks.test.mjs
```

핵심 확인 항목은 실제 A/B 원문 독립 재계산, 58/72 정상값, 내부적으로 일관된 56/72 오답, 잘못된 표시, 분자·분모·비율·허용 오차·유한성·범위, 단위·방법·출처 참조, 필수 배열·항목 누락/중복, 허위 계산 불가, 원문 누락/타입/중복/빈 값과 실패 우선순위, 충돌 보존/허위 충돌, 참조 문법/존재, 독립 API의 잘못된 입력, 입력 비변경이다. 리터럴 기대 정답은 테스트에만 두었다.

## 이전 오류의 회귀 검사와 한계

이전 원문은 읽기 전용으로 로드했다.

- `../2026-11-02-06/round-1/case-a/case-packet.json`
- `../2026-11-02-06/round-1/case-b/case-packet.json`
- `../2026-11-02-06/round-2/case-a/outputs/02-C1.json`

마지막 파일의 ‘현재 56개’ 문장을 확인하고, 별도로 만든 0.6 구조화 출력에 분자 56·분모 72·그 비율과 표시를 투영하여 거부됨을 검사했다. 이전 보고서의 자연어 오류를 직접 해석해 자동 검출한 것으로 표시하지 않는다.

자유 서술의 ‘현재 56개’ 또는 올바른 참조 옆에 덧붙인 틀린 56/72가 올바른 구조화 수치와 함께 있으면 이 모듈은 통과한다는 테스트도 명시적으로 포함했다. `[quality:source_ref/arm]` 문법과 존재만 자동 확인하며, 표시 밖 자유 서술의 수치 의미는 별도 의미 검토가 필요하다. 또한 합성 입력의 라벨 진실성, 현실 서비스 품질, 상충 출처 중 무엇이 옳은지는 판정하지 않는다.

작성한 파일은 quality-checks.mjs, quality-checks.test.mjs, quality-tests-red.txt, quality-tests-green.txt, 이 문서뿐이다. builder·format 검사·stage 연결 및 전체 실험 집계는 상위 작업의 별도 검증 범위다.
