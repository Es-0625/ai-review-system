# 정식 08 전체 검사 종료 결과 0.1

**M1 미완료. 실행기 정식 검사는 통과했다. 고정 10/10, 전체 139파일·2,104/2,104 통과이며 실패·취소·건너뜀은 0이다. 현재 후보의 전체 통과 근거를 발급했다. 실제 모델 평가는 아직 0건이다.**

정식 07의 원본과 실패를 보존하고, 무결성 시험 파일의 test 가져오기 한 줄을 기존 Worker 수명주기 연결로 바꾼 후보를 한 번 검사했다. 다른 로컬 검사·사본 생성·빌드를 겹치지 않는 운영 조건을 사전에 기록했다. 제품 코드·기능 단언·native 선언·T01 단계 경계는 그대로다. 사용자의 모든 백그라운드 프로그램을 격리했다는 뜻은 아니다.

| 검사 범위 | 결과 |
|---|---|
| 고정 T01–T10 | 10/10 통과, 모든 정리 확인 |
| 전체 실행 | 139파일, 2,104/2,104 통과, 한 번 실행 |
| 기록 무결성·기능 | passed / passed |
| 원시 근거 재확인 | 644파일 passed |
| 생성 프로세스 | 454개, 종료 후 활성 0개, 강제 종료 0개 |
| 종료 후 동결 근거 | passed, 후보 변경 없음 |
| 정식 전체 근거 | full_proof_issued=true |
| 제품 성능·실제 의미 정확성 | 이번 실행의 평가 대상 아님 |

고정 10개는 전체 검사와 겹치므로 합쳐서 고유 검사 2,114개로 보고하지 않는다. native 전체 관측 시간은 7131146.5231ms였다. 시간 관측은 성능 보장이나 최초 지연 원인 증명으로 사용하지 않는다.

## 이전 실패와 이번 결과

| 검사 | 정식 07 | 정식 08 |
|---|---|---|
| latency real worker preserves periodic full false and fresh required full true | failed | passed |
| latency SPEC03 predecessor diagnostic failure cannot erase an already observed receipt failure | failed | passed |
| latency SPEC02 read-back unavailability keeps current call on hold without claiming persisted observations | failed | passed |
| latency real worker retains code guard over isolated bytes during active transport | failed | passed |
| latency real worker retains plan guard over isolated bytes during active transport | failed | passed |
| latency real worker retains request guard over isolated bytes during active transport | failed | passed |

T01 전체 실행은 준비 13291.0645ms, 검증 3514.7787ms, 정리 6.1270ms로 각 기존 단계 조건을 충족했다. Worker 작업 4개와 기능 단언 6개가 실제 완료됐다. 정식 07의 중단 시각을 정상 완료 시간처럼 취급하거나 속도 개선율을 산출하지 않는다.

수정된 무결성 7개 검사는 이번 전체 실행에서도 모두 통과했고, 각 Worker의 종료가 해당 검사 종료보다 앞선 것을 사건 기록으로 대조했다. 원래 07에서 확인했던 검사 간 Worker 생존은 이번 정상 경로에서 관찰되지 않았다. 기존 수명주기 검사에는 의도적인 native 취소 후 정리가 포함되지만, 새 7개 모두에 각각 취소를 주입한 시험은 아니다. 07과 08은 코드 한 줄뿐 아니라 실행 시점·겹치는 작업 조건도 다르므로 최초 지연 원인을 하나로 확정하지 않는다.

## 실제 평가 재개 범위

후보 `c305091df674b4ddabc9546731b7695ea88892f00194369c0ac2e0e6cc2871b2`와 정식 08 근거에 맞춘 새 S08 준비 버전을 만든다. 기존 07을 가리키던 준비 스크립트는 그대로 보존한다. 환경·전송 사전검사가 통과한 배치만 실제 실행하며, 고정 여섯 자료를 세 번 평가하는 18개 일정·자동 재시도 0·이전 배치 완전 유효 조건을 유지한다. 실패·미확인이 나오면 원본을 보존하고 다음 배치를 차단한다.

S08은 고정된 기존 출력의 M07 재검토다. 최초 요청부터 F01→N05까지의 후보·기준선 대화 비교, 별도 자료, 사용자 의미 확인을 대신하지 않는다. 준비된 156개 대화 일정은 별도 실행 근거를 연결하기 전까지 preparation_only이며 M1 완료가 아니다.

R02의 사용자 확인은 P01–P04 입력 표현 동등성만 해당한다. F01 대표 네 판단·M07 DEC01–DEC03의 기존 승인 범위, M07-U01/U02 대기, R3-B undetermined, 전체 user_final not_run, approval_expanded=false를 유지한다.

[수치·원근거·Worker 순서](formal08-result-v01.json) · [이전 정식 실패](formal07-result-v01.md) · [수정 범위](integrity-owner-result-v01.md) · [사전 운영 조건](formal08-operating-plan-v01.md)
