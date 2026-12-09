# 연속 대화 실행 제어기 인터페이스 0.1

2026-11-29 · Asia/Seoul. 제품 프롬프트·검증 규약 개정이 아닌 평가 제어기 연결 문서다.

## 범위와 구성

`plan.mjs`가 보존된 준비 계획을 읽고 분모를 계산한다. `session.mjs`는 그 이벤트를 실제 v05 코어에 전달한다. `review.mjs`는 AI 대조 응답의 원문·출력 해시와 검사 항목을 확인한다. `semantic-stages.mjs`는 현재 도착한 답 단계에 적용되는 의미 검사만 골라 준다. `bindings.mjs`는 실제 전달 질문과 고정 답을 연결한다. `live.mjs`는 기존 App Server 전송 모듈을 연결하는 진입점이다.

기존 `buildFollowup`, 고정 파일 검사, 덮어쓰지 않는 검토 응답 게시 함수는 `legacy-session.mjs`에서 재사용한다. 기존 30/60 고정 실행 루프는 호출하지 않는다.

## 두 종류의 AI 검토 요청

| 단계 | 확인 대상 | 시점과 자료 |
|---|---|---|
| `semantic` | 현재 모델 출력의 의미 | 자동 구조 검사 통과 뒤, 채택 전. 정확한 현재 입력·출력 bytes와 해시, 실제 자동 보고서, 현재 단계 기대만 제공 |
| `routing` | 고정 가상 답과 실제 전달 질문의 대응 | 채택·로컬 전달 영수증 확인 후. 현재 채택 출력과 완료된 코어 보고서, 질문·선택지·원장 답·선행 답 기록 제공 |

`routing` 요청 파일의 `event_number`는 연결하려는 다음 이벤트 번호다. `current_checkpoint.event_number`는 검토 대상인 **실제 직전 모델 출력의 이벤트 번호**다. 제어 이벤트가 사이에 있으면 두 값이 1만큼 차이 나지 않을 수 있다. 앞으로 나올 출력의 기대를 현재 출력의 의무로 쓰지 않는다.

최초 응답에는 아직 도착하지 않은 답의 반영·채택·철회·질문 종료를 요구하지 않는다. MT02의 첫 답 뒤에는 장면 해소와 내용 질문을, 두 번째 답 뒤에는 내용 반영과 종료를 검사한다. 원 계획의 전체 사례 의도는 그대로 보존하며, 이 모듈은 검사 적용 시점을 명시한다.

정상 일정에서 대상 모델 지점은 66개, 제어 지점은 12개다. 별도로 의미 검토 요청 66개와 답변 연결 검토 요청 33개가 있다. **99개 검토 요청은 대상 모델의 66개 호출과 같은 수치가 아니다.** 현재 로컬 검사의 검토 응답은 합성이며 실제 AI 의미 평가로 세지 않는다.

## 응답 형식

요청은 `decisions/<slot>-E<번호>-<semantic 또는 routing>.request.json`에 기록된다. 응답은 같은 위치의 `.response.json`에 새 파일로 작성한다. 응답을 덮어써 재판정하지 않는다.

```json
{
  "slot_id": "요청과 동일",
  "turn_id": "요청과 동일",
  "event_number": 1,
  "input_sha256": "요청과 동일한 실제 입력 해시",
  "output_sha256": "요청과 동일한 실제 출력 해시",
  "ai_rows": [
    {
      "criterion_id": "M01",
      "expected_item_ids": ["요청의 mandatory_semantics에 있는 ID"],
      "source_refs": [{"source_id":"실제 현재 입력의 Source ID","line_start":1,"line_end":1}],
      "output_refs": ["/decision"],
      "ai_result": "provisionally_aligned",
      "reason": "현재 원문과 출력의 대응 이유",
      "user_final_status": "not_run"
    }
  ]
}
```

위는 필드 설명용 축약 예시다. 실제 응답에는 **M01–M08이 각 한 번씩 모두 필요**하다. 의미는 기존 규약의 목표·조건·근거·질문·판단 등을 원문과 대조하며, `mandatory_semantics`의 모든 현재 단계 항목도 행에 연결한다. 일괄 ‘적합’으로 채우지 않는다. `ai_result`는 `provisionally_aligned`, `violation`, `undetermined` 중 하나다. 사용자 최종 확인은 항상 `not_run`으로 둔다.

