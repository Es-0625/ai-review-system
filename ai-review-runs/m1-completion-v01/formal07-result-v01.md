# 정식 07 전체 검사 종료 결과 0.1

**M1 미완료. 전체 검사 139/139파일을 수집했고, 통과 2098·실패 1·취소 5다. 정식 통과 증명을 발급하지 않았다.**

선행 고정 검사 10/10 이후 전체 검사를 한 번 실행했다. 전체 파일 동시 수는 1이며, 실행 중 후보를 수정하거나 성공할 때까지 재호출하지 않았다. 실제 모델 호출은 0이다.

| 실패·중단이 관측된 검사 | 종류 | 관측 지속시간 ms |
|---|---|---:|
| latency real worker preserves periodic full false and fresh required full true | phase_deadline | 46922.71 |
| latency SPEC03 predecessor diagnostic failure cannot erase an already observed receipt failure | native_case_timeout | 47305.20 |
| latency SPEC02 read-back unavailability keeps current call on hold without claiming persisted observations | native_case_timeout | 47459.23 |
| latency real worker retains code guard over isolated bytes during active transport | native_case_timeout | 55763.08 |
| latency real worker retains plan guard over isolated bytes during active transport | native_case_timeout | 64960.43 |
| latency real worker retains request guard over isolated bytes during active transport | native_case_timeout | 41969.84 |

native 집계는 총 2104개이며 skipped 0·todo 0다. 공통 판정의 기록 무결성은 `unavailable`, 기능 판정은 `unverified`, 정리 상태는 `settled`다. 이 상태들을 native 통과 수와 혼동하지 않는다. 기능 단언이 끝나기 전에 중단된 결과는 기능 정상으로 판정하지 않는다.

종료 후 동결 근거 검사는 `passed`다. 후보 지문은 `8d09207d7dcc37a199ddcc8212db8185f66d016707cad4fca8069dab034b5eed`이며 원본·실패·중단 원기록을 그대로 보존한다. 시간 경계 초과 자체와 그 원인·제품 기능 오류를 구분한다. 제품 처리시간의 성능 요구를 새로 설정하지 않았다.

실제 S08 18건·전체 대화 비교는 계속 차단한다. 전체 종료·원본 보존·프로세스 정리가 확인된 경우에만 준비된 실패 파일별 추적 진단을 한 번 수행한다. 추적은 원래 native/단계 경계와 단언을 유지하며, 진단 통과를 정식 전체 증명으로 대체하지 않는다.

R02 확인은 P01–P04 입력 표현 동등성만 해당한다. F01 대표 네 판단과 M07 DEC01–DEC03의 승인 범위를 유지한다. R3-B는 undetermined, 전체 user_final은 not_run, approval_expanded는 false다.

[수치와 원근거 지문](formal07-result-v01.json) · [완료까지 남은 기준](m1-remaining-acceptance-v03.md)
