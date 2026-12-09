# N03 결과 보고 생성기 검토

2026-11-27 · Asia/Seoul

**최종 판정: PASS.** R01–R04는 수정 후 집중 재검증에서 해소됐으며 검토 범위에서 미해결 문제를 발견하지 않았다. 범위는 새 `analysis/build_accuracy_report.py`이며 동결된 평가 제어기와는 별도다. 진행 중인 실제 batch에 생성기를 실행하지 않았고 최종 보고서나 가상 최종 보고서를 만들지 않았다. 실제 F01 호출 0회, 평가 원본·동결 파일 변경 0개다. 전체 완료 batch의 최종 렌더링을 수행했다는 판정은 아니다.

## R01 — 검토 유효성을 slot의 마지막 종료 사유에서 추정함: 해소

**Important.** 초기 `build_accuracy_report.py:81–89`는 마지막 turn의 slot 사유가 `invalid_review_response`일 때만 해당 AI 응답을 제외한다. 그러나 고정 제어기는 잘못된 검토와 취소가 겹치면 `batch_aborted`, 자동 검사 실패가 겹치면 `automatic_validation_failed`를 먼저 기록할 수 있다. 따라서 제어기가 거부한 JSON 응답을 생성기가 유효하다고 다시 취급한다.

실제 분기 코드만 메모리에서 실행해 다음을 확인했다. `main()`과 파일 쓰기는 실행하지 않았다.

| 입력 경계 | 관측 결과 |
|---|---|
| `batch_aborted` + 잘못된 `output_sha256` 응답 | `AssertionError`로 보고 생성 중단 |
| `automatic_validation_failed` + 미도착 Source를 참조하는 AI 행 | `valid=true`, 8개 행 사용 |

두 번째 응답을 실제 고정 `validateReviewResponse`에 넣으면 `Invalid source reference.`로 거부됐다. 생성기는 이 행을 `criterion_counts`에 포함해 제어기가 승인하지 않은 의미 근거를 보고할 수 있다.

각 turn의 보존된 `ai-review-decision`과 정확한 응답 snapshot SHA·slot/turn/output 결합을 사용해 응답이 실제 구조 검증을 통과했는지 확인해야 한다. slot 종료 사유와 분리해야 하며, 나중 turn의 잘못된 검토 때문에 앞선 정상 turn을 제외해서도 안 된다. 유효하지 않은 검토는 `unavailable`로 표시하고 알려진 모델 위반으로 새로 만들지 않는다.

## 추가 확인 사항

- **R02 — 근거 결합 보강: 해소.** 초기 `:67–68`은 실제 입력·출력 파일 SHA를 확인하지만 `:92`의 표시용 decision/scope는 검증하지 않은 `request['output']`을 사용했다. 이는 실제 데이터의 불일치를 발견했다는 뜻이 아니라 다른 request와 raw의 조합을 검출하지 못한 공백이었다. 수정본은 원출력을 직접 파싱하고 request의 신원·SHA·base64·parsed 입력/출력과 결합한다.
- **R03 — Minor 표시 오류: 해소.** 초기 `:123`의 빈 `output_refs`를 `출력 부재`로 표현하면, 참조가 없다는 사실을 출력 내용이 없다는 판단으로 바꿨다. 수정본 `:141`은 `출력 참조 없음`을 사용한다.

## 집중 재검증과 R04

수정본 SHA-256 `19f499cfad0331e82e304daa1ff57d8de6e1d3685c9b346a8e5386c80f2ff955`의 실제 코드 구간만 메모리에서 실행했다. `main()`과 파일 쓰기는 실행하지 않았다.

| 검사 | 결과 |
|---|---|
| 취소 + 거부된 bad-hash 응답 | valid=false, 행 0개, 예외 없음 |
| 자동 실패 + 거부된 미래 Source 참조 | valid=false, 행 0개 |
| 앞선 정상 검토 뒤 마지막 검토 거부 | 앞선 turn의 행 8개 유지, 마지막 turn은 행 0개 |
| snapshot SHA 불일치 | 행 0개 |
| 원래 request와 원입출력 | 결합 검사 통과 |
| request.output 또는 request.input의 Source만 변경한 복제 객체 | 결합 검사에서 거부 |

따라서 R01–R03은 해소됐다. 유효성은 `:98–101`에서 해당 turn의 `ai-review-decision`과 snapshot SHA·응답 내용에 결합되며 slot 종료 사유를 사용하지 않는다.

