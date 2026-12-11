# AI 아이디어 검토 시스템

아이디어를 받아 목표와 핵심 조건을 파악하고, 대상에 맞는 기준으로 검토한 뒤 근거·문제점·미확인 사항·다음 행동을 보고서로 남기는 에이전트의 공개 개발 기록입니다.

**현재 상태 — 2026-12-12: M1 미완료, N05-P3. 의미0.7·other0.4의 현재 환경 사전검사와 고정18건 조건부 평가를 기록했습니다. 실제 호출15회·유효14·실패1·미확인0·미실행3, 3회 비교 가능2/6. R3-B 미확정·기존 승인 범위·과거 실패를 보존합니다.**

이 저장소에는 설계, 프롬프트, 버전별 소스, 결과 보고서를 공개합니다. 원시 실행 로그·중첩 실행 사본·인증 자료는 포함하지 않습니다. 로컬 원본은 별도로 보존하며, 공개 사본에서 경로·연락처·세션 식별자 일부와 비공개 자료 링크를 정리했습니다. 정확한 범위는 [공개 정책](PUBLICATION.md)을 확인하세요.

## 만들고 있는 것

첫 목표는 **개인 업무·자동화 아이디어 한 건과 제공 자료를 받아 검토 보고서 하나를 만드는 최소 흐름**입니다. 한 번에 모든 기능을 만들지 않고, 필요한 기능을 우선순위에 따라 추가합니다. Graphify를 비롯한 외부 도구는 필요성을 확인한 뒤 선택하는 후보입니다.

```mermaid
flowchart LR
    A[아이디어와 제공 자료] --> B[F01 목표·핵심 조건 이해]
    B --> C[필요한 질문과 계속·종료·보류 판단]
    C --> D[N05 분류·기준 선택·관점별 검토]
    D --> E[실제 검사와 보고서 구성]
    E --> F[사용자 의미 확인과 다음 행동]
```

품질 개선 순서는 **일관성 → 정확성 → 비용관리**입니다. 정확성은 첫 평가부터 함께 확인합니다. 같은 오답의 반복이나 미검증 결과의 진행 채택은 일관성 통과로 간주하지 않습니다.

F01은 질문 개수만으로 종료하지 않고 목표·필수 조건·미해결 쟁점과 완료 기준으로 판단합니다. N05의 최소 흐름은 한 번의 검토 안에서 관점을 구분하며, 이를 여러 독립 에이전트의 합의로 표현하지 않습니다.

## 먼저 읽을 문서

