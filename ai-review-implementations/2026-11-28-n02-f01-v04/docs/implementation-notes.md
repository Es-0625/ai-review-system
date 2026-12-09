# C03 A안 0.2 구현 기록

2026-11-28 · Asia/Seoul. 작업 폴더: `ai-review-implementations/2026-11-28-n02-f01-v04`. 원본 v03 및 기획 문서는 읽기 전용으로 사용했다. 실제 모델 평가·서비스 실행·외부 연결·설치·Git 생성/커밋은 수행하지 않았다.

- 후보 N02-F01-0.4 / 규칙 F01-RULES-0.5 / 프롬프트 F01-PROMPT-0.5로 연결했다. wire F01-CONTRACT-0.3은 유지했다. 기획 명세 첫 두 text 블록의 C03 정의·R02–R09와 평가 기획 text 블록을 그대로 복사했다. 실제 대상 고정 본문과 평가자 고정 본문에 같은 renderSharedRules 결과를 넣고 기존 M01–M08을 보존했다.
- V06은 공유 C03 최소 조건의 두 배열과 자기 open blocking 참조를 검사한다. V02·V03·V05·C04/C06·ready·runtime 검사는 유지했다. 합성 S01–S10은 구조와 분리된 검사 결과를 확인하며 자연어 의미의 증거가 아니다.
- completion_results를 private checkpoint 선택 필드로 추가했다. definitionErrors를 독립 내보내기하고 모든 명시 상태·모순을 검사한다. compareCheckpoint는 정확한 상태 비교를 추가하며 기존 must_not_met, 오류 unavailable, 일치/불일치 상태와 별도 semantic을 유지한다.
- replaySnapshots는 전체 checkpoint 사전 보고서를 쓰기 전에는 worker를 만들지 않는다. 마지막 오류·읽기/파싱 오류·보고서 쓰기 실패는 0호출로 차단한다. 후속 무결성 검사, 중단·drain·기록 실패, 배타적 쓰기와 원출력 bytes를 유지했다. 원래 freeze 실패 시험은 실패 발생 위치가 전체 사전 검사로 앞당겨져 거부와 보고서를 확인하도록 변경했고 0호출 조건을 유지했다.
- C03 12×3 일정·ID·반복·동일 입력 SHA·input/private 대응을 검사한다. read-only inspectC03Plan/--validate-only가 모든 입력·상태·기대 정의를 검증한다. 최초 상태의 과거 채택 내용도 거부한다. 합성 runtime 출처와 새 임시 폴더 접두사를 사용한다. 대상 모델에는 private checkpoint를 전달하지 않는다.
- 현재 로컬 전용 계획은 실제 실행 경로에서 거부된다. 미래 승인에는 실제 출처·evidence_ref와 일정/프롬프트 해시 결합이 필요하다. 이를 확인하는 가드는 실제 사람의 승인 여부를 증명하지 않으며 새 승인 자료나 live 환경 기록을 만들지 않았다. 현재 계획으로 live CLI를 실행하는 시험도 하지 않았다.

로컬 기록은 `records/local-tests/<label>/`에 명령, 소스·지침 스냅샷, stdout/stderr, 결과 JSON으로 보존했다. 모든 호출에서 실제 모델 호출은 0이다.

| 기록 | 검사 결과 | 의미 |
|---|---|---|
| c03-red-01 | 99개: 53 통과 / 46 실패 | S01/S03, 버전·문구 연결, exact 기대값·사전 검사·CLI 준비 기능 부재를 assertion으로 재현 |
| c03-replay-red-02 | 30개: 7 통과 / 23 실패 | 실행 사전 검사 및 v05/평가자 freeze 경로 부재를 재현 |
| c03-green-01 | 100개: 99 통과 / 1 실패 | 새 테스트의 case_ids 공유 배열이 의도적 mutation을 다음 사례에 전파함 |
| c03-green-02 | 100개: 100 통과 | 테스트 fixture에서 case_ids를 복사해 격리; 주장이나 검사 조건은 완화하지 않음 |
| c03-preparation-red-03 | 17개: 15 통과 / 2 실패 | revision 0의 숨은 채택 내용과 독립 승인 자료 결합 검사 공백 재현 |
| c03-preparation-green-03 | 17개: 17 통과 | 최초 상태 검사와 순수 승인 결합 검사를 보완 |
| c03-full-green-01 | 204개: 204 통과 / 0 실패 | candidate 단위 검사·가짜 transport 자식 프로세스 검사·전체 tests 회귀, 취소/건너뜀 0 |

새 테스트 파일은 c03-contract.test.mjs, c03-expectations.test.mjs, c03-replay-plan.test.mjs다. core-rules.test.mjs의 버전·최소 조건 assertion만 새 계약에 맞춰 갱신했고 이전 V05 등 회귀 검사는 유지했다. transport 검사는 기존 가짜 Node 자식 프로세스를 사용한다.

최종 전체 회귀는 종료 코드 0이며 204/204다. 기존 기준 145개에서 총 59개 검사가 추가됐다. 자체 검토에서 contract.mjs의 변경이 V06 공유 최소 조건 루프에 한정되고, 프롬프트 변경이 버전·링크·설명과 공통 C03 블록에 한정됨을 이전 소스 스냅샷과 대조했다. 원본 후보·기획은 수정하지 않았다.

실제 모델 36개 출력, AI 의미 대조 54단위, 사용자 최종 의미 확인은 수행하지 않았다. 의미 충분성·누락된 미확인·무관한 실제 Ref는 로컬 구조 검사로 해결했다고 주장하지 않는다. 전체 시험 이후 변경은 이 문서의 결과 기록뿐이며 실행 코드·검사·고정 지침은 전체 시험 당시와 같다.