**R04 — Important, 해소.** 중간 수정본 `19f499cf…`는 형식 실패로 이미 기록된 원출력도 보고할 수 있어야 하지만, `:125`의 `output.get('decision', {}).get('status')`가 raw `{"decision":null}` 또는 `{"decision":[]}`에서 `AttributeError`를 냈다. 당시 raw 파서 `:75`의 Python `json.loads`는 비표준 `NaN`을 허용하지만 controller의 JSON.parse는 이를 거부하므로, raw `NaN`은 `request.output=null`과 `:89`에서 불일치해 `AssertionError`가 났다. 세 경우 모두 실제 코드 구간의 메모리 실행으로 확인했다. 실제 평가에서 이런 출력이 이미 발생했다는 주장은 아니다.

표시 전에 decision의 자료형을 확인하고, 형식 실패 출력의 파싱 결과는 고정 controller와 모순되지 않게 처리해야 한다. 원문의 SHA·base64 결합은 유지하되, 서로 다른 언어의 JSON 숫자 처리나 초기 UTF-8 BOM 처리 차이를 원본 손상으로 오인하지 않아야 한다. 이 수정은 보고 보조 코드에만 필요하며 원출력·자동 검사·기존 판정을 변경할 이유가 없다.

최종 수정본의 `parse_like_controller`(`:15–19`)는 현재 설치된 같은 Node 실행 파일에 정적인 파서 코드를 인자로 주고 원출력 바이트를 표준 입력으로 전달한다. `TextDecoder`의 fatal UTF-8 해독, `JSON.parse`, `JSON.stringify`를 사용해 고정 controller가 요청 기록을 직렬화한 결과와 일치시킨다. 원문을 코드로 평가하거나 shell·모델·네트워크를 호출하지 않는다. 기존 SHA·base64·신원 검사도 유지된다. `:135–136`은 decision이 객체일 때만 상태를 읽고, 파싱 실패와 필드 형태 오류를 구별한다. `:125`의 `raw_json_parse_ok`로 JSON null의 정상 파싱과 파싱 실패도 구별된다.

실제 최종 보조 함수와 실제 표시 코드 두 줄을 파일 쓰기 없이 실행해 **12/12 통과, exit 0**을 확인했다.

| 경계 사례 | 확인 결과 |
|---|---|
| `decision: null`, 배열, 문자열 | JSON 파싱은 성공하고 형태 오류로 표시, 예외 없음 |
| `NaN`, `Infinity`, `-Infinity` | 파싱 실패, value null, 파싱 불가 표시 |
| 처음의 UTF-8 BOM | controller와 같이 제거 후 정상 파싱 |
| `9007199254740993` | JS Number의 `9007199254740992`와 일치 |
| `1e400` | JSON 파싱 성공 뒤 기록 직렬화 값 null과 일치 |
| 정상 JSON `null` | 파싱 성공으로 기록하고 형태 오류로 표시 |
| 잘못된 UTF-8, 미완성 JSON | 파싱 실패로 표시, 예외 없음 |

최종 검토 파일 SHA-256은 `25633ac15660e2293882d3c654826095642bc16639132700be0686ad31c4ba90`이다. R01–R03의 앞선 재검증 결과와 함께 최종 PASS로 갱신한다. 위 검사는 `main()`을 호출하지 않았으며 실제/가상 최종 보고서를 생성하지 않았다.

## 문제를 발견하지 않은 경로와 범위

정상적인 고정 제어기 summary에서 30개 슬롯 순서를 유지하고, passed/failed/incomplete/not_run 상태를 복사하며 passed=0을 확인한다. 원응답 없는 turn은 관측에 추가하지 않고 전송 실패의 usage는 포함한다. 관측 개수는 summary의 observed와 대조하고 미도착 checkpoint를 유지한다. 60개 분모의 값은 summary/manifest의 기존 신뢰에 의존하며 생성기가 새로운 관측을 만들지 않는다.

`known_failure_observations`는 자동 failed 또는 실제 `known_semantic_violation`만 세므로 unavailable를 실패로 바꾸지 않는다. 수정 후 이전 정상 turn과 마지막 거부된 turn의 구별도 집중 재검증으로 확인했다.

input/cached/output/total 토큰은 필드별로 합산한다. cached 값을 total에 다시 더하지 않으며 미측정 항목이 있으면 complete_total은 null이다. 금액·제공사 내부 호출 수는 null과 사유를 남긴다. adapter 소요 시간 필드를 `observed_adapter_elapsed_ms`로 이름 바꾼 것도 실제 측정 범위와 일치한다. JSON/Markdown을 배타 생성하고 각 관측의 입력·원출력·검사·응답 링크를 제공하는 구조다.

Python AST 문법 검사는 통과했다. 초기 검사 지문은 `5f5cfae2c94179e731ded92891dd345949ab163fee079cc16e7b24b71942c4e0`이다. 원래 합성 재현의 복사본을 읽고 응답의 복제 객체만 메모리에서 변경했으며, 저장된 관측이나 보고서를 수정하지 않았다. 전체 최종 렌더링과 실제 완료 batch 대조는 아직 수행하지 않았다.