| 목적 | 문서 |
|---|---|
| 최신 진행 상태와 남은 작업 | [현재 상태](STATUS.md) |
| 최신0.7 실제 평가 | [실제 결과](ai-review-evaluations/2026-12-12-n05-s07-live-v01/results-and-remaining.md) · [의미 대조](ai-review-evaluations/2026-12-12-n05-s07-live-v01/meaning-review.md) · [M1·재개 조건](ai-review-evaluations/2026-12-12-n05-s07-live-v01/m1-status-and-resume.md) |
| 최신0.7 제어기 연결·로컬 검사 | [결과](ai-review-implementations/2026-12-12-n05-s07-v01/results-and-remaining-s07-live-v01.md) · [검사 매핑](ai-review-implementations/2026-12-12-n05-s07-v01/local-check-matrix-s07-v01.md) · [재개 안내](ai-review-implementations/2026-12-12-n05-s07-v01/START-HERE-s07-live-v01.md) |
| 최신 대상·범위 보완 적용·로컬 검사 | [결과](ai-review-implementations/2026-12-11-n05-rel-v01/results-and-remaining-relevance-v01.md) · [검사 매핑](ai-review-implementations/2026-12-11-n05-rel-v01/local-check-matrix-v01.md) · [재개 안내](ai-review-implementations/2026-12-11-n05-rel-v01/START-HERE-relevance-v01.md) |
| 최신 대상·범위 보완 기획 | [보완안](ai-review-planning/2026-12-11-n05-m07-relevance-v01/m07-subject-scope-plan-v01.md) · [근거·권고](ai-review-planning/2026-12-11-n05-m07-relevance-v01/evidence-review-v01.md) · [로컬 검사 계획](ai-review-planning/2026-12-11-n05-m07-relevance-v01/boundary-check-plan-v01.md) |
| 최신 실제 평가와 중단 결과 | [결과·남은 작업](ai-review-evaluations/2026-12-11-n05-s06-live-v01/results-and-remaining-v01.md) · [의미 검토 2항목](ai-review-evaluations/2026-12-11-n05-s06-live-v01/meaning-review-v01.md) · [M1 상태 보충](ai-review-evaluations/2026-12-11-n05-s06-live-v01/m1-status-update-v01.md) · [수치·지문](ai-review-evaluations/2026-12-11-n05-s06-live-v01/actual-evidence-summary-v01.json) |
| 앞선 실제 경로 연결·로컬 검사 | [결과·남은 작업](ai-review-implementations/2026-12-11-n05-live-v01/results-and-remaining-s06-live-v01.md) · [시작 안내](ai-review-implementations/2026-12-11-n05-live-v01/START-HERE-s06-live-v01.md) · [검사 요약](ai-review-implementations/2026-12-11-n05-live-v01/connection-evidence-summary-v01.json) |
| M1 완료 기준에 연결한 남은 검증·재개 조건 | [AC01–AC08 연결표](ai-review-planning/2026-12-11-n05-m1-resume-map-v01/n05-m1-remaining-and-resume-v01.md) · [문서·보존 점검](ai-review-planning/2026-12-11-n05-m1-resume-map-v01/document-check.md) |
| 최신 실제 M/D 비교 4/4와 한계 | [결과 보고서](ai-review-implementations/2026-12-10-n05-m07-trace-run-v01/results-and-remaining-trace-run-v01.md) · [재개 안내](ai-review-implementations/2026-12-10-n05-m07-trace-run-v01/START-HERE-trace-run-v01.md) · [수치 요약](ai-review-implementations/2026-12-10-n05-m07-trace-run-v01/actual-run-evidence-summary-v01.json) |
| 앞선 실제 M/D 연결 준비와 사전검사 | [시작 안내](ai-review-implementations/2026-12-10-n05-m07-trace-connection-v01/START-HERE-trace-connection-v01.md) · [결과 보고서](ai-review-implementations/2026-12-10-n05-m07-trace-connection-v01/results-and-remaining-trace-connection-v01.md) |
| 앞선 M/D 관측 적용·로컬 검사와 남은 작업 | [시작 안내](ai-review-implementations/2026-12-10-n05-m07-trace-local-v01/START-HERE-trace-local-v01.md) · [결과 보고서](ai-review-implementations/2026-12-10-n05-m07-trace-local-v01/results-and-remaining-trace-local-v01.md) |
| 최초 실패·후속 성공의 조건과 다음 가설 | [조건 비교·H-TRACE-01 설계](ai-review-planning/2026-12-10-n05-m07-execution-conditions-v01/execution-conditions-and-next-hypothesis-v01.md) |
| 전체 개발 기록 찾기 | [문서 색인](PROJECT-INDEX.md) |
| 기능별 필요성과 재사용 후보 | [필요 기능–재사용 후보 대응표](ai-review-planning/2026-11-25-feature-reuse/README.md) |
| M1 범위와 품질 우선순위 | [전체 계획 0.4](ai-review-planning/2026-11-26-quality-plan-v04/README.md) |
| F01의 질문·종료·보류 계약 | [F01 규약](ai-review-planning/2026-11-26-quality-plan-v04/f01-contract-v03/README.md), [프롬프트](ai-review-planning/2026-11-26-quality-plan-v04/f01-contract-v03/prompts.md) |
| F01에서 검토 보고서까지의 연결 | [N05 최소 검토 흐름](ai-review-planning/2026-12-01-n05-minimal-review-v01/n05-minimal-review-plan-v01.md) |
| 앞선 순차·동시 진단 비교 | [4회 비교 결과와 한계](ai-review-implementations/2026-12-09-n05-m07-concurrency-run-v01/results-and-remaining-concurrency-run-v01.md), [공개용 수치 요약](reports/latest-comparison.json) |
| 초기 다중 관점 검토와 문서 정리 시제품의 이력 | [초기 설계·실험 기록](ai-review-system-design.md) |

## 소스 구성

| 경로 | 내용 |
|---|---|
| `ai-review-planning/` | 기능 대응표, 전체 계획, F01·N05 규약과 프롬프트·검사 기준 |
| `ai-review-implementations/` | 버전별 후보 코드, 검사기, 실행 제어기, 구현·보완 보고서 |
| `ai-review-evaluations/` | 평가 계획, 대조표, 사용자 검토와 후속 보완 기록·관련 코드 |
| `ai-review-runs/` | 초기 검토 규약 0.3–0.9, 가상 사례, P1-R 문서 정리 시제품과 검색 개선 기록 |
| `ai-review-checkpoints/` | 2026-11-22 중지 시점의 인계 문서. 현재 전체 상태는 `STATUS.md` 기준 |
| `reports/` | 원시 로그에서 필요한 사실만 옮긴 공개용 요약 |

