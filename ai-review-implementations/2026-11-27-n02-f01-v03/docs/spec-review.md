# N02-F01-0.3 요구사항 검토

2026-11-27 · Asia/Seoul. 검토 대상은 새 후보와 12건 개발 재시험 준비 구현이다. 판정: **PASS — 검토 범위에서 미해결 명세 불일치 없음**. 실제 모델 출력의 의미 적합성이나 F01 전체 합격을 뜻하지 않는다. 검토자는 구현 코드를 변경하지 않았고 이 문서만 작성했다.

## 직접 확인한 근거

원본 `ai-review-evaluations/2026-11-27-n03-run-v01/basis/candidate`와 새 후보를 직접 비교했다. 새 후보의 계약 변경은 공통 규칙 읽기, 출력 형태 검사 공개, V05의 Ref 순서 및 필드 위치 비교, V06 최소 조건에 한정되어 있다. wire 구조와 버전 `F01-CONTRACT-0.3`, 기존 상태·권한·예산·질문 의존 규칙은 유지한다. `F01-RULES-0.4`, `F01-PROMPT-0.4`, `N02-F01-0.3` 표식을 확인했다.

| 요구사항 | 결과와 코드 근거 |
|---|---|
| C01은 제공된 목표·기대 결과의 충실성, C02는 알려진 조건 보존·중요 충돌 해소 | PASS. `candidate/basis/f01-rules-v04.json:19`와 `:23`, 실제 고정 프롬프트의 공통 문단이 같은 정의를 사용한다. 선택 미정 자체를 C01/C02 미충족으로 바꾸지 않는다. |
| C03의 명시적 산출물·완료 기준, C04의 남은 필수 미확인 | PASS. 공통 규칙 `:27`, `:31`; 검사기 `candidate/src/contract.mjs:239`가 최소 구조 조건을 추가하고 기존 C04/C06 및 ready 조건을 유지한다. |
| 구체적인 개인 작업은 자동화 단어 없이 지원 가능, 장소·막연한 정리는 unclear | PASS. 공통 규칙 `:6`; 없는 작업이나 목적을 만들지 말고 구체 장면을 묻도록 명시했다. 자연어 범위 판정을 자동 검사로 확정하지 않는다. |
| V05의 기존 critical 항목 보존, Ref 순서만 무시 | PASS. `candidate/src/contract.mjs:113`, `:231`. Ref 값을 정렬하지만 중복은 제거하지 않는다. 항목은 이전 summary 필드에서 찾는다. 문장·basis·critical·참조 구성·이동·삭제에는 변경 기록과 이전 항목의 모든 Ref에 없던 Ref가 필요하다. |
| unknown의 누락·해소·재분류 규칙 유지 | PASS. `candidate/src/contract.mjs:226`의 기존 로직이 유지된다. 새 테스트가 무근거 차단 해제와 open unknown 삭제를 거부한다. |
| D08의 혼합 근거 분리와 실제 사용자 확인 유지 | PASS. 실제 프롬프트 `:83`–`:89`와 V03 로직은 보존된다. 기존 근거 회귀 테스트도 통과했다. |
| 공유 JSON과 실제 프롬프트 연결 | PASS. `candidate/src/rules.mjs:12` 및 `tests/core-rules.test.mjs:144`. 고정 본문에 렌더 결과가 정확히 포함되는지 검사한다. |
| 기대 필드 비교와 의미 판단 분리 | PASS. `evaluation/expectations.mjs:43`은 scope/decision/next_action/all_completion_met/must_met/must_not_met를 독립 비교한다. 잘못된 정의·불완전 출력은 unavailable이다. semantic undetermined가 객관적 차이를 지우지 않으며 semantic_assessed=false를 유지한다. |
| 독립 12입력, 최대 3병렬, 무수리·무재시도, 실패·미실행 보존 | PASS. `evaluation/replay.mjs:21`, `:32`, `:50`, `:58`, `:82`. 각 건은 새 임시 폴더와 별도 App Server 호출을 사용한다. 전송 실패 후 아직 시작하지 않은 호출을 차단한다. 출력 형태 실패도 원바이트 그대로 남긴다. |
| 실행 전 고정·사전 검사, 채택/전달/handoff 없음 | PASS. `evaluation/replay.mjs:100`에서 고정 manifest, 프롬프트 해시, preflight, 환경 파일을 확인한다. 각 호출 직전 고정 자료를 다시 검증한다. 스냅샷 검증만 실행하며 실제 채택·전달·handoff는 0, 사용자 최종 의미 상태는 not_run으로 기록한다. |

검토자가 직접 다음 명령을 실행해 **144/144 통과, 실패 0**을 확인했다. 기존 102개, 핵심 규칙·기대값 37개, 재시험 하네스 5개다. 설치와 실제 모델 호출은 수행하지 않았다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test candidate/tests/*.test.mjs candidate/transport/*.test.mjs tests/core-rules.test.mjs tests/expectations.test.mjs tests/replay.test.mjs
```

`records/originals-before.json`의 1,672개 원본 파일을 다시 SHA-256으로 비교해 변경·누락 0개를 확인했다. 12개 새 입력은 각각 과거 요청의 base64 원바이트와 동일하다. private 자료의 과거 요청 해시·출력 해시·원래 checkpoint·자동 보고서·상태도 원본과 일치했다. 9건은 과거 V05 실패 입력이고, B04 3건은 request_id까지 완전히 같은 입력이다. 새 기대값의 차이는 모든 대상의 C01/C02 must_met 추가 및 B04의 C01 must_not_met 제거뿐이며, 변경 이유와 원래 기대값을 별도로 보존한다. 12개 입력과 이전 상태는 재시험과 같은 runtime 값의 **합성 검토 snapshot**을 넣은 입력 검증에서도 모두 통과했다. 이는 실제 런타임 관측을 대체하지 않는다.

## 검토 중 정정과 남은 경계

초기 `docs/development-replay-plan.md:14`의 “request_id만 다른” 설명은 실제 동일 바이트와 달랐다. 담당자가 “request_id를 포함한 입력 바이트 전체가 동일”로 정정했고 검토자가 다시 확인했다. 코드나 시험 기준을 바꿀 문제는 아니며 현재 미해결 사항이 아니다.

검토 시점에는 `records/preflight-acceptance.json`의 합성 프로토콜 점검이 passed이며 실제 모델 호출은 0이다. `records/execution-freeze.json`과 새 실제 실행 결과는 아직 생성 전이다. 검토·품질 확인을 마친 뒤 자료를 고정하고 실제 호출 전에 실행 진입점의 검사를 통과해야 한다. 이 문서는 실행 완료나 실제 모델의 12건 결과를 주장하지 않는다.

Ref 존재·출처 종류·새 값 및 구조적 보존만으로 근거가 실제 의미를 지지하는지 판정할 수 없다. C01/C02의 충실성, C03의 충분성, 지원 범위, 실제 사용자 확인, 질문의 적절성은 `docs/semantic-review-rules.md`에 따른 별도 대조가 필요하다. 사용자 최종 의미 판단은 **not_run**으로 남는다. 기존 문서 전체의 링크 감사는 이 독립 명세 검토 범위에서 제외했다.
