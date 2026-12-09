# 검증 결과 전달 모듈 개발 기록

2026-11-10, Asia/Seoul. 이 기록과 시험 fixture는 개발 자료이며 실제 A/B 실험 표본이 아니다. 실제 모델 호출·실험 실행·과거 실행 수정·커밋을 수행하지 않았다.

## 변경 범위

이 하위 작업에서 작성한 파일은 `handoff-validation.mjs`, `handoff-validation.test.mjs`, `handoff-red.txt`, `handoff-green.txt`, 이 문서뿐이다. 작성기·단계 검증기·프로토콜 연결은 상위 작업의 별도 변경이다. `protocol-v07.json`의 `validation_handoff`와 `$defs.validation_receipt`를 읽어 같은 계약 값을 사용한다.

## API와 처리 범위

| API | 반환값과 책임 |
| --- | --- |
| `createValidationEnvelope(base, audit)` | 파일을 읽기만 하며 `{report_sha256, report}`를 만든다. 보고서는 계획·여섯 검토의 실제 audit 결과와 원본 해시를 포함한다. 누락·잘못된 JSON·불완전한 audit·모호한 배정은 명확한 예외로 중단한다. |
| `expectedValidationReceipt(envelope)` | 정확한 8개 필드의 확인값을 만든다. `null`은 `unavailable`이며 해시 `null`, ID 배열 빈값, 오류 `review_validation unavailable`이다. 정상 envelope는 자체 본문 해시와 기본 구조를 검사한다. |
| `validateValidationReceipt(summary, envelope)` | `{pass, errors, expected}`를 반환한다. 확인값의 누락·추가·타입·배열 순서, 금지된 자체 검사 필드, 실패·미제공 시 진행·구현 준비, 무효 coverage와 근거 채택을 검사한다. 잘못된 envelope는 `pass=false`, `expected=null`이다. |
| `validateEnvelope(envelope, base, audit)` | 같은 현재 파일과 전달받은 fresh audit로 보고서를 다시 만든 뒤 전체 구조·내용을 대조해 `{pass, errors}`를 반환한다. 오래된 sidecar의 자체 해시만으로 통과시키지 않는다. |

`report_sha256`은 객체 키를 재귀적으로 정렬하고 배열 순서를 보존한 canonical JSON의 UTF-8 바이트에 대한 SHA-256이다. `source_hashes`는 다음 23개 원본 파일의 바이트 해시이며 상대 경로 사전순으로 고정한다.

- `run-config.json`, `case-packet.json`
- `outputs/01-plan.json`과 여섯 `outputs/02-Cn.json`
- 위 일곱 단계의 `inputs/*.md`와 `payloads/*.json`

검토의 순서는 `run-config.roles` 순서이며, ID는 설정의 역할·기준 슬롯에 일치하는 계획 배정에서 얻는다. 원본 검토가 주장한 ID로 슬롯이나 보고서 ID를 덮어쓰지 않는다. 별도 사례 packet이 설정의 packet과 다르면 예외로 중단한다. Markdown 입력의 마지막 JSON 블록도 파싱 가능해야 한다.

계획 실패 또는 전역 finding ID·check ID 중복, 새 근거 금지 검사 실패는 모든 결과를 무효화한다. 개별 검토 실패는 해당 결과만 무효화한다. `all_questions_complete=false`는 전체 보고서를 `failed`로 두지만 형식상 유효한 부분 검토의 ID까지 무효화하지 않는다. 오류 순서는 계획, 설정 순서의 검토, 고정 순서의 `review_checks`이며 원래 각 오류 배열 순서를 보존한다.

현재 계약은 여섯 필수 역할로 고정되어 있어 무효 결과가 하나 이상이면 `review_completion=부분`을 요구한다. `validation_receipt.summary_status`는 항상 `not_yet_validated`이며 `extensions.validation`와 `extensions.format_validation`은 값이 false여도 금지한다.

## 시험과 결과

실제 파일을 읽는 작은 합성 fixture를 OS 임시 폴더에 매 시험 생성한다. 기존 실행·실험 출력은 읽지 않는다. 정리 시 임시 디렉터리의 실제 경로가 OS temp 바로 아래이고 지정 prefix를 갖는지 확인한다.

1. 구현 전에 66개 시험과 import 가능한 최소 stub을 작성했다.
2. RED: `handoff-red.txt` — 66개 중 62개 assertion 실패, 4개 통과, 종료 코드 1. import 오류나 구문 오류가 아닌 미구현 동작의 실패를 확인했다. 방어적 false만 반환하는 stub에서 네 미제공 거부 시험은 이미 통과했다.
3. 실제 구현 후 GREEN: `handoff-green.txt` — 66개 통과, 0개 실패, 종료 코드 0.
4. 모듈과 시험 파일에 대한 `node --check`도 각각 종료 코드 0으로 확인했다.

시험은 정상·실패 확인값, 잘못된 통과 주장, 오류·ID 누락, 타입·배열 순서, 조기 취합 통과 주장, 자체 검사 중복, 무효 coverage와 근거 채택, `null` 및 안전한 부분 검토, 자체 해시 위조와 재계산된 위조, 원본·입력·payload·packet·설정 변경, audit 상태 변경, 누락·잘못된 자료를 포함한다. 파일과 전달 audit가 변경되지 않는 것도 확인한다.

새 실행 폴더에서 재현하는 명령:

```powershell
node --test --test-reporter=tap handoff-validation.test.mjs
node --check handoff-validation.mjs
node --check handoff-validation.test.mjs
```

## 한계와 연결 전제

- `audit`는 호출자가 현재 파일을 대상으로 단계 검증기를 실제 실행해 얻은 결과여야 한다. 이 모듈은 검증기를 다시 호출하거나 모델을 실행하지 않으며 audit 생성자의 정직성을 자체 인증하지 않는다. `validateEnvelope`와 확인값 검사를 함께 사용해야 한다.
- 보고서의 SHA-256은 서명이나 신원 인증이 아니다. 파일·audit와의 fresh 대조가 필요한 이유다.
- 일반 optional 배정, 잘못된 계획에서 기대 배정 ID를 추측해 복구하는 기능은 범위 밖이다. 모호한 배정은 예외로 중단한다.
- 전체 출력 스키마, 정량 계산, 일반 참조, 원문 해석은 기존 단계 검증기 책임이다. 이 모듈은 임의 자연어의 의미, 근거의 현실 진실성, 모든 의미적 주장을 검증하지 않는다.
- 개발 시험 66개 통과는 실제 A/B 모델 출력의 성공이나 반복 안정성을 입증하지 않는다. 작성기·단계 검증기 연결 및 실제 실험 결과는 상위 작업에서 별도로 확인한다.
