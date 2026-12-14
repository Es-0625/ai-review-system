# v04 실제 사례 대조표 0.2

**M1 미완료 · N05-P3 · 8종 계획, 3종 실행, 종합 2 passed·1 failed·5 not_run.**

기본 검사는 검사 호스트의 단언, 수집은 공통 기록 검사, 종합은 환경·역할까지 포함한 고정 기준 대조다. 소유 Job 종료는 별도 상태다. [결과 보고](results-and-remaining-aux-p2-run-v02.md) · [기계 집계](p2-actual-evidence-v02.json)

| 사례·목적 | 기본 검사 | 수집 | 환경 4단계 | 역할 | Job 종료 | 종합 |
|---|---|---|---|---|---|---|
| R01 빈 환경·종료 0 | passed | passed | 4/4 | passed | settled | passed |
| R02 SystemRoot만·종료 19 | passed | passed | 4/4 | passed | settled | passed |
| R03 전송 전 차단 | passed | passed | 4/4 | failed | settled | failed |
| R04 전송 후 취소·반복 제어 | not_run | — | — | — | — | not_run |
| R05 ENOENT 생성 실패 | not_run | — | — | — | — | not_run |
| R06 종료 후 두 번 제어 | not_run | — | — | — | — | not_run |
| R07 기록 저장 실패 | not_run | — | — | — | — | not_run |
| R08 미등록 Node 문맥 누락 | not_run | — | — | — | — | not_run |

실행한 각 Job은 총 5개 항목·활성 0·관찰 완료·quiescent true·개입 0이다. 총 15개 중 14개 신원 정보를 확보했다. R01·R02는 Node 3·conhost 2를 모두 대조했다. R03은 Node 3·conhost 1과 정체를 확인하지 못한 1개 항목이다.

R03의 사례 본문은 목표 동작에 도달했다. 로컬 가상 서버 생성 1, turn/start 전송 0, 제어 sent 1, close SIGTERM이 기록됐다. 기대된 전송 failed와 새 외부 역할 failed를 구분한다. 모델 호출은 0이다.

| R03 세부 오류 | 대응하는 부족한 근거 |
|---|---|
| P2_ROLE_IMAGE_IDENTITY | 해당 항목의 이미지 경로·지문 unavailable |
| P2_ROLE_PROCESS_IDENTITY | 개별 소속 조회 true와 커널 생성 식별값을 확보하지 못함 |
| P2_ROLE_CREATION_LINK | 생성 사건과 연결할 신원 근거 부족 |
| P2_ROLE_SUPPORT_POLICY | 검증 전 지원 후보에 대해 종료 코드 0을 확인하지 못함 |

외부 판정 `requires_stop: true` → 배치 `stop_reason: preflight_or_binding_failure` → R04–R08 not_run이 연결된다. 후속 5개 폴더는 없다. 같은 오류를 넣은 모의 시험이 아니라 이번 실제 신원 누락으로 작동한 차단이다. 모든 종류의 중단 경로를 실제 검증했다는 뜻은 아니다.

근거는 고정 후보의 `records/p2-v02/process-run-01` 안에 보존했다. 사례별 `case-result.json`, `outer-assessment.json`, `collected.json`, `job-summary.json`, `job-events.jsonl`, 환경 4단계 기록 및 R03 로컬 전송 자료를 대조했다. 공개 집계의 `private_evidence_fingerprints`는 해당 파일의 식별용이며 원시 파일은 공개하지 않는다.

R3-B 미확정·DEC01–DEC03 제한 승인·사용자 최종 의미 확인 not_run·P3/P4 not_run·M1 미완료를 유지한다.
