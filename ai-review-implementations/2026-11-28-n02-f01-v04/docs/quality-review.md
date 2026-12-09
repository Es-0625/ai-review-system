# C03 A안 구현 품질 검토

2026-11-28 · Asia/Seoul · 독립 코드 품질 검토. 대상: N02-F01-0.4 / F01-RULES-0.5 / F01-PROMPT-0.5 / F01-CONTRACT-0.3.

**판정: 현재 요청한 별도 폴더의 로컬 구현·검사 범위에서 준비 완료다. 수정이 필요한 Critical·Important·Minor 결함을 발견하지 못했다.** 실제 모델 품질이나 운영 준비 완료를 판정한 것은 아니다. 명세 검토 결과를 참고하되, 실제 변경 파일과 이전 v03 파일의 차이, 오류 경로, 합성 검사 및 현재 준비 자료를 직접 확인했다. 제품 코드·기획 원본은 수정하지 않았다.

## 확인한 품질 근거

| 항목 | 검토 결과 |
|---|---|
| 변경 범위와 기존 동작 | `candidate/src/contract.mjs:237`의 V06 루프 변경은 공유 최소 조건과 C03 자기 open blocking 연결 검사에 한정된다. 기존 V02/V03/V05, C04/C06, ready와 runtime 검사를 바꾸지 않았다. 중복 완료 ID는 기존 V06에서 별도로 실패하므로 새 `find` 사용이 전체 통과로 이어지지 않는다. |
| 정확 비교와 오류 구분 | `evaluation/expectations.mjs:14`의 정의 검사는 출력 없이 실행되며 비객체·미지 ID/상태·상호 모순을 거부한다. `:58`의 비교기는 유효한 상태 불일치를 failed로, 잘못된 정의·출력을 unavailable로 유지한다. 모델의 `undetermined`와 별도 의미 판단 상태를 섞지 않고 semantic을 복사해 보존한다. |
| 전체 사전 검사 | `evaluation/replay.mjs:102`의 전체 checkpoint 검사와 배타적 보고서 쓰기가 `:132`에서 worker 시작보다 먼저 수행된다. 마지막 자료 오류, 누락·읽기·파싱 오류, 보고서 쓰기 충돌은 모두 모델 시작 0으로 끝난다. worker 안의 재검사와 호출 직전 무결성 검사도 유지된다. |
| 중단·기록·원출력 보존 | `evaluation/replay.mjs:129`의 기존 실행 폴더 거부와 `wx` 쓰기를 유지한다. 기록 실패는 새 호출을 중단하고 `:210`의 `Promise.allSettled`로 시작된 작업을 기다린다. 원출력 bytes, 기록 실패용 별도 근거, 미실행 수를 보존한다. 합성 transport·기록 충돌·interrupt 검사에서 재시도·상태 채택·질문 전달·후속 실행이 발생하지 않았다. |
| 공유 문구 연결 | 공통 JSON의 C03 정의와 보조 규칙을 실제 대상 프롬프트·평가자 본문에 연결했다. 이전 C01/C02/C04–C06·범위·V05 정의를 보존하며 모델 입력과 private 기대값을 분리한다. 현재 고정 지침은 보관된 전체 회귀 실행의 소스 해시와 일치한다. |
| 시험의 독립성 | C03 계획 fixture는 사례 ID 배열을 매번 복사한다. 각 시험은 독립 임시 폴더·상태를 사용하며 의도적인 mutation이 다음 시험의 기대값으로 전파되지 않는다. 새 검사는 S04 정상 조합, 잘못된 Ref의 V02/V03 실패, 정확 상태의 양방향 불일치, 중단과 기록 실패 등 실제 관측 동작을 확인한다. |

Critical: 없음. Important: 없음. Minor: 없음. 위 결과는 읽고 검사한 현재 로컬 산출물에 관한 결론이며, 모든 가능한 입력에 결함이 없다는 보증은 아니다.

## 직접 수행한 검증

작업 위치는 이 후보 폴더다. 설치·Git·Codex CLI·실제 모델 서비스·live 실행 진입부는 호출하지 않았다.

