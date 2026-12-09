**M1 → N05-P3 · 이번 연결·고정 비교·기록 완료 · 실제 4/4·172/172 통과 · 1차 목표 미완료.**

# 실행 연결 계획의 완료 대조 0.1

기준일: 2026-12-09, Asia/Seoul.

[검토 당시 계획](execution-connection-plan-v01.md)은 품질 검토의 해시에 연결된 원문이므로 수정하지 않았다. 그 문서의 미체크 표시는 계획 시점의 상태다. 아래 표가 이번 요청의 최종 완료 상태이며 원본·실패 기록의 판정을 소급 변경하지 않는다.

| 계획 단계 | 실제 완료 상태 | 근거 |
|---|---|---|
| 새 입력·원본 보존 | 11,059개 입력 준비, 메타데이터 4개만 재연결, 원본 11,142개 대조 | [준비 기록](../../PUBLICATION.md#omitted-evidence), [입력 검토 32항목](../../PUBLICATION.md#omitted-evidence) |
| 실행 연결·로컬 검사 | 범위·PID·정확한 입력·일회 예약·실패 기록·후속 차단 연결, 102개 단위·3개 로컬·40개 구문·3개 CLI 검사 통과 | [로컬 검증](../../PUBLICATION.md#omitted-evidence) |
| 독립 검토 | 사양 27항목·가상 검사 9개, 품질 17항목 통과 | [사양](../../PUBLICATION.md#omitted-evidence), [품질](../../PUBLICATION.md#omitted-evidence) |
| 실행 범위 활성화 | 초기 범위 원문을 보존하고 고정 비교만 허용; 모델·외부 프로브 허용 안 함 | [활성화 기록](../../PUBLICATION.md#omitted-evidence), [해시 연결 허용 기록](../../PUBLICATION.md#omitted-evidence) |
| 실제 사전검사 | 외부 사전검사와 세션 내부 사전검사 모두 통과 | [사전검사 명령](../../PUBLICATION.md#omitted-evidence), [세션 사전검사](../../PUBLICATION.md#omitted-evidence) |
| 고정 관측 | C01-A1 → C02-B1 → C03-B2 → C04-A2를 각 한 번, 총 172/172 통과; 관측·노출 조건 모두 충족 | [실행 결과](../../PUBLICATION.md#omitted-evidence) |
| 최종 보존·수치 확인 | 이전 원본·기존 입력 유지, 추가 28,816개 기록 허용 범위 확인, 별도 대조 589항목 통과 | [해시 대조](../../PUBLICATION.md#omitted-evidence), [결과 재대조](../../PUBLICATION.md#omitted-evidence) |
| 결과·인계 | 이번 결과와 남은 한계·다음 기획을 기록 | [결과 MD](results-and-remaining-concurrency-run-v01.md), [다시 시작](START-HERE-concurrency-run-v01.md), [완료 색인](../../PUBLICATION.md#omitted-evidence) |

고정 비교 단계는 완료됐지만 최초 중간 종료 오류의 원인은 미확정이다. 고유 검사 43개의 네 번 통과를 전체 95파일 통과, 실제 모델 평가의 정확성, 장기 안정성 또는 M1 완료로 확대하지 않는다. 실제 관측에서 실패가 발생하지 않아 실제 실패 후 중단 분기는 이번 네 회차에서 새로 실행되지 않았다. 해당 제어의 근거는 별도 작성형 로컬 검사다.

R3-B `undetermined`·`preparation_only`, 실물 동일성 미확인·비차단·`no_merge_no_delete`, 제한된 승인 범위, 기대표 204개, 외부 정답표 12개 의존, `M1_complete=false`, `next_actual_evaluation_ready=false`를 유지한다. 기존 `actual_execution=not_run_unverified`는 원래 의미/구현 대상의 상태이며 이번 진단 검사 파일 4회 실행 수와 별개다.

다음 작업은 최초 실패와 이번 미재현의 조건·관측 공백 대조를 바탕으로 가설 하나와 다음 고정 관측 범위를 정하는 기획이다. 추가 실행·같은 회차 재호출은 이번 완료 범위에 포함하지 않는다.
