# P2 초기 실패·환경·프로세스 연결 규약 0.2

**M1 미완료 · N05-P3 · 로컬 검사 완료, 실제 P2 재실행 not_run.**

## 요청과 근거 흐름

고정 계획과 범위 확인 → 제어기 환경 대조 → helper 수신 환경 대조 → 검사 루트 환경 대조 → 검사 호스트 환경 대조 → 로컬 자료 실행 → 수집 → 사례·환경·프로세스 역할 대조 → 외부 결과 저장 → 후속 시작 여부 결정.

전 단계의 의미 승인과 실행 승인은 분리한다. 계획에서 모델 호출·재시도·자동 보호값 변경은 false다. R3-B 미확정, DEC01–DEC03만 승인, 사용자 최종 의미 확인 not_run은 변경하지 않는다.

## 초기 실패 기록과 후속 시작

[case-envelope.mjs](candidate/auxiliary-p2-v01/case-envelope.mjs)는 관찰 문맥이 제공한 신뢰 가능한 출력 위치를 사용한다. 단계는 `scope_validation`, `plan_loading`, `environment_validation`, `case_execution`, `complete`다. 결과에는 사례·실행·호스트 신원, 단계, `host_assertions`, `blocking`, 원래 오류 코드·메시지를 남긴다.

- 범위·계획·환경 연결 오류는 본문 전에 기록하고 차단한다.
- 정상적으로 연결된 기능 실패는 실패로 기록한다. 종료와 모든 연결이 확인된 경우에만 후속 사례를 허용한다.
- 신뢰 가능한 출력 위치 자체가 없으면 임의 경로를 추측하지 않는다. 바깥 실행기가 결과 누락과 원인을 기록하고 차단한다.
- 결과 파일 누락·잘못된 JSON은 별도 코드로 남긴다. helper의 원래 실패가 있으면 `source_failure`로 함께 보존한다.
- 외부 판정 저장까지 실패하면 그 실패를 배치 결과에 남기고 다음 시작을 차단한다. 저장 불가능한 경로에 결과 파일이 반드시 생긴다고 보장하지 않는다.

[pipeline.mjs](candidate/auxiliary-p2-v01/pipeline.mjs)는 가능한 경우 모든 시도에 `outer-assessment.json`을 작성한다. 안전한 종료 미확인은 먼저 차단하고, 이어 명시적인 연결·증거 오류를 차단한다. 일반 기능 실패를 연결 오류로 오분류하지 않도록 [assessment.mjs](candidate/auxiliary-p2-v01/assessment.mjs)에서 신원 조건과 성공 조건을 분리했다.

## 환경 계약

[environment-contract.mjs](candidate/auxiliary-p2-v01/environment-contract.mjs)와 [p2_evidence.py](candidate/acceptance-v02/p2_evidence.py)가 같은 네 단계 정의를 사용한다. 각 기록에는 실행·사례·계획 지문, 단계, 대문자로 정규화해 정렬한 키 목록, 키 지문, 추가·누락 목록, 상태를 남긴다. 실제 상속 환경 값은 기록하지 않는다.

| 단계 | 변화 |
|---|---|
| controller | 고정 시점의 제어기 키 목록 그대로 |
| helper_received | NODE_OPTIONS 및 기존 NODE_TEST_CONTEXT·NODE_TEST_WORKER_ID 제거 |
| root | 이전 N05 관찰 키 제거 후 정해진 관찰 설정 키를 추가 |
| host | Node 검사 실행기가 NODE_TEST_CONTEXT·NODE_TEST_WORKER_ID 추가 |

예상 밖 키는 자동 무시하거나 현재 값으로 기대를 덮어쓰지 않는다. 각 단계의 키 목록을 지문으로 재계산하고, 다른 실행·계획·단계의 기록을 재사용하지 못하게 확인한다. [case-evidence.mjs](candidate/auxiliary-p2-v01/case-evidence.mjs)는 기록 원본의 지문과 사례가 참조한 호스트 환경 기록을 연결한다. 값의 의미·동등성을 전부 검증하는 기능은 아니다.

현재 Node v24.18.0의 worker ID 부여는 [해당 버전 공식 문서](https://nodejs.org/download/release/v24.18.0/docs/api/test.html#contextworkerid)와 설치된 실행 코드에서 확인했다. 알려지지 않은 키를 추가로 제외하는 범용 예외는 만들지 않았다.

## 프로세스 역할 계약

[process-roles.mjs](candidate/auxiliary-p2-v01/process-roles.mjs)는 전체 수만으로 역할을 추정하지 않는다.

| 역할 | 연결 근거 | 수 |
|---|---|---:|
| root | Job root PID, 정지 생성→배정→재개 사건 | 1 |
| 검사 호스트 | 수집한 검사 파일의 host PID와 사례 owner PID | 1 |
| 목표 자식 | 사례 child PID, 고정 Node 이미지, 정상 보조 기록의 eligible PID 대조 | R05는 0, 나머지 1 |
| 지원 프로세스 | 시스템 디렉터리에서 고정한 conhost 경로·지문, Job 소속 및 생명주기 근거 | R05는 0–1, 나머지 0–2 |

모든 프로세스는 PID 외에 커널 생성 시각 식별값, 조회한 실행 파일 경로·지문, 해당 Job 소속, 생성·종료 사건 연결이 필요하다. 지원 프로세스가 목표 자식이나 호스트를 대신 채울 수 없다. 알 수 없는 추가 항목·중복 PID·잘못된 전체 수·지원 수 초과는 차단한다.

개별 종료 알림이 없더라도 완전한 Job 활성 0 회계와 연결되는 종료 상한은 인정한다. 정확한 개별 종료 시각으로 바꾸지 않는다. R07·R08의 수집 unavailable는 외부 기대 비교와 별개로 유지한다.

[job-guard.py](candidate/acceptance-v02/job-guard.py)와 [owned-run.mjs](candidate/acceptance-v02/owned-run.mjs)의 추가 환경·프로세스 관찰은 P2 문맥에서 연결한다. 일반 실행 경로의 기존 환경 전달 동작은 유지하며 전체 기존 회귀 검사를 통과했다고 주장하지 않는다.

## 이번 완료 조건과 다음 실행 조건

이번 로컬 완료 조건은 초기 오류 보존·후속 시작 0, JavaScript/Python 계약 일치, 이름·PID·생명주기 혼동 거부, 일반 기능 실패의 보존, unavailable와 승인 범위 유지다. 결과는 [82/82·14/14·5/5 집계](p2-correction-evidence-v02.json)에 있다.

실제 실행에는 새 고정 계획의 지문, 현재 소스·runtime·지원 이미지 지문, 새 승인 범위, 사용하지 않은 출력 폴더와 사전검사 통과가 필요하다. 지금 준비용 승인 파일은 false다. 초기 v03은 이력이며 현재 코드로 실행하면 차단된다. 실제 재실행 결과가 없으므로 다음 단계로 자동 진행하지 않는다.
