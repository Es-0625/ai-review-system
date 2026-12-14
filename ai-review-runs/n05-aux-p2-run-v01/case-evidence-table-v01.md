# P2 실제 실행 사례별 근거표 0.1

**M1 미완료 · N05-P3 · 실행 8/8, 종합 통과 0/8, 소유 프로세스 종료 확인 8/8.**

기본 검사는 Node 검사 호스트의 단언 결과다. 수집은 관찰 자료의 유효성, 종합은 고정 기대표 전체와의 대조, 종료 확인은 소유 Job의 정리 상태다. 서로 다른 의미이므로 각각 표시한다. [결과 보고](results-and-remaining-aux-p2-run-v01.md) · [기계 집계·파일 지문](p2-actual-evidence-v01.json)

| 사례·목적 | 기본 검사 | 수집 기대→실제 | Job 수 기대→실제 | 관찰된 구성 | 종합 | 실제 확인·미확인 |
|---|---|---|---:|---|---|---|
| R01 빈 환경·종료 0 | passed | passed→passed | 3→5 | Node 3·conhost 2 | failed | close 0·kill 0, Job 수 불일치 |
| R02 SystemRoot만·종료 19 | passed | passed→passed | 3→5 | Node 3·conhost 2 | failed | close 19·kill 0, Job 수 불일치 |
| R03 전송 전 차단 | failed | passed→failed | 3→3 | Node 2·conhost 1 | failed·외부 기대 unverified | 환경 지문 불일치, 목표 자식·전송 단계 미진입, 결과 파일 없음 |
| R04 전송 후 취소·반복 제어 | failed | passed→failed | 3→3 | Node 2·conhost 1 | failed·외부 기대 unverified | 환경 지문 불일치, 목표 자식·전송 단계 미진입, 결과 파일 없음 |
| R05 생성 실패 ENOENT | passed | passed→passed | 2→3 | Node 2·conhost 1 | failed | PID 없음·ENOENT·kill 0, Job 수 불일치 |
| R06 종료 후 두 번 제어 | passed | passed→passed | 3→5 | Node 3·conhost 2 | failed | close 0·kill 0, Job 수 불일치 |
| R07 기록 저장 실패 | passed | unavailable→unavailable | 3→5 | Node 3·conhost 2 | failed | EPERM·kill 1·SIGTERM·기능 unverified, Job 수 불일치 |
| R08 미등록 일반 Node | passed | unavailable→unavailable | 3→5 | Node 3·conhost 2 | failed | close 0이어도 문맥 누락, Job 수 불일치 |

모든 Job은 관찰 완료·활성 0·quiescent true, 개입 0, 회계 오류 목록 빈 배열이었다. 기본 검사 통과 6건 모두 종합 오류는 `P2_OWNED_JOB_EXPECTATION`이다. R03·R04는 종합 검사에 필요한 파일이 없어 `ENOENT`로 failed·unverified이며, 목표 동작을 수행한 실패 사례로 세지 않는다.

| 사례 | 수집 오류 코드 |
|---|---|
| R01·R02·R05·R06 | 없음 |
| R03·R04 | PROCESS_FAILURE, KNOWN_NATIVE_FAILURE, NATIVE_TOTALS, CASE_FILE_FAILURE, AUX_DIRECTORY_MISSING, AUX_EXPECTED_INVOCATION_MISSING |
| R07 | AUX_JOURNAL_STORAGE, AUX_CLOSE_MISSING, NODE_DESCENDANT_CONTEXT_MISSING |
| R08 | NODE_DESCENDANT_CONTEXT_MISSING |

R07·R08의 unavailable는 사전에 기대한 안전한 관찰 실패다. 이 부분이 기대와 같아도 Job 수를 포함한 종합 기준을 통과한 것은 아니다. R03 이후 나머지 사례가 계속된 사실도 중단 규칙 위반 공백으로 별도 기록한다.

근거는 로컬 후보 `ai-review-implementations/n05-aux-p2-v01/records/p2-v01/process-run-01`의 `summary.json`, 각 사례의 `job-summary.json`, `collected.json`, `raw.spec.txt`, `native-events.jsonl` 및 존재하는 6개 `case-result.json`·`outer-assessment.json`이다. 지문은 집계의 사례별 `private_evidence_fingerprints`에 있다. 원시 파일은 공개하지 않으며 외부 독자가 지문만으로 원본을 재검증할 수 있다고 주장하지 않는다.

실제 모델 호출 0, 재시도 0, R3-B 미확정, DEC01–DEC03 제한 승인, 사용자 최종 의미 확인 not_run, P3/P4 not_run을 유지한다.