```powershell
python -X utf8 scripts/run-local-tests.py quality-review-01 tests/c03-contract.test.mjs tests/c03-expectations.test.mjs tests/c03-replay-plan.test.mjs tests/replay.test.mjs
python -X utf8 records/local-tests/quality-review-audit-01/audit.py
```

| 근거 | 실제 결과 |
|---|---|
| [추가 합성 검사](../../../PUBLICATION.md#omitted-evidence) | **64/64 통과**, 실패·취소·건너뜀 0, 종료 코드 0. [실행 명령·52개 소스 스냅샷](../../../PUBLICATION.md#omitted-evidence), [원시 TAP](../../../PUBLICATION.md#omitted-evidence), stderr를 별도 고유 폴더에 보존했다. |
| [독립 파일·준비 자료 감사](../../../PUBLICATION.md#omitted-evidence) | 현재 12개 private checkpoint의 C01/C02/C03/C04·scope·decision·next_action·전체 충족·must 목록을 기획 표와 직접 대조했다. 질문 사례의 C05/C06을 추가로 고정하지 않았다. 원문 25개 Source 블록의 본문·행·출처 해시·발언 유형이 일치한다. |
| [순수 준비 검사](../../../PUBLICATION.md#omitted-evidence) | `inspectC03Plan`을 직접 가져와 실행했다. 36행 passed, model_started=0, observed_outputs=0, not_run=36. [명령 기록](../../../PUBLICATION.md#omitted-evidence)을 보존했다. |
| 보관된 전체 회귀와 현재 코드 연결 | c03-full-green-01의 TAP 집계와 result.json은 모두 **204/204 통과**다. 그 실행의 52개 소스·고정 지침 스냅샷과 현재 파일 해시가 모두 일치한다. 전체 회귀를 중복 실행하지 않았으며 64개 검사를 더해 별개의 총 검사 수로 보고하지 않는다. |
| 원본 보존·현재 실행 상태 | 원본 목록의 **2,029개 파일**이 모두 원래 해시와 일치한다. 현재 계획은 not_authorized/local_validation_only이며 후보 루트에 execution, execution-freeze, preflight-acceptance, live 환경 기록이 없다. |

## 공개 함수의 전제와 비차단 한계

`completion_results`가 선택 사항인 것은 기존 checkpoint와의 호환 계약이다. 이를 생략하거나 비워도 통과하는 일반 비교기를 결함으로 보지 않았다. 대신 이번 고정 C03 자료 12개에는 필요한 정확 상태가 실제로 들어 있고 기획 표와 일치함을 별도 감사로 확인했다. C03 기대 분포 met 18 / not_met 15 / undetermined 3은 준비 값이며 관측된 모델 결과가 아니다. `inspectC03Plan`은 구조·일정·입력·최초 상태·정의 검사를 담당하므로 그것만으로 기획 표의 정답이나 자연어 의미를 검증했다고 해석하지 않는다.

`replaySnapshots`는 주입된 `model`과 `verify` 함수를 사용하는 실행 도우미다. 이 함수에 합성 함수를 넣어 호출할 수 있다는 사실은 실제 실행 승인 증거가 아니다. 실제 CLI 경로는 `evaluation/replay.mjs:242`에서 승인 가드를 먼저 거치고 C03 준비·프롬프트/일정 결합·동결·환경을 확인한다. 승인 자료의 문자열과 해시를 검사하는 코드가 진짜 사람의 승인 여부까지 입증하지 않는다는 한계도 문서와 일치한다. 현재 실제 실행은 승인되지 않았다.

빈 배열·직접 연결된 차단 항목·Ref 존재 검사로는 자연어의 충분성, 누락된 관련 미확인, 문맥과 무관한 실제 Ref를 판별할 수 없다. 실제 36개 출력, 54개 의미 검토 단위, 사용자 최종 의미 확인, 같은 입력 3회 판단 일관성, 질문 전달과 상태 채택을 잇는 전체 대화는 미실행이다. 이 한계는 이번 로컬 구현 완료를 막는 결함이 아니며 이후 해당 작업이 요청될 때 별도로 검증해야 한다.

추가 제품 코드 수정이나 추가 시험은 이 검토에서 요구하지 않는다. 최종 문서 갱신 뒤 부모 작업에서 원본 보존과 로컬 산출물 목록을 고정하면 된다.