현재 새 연결은 [의미0.7 실제 경로 적용본](ai-review-implementations/2026-12-12-n05-s07-v01/candidate/controller-s07-live-v01)이며 [공개 범위·재사용 의존성](ai-review-implementations/2026-12-12-n05-s07-v01/PUBLIC-SOURCE-NOTES-s07-v01.md)을 함께 읽습니다. 이전 연결 코드는 [의미 0.6 실제 경로 적용본](ai-review-implementations/2026-12-11-n05-live-v01/candidate)이며, 재사용 의존성과 공개에서 제외한 부분은 [소스 안내](ai-review-implementations/2026-12-11-n05-live-v01/PUBLIC-SOURCE-NOTES.md)에 있습니다. 상위 제어 코드의 출처는 [S06 지연 제어 적용본](ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate)과 [고정 비교 관측기](ai-review-implementations/2026-12-09-n05-m07-concurrency-run-v01/observer)입니다. 각 버전은 당시 규약·보고서와 함께 읽습니다.

## 실행과 증거의 범위

공개본은 원래 실행 환경에서 분리한 개발 아카이브입니다. 개인 경로가 치환됐고 원시 기록·외부 정답표·일부 실행 의존 자료가 제외돼 있어, 이 저장소만으로 과거 실행을 그대로 재현할 수 있다고 주장하지 않습니다. 기존 검사에서 고정한 해시는 로컬 원본 바이트에 대한 값이며 공개 사본의 실행 검증을 뜻하지 않습니다.

과거 일회 실행용 스크립트와 당시 승인 기록은 새 실행 권한이 아닙니다. 고정 비교를 다시 호출하거나 모든 검사 파일을 한꺼번에 자동 탐색해 실행하지 마세요. 공개를 위한 정리에서 로컬 실험 원본을 변경하거나 모델 평가·GitHub Actions 자동 실행을 추가하지 않았습니다. 최신 적용본의 로컬 검사 실행은 해당 결과 보고서에 별도로 기록했습니다.

로컬 검사 통과, 실제 검사 파일 실행, 모델 의미 정확성, 사용자 최종 의미 승인은 서로 구분합니다. 각 172/172 보고는 **고유 검사 43개를 4회 실행한 관측 수**이며, 172개 독립 사례나 모델 평가 결과가 아닙니다.

첫 전체1620/1629·실패9는 사본에 누락된 역사적 검사 자료 때문이었습니다. 동일339바이트를 보충하고 필수 자료 점검과 두 보고서 제목을 보완한 뒤 관련 표시 검사1/1 및 최종 전체 회귀를 통과했습니다. 이전 실패·전후 지문은 보존하며 실제 모델 평가나0.7 실행 연결 완료로 확대하지 않습니다.

## 다음 작업

R2-B OC-0031의 동일성 미확인과 가정 금지 조건을 구분하는 경계를 원문·규칙·기대표로 재검토하고, 프롬프트·후보 정의·검증기·기대표의 보완 범위를 새 계획으로 확정한다. 현재 실패는 유지하며 남은3건을 이어 실행하거나 성공을 위한 재호출은 하지 않는다. [결과와 재개 조건](ai-review-evaluations/2026-12-12-n05-s07-live-v01/m1-status-and-resume.md)

실제 호출15회·유효14·실패1·미확인0·미실행3, 3회 비교 가능2/6입니다. 자동 검사와 고정 개발 기대의 일치는 일반 의미 정확성이나 사용자 최종 승인을 뜻하지 않습니다. 원시 실패·미실행 이유를 보존하고 성공할 때까지 재호출하지 않았습니다. 전체72건/제어12개·독립 자료·F01부터의 전체 흐름과 M1 종합은 별도 남습니다. [공개 범위](ai-review-evaluations/2026-12-12-n05-s07-live-v01/PUBLIC-SOURCE-NOTES.md)

라이선스는 아직 지정하지 않았습니다. 외부 프로젝트는 재사용 후보로 검토한 것과 실제 도입한 것을 구분해 각 문서에 기록합니다.
