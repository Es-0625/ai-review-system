# C03 A안 구현 명세 검토

2026-11-28 · Asia/Seoul · 독립 코드 검토. 대상: N02-F01-0.4 / F01-RULES-0.5 / F01-PROMPT-0.5 / F01-CONTRACT-0.3.

검토한 구현·합성 자료·로컬 검사 범위에서 **수정이 필요한 명세 위반을 발견하지 못했다**. 기획 0.2의 C03 적용 명세와 평가 기획을 읽고, 이전 v03 코드와 현재 파일을 직접 대조했다. 이 결론은 실제 F01 출력이나 자연어 판단 정확성에 대한 합격 판정이 아니다. 최종 README·결과 문서는 부모 작업에서 작성할 예정이므로 이 검토의 코드 결함 판정에서 제외했다.

| 검토 항목 | 확인 결과와 근거 |
|---|---|
| C03 A 정책·버전·공유 문구 | [공통 규칙](../../../PUBLICATION.md#omitted-evidence)의 C03 정의와 R02–R09가 기획 명세의 첫 두 text 블록과 일치한다. [실제 고정 프롬프트](../../../PUBLICATION.md#omitted-evidence) 129–143행과 [평가자 지시문](semantic-review-rules.md) 32–68행이 같은 렌더 결과를 한 번씩 포함한다. 산출물·내용상 조건·실제 근거, 누락과 충돌의 구분, C03 met/C04 not_met 병존, 불필요한 재질문·수치 기준 금지가 유지된다. |
| 기존 의미·wire 보존 | 공통 JSON의 변경은 버전, C03 정의, C03 보조 규칙 추가, C03 최소 조건에 한정된다. C01/C02/C04–C06, 지원 범위, V05 보존 규칙은 v04 JSON과 같다. [contract.mjs](../candidate/src/contract.mjs) 변경은 239–244행의 V06 최소 조건 루프뿐이며 기존 wire 형식·runtime·V02/V03/V05·C04/C06·ready 검사와 workflow/transport 구현은 보존됐다. |
| V06와 S01–S10 | C03 met에 expected_result와 done_criteria가 모두 필요하며, 자기 unknown_ids에 연결된 open blocking만 추가로 금지한다. unrelated goal, resolved, nonblocking, nonmet 빈 배열, 없는 ID, 혼합 출처, 여섯 ID 중복/누락을 [합성 검사](../tests/c03-contract.test.mjs)에서 담당 검사별로 확인한다. 없는 ID는 V02, 혼합 근거는 V03 결과와 구분한다. |
| 정확한 기대 상태와 정의 검사 | [expectations.mjs](../../2026-12-01-f01-resume-v02/evaluation/expectations.mjs) 14–50행의 독립 definitionErrors가 선택 필드 completion_results의 타입·키·상태와 네 교차 모순을 검사한다. 59–83행 비교는 유효한 불일치를 failed, 잘못된 정의/출력은 unavailable로 남긴다. 기존 must_not_met의 not_met/undetermined 허용과 별도 semantic 복사·semantic_assessed=false를 보존한다. [E01–E08 검사](../../2026-12-01-f01-resume-v02/tests/c03-expectations.test.mjs)가 두 비충족 상태의 양방향 불일치와 오류 경로를 포함한다. |
| 전체 사전 검사·기록 실패 차단 | [replay.mjs](../evaluation/replay.mjs) 102–132행은 모든 checkpoint 정의를 검사하고 배타적으로 expectation-preflight.json을 쓰기 전에는 worker를 시작하지 않는다. 마지막 슬롯 오류, 누락·파싱·읽기 오류, 보고서 쓰기 충돌은 모두 0호출이다. 143–162행의 입력 해시·검증·호출 전 동결 검사를 유지한다. [P01/P02와 오류 경로 검사](../tests/replay.test.mjs)에서 확인했으며 원출력 bytes·중단 후 drain·기록 실패 보존·재시도/채택/전달/후속 실행 0도 유지된다. |
| 일정·최초 상태·읽기 전용 준비 | [replay.mjs](../evaluation/replay.mjs) 25–79행은 C03-D01–D12, 각 3회, 36칸, attempts=1, 정해진 replay/request/turn ID와 사례 내 동일 input/private/SHA 결합을 검사한다. 모든 입력과 private checkpoint를 실제로 읽어 Source 형식·종류·가상 최초 입력·상태를 검사하고, revision=0이어도 accepted_output이 있으면 거부한다. |
| 실행 권한·동결·가상 출처 | [현재 계획](../data/replay-plan.json) 22–26행은 not_authorized/local_validation_only다. [실행 진입부](../evaluation/replay.mjs) 241–266행은 서비스 접근 전에 이 상태를 거부한다. 미래 승인 자료는 출처·evidence_ref·일정/실제 프롬프트 해시를 결합하며, 가드 자체가 진짜 사람의 승인을 증명하지 않는다고 명시한다. v05 규칙·실제 평가자 지침·입력/private 자료가 필수 동결 경로에 포함되고, 독점 실행 폴더와 가상 최초 상태 출처가 유지된다. 이번 후보 루트에는 새 실행 폴더, 실제 평가 승인 자료, execution-freeze, preflight-acceptance, live 환경 기록이 없다. |
| 평가자 지침·판정 층 분리 | 기존 M01–M08과 출력 필드는 보존됐고, 평가 기획의 유일한 text 블록을 실제 평가자 지시문에 그대로 추가했다. 실제 automatic_report/expectation_report, AI 잠정 의미 판정, user_final_status=not_run을 구분한다. 대상 모델 고정 프롬프트에 사례 정답이나 completion_results를 넣지 않았다. |

직접 수행한 검증은 다음과 같다. 작업 위치는 이 후보 폴더이며 설치·Git·실제 모델 서비스 호출은 하지 않았다.

```powershell
python scripts/run-local-tests.py spec-review-01 tests/c03-contract.test.mjs tests/c03-expectations.test.mjs tests/c03-replay-plan.test.mjs tests/core-rules.test.mjs tests/replay.test.mjs
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' evaluation/replay.mjs --validate-only
```

첫 명령은 **90/90 통과**, 실패·취소·건너뜀 0, 종료 코드 0이다. [호출과 소스 스냅샷](../../../PUBLICATION.md#omitted-evidence), [원시 TAP 로그](../../../PUBLICATION.md#omitted-evidence), [결과](../../../PUBLICATION.md#omitted-evidence)를 새 폴더에 보존했다. replay 검사는 주입한 합성 함수만 사용한다. 둘째 명령은 실제 준비 자료 36행 모두 passed, model_started=0, observed_outputs=0, not_run=36을 반환했다.

별도 읽기 전용 대조에서 12개 입력의 **25개 Source 블록**을 원본 MD 행과 본문 해시까지 확인했고, 12개 private checkpoint를 기획의 기대값 표와 대조했다. 36칸의 C03 기대 분포는 met 18 / not_met 15 / undetermined 3이며 질문 사례의 C05/C06을 추가로 고정하지 않았다. 사례별 세 반복은 동일 입력 파일·입력 해시·private 파일을 공유한다. 생성 기록의 입력·private·계획·원문 해시도 일치한다. 이는 준비된 기대값이지 관측된 모델 결과가 아니다.

[원본 목록](../../../PUBLICATION.md#omitted-evidence)의 **2,029개 파일**에서 변경·누락이 없고 보호 폴더에 새 파일도 없었다. 보관된 각 로컬 실행의 소스 스냅샷 해시, stdout의 실제 집계, result.json 집계를 대조했다. baseline-01의 145/145, c03-red-01의 53/99 통과·46실패, c03-green-01의 99/100 통과·1실패, c03-green-02의 100/100, preparation-red-03의 15/17 통과·2실패, preparation-green-03의 17/17 기록이 보존돼 있다. green-01→green-02의 변경은 case_ids 배열 복사와 실패 메시지 보강뿐이며 assertion을 완화하지 않았다. 추가 replay-red-02의 7/30 통과·23실패 기록도 존재한다.

전체 회귀 기록 c03-full-green-01은 원시 TAP과 결과 JSON 모두 **204/204 통과**다. 독립 검토에서 전체 회귀를 중복 실행하지는 않았으며, 그 실행이 보관한 52개 소스·고정 지침의 현재 해시가 모두 같음을 확인했다. 검토용 원문/해시 대조 명령 하나는 대조 완료 후 diff 출력 과정에서 Windows 기본 cp949 인코딩 오류가 났다. 파일을 바꾸지 않고 stdout을 UTF-8로 지정해 diff 출력을 다시 확인했으며 구현 실패로 취급하지 않았다.

이 검토로 자연어의 내용상 충분성, 관련 미확인의 누락, 존재하지만 문맥과 무관한 Ref, 실제 모델의 C03/C04 선택 정확도나 반복 일관성은 입증되지 않는다. 실제 36개 출력 수집, 54개 의미 검토 단위, 사용자 최종 의미 확인, 실제 대화의 상태 채택·질문 전달·V05 전이는 수행하지 않았다. 이후 실제 평가가 승인되면 새 승인 근거·환경·동결과 해당 실행 결과를 별도로 검증해야 한다.
