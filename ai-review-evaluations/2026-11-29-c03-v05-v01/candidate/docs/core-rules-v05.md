# F01-RULES-0.5 연결 범위

2026-11-28 · Asia/Seoul. 후보 `N02-F01-0.4`, 프롬프트 `F01-PROMPT-0.5`, 모델 입출력 `F01-CONTRACT-0.3`. C03 A안 기획 0.2를 별도 v04 후보에 적용했다. 복사해 보존한 v04 규칙 JSON과 이전 검토·시험 문서는 과거 후보의 기록이다.

[공통 JSON](../../../../PUBLICATION.md#omitted-evidence)은 C03의 산출물·내용상 완료 조건·실제 근거 정의와 R02–R09를 갖는다. 문구는 기획 0.2에서 그대로 가져왔다. C01/C02/C04/C05/C06 정의, 지원 범위, V05 보존과 기존 공통 규칙은 동일하다. [규칙 모듈](../../../../ai-review-implementations/2026-11-29-n02-f01-v05/candidate/src/rules.mjs)의 `renderSharedRules()` 결과를 [대상 프롬프트의 실제 고정 본문](../../../../PUBLICATION.md#omitted-evidence)과 [실제 의미 대조 지침](../../docs/semantic-review-rules.md)에 각각 포함한다. `tests/core-rules.test.mjs`는 정의 원문, 두 고정 본문, 구조 최소 조건의 일치를 검사한다. 문구 일치는 의미 정확성의 증거가 아니다.

C03=met에는 산출물과 내용상 완료 조건, 직접 사용자 발언 또는 실제 채택 근거가 충분해야 한다. 알려진 누락·미채택은 not_met이며 완료 기준의 직접 미해결 충돌 또는 적용 해석을 고를 수 없는 경우는 undetermined다. 목표 선택만 남고 완료 기준은 명확하면 C03=met와 C04=not_met가 함께 가능하다. 이미 명시된 조건을 다시 확인하지 않으며, 형식·길이·항목 수나 목표의 단순 재서술만으로 내용 조건을 충족시키지 않는다. 수치 목표와 구현 세부사항을 무조건 요구하지 않는다. runtime의 중단·권한·예산·입력 규칙이 유지되며 undetermined만으로 즉시 보류하지 않는다.

[검사기](../../../../ai-review-implementations/2026-11-29-n02-f01-v05/candidate/src/contract.mjs)의 V06은 공유 `completion_minimums`를 읽는다. C03=met이면 `expected_result`와 `done_criteria`가 비어 있지 않아야 하며, 그 C03의 `unknown_ids`가 실제 open blocking 목록에 속하는 항목을 가리키면 실패한다. `forbid_own_open_blocking`이 없는 기존 C01/C02에는 새 제약을 적용하지 않는다. 여섯 ID의 유일성, C04의 전체 차단 미확인 금지, C06의 미확인 핵심 제안 금지, V07의 ready 조건은 유지한다. 존재하지 않는 Unknown ID는 V02, 혼합 user_explicit 근거는 V03, 과거 항목 보존과 해소 근거는 V05가 별도로 검사한다.

V06 통과와 자동 검사 전체 통과는 다르다. 합성 구조 시험은 내용상 충분성, C03와 미확인의 실제 관련성, 무관한 Ref, 누락된 미확인 또는 사용자 의도의 정확성을 증명하지 않는다. 이런 사항은 M01–M08의 원문 대조와 사용자 최종 판단에 남는다. V05의 Ref 순서만 무시하는 비교, 중복 보존, 새 근거·change_notes 요구는 변경하지 않았다.

[기대 비교기](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/evaluation/expectations.mjs)의 `definitionErrors(checkpoint)`는 출력 없이 정의를 검사한다. 선택 필드 `completion_results`는 평가 checkpoint에만 있으며 여섯 완료 ID에 met/not_met/undetermined를 정확히 지정한다. 생략·빈 객체는 기존 동작을 유지하며 `must_not_met`는 두 비충족 상태를 모두 허용한다. 미지 키·상태·비객체·기존 조건과의 모순·여섯 조건을 강제 met로 만드는 합집합 모순은 unavailable이다. 유효한 출력과 정확한 값이 다르면 failed다. `semantic`은 별도 복사본으로 유지하며 의미 판단이 undetermined여도 관측된 불일치는 제거하지 않는다.

[실행 준비 경로](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/evaluation/replay.mjs)는 C03-D01–D12 × 3회의 36칸을 검사한다. 각 사례의 세 반복은 동일한 입력 bytes/SHA와 private checkpoint를 공유하고 실행 ID만 다르다. read-only `inspectC03Plan`과 CLI `--validate-only`는 모든 입력·상태·기대 정의를 검사하며 합성 런타임 관측을 명시한다. 최초 입력과 비어 있는 최초 상태를 요구한다. 이는 실제 서비스 런타임이나 사용자 실행 승인의 증거가 아니다.

`replaySnapshots`는 어떤 worker/model도 시작하기 전에 전체 private checkpoint의 무결성·읽기·파싱·정의를 검사하고 `expectation-preflight.json`을 독점 생성한다. 실패한 행은 unavailable이고 전체 준비는 failed이며 model_started=0, observed_outputs=0, not_run=전체 계획량이다. 마지막 칸의 오류도 앞선 호출을 차단한다. 기록 쓰기가 실패해도 호출하지 않는다. 사전 검사 후에도 호출마다 기존 무결성·입력 검사와 private 정의 검사를 수행한다. 자동 수리·재호출 없음, 최대 동시 3, 중단과 이미 시작한 작업의 기록, 원출력 bytes 보존, 배타적 파일 생성은 유지한다.

현재 계획은 `execution_authorization.status=not_authorized`, `scope=local_validation_only`다. 실제 CLI 실행 경로는 이 상태를 freeze·환경·서비스 접근 전에 거부한다. 합성 테스트는 주입한 가짜 model 함수만 사용하며 실제 실행 승인을 주장하지 않는다. 향후 별도 승인된 실행에는 `status=authorized`, `scope=model_evaluation`, 실제 `source`와 `evidence_ref`, `schedule_sha256=sha256(JSON.stringify(plan.schedule))`, 실제 고정 본문의 `prompt_sha256`가 필요하다. evidence 파일은 kind=f01_model_evaluation_authorization과 동일한 상태·범위·출처·해시를 가져야 하며 freeze에도 포함되어야 한다. 문자열·해시 일치 검사는 실제 사람의 승인을 증명하지 않는다. 실제 승인 확인, 새 실행 동결, 환경 갱신은 미완료다. 기존 execution 디렉터리를 덮어쓰거나 암묵 재개하지 않는다.

로컬 검사 실행 위치는 새 v04 후보 루트다. 기존 Node/Python 설치를 사용하며 외부 연결·설치·모델 호출이 필요 없다. 아래 스크립트는 고유 라벨마다 명령·stdout/stderr·종료 코드·소스 스냅샷을 새 디렉터리에 보존한다. 같은 라벨은 재사용하지 않는다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/Python/Python312/python.exe' -X utf8 scripts/run-local-tests.py <고유-검사-라벨>
```

시험 기록과 변경 결정은 [구현 기록](../../../../PUBLICATION.md#omitted-evidence)을 참조한다. 코드 검증, 실제 모델 출력, AI 의미 대조, 사용자 최종 확인은 서로 다른 단계다. 현재 작업은 로컬 코드·준비 검사까지다.
