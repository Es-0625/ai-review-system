# AI 아이디어 검토 시스템

아이디어를 받아 목표와 핵심 조건을 파악하고, 대상에 맞는 기준으로 검토한 뒤 근거·문제점·미확인 사항·다음 행동을 보고서로 남기는 에이전트의 공개 개발 기록입니다.

**현재 상태 — M1 미완료 · 현재 실행 환경 확인 · 전체 로컬 199+32+6 통과 · 새 비활성 준비 검증**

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
| M1 최신 적용·검증 | [현재 실행 환경·전체 로컬 근거와 재개 조건](ai-review-runs/m1-completion-v01/START-HERE-v151.md) |
| M1 최신 적용·검증 | [권한 연결 보완·로컬 검증과 다음 조건](ai-review-runs/m1-completion-v01/START-HERE-v150.md) |
| M1 최신 적용·검증 | [새 사전검사·실행 실패와 다음 보완](ai-review-runs/m1-completion-v01/START-HERE-v149.md) |
| M1 최신 적용·검증 | [Task 7 검증 결과와 다음 단계](ai-review-runs/m1-completion-v01/START-HERE-v148.md) |
| M1 최신 적용·검증 | [통합 준비 6/7과 저장한 재개 지점](ai-review-runs/m1-completion-v01/START-HERE-v146.md) |
| M1 최신 적용·검증 | [통합 준비 5/7과 다음 작업](ai-review-runs/m1-completion-v01/START-HERE-v144.md) |
| M1 최신 적용·검증 | [통합 준비 4/7과 다음 작업](ai-review-runs/m1-completion-v01/START-HERE-v143.md) |
| M1 최신 적용·검증 | [고정57 결과와 통합 준비 3/7](ai-review-runs/m1-completion-v01/START-HERE-v141.md) |
| M1 최신 적용·검증 | [F01 연결 완료와 계속 진행 상태](ai-review-runs/m1-completion-v01/START-HERE-v140.md) |
| M1 최신 적용·검증 | [공통 의미 규칙 완료와 계속 진행 상태](ai-review-runs/m1-completion-v01/START-HERE-v139.md) |
| M1 최신 적용·검증 | [M1 연속 작업의 중간 기록](ai-review-runs/m1-completion-v01/START-HERE-v138.md) |
| M1 최신 적용·검증 | [의미 규칙 적용본 실행 근거와 사전검사](ai-review-runs/m1-completion-v01/START-HERE-v137.md) |
| M1 최신 적용·검증 | [의미 대조 규칙 보완과 로컬 결과](ai-review-runs/m1-completion-v01/START-HERE-v136.md) |
| M1 최신 적용·검증 | [속성 규약 0.2 실제 평가와 의미 불일치](ai-review-runs/m1-completion-v01/START-HERE-v135.md) |
| M1 최신 적용·검증 | [새 적용본 실행 근거와 환경·전송 사전검사](ai-review-runs/m1-completion-v01/START-HERE-v134.md) |
| M1 최신 적용·검증 | [속성별 상태 규약 보완과 로컬 결과](ai-review-runs/m1-completion-v01/START-HERE-v133.md) |
| M1 최신 적용·검증 | [고정 57개 실제 평가 결과와 남은 작업](ai-review-runs/m1-completion-v01/START-HERE-v132.md) |
| M1 최신 적용·검증 | [새 사전검사 결과와 재개 조건](ai-review-runs/m1-completion-v01/START-HERE-v131.md) |
| M1 최신 적용·검증 | [실제 연결 준비·로컬 검사 결과와 재개 조건](ai-review-runs/m1-completion-v01/START-HERE-v130.md) |
| M1 최신 적용·검증 | [전용 회귀 연결·로컬 검사 결과와 다음 조건](ai-review-runs/m1-completion-v01/START-HERE-v129.md) |
| M1 최신 적용·검증 | [속성 경계 회귀 9종 입력·10종 고정 출력과 다음 연결 조건](ai-review-runs/m1-completion-v01/START-HERE-v128.md) |
| M1 최신 적용·검증 | [새 실평가 준비 연결·사전검사 결과와 재개 조건](ai-review-runs/m1-completion-v01/START-HERE-v127.md) |
| M1 최신 적용·검증 | [전체 제어기·보고서 연결의 검사 결과와 다음 조건](ai-review-runs/m1-completion-v01/START-HERE-v126.md) |
| M1 최신 적용·검증 | [D03 속성 보존·실패 진단의 적용 결과와 남은 범위](ai-review-runs/m1-completion-v01/START-HERE-v125.md) |
| M1 최신 적용·검증 | [고정 평가의 실제 결과·중단 원인·남은 범위](ai-review-runs/m1-completion-v01/START-HERE-v124.md) |
| M1 최신 적용·검증 | [156건 실행 조건 연결 결과와 재개 조건](ai-review-runs/m1-completion-v01/START-HERE-v123.md) |
| M1 최신 적용·검증 | [실제 사전검사 결과와 다음 재개 조건](ai-review-runs/m1-completion-v01/START-HERE-v122.md) |
| M1 최신 적용·검증 | [사전검사 준비 결과와 다음 실행 절차](ai-review-runs/m1-completion-v01/START-HERE-v121.md) |
| M1 최신 적용·검증 | [전체 평가·보고서 연결 결과와 다음 실행 준비](ai-review-runs/m1-completion-v01/START-HERE-v120.md) |
| M1 최신 적용·검증 | [F01–N05 연결 결과와 다음 전체 평가 경로 준비](ai-review-runs/m1-completion-v01/START-HERE-v119.md) |
| M1 최신 적용·검증 | [F01 규약 0.4 로컬 적용 결과와 다음 연결 범위](ai-review-runs/m1-completion-v01/START-HERE-v118.md) |
| M1 최신 적용·검증 | [D13 한정 확인·진단 보완과 다음 단계](ai-review-runs/m1-completion-v01/START-HERE-v117.md) |
| M1 최신 적용·검증 | [새 경로 실제 평가 결과와 재개 안내](ai-review-runs/m1-completion-v01/START-HERE-v116.md) |
| M1 최신 적용·검증 | [?? ??? ????? ??](ai-review-runs/m1-completion-v01/START-HERE-v115.md) |
| M1 최신 적용·검증 | [평가 준비 연결 결과와 재개 안내](ai-review-runs/m1-completion-v01/START-HERE-v114.md) |
| M1 최신 적용·검증 | [복합 답변 연결·계속 조건 적용 결과와 재개 안내](ai-review-runs/m1-completion-v01/START-HERE-v113.md) |
| M1 최신 기획 | [복합 답변 연결·계속 조건 기획과 재개 안내](ai-review-runs/m1-completion-v01/START-HERE-v112.md) |
| M1 연속 진행의 최신 검증 | [새 경로 실제 평가 결과와 재개 안내](ai-review-runs/m1-completion-v01/START-HERE-v111.md) |
| M1 연속 진행의 최신 검증 | [실제 평가 초기 관측과 진행 확인](ai-review-runs/m1-completion-v01/START-HERE-v110.md) |
| M1 연속 진행의 최신 검증 | [새 실행 경로 연결 결과와 재개 안내](ai-review-runs/m1-completion-v01/START-HERE-v109.md) |
| M1 연속 진행의 최신 검증 | [제어기 보완 결과와 재개 안내](ai-review-runs/m1-completion-v01/START-HERE-v108.md) |
| M1 연속 진행의 최신 검증 | [종료 결과와 재개 조건](ai-review-runs/m1-completion-v01/START-HERE-v107.md) |
| M1 연속 진행의 최신 검증 | [실행 중 상태와 재개 안내](ai-review-runs/m1-completion-v01/START-HERE-v106.md) |
| M1 연속 진행의 최신 검증 | [검토를 통과한 새 실행 경로](ai-review-runs/m1-completion-v01/START-HERE-v105.md) |
| M1 연속 진행의 최신 검증 | [진입점 검사 결과와 보완 범위](ai-review-runs/m1-completion-v01/START-HERE-v104.md) |
| M1 연속 진행의 최신 검증 | [실행 연결 검토 결과와 남은 작업](ai-review-runs/m1-completion-v01/START-HERE-v103.md) |
| M1 연속 진행의 최신 검증 | [실행 연결 결과와 명세 보완](ai-review-runs/m1-completion-v01/START-HERE-v102.md) |
| M1 연속 진행의 최신 검증 | [공통 지침 검증 결과와 다음 통합](ai-review-runs/m1-completion-v01/START-HERE-v101.md) |
| M1 연속 진행의 최신 검증 | [검사 기대 보완 결과와 다음 지침 연결](ai-review-runs/m1-completion-v01/START-HERE-v98.md) |
| M1 연속 진행의 최신 검증 | [관측 경로 보완과 다음 연결 단계](ai-review-runs/m1-completion-v01/START-HERE-v97.md) |
| M1 연속 진행의 최신 검증 | [세 확인·A안 적용과 재개 조건](ai-review-runs/m1-completion-v01/START-HERE-v93.md) |
| M1 연속 진행의 최신 검증 | [종료 결과·남은 의미 확인·평가 규약 선택](ai-review-runs/m1-completion-v01/START-HERE-v92.md) |
| M1 연속 진행의 최신 검증 | [첫9종·18개 관측과 남은 판단 차이](ai-review-runs/m1-completion-v01/m1-completion-continuation-v08/first-nine-cases-v01.md) |
| M1 연속 진행의 최신 검증 | [첫6종·12개 관측과 D04의 남은 대조](ai-review-runs/m1-completion-v01/m1-completion-continuation-v08/first-six-cases-v01.md) |
| M1 연속 진행의 최신 검증 | [D01·D02 첫 비교쌍 관측과 남은 검증](ai-review-runs/m1-completion-v01/m1-completion-continuation-v08/first-two-pairs-result-v01.md) |
| M1 연속 진행의 최신 검증 | [D02 기대 정렬·검증 결과와 실제 실행 연결](ai-review-runs/m1-completion-v01/m1-completion-continuation-v08/d02-alignment-local-result-v02.md) |
| M1 연속 진행의 최신 검증 | [D02 한 필드 확인과 다음 적용 범위](ai-review-runs/m1-completion-v01/m1-completion-continuation-v08/d02-confirmation-result-v01.md) |
| M1 연속 진행의 최신 검증 | [새 전체 연결의 검증 결과와 재개 조건](ai-review-runs/m1-completion-v01/m1-completion-continuation-v07/baseline-wholeflow-local-result-v01.md) |
| M1 연속 진행의 최신 검증 | [기준선 계약 보완 결과와 남은 연결](ai-review-runs/m1-completion-v01/m1-completion-continuation-v07/baseline-contract-local-result-v01.md) |
| M1 연속 진행의 최신 검증 | [전체 평가 종료 결과와 재개 조건](ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/wholeflow-terminal-summary-v01.md) |
| M1 연속 진행의 최신 검증 | [첫 일곱 비교쌍 관측과 남은 확인](ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/wholeflow-progress-first-seven-pairs-v01.md) |
| M1 연속 진행의 최신 검증 | [첫 세 비교쌍 관측과 남은 확인](ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/wholeflow-progress-first-three-pairs-v01.md) |
| M1 연속 진행의 최신 검증 | [전체 연결 검토와 실제 준비 결과](ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/wholeflow-preparation-result-v01.md) |
| M1 연속 진행의 최신 검증 | [정책0.5 개발 비교용 채택 결과](ai-review-runs/m1-completion-v01/m1-completion-continuation-v06/adoption-result-v01.md) |
| M1 연속 진행의 최신 검증 | [정책0.5 R1 한 필드 확인과 보존](ai-review-runs/m1-completion-v01/policy05-r1-confirmation-v01/README.md) |
| M1 연속 진행의 최신 검증 | [M1 연속 진행0.5 결과](ai-review-runs/m1-completion-v01/m1-completion-continuation-v05/result-v01.md) |
| M1 연속 진행의 최신 검증 | [M1 ?? ??0.4 ??](ai-review-runs/m1-completion-v01/m1-completion-continuation-v04/result-v01.md) |
| M1 연속 진행의 최신 검증 | [D07-U04 반영·실제18 결과·기술 검증](ai-review-runs/m1-completion-v01/m1-completion-continuation-v03/result-v01.md) · [완료 기준 AC01–AC08 현황](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v10.md) · [재개 안내](ai-review-runs/m1-completion-v01/START-HERE-v60.md) |
| M1 연속 진행의 최신 검증 | [M1 연속 진행 결과와 재개 조건](ai-review-runs/m1-completion-v01/m1-completion-continuation-v02/result-v01.md) |
| D07 한정 사용자 확인과 다음 단계 | [D07 사용자 확인 결과](ai-review-runs/m1-completion-v01/d07-user-confirmation-v01/README.md) · [다음 보완 계획 0.2](ai-review-runs/m1-completion-v01/d07-user-confirmation-v01/next-plan.md) · [남은 완료 기준 0.9](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v09.md) |
| D07 이후 의미 대조와 확인 범위 | [D07 의미 대조](ai-review-runs/m1-completion-v01/d07-m07-review-v01/review.md) · [사용자 확인 3묶음](ai-review-runs/m1-completion-v01/d07-m07-review-v01/user-review.md) · [다음 보완 계획](ai-review-runs/m1-completion-v01/d07-m07-review-v01/next-plan.md) · [남은 완료 기준](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v08.md) |
| D07 재검증 종료와 재개 위치 | [D07 종료 결과](ai-review-runs/m1-completion-v01/d07-recheck-terminal-v02.md) · [질문·원문 대조](ai-review-runs/m1-completion-v01/d07-question-source-comparison-v01.md) · [재개 위치](ai-review-runs/m1-completion-v01/restart-checkpoint-v01.md) |
| 질문 범위 보완과 현재 완료 기준 | [질문 범위 보완·로컬 결과](ai-review-runs/m1-completion-v01/question-scope-local-result-v01.md) · [M1 진행 상태와 남은 기준 0.7](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v07.md) |
| 전체 실행 03 종료와 D07 보완 | [전체 실행 종료](ai-review-runs/m1-completion-v01/wholeflow-v03-terminal-result-v01.md) · [D07 원인·보완 방향](ai-review-runs/m1-completion-v01/wholeflow-v03-d07-diagnosis-v01.md) · [완료 기준과 남은 범위 0.6](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v06.md) |
| 보류·범위 밖 경계 결과 | [보류·범위 밖 결과](ai-review-runs/m1-completion-v01/wholeflow-v03-nonreview-v01.md) · [요청 이해 근거 색인 준비](ai-review-runs/m1-completion-v01/understanding-index-preparation-v01.md) · [사용자 확인 범위](ai-review-runs/m1-completion-v01/s08-user-confirmation-v01.md) |
| 첫 네 사례의 중간 결과 | [첫 네 사례 중간 결과](ai-review-runs/m1-completion-v01/wholeflow-v03-first-four-v01.md) · [집계 단위](ai-review-runs/m1-completion-v01/wholeflow-comparison-units-v01.md) · [사용자 확인 범위](ai-review-runs/m1-completion-v01/s08-user-confirmation-v01.md) |
| D02 첫 연속 대화 비교 | [D02 연속 대화 비교](ai-review-runs/m1-completion-v01/wholeflow-v03-d02-pair-v01.md) · [고정 비교의 집계 단위](ai-review-runs/m1-completion-v01/wholeflow-comparison-units-v01.md) · [사용자 확인 범위](ai-review-runs/m1-completion-v01/s08-user-confirmation-v01.md) |
| 전체 대화 비교의 집계 단위 | [고정 비교의 집계 단위](ai-review-runs/m1-completion-v01/wholeflow-comparison-units-v01.md) · [첫 비교쌍 실제 관측](ai-review-runs/m1-completion-v01/wholeflow-v03-first-pair-v01.md) · [사용자 확인 범위](ai-review-runs/m1-completion-v01/s08-user-confirmation-v01.md) |
| 첫 전체 대화 비교쌍·최종 대조 방법 | [첫 비교쌍 실제 관측](ai-review-runs/m1-completion-v01/wholeflow-v03-first-pair-v01.md) · [최종 판정의 근거 대조](ai-review-runs/m1-completion-v01/m1-final-adjudication-checklist-v01.md) · [사용자 확인 범위](ai-review-runs/m1-completion-v01/s08-user-confirmation-v01.md) |
| M07-U01/U02 사용자 확인 범위 | [사용자 의미 확인 범위](ai-review-runs/m1-completion-v01/s08-user-confirmation-v01.md) · [전체 대화 권한 보완](ai-review-runs/m1-completion-v01/wholeflow-authorization-result-v01.md) · [완료 기준과 남은 범위](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v05.md) |
| 전체 대화 권한 연결 실패·보완 | [실행 02 종료 결과](ai-review-runs/m1-completion-v01/wholeflow-v02-terminal-result-v01.md) · [권한 연결 보완](ai-review-runs/m1-completion-v01/wholeflow-authorization-result-v01.md) · [완료 기준과 남은 범위](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v05.md) |
| S08 실제 결과·전체 대화 경로 보완 | [S08 실제 결과](ai-review-runs/m1-completion-v01/s08-actual-result-v01.md) · [의미 확인 두 항목](ai-review-runs/m1-completion-v01/pending-s08-meaning-review-v02.md) · [전체 대화 경로 보완](ai-review-runs/m1-completion-v01/wholeflow-runtime-path-result-v01.md) · [실행 02 환경 통과](ai-review-runs/m1-completion-v01/wholeflow-v02-environment-result-v01.md) |
| 정식 09 통과·전체 대화 진입 계획 | [정식 09 결과](ai-review-runs/m1-completion-v01/formal09-result-v01.md) · [전체 대화 진입 계획](ai-review-runs/m1-completion-v01/wholeflow-actual-entry-plan-v01.md) |
| 정식 08 통과·S08 진입 차단 보완 | [정식 08 통과 범위](ai-review-runs/m1-completion-v01/formal08-result-v01.md) · [S08 누락·보완 결과](ai-review-runs/m1-completion-v01/s08-proof-gap-result-v01.md) · [정식 09 조건](ai-review-runs/m1-completion-v01/formal09-operating-plan-v01.md) |
| 정식 검사 종료·소유권 연결 보완 | [정식 07 종료](ai-review-runs/m1-completion-v01/formal07-result-v01.md) · [분리 진단](ai-review-runs/m1-completion-v01/formal07-diagnostic-result-v01.md) · [소유권 연결 보완](ai-review-runs/m1-completion-v01/integrity-owner-result-v01.md) · [정식 08 조건](ai-review-runs/m1-completion-v01/formal08-operating-plan-v01.md) |
| 전체 대화 집계·표시 검사 | [전체 대화 결과 집계와 표시](ai-review-runs/m1-completion-v01/wholeflow-report-result-v01.md) · [AC01–AC08 잔여 범위](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v03.md) |
| 준비 계획 차단·추가 오류·잔여 완료 기준 | [추가 오류 4군](ai-review-runs/m1-completion-v01/wholeflow-extra-fault-result-v01.md) · [준비용 계획 차단](ai-review-runs/m1-completion-v01/wholeflow-entry-guard-result-v01.md) · [AC01–AC08 잔여 범위](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v03.md) |
| R02 확인·제어·오류 검사 | [표현 동등성 확인 범위](ai-review-runs/m1-completion-v01/r02-equivalence-confirmation-v01.md) · [제어·오류 결과와 남은 조건](ai-review-runs/m1-completion-v01/wholeflow-control-fault-result-v01.md) · [실행 준비 근거](ai-review-runs/m1-completion-v01/wholeflow-readiness-result-v01.md) |
| 비교 제어기·검사 실행 분리 | [쌍별 제어기와 보존한 실패](ai-review-runs/m1-completion-v01/wholeflow-controller-result-v01.md) · [중단 감시와 검사 실행 분리](ai-review-runs/m1-completion-v01/wholeflow-inspection-result-v01.md) |
| 정식 실패 관측·전송 제어 | [정식 07 중간 실패 관측](ai-review-runs/m1-completion-v01/formal07-interim-observation-v01.md) · [전송 제어와 전체 대화 연결](ai-review-runs/m1-completion-v01/wholeflow-dispatch-result-v01.md) |
| 대화 중 목표 변경·호출 기록 | [목표 변경과 단계별 근거 연결](ai-review-runs/m1-completion-v01/wholeflow-conversation-schedule-result-v01.md) · [역할별 호출 기록 검사와 보존한 실패](ai-review-runs/m1-completion-v01/wholeflow-conversation-audit-result-v01.md) |
| 정식 검사·전체 흐름 연결 | [정식 06 실패](ai-review-runs/m1-completion-v01/formal06-result-v01.md) · [정책 0.8 관련 50개 검사](ai-review-runs/m1-completion-v01/finalization-guard-result-v01.md) · [F01 의미 연결](ai-review-runs/m1-completion-v01/wholeflow-f01-meaning-result-v01.md) · [두 방식의 대화 연결](ai-review-runs/m1-completion-v01/wholeflow-conversation-result-v01.md) |
| 통합 후보 검사 진행 | [경계 정책·일반 M07 통합 결과](ai-review-runs/m1-completion-v01/guard-and-general-integration-result-v01.md) |
| 새 후보 정식 검사 결과 | [정식 검사 04 결과](ai-review-runs/m1-completion-v01/formal04-result-v01.md) · [기준선 재개·변경 30개 검사](ai-review-runs/m1-completion-v01/wholeflow-baseline-resume-result-v01.md) · [기준선 감시 연결 37개 검사](ai-review-runs/m1-completion-v01/wholeflow-baseline-monitor-result-v01.md) · [의미 연결 잔여 범위](ai-review-runs/m1-completion-v01/wholeflow-meaning-connection-gap-v01.md) · [답변 연결 17개 검사](ai-review-runs/m1-completion-v01/wholeflow-routing-review-result-v01.md) · [기준선 의미 연결 53개 검사와 8실패 보존](ai-review-runs/m1-completion-v01/wholeflow-baseline-meaning-result-v01.md) |
| 단순 기준선 준비 결과 | [기준선 연결안](ai-review-runs/m1-completion-v01/wholeflow-baseline-plan-v01.md) · [규약 11개 검사](ai-review-runs/m1-completion-v01/wholeflow-baseline-contract-result-v01.md) · [대화·제어 20개 검사](ai-review-runs/m1-completion-v01/wholeflow-baseline-workflow-result-v01.md) |
| 전체 흐름 연결의 국소 결과 | [답변 원장](ai-review-runs/m1-completion-v01/wholeflow-ledger-result-v01.md) · [F01→N05](ai-review-runs/m1-completion-v01/wholeflow-bridge-result-v01.md) · [전송·실패 연결](ai-review-runs/m1-completion-v01/wholeflow-transport-result-v01.md) · [질문→보고서 로컬 재생](ai-review-runs/m1-completion-v01/wholeflow-chain-result-v01.md) |
| 일반 M07 사본 결과와 남은 연결 | [일반 M07 보고서 연결](ai-review-runs/m1-completion-v01/general-m07-report-result-v01.md) · [과거 규약 호환](ai-review-runs/m1-completion-v01/general-m07-history-result-v01.md) · [전체 연결 사본 준비](ai-review-runs/m1-completion-v01/general-m07-candidate-preparation-v01.md) |
| 진행 중인 검사와 후속 설계 | [시간 초과 관측](ai-review-runs/m1-completion-v01/formal04-timeout-observation-v01.md) · [경계 검사 보완안](ai-review-runs/m1-completion-v01/formal04-boundary-followup-v01.md) · [일반 M07 설계](ai-review-runs/m1-completion-v01/general-m07-followup-plan-v01.md) · [시나리오 범위 대조](ai-review-runs/m1-completion-v01/scenario-inventory-v01.md) |
| 원래 실패 진단과 새 조건의 국소 검사 | [정책·시험 자료 보완과 로컬 결과](ai-review-runs/m1-completion-v01/fixture-profile-local-result-v01.md) · [8파일 진단](ai-review-runs/m1-completion-v01/isolated-diagnostic-result-v01.md) |
| 전체 검사 종료·실패와 다음 진단 | [정식 검사 03 결과](ai-review-runs/m1-completion-v01/formal-local-result-v01.md) · [같은 필수 사례의 실행 조건 대조](ai-review-runs/m1-completion-v01/fixed-full-observation-v01.md) |
| 최신 진행 상태와 남은 작업 | [현재 상태](STATUS.md) |
| M1 연속 작업·대표 판단 확인 | [중간 결과](ai-review-runs/m1-completion-v01/progress-snapshot-v01.md) · [AC별 남은 작업](ai-review-runs/m1-completion-v01/m1-remaining-acceptance-v02.md) · [F01 확인](ai-review-runs/m1-completion-v01/f01-representative-confirmation-v01.md) · [공개 범위](ai-review-runs/m1-completion-v01/PUBLIC-SOURCE-NOTES-v01.md) |
| v04 실제 실행·신원 누락 및 후속 차단 | [실제 결과](ai-review-runs/n05-aux-p2-run-v02/results-and-remaining-aux-p2-run-v02.md) · [사례 대조](ai-review-runs/n05-aux-p2-run-v02/case-evidence-table-v02.md) · [집계](ai-review-runs/n05-aux-p2-run-v02/p2-actual-evidence-v02.json) · [재개](ai-review-runs/n05-aux-p2-run-v02/START-HERE-aux-p2-run-v02.md) |
| P2 초기 실패·환경·프로세스 역할 보완 | [보완 결과](ai-review-implementations/n05-aux-p2-v02/results-and-remaining-aux-p2-v02.md) · [규약](ai-review-implementations/n05-aux-p2-v02/correction-contract-aux-p2-v02.md) · [집계](ai-review-implementations/n05-aux-p2-v02/p2-correction-evidence-v02.json) · [소스 지문](ai-review-implementations/n05-aux-p2-v02/source-snapshot-aux-p2-v02.json) · [재개](ai-review-implementations/n05-aux-p2-v02/START-HERE-aux-p2-v02.md) |
| 보조 프로세스 8종 실제 실패·후속 보완 | [실제 결과](ai-review-runs/n05-aux-p2-run-v01/results-and-remaining-aux-p2-run-v01.md) · [사례 대조](ai-review-runs/n05-aux-p2-run-v01/case-evidence-table-v01.md) · [집계](ai-review-runs/n05-aux-p2-run-v01/p2-actual-evidence-v01.json) · [재개](ai-review-runs/n05-aux-p2-run-v01/START-HERE-aux-p2-run-v01.md) |
| 보조 프로세스 8종 실행 준비·사전검사 | [준비 규약](ai-review-implementations/n05-aux-p2-v01/p2-execution-preparation-v01.md) · [결과](ai-review-implementations/n05-aux-p2-v01/results-and-remaining-aux-p2-v01.md) · [집계](ai-review-implementations/n05-aux-p2-v01/p2-preparation-evidence-v01.json) · [소스 지문](ai-review-implementations/n05-aux-p2-v01/source-snapshot-aux-p2-v01.json) · [재개](ai-review-implementations/n05-aux-p2-v01/START-HERE-aux-p2-v01.md) |
| 보조 프로세스 규약 적용·자료 검사 | [결과](ai-review-implementations/n05-aux-process-v01/results-and-remaining-aux-process-v01.md) · [적용 규약](ai-review-implementations/n05-aux-process-v01/implementation-contract-aux-process-v01.md) · [집계](ai-review-implementations/n05-aux-process-v01/aux-process-evidence-v02.json) · [소스 지문](ai-review-implementations/n05-aux-process-v01/source-snapshot-aux-process-v01.json) · [재개](ai-review-implementations/n05-aux-process-v01/START-HERE-aux-process-v01.md) |
| 보조 프로세스 기록 규약·최소 재현 계획 | [규약](ai-review-planning/n05-aux-process-protocol-v01/aux-process-protocol-v01.md) · [재현 계획](ai-review-planning/n05-aux-process-protocol-v01/minimal-reproduction-plan-v01.md) · [사례 명세](ai-review-planning/n05-aux-process-protocol-v01/reproduction-cases-v01.json) · [작성 결과](ai-review-planning/n05-aux-process-protocol-v01/planning-result-and-next-v01.md) · [재개](ai-review-planning/n05-aux-process-protocol-v01/START-HERE-aux-process-protocol-v01.md) |
| 과거 전체의 관찰 누락50건 대조 | [계획](ai-review-implementations/n05-observation-audit-v01/observation-audit-plan-v01.md) · [결과](ai-review-implementations/n05-observation-audit-v01/results-and-remaining-observation-audit-v01.md) · [50행 근거표](ai-review-implementations/n05-observation-audit-v01/pid-evidence-table-v01.md) · [집계](ai-review-implementations/n05-observation-audit-v01/observation-audit-summary-v01.json) · [재개](ai-review-implementations/n05-observation-audit-v01/START-HERE-observation-audit-v01.md) |
| 중첩 부모 관찰 연결·실패 차단 | [계획](ai-review-implementations/n05-observer-connection-v01/observer-connection-plan-v01.md) · [결과](ai-review-implementations/n05-observer-connection-v01/results-and-remaining-observer-connection-v01.md) · [재개](ai-review-implementations/n05-observer-connection-v01/START-HERE-observer-connection-v01.md) |
| 중첩 테스트 부모 관찰 누락 진단 | [계획](ai-review-implementations/n05-observer-repro-v02/minimal-reproduction-plan-v02.md) · [결과](ai-review-implementations/n05-observer-repro-v02/results-and-remaining-observer-v02.md) · [재개](ai-review-implementations/n05-observer-repro-v02/START-HERE-observer-v02.md) |
| 과거 비교 자료·관찰 모듈 분리 | [계획](ai-review-implementations/n05-dependencies-v01/dependency-separation-plan-v01.md) · [결과](ai-review-implementations/n05-dependencies-v01/results-and-remaining-dependencies-v01.md) · [재개](ai-review-implementations/n05-dependencies-v01/START-HERE-dependencies-v01.md) |
| 정식 중단 정책·고정/전체 실행 | [계획](ai-review-implementations/n05-formal-v01/formal-policy-and-run-plan-v01.md) · [결과](ai-review-implementations/n05-formal-v01/results-and-remaining-formal-v01.md) · [재개](ai-review-implementations/n05-formal-v01/START-HERE-formal-v01.md) |
| 공통 수용 보고서·정식 재개 조건 | [규약](ai-review-implementations/n05-acceptance-v03/common-acceptance-protocol-v03.md) · [결과](ai-review-implementations/n05-acceptance-v03/results-and-remaining-acceptance-v03.md) · [재개](ai-review-implementations/n05-acceptance-v03/START-HERE-acceptance-v03.md) |
| 기능·처리시간·중단 판정 분리 | [규약](ai-review-implementations/2026-12-12-n05-time-v01/time-decision-protocol-v01.md) · [결과](ai-review-implementations/2026-12-12-n05-time-v01/results-and-remaining-time-v01.md) · [재개](ai-review-implementations/2026-12-12-n05-time-v01/START-HERE-time-v01.md) |
| 고정10개 실행·전체 차단 | [결과](ai-review-implementations/2026-12-12-n05-collector-v01/results-and-remaining-fixed-full-v01.md) · [집계](ai-review-implementations/2026-12-12-n05-collector-v01/fixed-full-evidence-summary-v01.json) · [재개 안내](ai-review-implementations/2026-12-12-n05-collector-v01/START-HERE-fixed-full-v01.md) |
| 고정·전체 실행기와 소유 프로세스 관찰 | [결과](ai-review-implementations/2026-12-12-n05-collector-v01/results-and-remaining-collector-v01.md) · [구현](ai-review-implementations/2026-12-12-n05-collector-v01/implementation-collector-v01.md) · [재개 안내](ai-review-implementations/2026-12-12-n05-collector-v01/START-HERE-collector-v01.md) |
| T01 단계·준비·수용 조건 적용 | [결과](ai-review-implementations/2026-12-12-n05-t01-v01/results-and-remaining-t01-v01.md) · [구현 범위](ai-review-implementations/2026-12-12-n05-t01-v01/implementation-t01-v01.md) · [재개 안내](ai-review-implementations/2026-12-12-n05-t01-v01/START-HERE-t01-v01.md) |
| T01 시간 기준·전체 검사 수용 계획 | [계획](ai-review-planning/2026-12-12-n05-t01-acceptance-v01/t01-and-full-acceptance-plan-v01.md) · [실행·검사 계약](ai-review-planning/2026-12-12-n05-t01-acceptance-v01/execution-and-local-checks-v01.md) · [재개 안내](ai-review-planning/2026-12-12-n05-t01-acceptance-v01/START-HERE.md) |
| 취소 시험 대기 순서·정리 보완 | [결과](ai-review-implementations/2026-12-12-n05-track-v01/results-and-remaining-track-v01.md) · [다음 조건](ai-review-implementations/2026-12-12-n05-track-v01/next-scope-track-v01.md) · [재개 안내](ai-review-implementations/2026-12-12-n05-track-v01/START-HERE-track-v01.md) |
| 독립 검사 내 자료 공유·T02 결과·취소 실패 | [결과](ai-review-implementations/2026-12-12-n05-scope-v01/results-and-remaining-scope-v01.md) · [다음 작업](ai-review-implementations/2026-12-12-n05-scope-v01/next-scope-scope-v01.md) · [재개 안내](ai-review-implementations/2026-12-12-n05-scope-v01/START-HERE-scope-v01.md) |
| 최신 취소 처리 보완·T02 내부 계측 | [결과](ai-review-implementations/2026-12-12-n05-cancel-v01/results-and-remaining-cancel-v01.md) · [다음 후보](ai-review-implementations/2026-12-12-n05-cancel-v01/next-scope-cancel-v01.md) · [재개 안내](ai-review-implementations/2026-12-12-n05-cancel-v01/START-HERE-cancel-v01.md) |
| 최신 준비·검사·Worker 계측 | [결과](ai-review-implementations/2026-12-12-n05-phase-v01/results-and-remaining-phase-v01.md) · [다음 범위](ai-review-implementations/2026-12-12-n05-phase-v01/next-scope-and-resume-phase-v01.md) · [재개 안내](ai-review-implementations/2026-12-12-n05-phase-v01/START-HERE-phase-v01.md) |
| 최신 동일성 경계 적용·검사 | [결과](ai-review-implementations/2026-12-12-n05-id-v01/results-and-remaining-identity-v08.md) · [과거 응답 대조](ai-review-implementations/2026-12-12-n05-id-v01/historical-compatibility-v01.md) · [재개 안내](ai-review-implementations/2026-12-12-n05-id-v01/START-HERE-identity-v08.md) |
| 최신 동일성·행동 조건 경계 기획 | [보완안](ai-review-planning/2026-12-12-n05-identity-boundary-v01/identity-boundary-plan-v01.md) · [근거·대비 사례](ai-review-planning/2026-12-12-n05-identity-boundary-v01/boundary-evidence-and-cases.md) · [문서 점검](ai-review-planning/2026-12-12-n05-identity-boundary-v01/document-check.md) |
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

이전 전체 실패의 Node 문맥 누락46건·종료/관찰4건을 원시 기록의 부모/자식·실제 호출 경로와 대조합니다. 이번 연결로 설명되는 항목, 다른 진입점, 종료 기록 문제를 나누고 남은 보완·재실행 범위를 정합니다. 과거 판정을 수정하거나 전체 실행을 먼저 재개하지 않습니다. [결과와 재개](ai-review-implementations/n05-observer-connection-v01/START-HERE-observer-connection-v01.md)

기존 시간 초과·전체 로컬 증명·실제 모델 의미 정확성·반복 일관성·사용자 최종 확인·M1 완료 기준 종합은 남습니다. R3-B 미확정과 DEC01–DEC03 제한 승인을 유지합니다.

라이선스는 아직 지정하지 않았습니다. 외부 프로젝트는 재사용 후보로 검토한 것과 실제 도입한 것을 구분해 각 문서에 기록합니다.