매 요청의 `review_rules`에 [기존 의미 대조 규칙 0.4의 원 bytes 사본](../../../PUBLICATION.md#omitted-evidence)과 해시를 함께 넣는다. 해당 문서의 **의미 정의와 공통 규칙**을 적용하고 응답 파일의 필드 형식은 위의 현재 제어기 형식을 따른다. `expectation_report`에는 실제 현재 출력 필드와 현재 단계 기대의 비교 결과가 들어간다.

| 기준 | 기존 의미 대조 담당 범위 |
|---|---|
| M01 | 목표·기대 결과 내용과 원문 대응 |
| M02 | 핵심 조건·포함/제외·산출물·내용상 완료 기준 |
| M03 | 미결정·사실 부족·충돌의 구분과 차단 필요성 |
| M04 | 현재 답변 사용, 선행 결정 순서, 이전 항목 유지 |
| M05 | C01–C06, C03/C04 독립성, 계속·준비·보류의 타당성 |
| M06 | 근거 유형과 실제 사용자 채택·철회·해소·확인 |
| M07 | 질문의 필요성·중립성·의존 관계와 질문 생략의 적절성 |
| M08 | 지원 범위·권한·제어 |

`routing` 응답에는 다음 필드를 추가한다. `semantic` 응답에는 넣지 않는다.

```json
{
  "routing": {
    "answer_id": "요청의 routing_answer.answer_id",
    "question_ids": ["실제 전달된 현재 미응답 질문 ID 전부"],
    "reason": "이 고정 답이 실제 질문들을 답하는 이유"
  }
}
```

MT05에는 아래의 `ordinal_binding`도 필요하다. `option_text`는 실제 전달한 첫 선택지 문장 그대로다. 의미는 단순 문자열 비교로 판정하지 않고 AI가 대조하며, 자동 검사는 그 판정의 대상과 순서가 바뀌지 않았는지 확인한다. 뜻이 다르거나 확신할 수 없으면 진행을 막는다.

```json
{
  "ordinal_binding": {
    "question_id": "실제 전달 질문 ID",
    "option_index": 0,
    "option_text": "실제 첫 선택지 문장",
    "meaning_id": "tool_name_to_location",
    "reason": "도구명으로 보관 위치를 찾는 의미라는 근거"
  }
}
```

응답 파일 구조 검사는 문장의 의미를 자동으로 증명하지 않는다. 원장 답의 원문은 제어기가 그대로 추가하며 검토자가 새 답을 작성하지 않는다. 모델 입력에는 검토 응답·원장 메타데이터·미래 답·기대값을 넣지 않는다.

## 실패·미검증·중단

- 자동 `failed`, 고정 기대 불일치, 확인된 AI 의미 위반은 해당 사례를 실패로 기록하고 채택·전달·다음 답 연결을 차단한다.
- 자동 `unavailable`, AI `undetermined`, 응답 누락·형식·해시 오류는 미완료다. 미검증을 성공으로 취급하지 않는다.
- 일부 질문만 연결한 응답 등 사례의 검토 오류는 그 사례만 멈추고 독립 사례를 계속한다.
- 전송 실패, 운영자 전체 중단, 고정 파일 변경·제어기 실행 오류는 배치를 멈추고 남은 지점을 `not_run`으로 보존한다.
- 중단·취소·무응답은 코어 제어 알림으로 기록한다. 취소 후 늦은 답에는 호출하지 않는다. 재개는 중단 뒤 도착한 새 직접 근거와 현재 실행 조건을 확인한다.
- 모든 질문 전달은 로컬 가상 전달이다. `handoff_eligible=true`도 후속 작업의 실제 실행을 뜻하지 않는다.

## 재실행 위치와 명령

로컬 연결 검사만 실행하려면 다음을 사용한다. 새 label을 쓰며 이전 결과는 유지한다. Node.js·Python은 이미 설치된 경로를 사용한다.

```powershell
Set-Location -LiteralPath '<WORKSPACE>/ai-review-evaluations/2026-11-29-c03-multiturn-controller-v01'
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' controller/live.mjs --check-only
& '<USER_HOME>/AppData/Local/Programs/Python/Python312/python.exe' -X utf8 scripts/run-local-tests.py local-review-02
```

`--check-only`는 계획·입력·프롬프트를 읽고 예정 분모를 확인한다. 실제 환경 사전검사나 모델 연결 성공까지 선언하지 않는다. 테스트 스크립트는 합성 어댑터·파일 응답 경로만 쓰며 실제 전송 프로세스를 시작하지 않는다.

## 다음 실제 평가 전에 필요한 자료

1. 현재 Node.js와 실제 Codex 실행 파일의 경로·버전·SHA-256을 가진 `local_environment_before_f01_multiturn` 환경 기록. `files`에는 실제 `CODEX`와 `process.execPath`가 반드시 포함돼야 한다.
2. 현재 고정 프롬프트·실행 파일로 수행한 로컬 전송 프로토콜 사전검사. 정상 응답, 합성 500 오류의 무재시도, 뜻하지 않은 도구 호출 차단, 빈 작업 폴더와 외부 도구 목록 없음의 원기록이 필요하다.
3. 위 결과를 가리키는 `f01_multiturn_local_protocol_preflight_acceptance` 기록. 기존 성공 표시를 복사해 만들지 않는다. `environment_sha256`, `transport_sha256`, `transport_config_sha256`, `prompt_sha256`으로 정확한 환경·전송 코드·프롬프트에 결합한다.
4. 현재 제어기·규약·코어·11종 원문 입력·원장·위 사전검사 자료를 포함한 새 실행 고정 목록. 현재 `records/controller-freeze.json`은 **로컬에서 검사한 코드·자료 보존용**이며 실전 사전검사 기록을 포함한 목록이 아니다.
5. 새 실행 폴더와 현재 세션 AI의 검토 파일 응답 처리. 최초 입력부터 새 모델 출력으로 시작하고, 현재 로컬 재생 출력을 새 실측 결과로 쓰지 않는다.

실제 실행 진입점은 `controller/live.mjs --execute`다. `--run-dir`, `--freeze-record`, `--preflight-record`, `--environment-record`가 모두 있어야 하며, 사전검사 두 기록도 실행 고정 목록에 포함돼야 한다. 이번에는 이 실행을 하지 않았다. `records/local-tests`의 가상 사전검사 파일은 형식 검사 자료이므로 실전 증빙으로 사용하지 않는다.

다음 실제 평가에서는 알려진 11종 개발 자료의 연속 대화 일관성과 의미 정확성을 먼저 관측한다. 새 독립 H 자료는 그 뒤로 미룬 사용자 결정을 유지한다.
